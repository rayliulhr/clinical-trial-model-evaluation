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

## CAIRO4 access and baseline BMI

CAIRO4 assigned 103 participants to systemic therapy without upfront surgery in the final analysis. The earlier report tabulates BMI categories for all 99 participants in that arm and all 97 in the surgery arm. The individual BMI measurements and coverage for the final 103 require confirmation. The 2021 report explicitly said data were unavailable. The registry lists sharing as undecided, and the 2024 supplement contains figures and summary tables. The trial directory names Prof. Miriam Koopman as PI. A feasibility enquiry can request a blank dictionary and baseline counts, and ask whether her group could run fixed models locally. [Trial contacts](https://dccg.nl/studies/cairo-4/) · [Interim baseline table](https://jamanetwork.com/journals/jamasurgery/fullarticle/2784822) · [2021 sharing statement](https://pmc.ncbi.nlm.nih.gov/articles/instance/8495602/bin/jamasurg-e214992-s004.pdf) · [Final report](https://doi.org/10.1016/j.annonc.2024.06.001) · [2024 supplement](https://ars.els-cdn.com/content/image/1-s2.0-S0923753424007221-mmc1.docx) · [Registry](https://clinicaltrials.gov/study/NCT01606098)

The interim tables group organ count as one or more than one and LDH as normal or elevated. To score the three predictors, obtain exact organ count or a complete organ list, any-liver and liver-only flags, and LDH with its local upper limit or equivalent threshold. Link these to each person's PFS time and event or censoring status. CAIRO4 used bevacizumab-containing regimens. A model developed on FOLFOX4 with or without panitumumab can be assessed here only under an explicitly specified transport scenario.

## A public BMI check that can run today

The AtezoTRIBE microbiome release contains positive numeric BMI for all 163 distinct sample-source IDs. The field called Body Site is the stool sampling site. This table has no metastatic organs, clinical LDH or PFS. Linking source IDs to the randomized clinical population and establishing the BMI measurement date require the study team. The separate clinical-data sharing statement describes a proposal, ethics approval and a data transfer agreement. [Baseline archive](https://doi.org/10.5281/zenodo.15069069) · [Clinical data access](https://www.nature.com/articles/s41591-026-04481-9)

Download the metadata tarball from the baseline archive and run:

```sh
python3 audit_atezotribe_baseline.py metadata.tar.gz
```

## Independence and scoring order

PARADIGM appeared in a later ARCAD analysis; DEEPER is listed in the ARCAD Asia database. Check both the original nomogram roster and subsequent consortium usage when defining an independent trial. Confirm unresolved identities with the data holder. [Original nomogram](https://doi.org/10.1093/jnci/djx253) · [Later pooled analysis](https://doi.org/10.1093/jncics/pkaf042) · [ARCAD Asia registry](https://www.ncc.go.jp/jp/ncce/division/arcadasia/database/index.html)

Inspect baseline records first. Prespecify the model pair for measured BMI and the fallback for structurally unavailable BMI. Freeze the exact roster and both predictions before joining follow-up. Test the same patients with and without the three predictors at 183 days, using the paired change in censoring-adjusted Brier score with a bootstrap interval. These source checks have yielded no new external performance estimate.

## ITACa offers a closer treatment match

In ITACa, the chemotherapy-alone group with FOLFOX4 planned at randomization matches the reference regimen. The trial protocol calls for height, weight and LDH within seven days before the first infusion and records target and non-target disease. Check whether results were available by randomization. The investigators reported pretreatment LDH in 344 of 370 participants across both arms. Obtain the patient-specific LDH and local upper limit, full organ involvement and patient-linked PFS. The protocol censors at the last tumor evaluation. The 2024 sharing offer covers the analyzed dataset, which selected 239 patients with baseline and longitudinal blood counts. The intended external test needs the parent randomized subgroup, including patients without follow-up blood counts. [Trial protocol, sections 5.3 and 9 and Appendix A](https://doi.org/10.1371/journal.pone.0134732.s002) · [LDH analysis](https://doi.org/10.1371/journal.pone.0134732) · [Study data requests](https://doi.org/10.1200/PO.23.00256)

The planned 183-day comparison retains fixed coefficients, a common roster, and no target-trial recalibration. If continuous baseline BMI is available, compare the measured-BMI pair among participants with complete eligible baseline fields. With partial BMI coverage, repeat the BMI-free pair on that same roster and on the wider eligible cohort. If the whole trial lacks accessible numeric BMI, use the BMI-free pair. Confirm unresolved availability before selecting a pair. Estimate the difference as the Brier score with the three predictors minus the score without them. Use 2,000 paired bootstrap samples with censoring weights refitted in each sample. Freeze both predictions, roster and exclusions before individual endpoints are joined. Separate the exact FOLFOX4 result from a CAIRO4 cross-regimen result.

## Additional first-line sources

**EFC2962.** The FOLFOX4 arm included 210 randomized patients. The original analysis used metastatic site count as a numeric variable and distinguished liver-only disease. It reported baseline LDH as normal or elevated for 177 of the 210. The safety report reports body surface area categories for 209 treated patients. To reproduce the frozen scores, the archive would need to support continuous baseline BMI, distinct organ count, liver involvement and LDH at the prespecified 1.5-times-local-upper-limit threshold. Sanofi's standard anonymization groups age and adult BMI and removes height, so scoring inside an approved environment may need a study-specific arrangement. [Original trial](https://doi.org/10.1200/JCO.2000.18.16.2938) · [Safety report, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4127629/) · [Sanofi data-sharing policy](https://vivli.org/ourmember/sanofi/)

**SOLARIS.** The protocol required pretreatment height and weight. Published BMI categories cover 421 of 455 randomized participants. The trial records metastatic sites, liver involvement and PFS, but its laboratory schedule does not specify LDH. The decisive number is how many BMI-measured patients have all three harmonized predictors and linkable PFS time and event or censoring status. Both arms used bevacizumab with mFOLFOX6 or FOLFIRI, which makes this a test across regimens. Later ARCAD use remains unverified for both SOLARIS and EFC2962. [Trial and data-sharing supplement](https://doi.org/10.1001/jama.2026.9350) · [Protocol](https://cdn.clinicaltrials.gov/large-docs/88/NCT04094688/Prot_SAP_000.pdf)

**Two additional leads.** POSIBA specified screening height, weight and LDH. Its analysis plan lists organ count and liver involvement. A fixed LDH cut at 450 U/L and PFS measured from signed consent make local lab ranges and the index date essential for comparison. AGENT's control arm used mFOLFOX6 plus bevacizumab. It specified screening height and weight, a chemistry panel including LDH and separate liver, lung and peritoneal indicators. Its combined "other metastasis" flag cannot give an exact organ count. Neither public record supplies a patient-linked baseline and PFS dataset sufficient for the frozen comparison. [POSIBA protocol](https://cdn.clinicaltrials.gov/large-docs/79/NCT01276379/Prot_000.pdf) · [POSIBA analysis plan](https://cdn.clinicaltrials.gov/large-docs/79/NCT01276379/SAP_001.pdf) · [AGENT protocol](https://cdn.clinicaltrials.gov/large-docs/86/NCT03750786/Prot_000.pdf) · [AGENT analysis plan](https://cdn.clinicaltrials.gov/large-docs/86/NCT03750786/SAP_001.pdf)

**PLANET-TTD.** The trial included 38 participants in its FOLFOX4 plus panitumumab arm and reported baseline BMI by arm. Eligibility required liver-limited disease. Everyone meeting that criterion had one involved organ and liver involvement, even with multiple lesions. This design cannot test whether variation in either anatomical feature helps distinguish patients' risks. The model and predictions remain untested in a new qualifying trial. [Trial](https://pubmed.ncbi.nlm.nih.gov/28633089/) · [Investigator baseline table](https://www.seom.org/seomcms/images/stories/recursos/Planet_A_Carrato.pdf)

A small command-line tool now seals the eligible roster and both sets of prescored baseline predictions. The custodian retains the fingerprint before endpoint release. The later command verifies that fingerprint before opening the PFS file and rejects any missing, extra or repeated patient key. A self-contained fictional example exercises all three BMI coverage scenarios. [Instructions and verification](BLIND_ROSTER.md)
