# Freeze paired predictions before opening PFS

Run the self-contained demonstration with `python3 verify_blind_roster.py`. It creates a fictional protocol, scores and endpoint file and exercises the CLI in a temporary folder. With `python3 verify_blind_roster.py design_lock.json protocol.md` it repeats the same checks against supplied protocol and design files. Both versions were verified with 23 CLI checks.

## Baseline only

Confirm trial ID, site-specific ID namespace, randomized arm or prespecified stratum, assigned regimen, 183-day index and outcome definition with the custodian. Keep patient-level outcome values inaccessible during scoring. Request the full allocated baseline roster, including non-initiators. Form stable pseudonymous patient keys across all sites. Record the intended scope, exclusion rules, accession, source version, harmonization code and scoring provenance in the controlled study record.

The tool accepts prescored probabilities. Generate them with the verified score implementation and frozen model artifacts identified by the approved design. A checksum identifies a declared artifact; the tool cannot prove an analyst used that model, which pretreatment fields were available, or when a person saw outcomes. Approve those items at source. Keep all baseline rows, bundle and joined files inside the authorized environment.

Supply exactly these CSV fields:

```
patient_id,bmi_kg_m2,eligible_non_bmi,bmi_reference,bmi_full,no_bmi_reference,no_bmi_full
```

Use numeric BMI in kg/m² or blank. The supported range matches the current scoring wrapper (4–300). Set eligible_non_bmi to 1 for patients who meet all other baseline conditions, including the three clinical fields required for the comparison. Set it to 0 and leave scores blank for excluded rows.

When numeric BMI is available, fill the BMI-model pair on all otherwise eligible measured-BMI rows. If any BMI is missing in the full baseline roster, also supply the BMI-free scores for every otherwise eligible patient. The tool freezes the measured primary comparison, a BMI-free sensitivity on exactly the primary patients, and a BMI-free sensitivity on the wider eligible group. With complete baseline BMI, only the BMI pair is expected. For documented whole-cohort BMI unavailability, use never_measured, category_only or withheld and supply only BMI-free scores. Resolve unknown coverage in the baseline dictionary first.

```sh
python3 blind_roster.py freeze --baseline baseline.csv --bmi-status collected \
  --design design_lock.json --protocol protocol.md --design-sha256 APPROVED_DESIGN_DIGEST \
  --trial TRIAL_AND_ARM --data-version CUSTODIAN_RELEASE --bundle locked-baseline.json
```

The design JSON contains protocol_sha256, horizon_elapsed_days (183) and two model pairs named bmi_pair_for_measured_bmi and bmi_free_pair_if_numeric_BMI_unavailable. Each pair contains distinct reference and full SHA-256 digests. The design digest must come from the approved record. The command produces a private bundle and prints its digest and aggregate counts. Before outcomes become available, record that digest in an independently timestamped study record or give it to the endpoint custodian. A digest computed after seeing outcomes cannot establish prior masking.

## Join after locking

Have the custodian supply exactly the union of the frozen analysis IDs, with the same trial, site and patient namespace, arm, index, censoring rules and data version. A match on unqualified numeric IDs alone cannot establish those facts. Use a separate CSV with patient_id,followup_days,pfs_event. Days are elapsed from the agreed time origin; 1 indicates progression or qualifying death, 0 censoring.

```sh
python3 blind_roster.py join --bundle locked-baseline.json \
  --expected-sha256 DIGEST_FROM_PREOUTCOME_RECORD \
  --endpoint restricted-pfs.csv --analysis primary --output private-paired.csv
```

The command checks the independent digest before opening PFS. Missing, extra, substituted and repeated keys cause an error. Reordering rows is supported. Repeat for sensitivity_measured and sensitivity_all when partial BMI coverage selected those comparisons, using a different output path each time.

The five private output columns match paired_pfs.py. risk_a is the full model and risk_b the reference, so a negative full-minus-reference Brier difference favors the three features. Calculate the prespecified IPCW Brier, paired bootstrap uncertainty and calibration in the analysis environment. This CLI handles freezing and joining. Completed artifacts are published exclusively with mode 0600 using a hard link within the output directory. Existing files are preserved.
