"""Exercise the blind freeze/join commands with fictional data and original design receipts."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BASE = ["patient_id", "bmi_kg_m2", "eligible_non_bmi", "bmi_reference", "bmi_full",
        "no_bmi_reference", "no_bmi_full"]
END = ["patient_id", "followup_days", "pfs_event"]


def write(path, fields, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f); w.writerow(fields); w.writerows(rows)


def verify(design, protocol):
    results = []
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        raw, end, bundle, output = (d / s for s in ("base.csv", "endpoint.csv", "lock.json", "paired.csv"))
        def run(label, parts, error=None):
            res = subprocess.run([sys.executable, str(HERE / "blind_roster.py"), *map(str, parts)],
                                 capture_output=True, text=True)
            if error is None:
                assert res.returncode == 0, res.stderr
            else:
                assert res.returncode == 2 and error in res.stderr, (label, res.stderr)
            results.append(label)
            return json.loads(res.stdout) if res.stdout else None
        def f(mode, out=bundle, path=raw):
            return ["freeze", "--trial", "fictional", "--data-version", "synthetic-v1",
                    "--design", design, "--protocol", protocol, "--design-sha256",
                    hashlib.sha256(design.read_bytes()).hexdigest(), "--baseline", path,
                    "--bmi-status", mode, "--bundle", out]
        def j(digest, name="primary", path=output, lock=bundle):
            return ["join", "--bundle", lock, "--endpoint", end, "--expected-sha256", digest,
                    "--analysis", name, "--output", path]
        base = [["A", 24, 1, .30,.20,.25,.20], ["B", "", 1, "", "",.60,.61],
                ["C", 27, 0,"","","",""]]
        write(raw, BASE, base)
        info = run("partial BMI routes to three frozen comparisons", f("collected"))
        assert info["analyses"] == {"primary":1, "sensitivity_measured":1, "sensitivity_all":2}
        digest = info["bundle_sha256"]
        assert hashlib.sha256(bundle.read_bytes()).hexdigest() == digest
        run("refuses existing baseline bundle", f("collected"), "File exists")
        run("wrong external digest rejected before endpoint exists", j("0" * 64), "externally retained")
        altered = d/"altered"; altered.write_bytes(bundle.read_bytes().replace(b'0.2',b'0.4',1))
        run("changed baseline bundle rejected before endpoint exists", j(digest, lock=altered), "externally retained")
        valid = [["B", 300, 0],["A", 42, 1]]
        for label, vals, msg in [
            ("missing ID", valid[:1], "exactly match"),
            ("extra ID", valid+[["C", 12, 0]], "exactly match"),
            ("substituted ID", [valid[0],["X", 42, 1]], "exactly match"),
            ("duplicate ID", valid+[valid[0]], "unique"),
            ("negative followup", [valid[0],["A",-1,1]], "numeric"),
            ("unknown event", [valid[0],["A",42,2]], "0 or 1")]:
            write(end,END,vals);run(label, j(digest), msg)
            assert not output.exists()
        write(end,END,valid)
        assert run("join scores by ID on permuted endpoint file",j(digest))["paired"] == 1
        with output.open() as stream:
            assert list(csv.DictReader(stream)) == [dict(patient_id="A", followup_days="42", pfs_event="1",
                                                         risk_a="0.2",risk_b="0.3")]
        run("refuses overwriting joined output", j(digest), "File exists")
        assert run("BMI-free sensitivity on wider roster",j(digest, "sensitivity_all", d/"all"))["paired"]==2
        assert run("BMI-free sensitivity on same primary roster",j(digest, "sensitivity_measured", d/"same"))["paired"]==1
        valid_full = [base[0][:5]+["",""],base[2]]
        write(raw,BASE,valid_full)
        assert run("fully observed BMI uses measured pair only", f("collected",d/"complete"))["analyses"] == {"primary":1}
        write(raw,BASE,[base[1]])
        assert run("verified structural unavailability routes to frozen BMI-free pair", f("never_measured",d/"none"))["analyses"] == {"primary":1}
        run("ambiguous zero coverage when collected rejected", f("collected",d/"zero"), "Resolve before")
        write(raw,BASE,base)
        run("numeric BMI inconsistent with whole-cohort unavailability", f("withheld", d/"bad"), "conflicts")
        write(raw,BASE,base + [base[0]])
        run("duplicate baseline ID", f("collected",d/"duplicate"), "unique")
        write(raw,BASE+["pfs_event"],[base[0]+[1]])
        run("endpoint-bearing baseline schema rejected", f("collected",d/"extra"), "header")
        write(raw,BASE,[base[0][:3]+["nan",.1,.2,.3], base[1]])
        run("nonfinite prediction", f("collected",d/"nan"), "numeric")
        write(raw,BASE,base)
        args=f("collected",d/"design")
        args[args.index("--design-sha256")+1]="1"*64
        run("wrong design pin", args, "pinned design")
        bad_doc = json.loads(design.read_bytes())
        key = "bmi_pair_for_measured_bmi"
        bad_doc[key]["full"] = bad_doc[key]["reference"]
        fake = d/"wrong_models.json"; fake.write_text(json.dumps(bad_doc))
        args=f("collected", d/"bad-models"); args[args.index("--design")+1]=fake
        args[args.index("--design-sha256")+1]=hashlib.sha256(fake.read_bytes()).hexdigest()
        run("identical reference and full model fingerprints",args,"model fingerprint")
    return {"source":"fictional independent CLI fixtures", "checks":results, "count":len(results),
            "new_patient_outcome_files_used":0}

def fictional_design(directory):
    protocol=directory/"fictional-protocol.md"
    protocol.write_text("Fictional 183-day baseline roster test. No clinical use.\n")
    demo={"protocol_sha256":hashlib.sha256(protocol.read_bytes()).hexdigest(), "horizon_elapsed_days":183}
    for key in ("bmi_pair_for_measured_bmi", "bmi_free_pair_if_numeric_BMI_unavailable"):
        demo[key]={role:hashlib.sha256(("fictional "+key+" "+role).encode()).hexdigest()
                   for role in ("reference","full")}
    design=directory/"fictional-design.json"
    design.write_text(json.dumps(demo))
    return design, protocol


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="*",type=Path,metavar="DESIGN_AND_PROTOCOL")
    a=p.parse_args()
    if len(a.files) not in (0,2):
        p.error("Supply both design and protocol, or omit both for the fictional demonstration.")
    with tempfile.TemporaryDirectory() as directory:
        paths=a.files or fictional_design(Path(directory))
        r=verify(*paths)
        r["verified_design"]="supplied design and protocol" if a.files else "temporary fictional design and protocol"
        print(json.dumps(r,indent=2))
