# Can two models be tested fairly on a new colorectal cancer trial?

Consider two models that predict a patient's risk of progression or death six months after starting first-line treatment. A trial can have the right disease and thousands of records and still answer a different question. These decisions illustrate an outcome-blind screen. We ran the available checks before examining individual outcomes.

| Trial | What we could check | Decision |
|---|---|---|
| PARADIGM | Patients received mFOLFOX6 plus panitumumab or bevacizumab. The trial is absent by name from the original ARCAD nomogram appendix. A later ARCAD study explicitly used its patients. | A possible test of the original model after history, regimen and endpoint review. The consortium has already analyzed this study. Participant records require an approved request. |
| TAILOR | Its FOLFOX4-alone arm is an exact regimen match for a model restricted to that arm. Its central endpoint counts deaths within a specified 90-day window. The paper reports 200 patients on FOLFOX4 alone in its RAS wild-type analysis. | Prioritize the control arm for a data enquiry. Obtain the randomization roster, endpoint rules and baseline variables before selecting patients. |
| FFCD 2000-05 | Its published extract contains 150 people and 289 interval records. Initial treatment was LV5FU2 or FOLFOX6. The extract records new lesions and death. Existing lesions can also grow and cause progression. | Runnable for a data audit today. Neither arm uses FOLFOX4 alone. The extract lacks an adjudicated first-line PFS variable or sufficient evidence to derive it. No patient was scored. |

The original ARCAD paper drew its validation patients from each contributing trial. A whole independent trial tests how well a score transports to a new setting. Published arm-level survival summaries cannot reveal individual prediction errors. [ARCAD model](https://pmc.ncbi.nlm.nih.gov/articles/PMC6005015/) and [trial appendix](https://ora.ox.ac.uk/objects/uuid%3Ae903443b-6a66-4cd0-ad0a-79ea26ac253f/files/rv692t7586).

Trial sources include the [PARADIGM main paper and data sharing supplement](https://jamanetwork.com/journals/jama/fullarticle/2803803), [later ARCAD analysis](https://doi.org/10.1093/jncics/pkaf042), [TAILOR registry](https://clinicaltrials.gov/study/NCT01228734), [TAILOR publication](https://doi.org/10.1200/JCO.2018.78.3183), [FFCD paper](https://pubmed.ncbi.nlm.nih.gov/21903473/) and [frailtypack data manual](https://cran.r-project.org/web/packages/frailtypack/refman/frailtypack.html).

## Two practical follow-ups

On November 29, 2026, exact registration and sponsor-protocol searches for PARADIGM and TAILOR returned no study on the public Vivli catalogue. A known registration number returned its correct record. Both sponsors describe a route for enquiring about an unlisted study. The PARADIGM main paper has its own data-sharing statement in Supplement 4. Any access depends on study availability, intended use and review. [Vivli enquiries](https://vivli.org/members/enquiries-about-studies-not-listed-on-the-vivli-platform/), [Takeda](https://vivli.org/ourmember/takeda/) and [EMD Serono / Merck KGaA](https://vivli.org/ourmember/emd-serono/).

ITACa offers a separate way to test whether a baseline feature has the same meaning in another trial. Its authors report baseline lactate dehydrogenase (LDH) for 344 of 370 participants. Their published high/normal grouping cannot recover who crossed a different threshold, such as 1.5 times the local upper limit of normal. An external evaluation needs the original value, units, local upper limit and timing, together with each patient's assigned regimen. The relevant FOLFOX4 subgroup came from physician choice within a randomized strategy. A later paper provides a data-request route for its selected cohort. Access to the full trial remains unconfirmed. [LDH study](https://doi.org/10.1371/journal.pone.0134732), [treatment details](https://pmc.ncbi.nlm.nih.gov/articles/PMC6522652/) and [subset data availability](https://pmc.ncbi.nlm.nih.gov/articles/PMC10843252/).

## Run the public data audit

Run from the repository root. This optional audit uses R with the digest and jsonlite packages. It retrieves a public R object pinned to a commit and SHA-256 digest. To use a local copy, pass its path as the argument. It loads the object, selects patient ID and four baseline fields, and prints aggregates. It reads the outcome column names without selecting their values.

```sh
Rscript --vanilla ffcd_preflight.R
```

The combination arm had 73 patients and the sequential arm had 77. Allocated strategy, recorded age band, WHO performance status and previous resection were present for all 150. The R file labels its youngest group as under 60, while the manual describes it as under 50. The audit retains the file's labels. Either grouping is insufficient for a model that requires exact age.

## Separate two questions before opening the next trial

For the feature question, we froze three versions of the same Cox model on the same development cohort. The first uses baseline demographics, BMI and assigned regimen. The second adds performance status. The third also includes metastatic burden, liver involvement and baseline LDH. We checked the first two portable scorers against their original software for every development participant and preserved the original third scorer. All three can now be applied to the same patients without refitting. A difference between the second and third will estimate the incremental value of the added features as a group in the new trial.

The comparison with ARCAD asks a different question. It tests which already-developed model gives more accurate absolute risks on the same patients. A model-to-model difference alone cannot identify which individual variable explains it. Both questions still require an appropriate external cohort.

## Try the paired score calculation

Lock the clinical endpoint, cohort, prediction time, model versions and shared horizon first. Generate the two baseline scores before linking outcomes. Obtain the official comparator or verify a faithful implementation against it. Establish what six months means in days for each model.

```sh
python3 paired_pfs.py examples/fictional_pfs.csv --horizon 183
python3 -m unittest discover -s tests -v
```

Supply one row per eligible patient, including patients with missing scores. The five fields are a unique ID, observed follow-up in days from the agreed index, an event indicator (1 for progression or death, 0 for censoring), and two probabilities of **an event by the same horizon**. Empty risk fields represent an unavailable prediction. The program reports coverage for each model and labels any estimate restricted to the common subset. A prepared CSV cannot establish trial independence or clinical endpoint validity.

In the four fictional records, one patient is censored on day 40. Two have events by day 183 and one remains under observation beyond it. Censoring survival is 0.75 after day 40. The paired Brier scores are (0.16 + 0.09 + 0.04) / 3 = 0.0967 for A and 0.2500 for B. Both sets of predictions are invented.

The implementation uses marginal inverse-probability-of-censoring weights on the common test cohort. At tied times, events precede censoring. Events through the horizon use censoring survival immediately before the event. Observations beyond it use censoring survival at the horizon. If estimated censoring survival reaches zero by the horizon, the program withholds the estimate. It reports how many people were observed past the horizon so that readers can see sparse follow-up. A real trial also needs an assessment of covariate-dependent or informative censoring, calibration, and paired uncertainty estimates that respect patient or site clustering. [Brier score under censoring](https://pubmed.ncbi.nlm.nih.gov/17240660/).
