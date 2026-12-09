# CarryBee Express | Delivery Operations Analysis

**Team:** The Enchanters  
**Project:** CarryBee Data Analyst technical assessment

This repository contains an end-to-end analysis of CarryBee Express's supplied delivery assessment data. It brings together source-data validation, six SQL assessments, independently checked results, an interactive dashboard, and a reproducible research-style notebook with exportable figures and tables.

> **Scope:** The supplied records are a small, closed historical assessment dataset. Findings describe these records only; they do not establish causal effects or predict performance in a live network. The dashboard is a local HTML deliverable. A published dashboard URL and native Power BI report are not included.

| Orders reviewed |       Delivered |        Returned |    SLA breaches |
| --------------: | --------------: | --------------: | --------------: |
|         **700** | **473 · 67.6%** | **188 · 26.9%** | **282 · 40.3%** |

<p align="center">
  <img src="analysis/figures/figure_01_final_outcomes.png" alt="Bar chart showing 473 delivered orders, 188 returned orders, and 39 lost orders" width="760">
</p>

<p align="center"><em>Outcome mix across the supplied 700-order assessment snapshot.</em></p>

**Explore:** [Dashboard](#start-here) · [Research analysis](analysis/README.md) · [SQL tasks](sql/SQL_DOCUMENTATION.md) · [Project status](project_documentation/project_roadmap.md)

## Start here

1. Read the [technical report](final_submission/CarryBee_Technical_Report.md) for the consolidated methods, findings, and limitations. Its print-ready PDF is available as [CarryBee_Technical_Report.pdf](final_submission/CarryBee_Technical_Report.pdf).
2. Open [the interactive dashboard](dashboard/CarryBee_Dashboard.html) in a modern browser. It uses the bundled data snapshot; Chart.js is loaded from its CDN, so an internet connection is needed to render the charts. See the [dashboard guide](dashboard/documentation/dashboard_documentation.md) for filters, interactions, and CSV upload.
3. Read the [research notebook](analysis/exploratory_data_analysis.ipynb) for data checks, statistical estimates, operational findings, and the exploratory prediction experiment. The [analysis guide](analysis/README.md) explains how the outputs are organized.
4. Browse the [SQL assessment queries](sql/) and [SQL assumptions](sql/SQL_DOCUMENTATION.md).

## Project map

| Folder or file           | Contents                                                                                              |
| ------------------------ | ----------------------------------------------------------------------------------------------------- |
| `source_data/`           | The four supplied Excel workbooks used as source data                                                 |
| `analysis/`              | Executed notebook, reproducible notebook builder, exported figures, tables, and validation comparison |
| `dashboard/`             | Local interactive dashboard, separated CSS and JavaScript, bundled data, measures, and documentation  |
| `database/`              | Relational schema, import script, and validation SQL                                                  |
| `sql/`                   | Six task queries and the complete assessment query set                                                |
| `sql_results/`           | Query outputs and validation detail exports                                                           |
| `project_documentation/` | Assessment requirements, dataset profile, acceptance checklist, and roadmap                           |
| `final_submission/`      | Technical report source/PDF and task-specific assessment material                                     |

## Dataset at a glance

| Source       |      Rows | Fields | Missing cells | Exact duplicate rows |
| ------------ | --------: | -----: | ------------: | -------------------: |
| Orders       |       700 |      8 |             0 |                    0 |
| Order logs   |     4,052 |      7 |             0 |                    0 |
| Delivery men |        48 |      4 |             0 |                    0 |
| Customers    |       180 |      3 |             0 |                    0 |
| **Total**    | **4,980** |      — |             — |                    — |

The total is a count of rows across four tables, not a count of unique entities. The order snapshot contains 473 delivered orders, 188 returned orders, and 39 lost orders. The unfiltered dashboard snapshot reports 282 SLA breaches. Definitions, date windows, and parsing assumptions are documented in [dataset analysis](project_documentation/dataset_analysis.md) and [SQL documentation](sql/SQL_DOCUMENTATION.md).

## Analysis and deliverables

- **Assessment queries:** delivery success and SLA, repeat customers, address-city mismatch, top couriers by city, courier tenure and return ratio, and City Change orders.
- **Independent validation:** SQL outputs are compared with independently calculated results. PostgreSQL scripts are provided; local validation used SQLite where PostgreSQL was unavailable.
- **Interactive dashboard:** filter orders by pickup city, delivery city, and date; inspect KPI cards and charts; click chart marks to view order-level details; and upload compatible CSV data.
- **Research-style analysis:** the notebook reports data integrity, descriptive estimates and uncertainty, time and city summaries, event-log analysis, and a chronological holdout experiment with model diagnostics.
- **Exportable artifacts:** nine figures in SVG and PNG formats and seventeen analysis tables in CSV format are under `analysis/figures/` and `analysis/tables/`.

The model experiment is exploratory. Its holdout accuracy matches the majority-class baseline, balanced accuracy is 0.50, and ROC AUC is approximately 0.515; this dataset does not support a useful delivery-success predictor. See the notebook for the evaluation design and full diagnostics.

## Assessment status and limitations

The analysis, SQL deliverables, local dashboard, and PDF are prepared. A native `.pbix` report, PostgreSQL execution in this environment, and a hosted public dashboard URL remain outstanding. The supplied files and results should not be represented as a published production dashboard or as evidence from a live network.

For a task-by-task status, see the [acceptance checklist](project_documentation/acceptance_checklist.md). For the original submission requirements and remaining gaps, see [assessment requirements](project_documentation/assessment_requirements.md).

## Documentation

- [Project roadmap](project_documentation/project_roadmap.md)
- [Journal submission readiness review](project_documentation/journal_submission_readiness.md)
- [Technical report source](final_submission/CarryBee_Technical_Report.md)
- [Dataset analysis](project_documentation/dataset_analysis.md)
- [Assessment requirements](project_documentation/assessment_requirements.md)
- [Acceptance checklist](project_documentation/acceptance_checklist.md)
- [Dashboard documentation](dashboard/documentation/dashboard_documentation.md)
- [SQL assessment documentation](sql/SQL_DOCUMENTATION.md)

---

**Prepared by The Enchanters**
