# Dataset Profile and Analysis Rules

This profile summarizes the four supplied CarryBee assessment workbooks used throughout the repository. The figures below describe the supplied snapshot, not a live operating network.

## Data profile

| Dataset      |   Records | Columns | Duplicate rows | Missing cells |
| ------------ | --------: | ------: | -------------: | ------------: |
| Orders       |       700 |       8 |              0 |             0 |
| Order logs   |     4,052 |       7 |              0 |             0 |
| Delivery men |        48 |       4 |              0 |             0 |
| Customers    |       180 |       3 |              0 |             0 |
| **Total**    | **4,980** |       — |              — |             — |

The total is a count of rows across four tables, not a count of unique entities. Primary keys are unique and the customer, delivery-man, and order-log references resolve against the corresponding source tables.

## Snapshot findings

- Order timestamps span **1 March 2026, 09:20:46** through **21 April 2026, 05:16:38**.
- Order-log timestamps span **1 March 2026, 07:19:25** through **21 April 2026, 05:21:38**.
- Final order statuses are **473 delivered**, **188 returned**, and **39 lost**.
- The data contains **12 cities** across the relevant city fields.

<p align="center">
  <img src="../analysis/figures/figure_01_final_outcomes.png" alt="Final order outcome counts" width="720">
</p>

<p align="center"><em>Figure 1. Delivered, returned, and lost orders in the assessment snapshot.</em></p>

### Daily operating pattern

<p align="center">
  <img src="../analysis/figures/figure_02_daily_trend.png" alt="Daily order and delivery performance trend" width="900">
</p>

<p align="center"><em>Figure 2. Daily order volume and performance across the observation window. Daily variation is descriptive and should be interpreted alongside the small sample.</em></p>

## Parsing and event rules

- Registered city is the final comma-separated component of the customer address (`area, zone, city`). Whitespace is trimmed and comparisons are case-insensitive.
- A City Change event is identified from its log description. If an order has multiple matching events, the earliest event is retained for the event-level assessment.
- City Change aging is measured from the retained event timestamp to the final order delivery timestamp.
- Same-city SLA is 24 hours; outside-city SLA is 48 hours. A breach requires elapsed time to be strictly greater than the applicable threshold.
- The seven-day repeat-customer window consists of the seven inclusive calendar dates ending on the maximum order delivery date in the dataset.

## Interpretation limits

These records are closed historical assessment data covering a short period. They can support descriptive summaries and an exploratory chronological model evaluation, but do not establish causal relationships or represent the distribution of future production orders. See the [research analysis guide](../analysis/README.md) for the notebook, methods, and generated artifacts.
