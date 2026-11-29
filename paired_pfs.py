"""Compare two frozen event-risk predictions on one prespecified patient roster."""

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path


FIELDS = ("patient_id", "followup_days", "pfs_event", "risk_a", "risk_b")


def probability(text):
    if not text.strip():
        return None
    value = float(text)
    if not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError("Risks must be probabilities between zero and one.")
    return value


def read_cohort(stream):
    reader = csv.DictReader(stream)
    if not reader.fieldnames or sorted(reader.fieldnames) != sorted(FIELDS):
        raise ValueError("The CSV must contain each of the five documented fields once.")
    patients = set()
    rows = []
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("Malformed CSV row.")
        patient = row["patient_id"].strip()
        if not patient or patient in patients:
            raise ValueError("Each eligible patient needs one nonempty, unique ID.")
        patients.add(patient)
        day = float(row["followup_days"])
        if not math.isfinite(day) or day < 0 or row["pfs_event"] not in {"0", "1"}:
            raise ValueError("Follow-up must be nonnegative and event must be 0 or 1.")
        rows.append((day, int(row["pfs_event"]), probability(row["risk_a"]), probability(row["risk_b"])))
    if not rows:
        raise ValueError("The prespecified patient roster is empty.")
    return rows


def compare(rows, horizon):
    if not math.isfinite(horizon) or horizon <= 0:
        raise ValueError("Use a positive, finite horizon.")
    paired = [row for row in rows if row[2] is not None and row[3] is not None]
    report = {
        "horizon_days": horizon,
        "eligible": len(rows),
        "score_a_available": sum(row[2] is not None for row in rows),
        "score_b_available": sum(row[3] is not None for row in rows),
        "paired": len(paired),
    }
    if not paired:
        return dict(report, status="no common predictions")

    # Reverse Kaplan-Meier on the paired cohort. Events precede censoring at ties.
    events = Counter(t for t, event, _, _ in paired if event and t <= horizon)
    censored = Counter(t for t, event, _, _ in paired if not event and t <= horizon)
    at_risk = len(paired)
    g = 1.0
    g_before = {}
    for t in sorted(events.keys() | censored.keys()):
        g_before[t] = g
        at_risk -= events[t]
        if censored[t]:
            g *= 1 - censored[t] / at_risk
            at_risk -= censored[t]
    report.update(events_by_horizon=sum(events.values()), censored_by_horizon=sum(censored.values()),
                  followed_past_horizon=at_risk, censoring_survival_at_horizon=g)
    if g <= 0:
        return dict(report, status="insufficient follow-up support")

    totals = [0.0, 0.0]
    for day, event, risk_a, risk_b in paired:
        if day > horizon:
            observed, denominator = 0, g
        elif event:
            observed, denominator = 1, g_before[day]
        else:
            continue
        for i, risk in enumerate((risk_a, risk_b)):
            totals[i] += (observed - risk) ** 2 / denominator
    a, b = (total / len(paired) for total in totals)
    status = "full prespecified roster" if len(paired) == len(rows) else "paired subset only"
    return dict(report, status=status, brier_a=a, brier_b=b, difference_a_minus_b=a-b)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--horizon", type=float, required=True, help="Days after the agreed prediction time")
    args = parser.parse_args()
    try:
        with args.csv_file.open(newline="", encoding="utf-8-sig") as stream:
            result = compare(read_cohort(stream), args.horizon)
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f"Input error: {exc}\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
