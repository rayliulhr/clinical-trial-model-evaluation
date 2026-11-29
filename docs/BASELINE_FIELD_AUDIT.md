# Can the same patients supply all three baseline predictors and PFS?

A test of metastatic organ count, liver involvement and baseline blood LDH needs all three predictors in people with a documented progression-free survival (PFS) time and event or censoring indicator. Each comparison must use the same patients. Two public releases show how a candidate can look eligible in a paper and still lack the fields needed to run the test.

| Public source | What can be reproduced | What prevents a joint test |
| --- | --- | --- |
| CAIRO and CAIRO2, GSE36864 | All 349 profiled patients have first-line PFS days and a progression flag. The matrix contains 216 CAIRO and 133 CAIRO2 samples. | The matrix omits the three baseline predictors. Supplementary Table 1 gives group counts. The flag alone does not establish how a death before documented progression was coded. Both trials appear in the original ARCAD nomogram supplement. |
| Zhongshan Hospital, Shanghai | The supplement lists metastatic sites for 126 people. After accounting for 14 continuation rows, literal site counts give 94 people with multiple labels. Table 1 reports 80 people with multiple sites in the same 126. Lung, bone and peritoneum totals match across the two tables. | The difference in the multiple-site totals needs a clinical coding explanation. The patient table also omits serum LDH and individual PFS. |

The Shanghai comparison matters even before outcomes enter the analysis. Counting labels in a spreadsheet changes who is classified as having multiple metastatic sites. To carry that feature into a new trial, check its definition against the case report form, lock the organ dictionary, then report both agreement and unresolved cases. In the absence of a patient identifier shared by two sources, a published group total cannot fill a missing value.

[CAIRO study and supplement](https://www.nature.com/articles/ncomms6457) · [ARCAD nomogram and supplement](https://pmc.ncbi.nlm.nih.gov/articles/PMC6005015/) · [Zhongshan study and supplement](https://doi.org/10.1186/s12885-020-07516-7)

## Run the two checks

Download the [GEO series matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE36nnn/GSE36864/matrix/GSE36864_series_matrix.txt.gz) and the [Zhongshan supplementary ZIP](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7566057/supplementaryFiles?includeInlineImage=false). The second script also accepts the original supplement DOCX. From the repository root, run the following commands with Python 3.11 or newer, substituting your file paths. Both print aggregate counts.

```sh
python3 audit_geo_release.py GSE36864_series_matrix.txt.gz
python3 zhongshan_site_audit.py zhongshan_supplement.zip
```

The GEO matrix has SHA-256 `4e4fa15502f9e8beeff82b97433137f0a59be037f839c35b5faed18fc215b92e`. The Zhongshan DOCX hash is `8d71ce0f1ff8a7f050d5a5795688f9b2559a3910204cc7fa6243bc8b27c4fddc`.

## One trial worth pursuing

CAIRO4 is a separate randomized trial. Its main paper reports multi-organ disease, any liver involvement, liver-only disease and elevated LDH by the local laboratory range. The arm assigned to systemic therapy without upfront surgery included 103 patients. Its bevacizumab-containing regimens would require a prespecified transport analysis for a score developed on FOLFOX4 with or without panitumumab. The registry lists individual data sharing as undecided. Exact organ counts, quantitative LDH with its local upper limit, and individual event and censoring records still need confirmation. [CAIRO4 trial report](https://doi.org/10.1016/j.annonc.2024.06.001) · [Trial registry](https://clinicaltrials.gov/study/NCT01606098)
