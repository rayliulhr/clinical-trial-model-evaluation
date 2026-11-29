# Data and publication scope

The case study describes Hongrui Liu's evaluation work in a collaborative oncology project. Clinical records, study-level performance estimates, shared model code and weights, meeting materials and third-party documents stay with their respective owners. The repository contains original educational implementations, synthetic outputs, audits and aggregate analyses of published clinical datasets and links to original sources.

| Public program | Origin of its inputs | Saved output |
|---|---|---|
| `demo.py` | Independent exponential event and censoring times, generated from a fixed seed and illustrative rates | Aggregate report and CSV |
| `landmark.py` | Six fictional clinical timelines written to exercise prediction-time rules | Console table |
| `control_subsets.py` | An invented binary outcome vector for each arm and two fixed score patterns | Console error summary across all subsets |
| `paired_pfs.py` | Four fictional patients with two invented baseline risk scores | Common-roster counts and a censoring-adjusted error calculation |
| `ffcd_preflight.R` | Public FFCD data distributed via the frailtypack R package and retrieved at runtime | Aggregate schema and baseline coverage |
| `okita_organ_count.R` | Supplementary Table 1 published by Okita and colleagues, supplied locally by the reader | Cross-center prediction errors and intervals |
| `audit_geo_release.py` and `zhongshan_site_audit.py` | Public GEO matrix and publisher supplementary table supplied locally | Sample counts, field coverage and comparison with published totals |

The Python examples run offline. The optional R audit accepts a local copy or downloads the checksum-pinned public object. The Python simulations illustrate the methods. The two-hospital results are an exploratory analysis using the authors' published data. They do not measure the clinical performance of the team's models. No open-source license has been selected.

[Authorship](CONTRIBUTIONS.md) · [Public methodology references](REFERENCES.md)
