# Does metastatic organ count improve six-month PFS predictions in another hospital?

Okita and colleagues released first-line treatment and follow-up data from 193 patients with metastatic colorectal cancer at two Japanese hospitals. They reported the number of metastatic organs, and the clinical workbook distinguishes first-line PFS from later anti-EGFR outcomes. This made one part of our proposed feature set testable in a new cohort. [Study and Table 1](https://www.oncotarget.com/article/24617/text/) and [supplementary materials](https://pmc.ncbi.nlm.nih.gov/articles/PMC5922348/).

We trained on one hospital and tested on the other, then reversed the roles. The baseline model used age, sex, first-line chemotherapy backbone and biologic use. The extended model added one indicator for at least two metastatic organs versus one. Both fitted a ridge logistic regression for progression or death by six months, with weights for right censoring. Both comparisons used the same patients and evaluation rules.

| Held-out patients | Patients | Baseline Brier | With organ count | Difference |
|---|---:|---:|---:|---:|
| National Cancer Center Hospital (NCCH) | 93 | 0.22113 | 0.22360 | +0.00247 |
| Tohoku University Hospital (TUH) | 99 | 0.15731 | 0.15677 | -0.00053 |
| Both test sets, weighted by patient count | 192 | 0.18822 | 0.18914 | +0.00092 |

Lower error is better. The 95% bootstrap interval for the pooled difference was -0.00893 to +0.01127. Each of 1,000 samples resampled patients within hospital and refit both models in both directions. The interval describes uncertainty for these two hospitals. The direction reversed across hospitals. These data provide no clear evidence that organ count improved six-month forecasts.

One participant's outcome was visible during preliminary inspection of the spreadsheet header. We excluded that row from the primary analysis before fitting. Repeating the analysis on all 193 gave a difference of -0.00008. The historical cohorts required archived primary-tumor specimens. NCCH also selected people who received anti-EGFR therapy during their treatment course. The study measured PFS from the start of the regimen and censored for discontinuation due to toxicity. The release does not contain serum LDH or a baseline liver-involvement variable. The result concerns one feature in this selected retrospective population. A trial with the entire feature set is needed to evaluate the frozen models.

## What two prospective trials could add

We checked the published source data for two other first-line trials. MEDITREME linked liver involvement and baseline LDH in 55 of 57 participants. The workbooks supplied LDH values in U/L but no local upper limit of normal. The protocol starts PFS at enrollment and the publication's statistical methods start it at metastatic diagnosis. We could not verify a patient-level offset to align the two dates. These records support a joint baseline feature audit. [MEDITREME and supplementary protocol](https://doi.org/10.1038/s41591-023-02497-z).

NIVACOR supplied total metastatic organ count for 73 participants. For 22, its four named organ flags accounted for one fewer organ than the reported total. The supplement reported individual PFS duration without a matching event/censor indicator. The audit kept the original totals and did not use elapsed time alone as a PFS label. [NIVACOR and Supplementary Dataset 1](https://doi.org/10.1038/s41467-026-70620-y).

## Reproduce the comparison

Download Okita et al.'s Supplementary Table 1 (`oncotarget-09-18698-s002.xlsx`) from the article's supplementary materials. Run the following command from the repository root with R and the readxl, digest and jsonlite packages installed. The program verifies the source file's SHA-256 digest, then prints aggregate results. The comparison uses the month units in the source. GSE104645 is the expression dataset from the same patients. [Study supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC5922348/) and [GEO accession](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE104645).

```sh
Rscript --vanilla okita_organ_count.R /path/to/oncotarget-09-18698-s002.xlsx
```
