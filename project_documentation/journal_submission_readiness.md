# Journal Submission Readiness Review

## Executive assessment

**Current status: not ready for submission as an empirical journal article.** The repository is a substantial technical assessment and reproducible analysis package, but the notebook identifies the supplied assessment data as **fictitious**. Results from these files cannot support claims about CarryBee's actual operations or a real delivery network. More statistical tests, visualizations, formatting, or model metrics cannot remedy that data-provenance limitation.

The available files can support an honest methods demonstration or teaching case about analyzing a small synthetic delivery dataset. The repository does not currently make a novel methodological contribution that would, by itself, establish a strong business analytics or information systems journal article. Acceptance by a Q1 journal cannot be guaranteed by meeting a checklist; the contribution must fit the selected journal and withstand editorial and peer review.

## What the repository already supports

| Area                    | Evidence in the project                                                                                                                 | Current boundary                                                                                                                                               |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Source integrity        | Row counts, missingness, duplicate checks, unique keys, foreign-key resolution, and date-order checks                                   | Does not verify whether synthetic records reflect real operations or whether source values are factually correct                                               |
| Operational summaries   | Final outcomes, SLA calculations, city/courier summaries, and City Change events                                                        | Describes only the supplied assessment extract                                                                                                                 |
| Calculation checks      | Independent SQL/Python comparison for selected headline results                                                                         | The comparison file is not a row-level reconciliation of every output from all six queries                                                                     |
| Statistical uncertainty | Wilson intervals and a day-cluster bootstrap for headline rates; permutation test for overall city/status association                   | Several subgroup intervals are descriptive and unadjusted; small groups and repeated observations limit inference                                              |
| Prediction experiment   | One chronological holdout, baseline comparison, multiple metrics, curves, calibration, and holdout bootstrap intervals                  | A single short-period split is not external validation and the bootstrap does not represent future time periods                                                |
| Model result            | Holdout accuracy 0.706, equal to the baseline; balanced accuracy 0.50; ROC AUC 0.515 with a 95% bootstrap interval of about 0.405–0.623 | At the fixed threshold, the model predicts every holdout order as delivered and identifies no non-delivered orders; it has no demonstrated operational utility |
| Reproducible artifacts  | Notebook builder, executed notebook, figures, and CSV tables                                                                            | Reproducibility of this synthetic analysis does not establish external validity or research novelty                                                            |

## Main blockers for a real-world journal article

### 1. Data provenance and research setting

The assessment dataset is explicitly described as fictitious. There is no real sampling frame, collection protocol, operational population, or evidence of how these observations were generated. A validity audit of IDs and timestamps can show internal consistency; it cannot turn simulated or assessment records into empirical evidence.

### 2. Research contribution and literature positioning

The current project answers assessment tasks rather than a literature-derived research question. A journal manuscript needs to establish what is unknown in the relevant business analytics or information systems literature, why the question matters, and what new theoretical, methodological, or empirical contribution the study makes. Building a dashboard or applying familiar metrics is not, on its own, a research contribution.

### 3. Sampling and generalizability

The 700 orders cover one short historical window. They are not a representative probability sample of the full operation, and they cannot show that observed patterns persist across later periods, regions, organizational changes, or peak seasons. A random split or a more polished confidence interval cannot fix this.

### 4. Prediction evidence

The model result is negative and should remain reported as such. The accuracy equals the majority-class baseline, balanced accuracy is chance-level, and the ROC AUC interval includes chance performance. Repeated rolling-origin evaluation and a genuinely later external dataset would be needed to estimate temporal stability and transportability. A final model claim also needs a pre-specified operational objective and a threshold tied to the cost of false positives and false negatives.

### 5. Statistical design and reporting

Before confirmatory claims, define the unit of analysis, target population, outcomes, estimands, and hypotheses in advance. Account for repeated orders by customer, courier, city, and day where appropriate; justify uncertainty methods; show group sizes; address multiple comparisons; and report effect sizes and uncertainty rather than relying on significance labels. The existing notebook appropriately warns that some subgroup intervals are descriptive and unadjusted.

### 6. Independent verification and research governance

For a stronger study, independently reproduce every reported result, validate SQL outputs against the database actually claimed, record source and software versions, and make a clean rerun possible. Obtain data-owner authorization and document privacy, de-identification, ethics review or exemption, and data-sharing restrictions before using real operational records.

## Practical paths forward

### If the current files are the only data available

- Keep the work clearly labeled as a synthetic assessment analysis; do not frame the numerical findings as evidence about CarryBee's actual operations.
- Present it as a reproducible technical report, portfolio project, or teaching case unless a genuinely novel methodological contribution can be developed and justified.
- Do not claim a validated production model: the current model does not outperform its baseline in a useful way.

### If the goal remains an empirical journal article

1. Obtain a real, authorized dataset or choose a suitable public dataset with documented provenance and variables that address the research question.
2. Define the research question and intended contribution from a focused literature review in business analytics or information systems.
3. Identify the journal and its exact scope, article type, and reporting requirements before locking the study design.
4. Pre-specify inclusion rules, outcome definitions, primary analyses, uncertainty methods, robustness checks, and validation design.
5. Rebuild the analyses for the real data, including independent calculation checks, repeated temporal validation where prediction is central, and external validation if feasible.
6. Have a domain expert and an independent statistician review the protocol and results; prepare transparent methods, limitations, data/code availability statements, and reproducible artifacts.

## About “Q1”

Q1 is a journal's quartile within a specific ranking system, year, and subject category; it is not a universal manuscript quality certification. Clarivate defines Journal Citation Reports quartiles from a journal's Impact Factor rank in a category, while Scopus provides CiteScore percentiles and quartiles by subject category. A journal can have different category rankings, so the intended index and category must be selected explicitly. See [Clarivate's quartile definitions](https://support.clarivate.com/s/article/Journal-Citation-Reports-Quartile-rankings-and-other-metrics?language=en_US) and [Scopus CiteScore guidance](https://service.elsevier.com/app/answers/detail/a_id/14880/supporthub/scopus/).

## Recommended disposition

Treat the current repository as a **well-developed assessment and reproducible analysis package**, not a Q1 empirical manuscript. With only the supplied fictitious files, the defensible next step is a transparent technical report. To pursue an empirical journal article, the study needs new, real or appropriately documented public data, a literature-backed contribution, and validation beyond this dataset.
