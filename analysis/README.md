# Research Analysis Guide

This folder contains the reproducible analysis package for the CarryBee Express assessment data. The work is descriptive and exploratory: estimates apply to the supplied closed historical records and should not be interpreted as causal or generalized to a live delivery network.

## Main files

| Path                                                                 | Purpose                                                      |
| -------------------------------------------------------------------- | ------------------------------------------------------------ |
| [`exploratory_data_analysis.ipynb`](exploratory_data_analysis.ipynb) | Executed, journal-style analysis notebook                    |
| [`build_journal_notebook.py`](build_journal_notebook.py)             | Rebuilds and executes the notebook from the source workbooks |
| [`validation_comparison.csv`](validation_comparison.csv)             | Cross-check of analysis outputs                              |
| [`figures/`](figures/)                                               | Nine publication-style figures, each exported as SVG and PNG |
| [`tables/`](tables/)                                                 | Seventeen machine-readable result tables in CSV format       |

## Rebuild the notebook

From the repository root, use a Python environment with `pandas`, `numpy`, `matplotlib`, and `openpyxl` installed:

```bash
python analysis/build_journal_notebook.py
```

The script locates the repository from its own path, reads the four workbooks in `source_data/`, and writes the notebook and its outputs under `analysis/`. Run the notebook from top to bottom to inspect the methods and generated results. Rebuilding replaces the generated notebook and analysis artifacts.

## What the notebook covers

1. Source row counts, missing values, duplicate records, key integrity, and timestamp checks.
2. Final order outcomes and service-level performance with uncertainty estimates.
3. Daily trends and city and courier comparisons.
4. City Change event identification, deduplication, aging, and final outcomes.
5. A chronological holdout experiment with a majority baseline, regularized logistic model, accuracy, ROC and precision-recall curves, calibration, and learning curves.

The prediction experiment is deliberately treated as a diagnostic rather than a deployable model. The holdout accuracy is about 0.706, equal to the majority-class baseline; balanced accuracy is 0.50 and ROC AUC is about 0.515. These results indicate little demonstrated predictive value in this sample. Review class balance, feature timing, and validation design in the notebook before drawing further conclusions.

## Figure gallery

### Operations and service performance

<table>
  <tr>
    <td width="50%"><img src="figures/figure_01_final_outcomes.png" alt="Final order counts by outcome"><br><strong>Figure 1.</strong> Final outcomes across the 700 orders.</td>
    <td width="50%"><img src="figures/figure_02_daily_trend.png" alt="Daily delivery operations trend"><br><strong>Figure 2.</strong> Daily order and service trend over the observation period.</td>
  </tr>
  <tr>
    <td width="50%"><img src="figures/figure_03_city_success_intervals.png" alt="City-level delivery success estimates with intervals"><br><strong>Figure 3.</strong> City-level delivery success with uncertainty intervals.</td>
    <td width="50%"><img src="figures/figure_04_closure_duration.png" alt="Order closure duration distribution"><br><strong>Figure 4.</strong> Distribution of order closure duration.</td>
  </tr>
  <tr>
    <td width="50%"><img src="figures/figure_05_courier_return_intervals.png" alt="Courier return estimates with intervals"><br><strong>Figure 5.</strong> Courier return estimates with uncertainty intervals.</td>
    <td width="50%"><img src="figures/figure_09_model_coefficients.png" alt="Regularized logistic model coefficient estimates"><br><strong>Figure 9.</strong> Exploratory model coefficient estimates.</td>
  </tr>
</table>

### Prediction diagnostics

<table>
  <tr>
    <td width="50%"><img src="figures/figure_06_roc_precision_recall.png" alt="ROC and precision-recall curves for the temporal holdout"><br><strong>Figure 6.</strong> ROC and precision-recall performance on the chronological holdout.</td>
    <td width="50%"><img src="figures/figure_07_calibration.png" alt="Calibration curve comparing predicted and observed probabilities"><br><strong>Figure 7.</strong> Predicted probabilities versus observed outcomes.</td>
  </tr>
  <tr>
    <td width="50%"><img src="figures/figure_08_learning_curves.png" alt="Training and validation learning curves"><br><strong>Figure 8.</strong> Training and validation behavior as sample size increases.</td>
    <td width="50%"><strong>Reading the curves</strong><br>The prediction charts are diagnostics, not evidence of a production-ready classifier. The model does not outperform the majority baseline on holdout accuracy and has near-chance discrimination in this sample.</td>
  </tr>
</table>

## Figure and table conventions

- SVG files are scalable for editing and publication workflows.
- PNG files are high-resolution raster counterparts for applications that do not support SVG.
- CSV tables preserve numeric and tabular results for reuse.
- Filenames use stable sequence numbers to make references and paper assembly straightforward.

The source workbooks are the authority for the data. Generated figures and tables are derived artifacts; regenerate them from the notebook rather than editing values by hand.
