"""Freeze prescored baseline rosters and match a later PFS export by exact ID."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path

BASE = ("patient_id", "bmi_kg_m2", "eligible_non_bmi", "bmi_reference", "bmi_full",
        "no_bmi_reference", "no_bmi_full")
END = ("patient_id", "followup_days", "pfs_event")
PAIR_KEYS = ("bmi_pair_for_measured_bmi", "bmi_free_pair_if_numeric_BMI_unavailable")
BMI_STATUS = ("collected", "never_measured", "category_only", "withheld")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def save_once(path, data):
    # Hard link publishes the fully written, mode-0600 file and fails if path exists.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        with tmp.open("wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, path)
    finally:
        tmp.unlink()


def read_rows(data, fields):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    require(reader.fieldnames is not None and sorted(reader.fieldnames) == sorted(fields),
            "CSV must contain exactly the documented header fields, once each.")
    rows = {}
    for row in reader:
        require(None not in row and None not in row.values(), "Malformed CSV row.")
        key = row["patient_id"]
        require(key and key == key.strip() and key.isprintable() and key not in rows,
                "Patient keys must be nonempty, unique and have no padding or control characters.")
        rows[key] = row
    require(rows, "Empty patient roster.")
    return rows


def number(s, low, high):
    x = float(s)
    require(math.isfinite(x) and low <= x <= high, "Invalid numeric value or units.")
    return x


def freeze(a):
    design_raw = a.design.read_bytes()
    require(sha(design_raw) == a.design_sha256, "Design file differs from the pinned design digest.")
    design = json.loads(design_raw)
    require(sha(a.protocol.read_bytes()) == design["protocol_sha256"] and
            design["horizon_elapsed_days"] == 183, "Unexpected protocol or risk horizon.")
    models = {key: design[key] for key in PAIR_KEYS}
    for pair in models.values():
        require(set(pair) == {"reference", "full"} and pair["reference"] != pair["full"] and
                all(re.fullmatch(r"[0-9a-f]{64}", v) for v in pair.values()),
                "Missing or malformed model fingerprint.")
    require(a.trial.strip() and a.data_version.strip(), "Trial identifier and data version required.")
    data = a.baseline.read_bytes()
    rows = read_rows(data, BASE)
    observed = set()
    eligible = set()
    for key, row in rows.items():
        if row["bmi_kg_m2"]:
            number(row["bmi_kg_m2"], 4, 300)
            observed.add(key)
        require(row["eligible_non_bmi"] in {"0", "1"}, "Invalid baseline eligibility flag.")
        if row["eligible_non_bmi"] == "1":
            eligible.add(key)
    require(eligible, "No otherwise eligible patients.")
    if a.bmi_status == "collected":
        require(observed & eligible, "No usable numeric BMI for an eligible patient. Resolve before freezing.")
        analyses = {"primary": ("bmi", eligible & observed)}
        if len(observed) < len(rows):
            analyses["sensitivity_measured"] = ("no_bmi", eligible & observed)
            analyses["sensitivity_all"] = ("no_bmi", eligible)
    else:
        require(not observed, "Structural BMI status conflicts with measured BMI.")
        analyses = {"primary": ("no_bmi", eligible)}
    required = {(key, kind) for kind, roster in analyses.values() for key in roster}
    for key,row in rows.items():
        for kind in ("bmi", "no_bmi"):
            scores = [row[kind + "_" + suffix] for suffix in ("reference", "full")]
            if (key, kind) in required:
                for s in scores:
                    number(s, 0, 1)
            else:
                require(scores == ["", ""], "Unexpected predictions outside the specified route.")
    scores_by_analysis = {}
    for name, (kind, roster) in analyses.items():
        scores_by_analysis[name] = {
            "model_pair": kind,
            "scores": {key: [float(rows[key][kind + "_reference"]), float(rows[key][kind + "_full"])]
                       for key in sorted(roster)},
        }
    obj = {"format": "paired-roster-v1", "trial": a.trial, "data_version": a.data_version,
           "protocol_sha256": design["protocol_sha256"], "design_sha256": sha(design_raw),
           "model_fingerprints": models, "source_baseline_sha256": sha(data),
           "horizon_days": 183, "bmi_status": a.bmi_status, "all_baseline_rows": len(rows),
           "bmi_observed": len(observed), "eligible_non_bmi": len(eligible),
           "analyses": scores_by_analysis}
    blob = dump(obj)
    save_once(a.bundle, blob)
    return {"bundle_sha256": sha(blob), "all_baseline_rows": len(rows), "bmi_observed": len(observed),
            "analyses": {name: len(entry["scores"]) for name,entry in scores_by_analysis.items()}}


def join(a):
    data = a.bundle.read_bytes()
    require(sha(data) == a.expected_sha256, "Frozen bundle differs from the externally retained digest.")
    b = json.loads(data)
    require(b["format"] == "paired-roster-v1" and a.analysis in b["analyses"], "Unknown bundle or analysis.")
    domain = {key for entry in b["analyses"].values() for key in entry["scores"]}
    # The endpoint file is first opened here, after external digest and analysis checks.
    rows = read_rows(a.endpoint.read_bytes(), END)
    require(rows.keys() == domain, "Endpoint keys must exactly match the union of frozen analysis IDs.")
    for row in rows.values():
        number(row["followup_days"], 0, math.inf)
        require(row["pfs_event"] in {"0", "1"}, "PFS event must be 0 or 1.")
    report = io.StringIO(newline="")
    w = csv.writer(report)
    w.writerow((*END, "risk_a", "risk_b"))
    scores = b["analyses"][a.analysis]["scores"]
    for key, (ref, full) in sorted(scores.items()):
        w.writerow((key, rows[key]["followup_days"], rows[key]["pfs_event"], full, ref))
    save_once(a.output, report.getvalue().encode())
    return {"analysis": a.analysis, "paired": len(scores), "risk_a": "full", "risk_b": "reference"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="op", required=True)
    f = sub.add_parser("freeze"); j = sub.add_parser("join")
    for flag in ("baseline", "design", "protocol", "bundle"):
        f.add_argument("--" + flag, type=Path, required=True)
    for flag in ("design-sha256", "trial", "data-version"):
        f.add_argument("--" + flag, required=True)
    f.add_argument("--bmi-status", required=True, choices=BMI_STATUS)
    for flag in ("bundle", "endpoint", "output"):
        j.add_argument("--" + flag, type=Path, required=True)
    j.add_argument("--expected-sha256", required=True)
    j.add_argument("--analysis", choices=("primary", "sensitivity_measured", "sensitivity_all"), required=True)
    a = p.parse_args()
    try:
        print(json.dumps(freeze(a) if a.op == "freeze" else join(a), sort_keys=True))
    except (ValueError, KeyError, OSError, csv.Error) as e:
        p.exit(2, f"Input error: {e}\n")

if __name__ == "__main__":
    main()
