# CarryBee Express Delivery Operations

## Technical Assessment and Reproducible Analysis Report

**Prepared by:** The Enchanters  
**Report date:** 9 December 2026  
**Data period:** 1 March–21 April 2026

> **Data status:** The supplied case files are described in the analysis notebook as fictitious assessment data. This report documents a reproducible technical analysis of those files; it does not make empirical claims about CarryBee's real-world operations.

### Snapshot at a glance

|  Orders |       Delivered |        Returned |          Lost |    SLA breaches |
| ------: | --------------: | --------------: | ------------: | --------------: |
| **700** | **473 (67.6%)** | **188 (26.9%)** | **39 (5.6%)** | **282 (40.3%)** |

![Final order outcomes: 473 delivered, 188 returned, 39 lost](../analysis/figures/figure_01_final_outcomes.png)

_Figure 1. Final status counts in the supplied 700-order assessment snapshot._

---

## Abstract

This technical report documents a reproducible analysis of four supplied CarryBee Express assessment workbooks: 700 orders, 4,052 order-log events, 48 delivery-person records, and 180 customer records. The source tables contain no missing cells or exact duplicate rows, and primary-key, foreign-key, and timestamp-order checks pass. The observed final outcomes are 473 delivered, 188 returned, and 39 lost; 282 orders exceed the stated strict city-based service-level thresholds. The analysis also summarizes repeat customers, delivery-city/address mismatches, courier performance, and City Change events. A regularized logistic-regression experiment uses pre-pickup features and one chronological holdout. It achieves 0.706 accuracy, equal to the majority-class baseline, 0.50 balanced accuracy, and ROC AUC 0.515 (95% holdout bootstrap interval 0.405–0.623); at the fixed 0.50 threshold it predicts every holdout order as delivered. The model therefore demonstrates no useful classification performance in this experiment. Because the source data are fictitious, small, and limited to a short period, findings are illustrative and must not be interpreted as evidence about actual CarryBee operations.

**Keywords:** delivery operations; data quality; service-level agreement; event logs; temporal validation; reproducible analysis; synthetic assessment data

## 1. Purpose and scope

The purpose of this report is to provide a traceable account of the technical assessment work: data preparation, metric definitions, SQL task coverage, independent calculations, descriptive analysis, dashboard design, and an exploratory prediction experiment. It consolidates the project's outputs into one readable document and states the boundaries of the evidence.

This is **not** a field study of a live delivery network. The assessment materials identify the case data as fictitious. No population sampling frame, operational data-collection process, or external dataset is available. The analysis can demonstrate methods on the supplied case files, but it cannot validate business claims about a real company.

## 2. Source data and integrity checks

The four Excel workbooks in `source_data/` are treated as the source-of-record files for this analysis.

| Workbook                |   Records | Source columns | Missing cells | Exact duplicate rows |
| ----------------------- | --------: | -------------: | ------------: | -------------------: |
| `orders.xlsx`           |       700 |              8 |             0 |                    0 |
| `order_logs.xlsx`       |     4,052 |              7 |             0 |                    0 |
| `delivery_men.xlsx`     |        48 |              4 |             0 |                    0 |
| `customers.xlsx`        |       180 |              3 |             0 |                    0 |
| **Combined table rows** | **4,980** |              — |         **0** |                    — |

The combined row count sums records at different table grains; it is not the number of unique orders or entities. The orders table has one row per order, while order logs contain multiple events per order.

### Integrity checks

The analysis reports passing checks for unique order, log, courier, and customer IDs; resolvable order-to-customer, order-to-courier, and log-to-order references; valid pickup and final-delivery timestamps; and final delivery timestamps not earlier than pickup timestamps. These checks establish structural consistency of the supplied files, not the factual accuracy or representativeness of their contents.

Order pickup timestamps begin on **1 March 2026 at 09:20:46**. Final delivery timestamps extend through **21 April 2026 at 05:16:38**. Order-log timestamps span **1 March 2026 at 07:19:25** through **21 April 2026 at 05:21:38**.

## 3. Definitions and analytical rules

| Measure or rule            | Operational definition used                                                                                                              |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Delivery success           | Orders with final `order_status = Delivery` divided by all 700 closed orders                                                             |
| Return rate                | Orders with final `order_status = Return` divided by all 700 closed orders                                                               |
| Daily average return ratio | Arithmetic mean of each delivery date's returned orders divided by that date's total orders                                              |
| SLA breach                 | Pickup-to-final-delivery elapsed time strictly greater than 24 hours for same-city routes or 48 hours for outside-city routes            |
| Repeat customer            | Customer with more than one order across the seven inclusive calendar dates ending on the maximum order-delivery date (15–21 April 2026) |
| Registered city            | Final comma-separated component of the customer address, trimmed and compared case-insensitively with `delivery_city`                    |
| City Change event          | Log description containing the City Change marker; earliest matching event retained per order                                            |
| City Change aging          | Final order-delivery timestamp minus the retained event's creation timestamp                                                             |
| Courier tenure             | Maximum dataset order-delivery date minus courier joining date; qualifying condition is strictly more than 30 days                       |

The SLA boundary is strict: an order at exactly 24 or 48 elapsed hours is not counted as breached. The calculation uses the supplied city strings after whitespace trimming and case-folding. The assessment's date-only and address-parsing conventions are followed as documented; alternative business definitions could change results.

## 4. Methods and validation

### 4.1 Descriptive estimates

Outcome and SLA proportions are reported with 95% Wilson score intervals. Overall delivery, return, and SLA rates also use a percentile bootstrap that resamples complete delivery-day clusters (51 observed days; 2,000 replicates) to preserve within-day grouping. These intervals describe sampling-style variation under the supplied case data; they do not quantify uncertainty about the real CarryBee network.

City-by-final-status association is summarized with a Monte Carlo permutation chi-square test (4,999 permutations) and Cramér's V. This is a global, non-causal association analysis. The permutation scheme does not account for all possible dependence among orders sharing customers, couriers, cities, or days, so the inferential result is treated as exploratory.

### 4.2 SQL and independent calculation checks

The repository contains six PostgreSQL-oriented assessment queries and an independent Python calculation path. The saved comparison table reports matches for selected headline outputs: order and outcome counts, delivery success, daily average return ratio, SLA breaches, repeat customers, city mismatch customers, and City Change totals. This is a metric-level comparison, not a row-level reconciliation of every result from all six query outputs.

PostgreSQL was unavailable in the preparation environment. SQLite was used for local validation; consequently, this report does not claim successful execution against PostgreSQL. The query files and schema remain available for execution in a configured PostgreSQL environment.

### 4.3 Prediction experiment

The target is binary delivery success (`Delivery` versus `Return` or `Lost`). Candidate predictors are restricted to route, pickup calendar/time, courier working area, and courier tenure known at pickup. IDs and post-outcome fields are excluded. Twenty-two records assigned to couriers whose joining date is after pickup are removed from the model sample, leaving 678 eligible records.

The eligible observations are ordered by pickup timestamp. The earliest 542 observations train a regularized logistic-regression model; the latest 136 form one chronological holdout, beginning 13 April 2026 at 19:00:18. Feature encoding and numeric scaling are fit on training data. The classification threshold is fixed at 0.50 and is not tuned on the test set. The model is compared with a training-prevalence baseline. Holdout bootstrap intervals resample test orders and are conditional on this one split; they do not reflect future-period or external-population uncertainty.

## 5. Findings

### 5.1 Order outcomes and service levels

| Outcome or measure | Count |  Rate | 95% Wilson interval |
| ------------------ | ----: | ----: | ------------------: |
| Delivered          |   473 | 67.6% |         64.0%–70.9% |
| Returned           |   188 | 26.9% |         23.7%–30.3% |
| Lost               |    39 |  5.6% |           4.1%–7.5% |
| SLA breached       |   282 | 40.3% |         36.7%–44.0% |

The day-cluster bootstrap estimates are 67.6% delivery success (95% interval 64.6%–70.3%), 26.9% returns (24.0%–30.0%), and 40.3% SLA breaches (37.0%–43.7%). These quantify variation across the observed day clusters only.

![Daily order and delivery performance trend](../analysis/figures/figure_02_daily_trend.png)

_Figure 2. Daily order volume and operational rates over the observation window. Low-volume days can produce volatile daily percentages._

### 5.2 City and event-log summaries

Delivery success varies descriptively across the 12 delivery cities. Cumilla has the highest observed city rate in the scorecard (39 of 51 orders; 76.5%), while Chattogram has the lowest (34 of 60; 56.7%). These are unadjusted comparisons with unequal group sizes, not evidence that city caused the differences.

![Delivery success by city with uncertainty intervals](../analysis/figures/figure_03_city_success_intervals.png)

_Figure 3. Delivery-city success estimates with Wilson intervals. Intervals are descriptive and are not adjusted for repeated observations or multiple comparisons._

The global city-by-final-status permutation test returns χ² = 15.70, Monte Carlo _p_ = 0.837, and Cramér's V = 0.106. Under this exploratory test, the data do not show evidence of a global association. This result is not proof that cities have identical performance.

The earliest City Change event is identified for **111 distinct orders**; **26** eventually have a Return status (23.4% of City Change orders). These counts follow the event matching and de-duplication rule in Section 3. The data do not establish why the address changes occurred or whether the event caused the final outcome.

### 5.3 Assessment-query outputs

| Assessment task                     | Result in the supplied snapshot                                                       |
| ----------------------------------- | ------------------------------------------------------------------------------------- |
| Q1 — Delivery and SLA               | 67.57% delivery success; 28.55% daily average return ratio; 282 SLA breaches          |
| Q2 — Repeat customers               | 29 customers with more than one order in the final seven-day window                   |
| Q3 — Address/delivery-city mismatch | 85 distinct customer IDs                                                              |
| Q4 — Top couriers by delivery city  | Top three ranked within each city; see the query result exports for the detailed rows |
| Q5 — Tenure and return threshold    | 32 couriers satisfy the specified filters; see the query result export for details    |
| Q6 — City Change                    | 111 affected orders; 26 ultimately returned                                           |

These answers implement the documented assessment definitions. They are not causal explanations or recommendations about individual couriers or cities.

### 5.4 Exploratory delivery-success model

| Model                        | Accuracy | Balanced accuracy | Precision | Recall | Specificity |    F1 | ROC AUC | Average precision | Brier score |
| ---------------------------- | -------: | ----------------: | --------: | -----: | ----------: | ----: | ------: | ----------------: | ----------: |
| Training-prevalence baseline |    0.706 |             0.500 |     0.706 |  1.000 |       0.000 | 0.828 |   0.500 |             0.705 |       0.209 |
| L2 logistic regression       |    0.706 |             0.500 |     0.706 |  1.000 |       0.000 | 0.828 |   0.515 |             0.730 |       0.209 |

The holdout contains 96 delivered and 40 non-delivered orders. At the fixed 0.50 threshold, the model labels all 136 orders as delivered: it correctly classifies the 96 delivered orders and misses all 40 non-delivered orders. Thus its accuracy is exactly the majority-class baseline, while balanced accuracy is 0.50 and the Matthews correlation coefficient is 0.00.

The model's ROC AUC is 0.515 (95% holdout bootstrap interval 0.405–0.623), providing no evidence of useful discrimination in this split. Average precision is 0.730, but the positive-class prevalence in the holdout is 0.706; considered with the other metrics and threshold behavior, this does not establish useful performance. The prediction experiment should be interpreted as a negative/diagnostic result, not as a model recommendation.

![ROC and precision-recall curves](../analysis/figures/figure_06_roc_precision_recall.png)

_Figure 4. ROC and precision-recall curves for the single chronological holdout. The majority baseline and near-chance ROC performance show the limitations of this experiment._

The wider analysis package also includes calibration, learning, closure-duration, and courier/city interval figures. The calibration and learning curves are based on this same small holdout and should not be treated as stable estimates of future behavior.

## 6. Dashboard and technical deliverables

The interactive dashboard is a local HTML application with separate HTML, CSS, JavaScript, and bundled-data files. It supports filters for pickup city, delivery city, and delivery date; KPI and chart updates; hover tooltips; order-level chart drill-down; and compatible CSV uploads. The dashboard is a static assessment snapshot rather than a live database/API-connected service. Chart.js is loaded from a CDN, so chart rendering requires an internet connection.

The repository also includes a relational schema, six assessment SQL files, query result exports, a validation comparison, the executed notebook, a notebook builder, nine figure pairs (SVG and PNG), and 17 CSV analysis tables. A native Power BI `.pbix` and public dashboard URL are not included.

## 7. Limitations

1. **Fictitious case data:** results cannot be interpreted as evidence about CarryBee's real operations.
2. **Short period and small sample:** 700 orders across roughly seven weeks do not establish stable seasonal, regional, or future patterns.
3. **No external validation:** all reported statistics and model diagnostics use the same supplied case dataset.
4. **Single prediction split:** model estimates can vary materially across later periods; holdout bootstrap intervals are conditional on the selected split.
5. **Weak classifier:** the model predicts every test order as successful at the fixed threshold and does not outperform the baseline in accuracy.
6. **Dependence and multiplicity:** orders may share customers, couriers, cities, and dates. Subgroup intervals and the global permutation test do not fully model every dependency; subgroup comparisons are unadjusted.
7. **SQL execution scope:** PostgreSQL-specific execution was not available; SQLite was used for local checks, and selected headline outputs—not every row in every query result—are compared independently.
8. **Dashboard scope:** the HTML dashboard is not a live operational system, a native PBIX, or a published public dashboard.

## 8. Conclusion

This work provides a traceable technical assessment of the supplied fictitious delivery dataset. Structural data checks pass, selected headline calculations agree across independent implementations, and the query, dashboard, and research-analysis artifacts are organized for review and reuse. The descriptive results and prediction diagnostics are limited to the supplied case. In particular, the classifier's holdout accuracy equals a majority baseline and its thresholded predictions miss every non-delivered test order. The findings should therefore be used as an analysis demonstration and not as a live-network performance claim or operational predictive model.

## 9. Reproducibility and artifact map

From the repository root, use Python with `pandas`, `numpy`, `matplotlib`, and `openpyxl` installed:

```bash
python analysis/build_journal_notebook.py
```

The script rebuilds and executes `analysis/exploratory_data_analysis.ipynb` and exports figures and tables beneath `analysis/`. The original source workbooks are in `source_data/`. Run the analysis in a clean environment and inspect the resulting outputs before replacing any existing artifacts.

To rebuild the print-ready PDF, use an environment with `reportlab` installed:

```bash
python final_submission/build_technical_report.py
```

The PDF builder uses the report's documented results and exported figures; keep its layout and the Markdown report aligned when revising the analysis.

| Artifact                  | Path                                                                             |
| ------------------------- | -------------------------------------------------------------------------------- |
| Source workbooks          | `source_data/`                                                                   |
| Notebook and builder      | `analysis/exploratory_data_analysis.ipynb`, `analysis/build_journal_notebook.py` |
| Figures                   | `analysis/figures/`                                                              |
| Analysis tables           | `analysis/tables/`                                                               |
| SQL tasks and assumptions | `sql/`                                                                           |
| Validation comparison     | `analysis/validation_comparison.csv`                                             |
| Interactive dashboard     | `dashboard/CarryBee_Dashboard.html`                                              |

## References

1. Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. _Journal of the American Statistical Association, 22_(158), 209–212. [https://doi.org/10.1080/01621459.1927.10502953](https://doi.org/10.1080/01621459.1927.10502953)
2. Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. _Monthly Weather Review, 78_(1), 1–3. [https://doi.org/10.1175/1520-0493(1950)078%3C0001%3AVOFEIT%3E2.0.CO;2](<https://doi.org/10.1175/1520-0493(1950)078%3C0001%3AVOFEIT%3E2.0.CO;2>)
3. scikit-learn developers. _TimeSeriesSplit documentation_. [https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)
4. scikit-learn developers. _Probability calibration_. [https://scikit-learn.org/stable/modules/calibration.html](https://scikit-learn.org/stable/modules/calibration.html)
