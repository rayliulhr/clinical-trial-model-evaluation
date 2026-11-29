# Data and publication scope

The case study describes Hongrui Liu's evaluation work in a collaborative oncology project. Clinical records, study-level performance estimates, shared model code and weights, meeting materials and third-party documents stay with their respective owners. The repository contains original educational implementations, synthetic outputs, a schema audit of a public R dataset and links to original sources.

| Public program | Origin of its inputs | Saved output |
|---|---|---|
| `demo.py` | Independent exponential event and censoring times, generated from a fixed seed and illustrative rates | Aggregate report and CSV |
| `landmark.py` | Six fictional clinical timelines written to exercise prediction-time rules | Console table |
| `control_subsets.py` | An invented binary outcome vector for each arm and two fixed score patterns | Console error summary across all subsets |
| `paired_pfs.py` | Four fictional patients with two invented baseline risk scores | Common-roster counts and a censoring-adjusted error calculation |
| `ffcd_preflight.R` | Public FFCD data distributed via the frailtypack R package and retrieved at runtime | Aggregate schema and baseline coverage |

The Python examples run offline. The optional R audit accepts a local copy or downloads the checksum-pinned public object. The numbers illustrate the behavior of the evaluation methods. They do not measure the clinical performance of the team's models. No open-source license has been selected.

[Authorship](CONTRIBUTIONS.md) · [Public methodology references](REFERENCES.md)
