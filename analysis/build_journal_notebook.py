"""Build and execute the reproducible CarryBee journal-analysis notebook."""

from __future__ import annotations

import contextlib
import io
import json
import platform
import traceback
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "analysis" / "exploratory_data_analysis.ipynb"


def markdown(source: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": source.splitlines(keepends=True),
    }


def code(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


cells = [
    markdown(
        """# CarryBee Express: Delivery Outcomes and Operational Performance

**Journal-style analytical notebook · reproducible analysis · version 1.0**

This notebook turns the supplied fictitious assessment data into a transparent, paper-ready exploratory study. It combines data validation, descriptive estimates with uncertainty, operational comparisons, event-log analysis, and a leakage-aware chronological prediction experiment.

> **Scope.** The records are a small, closed historical assessment dataset. Results describe this dataset and should not be generalized to a live delivery network without external validation. Associations are not causal effects.

## Research questions

1. What are the final delivery, return, and lost-order proportions, and how do they vary over time, route, and courier workload?
2. How many orders exceed the stated same-city (24-hour) and outside-city (48-hour) service thresholds?
3. How are final outcomes associated with delivery city, and what City Change cases are present in the event logs?
4. Can delivery success be predicted from information available at pickup, when evaluation is performed on a later chronological holdout?

## Analysis map

| Stage | Paper-ready output |
|---|---|
| Source validation | Dataset profile, key and date checks, reproducible inclusion rules |
| Descriptive results | Outcome rates, Wilson intervals, daily trends, city and courier scorecards |
| Statistical comparison | City-by-outcome contingency table, permutation test, Cramér’s V |
| Event-log analysis | Deduplicated City Change cases, aging, final status, SLA flag |
| Prediction | Temporal holdout, majority baseline, regularized logistic model, accuracy and calibration diagnostics |
| Figures and tables | SVG and 300-dpi PNG figures plus CSV tables in `analysis/figures/` and `analysis/tables/` |

Run cells from top to bottom. The notebook uses only Python, pandas, NumPy, and Matplotlib already present in the project environment; the logistic solver and evaluation curves are implemented transparently with NumPy.
"""
    ),
    markdown(
        """## Abstract (generated results follow)

This study characterizes final order outcomes and service performance in CarryBee Express’s supplied closed-consignment assessment data. We validate the four source tables, estimate outcome and SLA rates with uncertainty, describe temporal and city-level variation, and identify City Change cases from order logs. We then evaluate a regularized logistic-regression model for delivery success using only route, pickup-time, and courier attributes available at pickup. The last chronological portion of orders is held out for evaluation. Discrimination, threshold-based performance, calibration, and learning behavior are reported alongside a majority-class baseline. Because the data are fictitious, small, and confined to one short period, all findings are exploratory and require independent external validation.

The following results cell fills the abstract’s dataset-specific values after execution.
"""
    ),
    code(
        '''from pathlib import Path
import os
import tempfile
import math
import json
import platform
import numpy as np
import pandas as pd

# Locate the project root so the notebook also works from a subfolder.
HERE = Path.cwd().resolve()
ROOT = next((p for p in (HERE, *HERE.parents) if (p / "source_data").is_dir()), None)
if ROOT is None:
    raise FileNotFoundError("Open this notebook from within the project containing source_data/.")

ANALYSIS_DIR = ROOT / "analysis"
FIGURE_DIR = ANALYSIS_DIR / "figures"
TABLE_DIR = ANALYSIS_DIR / "tables"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "carrybee-matplotlib"))

RANDOM_SEED = 20261209
CONFIDENCE_Z = 1.959963984540054
BOOTSTRAP_REPLICATES = 2000
PERMUTATION_REPLICATES = 4999
rng = np.random.default_rng(RANDOM_SEED)

def display(value):
    """Small dependency-free display helper for tables in the executed notebook."""
    if isinstance(value, (pd.DataFrame, pd.Series)):
        print(value.to_string(index=True))
    else:
        print(value)

print("Project:", ROOT)
print("Python:", platform.python_version())
print("pandas:", pd.__version__, "NumPy:", np.__version__)
print("Random seed:", RANDOM_SEED)
print("Figures:", FIGURE_DIR)
print("Tables:", TABLE_DIR)'''
    ),
    markdown(
        """## Data sources and analytical methods

The source consists of four Excel files: orders, order logs, delivery personnel, and customers. An order is the unit of analysis. `order_status` is treated as the **final** outcome, as specified by the assessment. Delivery success is the proportion of final `Delivery` outcomes among all orders. Return rate is defined similarly. SLA elapsed time is the difference between final order timestamp and pickup timestamp; the breach threshold is strictly greater than 24 hours when pickup and delivery cities match case-insensitively, and strictly greater than 48 hours otherwise.

For uncertainty intervals, order-level rates use two-sided 95% Wilson binomial intervals. Overall intervals additionally use a delivery-day cluster bootstrap, which better reflects same-day dependence. City and courier intervals remain descriptive Wilson intervals and do not adjust for repeated orders or multiple comparisons. City/outcome association is assessed with a Monte Carlo permutation test and Cramér’s V; it is an association test, not a causal test.

The predictive target is binary **delivered vs. not delivered** (`Delivery` vs. `Return`/`Lost`). Predictors are restricted to pickup-time or pre-existing operational fields. Customer IDs, delivery-man IDs, order IDs, final delivery time, status logs, and SLA outcome are excluded to reduce identity memorization and post-outcome leakage. Orders whose assigned courier joining date is after pickup are excluded from the *modeling sample only* because the assignment is temporally invalid. The test set is the latest 20% of eligible observations by pickup timestamp, with a date boundary separating train and test. The 0.50 probability threshold is fixed in advance; it is not optimized on the test set. The model is a regularized logistic regression implemented using Newton updates, and is compared with a majority-class baseline.

**Curves included:** chronological rolling success/volume, ROC, precision-recall, calibration, and learning curves. These are the curves suited to this binary prediction and operational time series; unrelated curve types are not added merely for appearance.
"""
    ),
    code(
        '''import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

PALETTE = {
    "Delivery": "#168a67",
    "Return": "#d18a17",
    "Lost": "#b54555",
    "blue": "#2463a6",
    "ink": "#18364f",
    "muted": "#697d8c",
    "grid": "#d9e2e9",
}
plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "axes.edgecolor": "#b8c5ce",
    "axes.labelcolor": PALETTE["ink"],
    "text.color": PALETTE["ink"],
    "xtick.color": PALETTE["muted"],
    "ytick.color": PALETTE["muted"],
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": PALETTE["grid"],
    "grid.linewidth": 0.6,
    "grid.alpha": 0.8,
    "legend.frameon": False,
    "svg.fonttype": "none",
})

def save_figure(fig, stem):
    """Save a publication-friendly vector figure and a 300-dpi raster copy."""
    fig.savefig(FIGURE_DIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(FIGURE_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    print(f"Saved {stem}.svg and {stem}.png")

def save_table(frame, stem):
    path = TABLE_DIR / f"{stem}.csv"
    frame.to_csv(path, index=False)
    print(f"Saved {path.relative_to(ROOT)}")

print("Publication style configured.")'''
    ),
    markdown("## 1. Load and validate the source data"),
    code(
        '''DATA_DIR = ROOT / "source_data"
orders = pd.read_excel(DATA_DIR / "orders.xlsx")
logs = pd.read_excel(DATA_DIR / "order_logs.xlsx")
delivery_men = pd.read_excel(DATA_DIR / "delivery_men.xlsx")
customers = pd.read_excel(DATA_DIR / "customers.xlsx")

for frame, columns in [
    (orders, ["order_pickup_date", "order_delivery_date"]),
    (logs, ["log_creation_time", "log_update_time"]),
]:
    for column in columns:
        frame[column] = pd.to_datetime(frame[column], errors="coerce")
delivery_men["joining_date"] = pd.to_datetime(delivery_men["joining_date"], errors="coerce")

print("Loaded source records:")
for name, frame in {"orders": orders, "order_logs": logs, "delivery_men": delivery_men, "customers": customers}.items():
    print(f"  {name:14s} {len(frame):5,d} rows × {frame.shape[1]} columns")
print("Order pickup range:", orders.order_pickup_date.min(), "to", orders.order_pickup_date.max())
print("Final outcome range:", orders.order_delivery_date.min(), "to", orders.order_delivery_date.max())
print("Final outcomes:", orders.order_status.value_counts().to_dict())'''
    ),
    code(
        '''quality_rows = []
for name, frame in {"orders": orders, "order_logs": logs, "delivery_men": delivery_men, "customers": customers}.items():
    quality_rows.append({
        "dataset": name,
        "rows": len(frame),
        "columns": frame.shape[1],
        "exact_duplicate_rows": int(frame.duplicated().sum()),
        "missing_cells": int(frame.isna().sum().sum()),
        "missing_percent": 100 * frame.isna().sum().sum() / max(frame.size, 1),
    })
quality = pd.DataFrame(quality_rows)

checks = {
    "unique_order_id": bool(orders.order_id.is_unique),
    "unique_log_id": bool(logs.id.is_unique),
    "unique_delivery_man_id": bool(delivery_men.id.is_unique),
    "unique_customer_id": bool(customers.id.is_unique),
    "orders_customer_fk_resolve": bool(orders.customer_id.isin(customers.id).all()),
    "orders_delivery_man_fk_resolve": bool(orders.delivery_man_id.isin(delivery_men.id).all()),
    "logs_order_fk_resolve": bool(logs.order_id.isin(orders.order_id).all()),
    "pickup_dates_valid": bool(orders.order_pickup_date.notna().all()),
    "final_dates_valid": bool(orders.order_delivery_date.notna().all()),
    "final_date_not_before_pickup": bool((orders.order_delivery_date >= orders.order_pickup_date).all()),
}
print("Dataset quality profile:")
display(quality.round(3))
print("Integrity checks:")
for check, passed in checks.items():
    print(f"  {'PASS' if passed else 'REVIEW'}  {check}")
save_table(quality, "table_01_data_quality")
save_table(pd.DataFrame([{"check": key, "passed": value} for key, value in checks.items()]), "table_02_integrity_checks")'''
    ),
    markdown("## 2. Define outcomes and estimate headline rates"),
    code(
        '''analysis = orders.copy()
analysis["pickup_city_clean"] = analysis.pickup_city.astype("string").str.strip()
analysis["delivery_city_clean"] = analysis.delivery_city.astype("string").str.strip()
analysis["same_city"] = analysis.pickup_city_clean.str.casefold().eq(analysis.delivery_city_clean.str.casefold())
analysis["order_duration_hours"] = (analysis.order_delivery_date - analysis.order_pickup_date).dt.total_seconds() / 3600
analysis["sla_hours"] = np.where(analysis.same_city, 24.0, 48.0)
analysis["sla_breached"] = analysis.order_duration_hours > analysis.sla_hours
analysis["delivered"] = analysis.order_status.eq("Delivery")
analysis["returned"] = analysis.order_status.eq("Return")
analysis["lost"] = analysis.order_status.eq("Lost")
analysis["delivery_day"] = analysis.order_delivery_date.dt.floor("D")

def wilson_interval(successes, total, z=CONFIDENCE_Z):
    """Two-sided Wilson score interval for a binomial proportion."""
    if total == 0:
        return (np.nan, np.nan)
    p = successes / total
    den = 1 + z * z / total
    center = (p + z * z / (2 * total)) / den
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return max(0.0, center - half), min(1.0, center + half)

N = len(analysis)
headline = []
for label, column in [("Delivery success", "delivered"), ("Return", "returned"), ("Lost", "lost"), ("SLA breach", "sla_breached")]:
    count = int(analysis[column].sum())
    lo, hi = wilson_interval(count, N)
    headline.append({"measure": label, "count": count, "denominator": N, "rate": count / N, "wilson_95_low": lo, "wilson_95_high": hi})
headline = pd.DataFrame(headline)
print("Headline outcomes with 95% Wilson intervals:")
display(headline.assign(rate_pct=100*headline.rate, ci_pct=lambda x: x.apply(lambda r: f"{100*r.wilson_95_low:.1f}–{100*r.wilson_95_high:.1f}%", axis=1))[["measure", "count", "denominator", "rate_pct", "ci_pct"]].round(2))
print("Median order closure duration (hours):", round(analysis.order_duration_hours.median(), 2))
print("SLA thresholds: strict >24h same-city, strict >48h outside-city.")
save_table(headline, "table_03_headline_estimates")'''
    ),
    code(
        '''# Delivery-day cluster bootstrap: resample whole days, not individual orders.
day_groups = [group for _, group in analysis.groupby("delivery_day", sort=True)]
bootstrap_samples = {"Delivery success": [], "Return": [], "SLA breach": []}
for _ in range(BOOTSTRAP_REPLICATES):
    selected_days = rng.integers(0, len(day_groups), size=len(day_groups))
    sample = pd.concat([day_groups[i] for i in selected_days], ignore_index=True)
    bootstrap_samples["Delivery success"].append(sample.delivered.mean())
    bootstrap_samples["Return"].append(sample.returned.mean())
    bootstrap_samples["SLA breach"].append(sample.sla_breached.mean())
cluster_ci = []
for label, values in bootstrap_samples.items():
    low, high = np.quantile(values, [0.025, 0.975])
    cluster_ci.append({"measure": label, "estimate": headline.loc[headline.measure.eq(label), "rate"].iloc[0], "cluster_bootstrap_95_low": low, "cluster_bootstrap_95_high": high, "clusters_delivery_days": len(day_groups), "replicates": BOOTSTRAP_REPLICATES})
cluster_ci = pd.DataFrame(cluster_ci)
print("Day-cluster bootstrap intervals (descriptive; accounts for within-day grouping):")
display(cluster_ci.assign(estimate_pct=100*cluster_ci.estimate, interval_pct=cluster_ci.apply(lambda r: f"{100*r.cluster_bootstrap_95_low:.1f}–{100*r.cluster_bootstrap_95_high:.1f}%", axis=1))[["measure", "estimate_pct", "interval_pct", "clusters_delivery_days"]].round(2))
save_table(cluster_ci, "table_04_day_cluster_intervals")'''
    ),
    markdown(
        """## 3. Outcome and time-series figures

Figure 1 shows final-status counts and the daily operational trajectory. The rolling seven-day success curve is calculated from rolling counts, not from an unweighted average of daily percentages. Dates with no orders are retained as gaps in the daily series rather than treated as zero-success days.
"""
    ),
    code(
        '''status_counts = analysis.order_status.value_counts().reindex(["Delivery", "Return", "Lost"]).dropna()
fig, ax = plt.subplots(figsize=(7.2, 4.3))
bars = ax.bar(status_counts.index, status_counts.values, color=[PALETTE[s] for s in status_counts.index], width=0.62)
ax.set_title("Final order outcomes")
ax.set_ylabel("Orders")
ax.set_xlabel("Final status")
ax.bar_label(bars, padding=4, fontsize=9)
ax.set_ylim(0, max(status_counts.values) * 1.16)
fig.tight_layout()
save_figure(fig, "figure_01_final_outcomes")
plt.close(fig)

daily = analysis.groupby("delivery_day").agg(
    total_orders=("order_id", "size"),
    delivered_orders=("delivered", "sum"),
    returned_orders=("returned", "sum"),
    sla_breaches=("sla_breached", "sum"),
).sort_index()
full_days = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
daily = daily.reindex(full_days)
daily.index.name = "delivery_day"
daily["success_rate"] = daily.delivered_orders / daily.total_orders
daily["success_7d"] = daily.delivered_orders.rolling(7, min_periods=7).sum() / daily.total_orders.rolling(7, min_periods=7).sum()
daily["return_rate"] = daily.returned_orders / daily.total_orders

fig, axes = plt.subplots(2, 1, figsize=(10.5, 7), sharex=True, gridspec_kw={"height_ratios": [1, 1.25]})
axes[0].bar(daily.index, daily.total_orders, color="#8eb2d0", width=0.82, label="Orders")
axes[0].set_ylabel("Orders / day")
axes[0].set_title("Daily order volume and delivery success")
axes[0].legend(loc="upper left")
axes[1].plot(daily.index, daily.success_rate, color="#9ab5c8", linewidth=1, alpha=0.55, marker=".", label="Daily success rate")
axes[1].plot(daily.index, daily.success_7d, color=PALETTE["blue"], linewidth=2.2, label="7-day pooled success rate")
axes[1].axhline(analysis.delivered.mean(), color=PALETTE["Delivery"], linestyle="--", linewidth=1.2, label="Overall success rate")
axes[1].yaxis.set_major_formatter(PercentFormatter(1))
axes[1].set_ylabel("Delivery success")
axes[1].set_xlabel("Delivery date")
axes[1].legend(loc="lower left", ncol=2, fontsize=8)
fig.autofmt_xdate()
fig.tight_layout()
save_figure(fig, "figure_02_daily_trend")
plt.close(fig)

daily.to_csv(TABLE_DIR / "table_05_daily_metrics.csv", index_label="delivery_day")
print("Daily series covers", len(daily), "calendar days; missing-volume days:", int(daily.total_orders.isna().sum()))'''
    ),
    markdown("## 4. City-level operational performance"),
    code(
        '''city_rows = []
for city, group in analysis.groupby("delivery_city_clean", dropna=False):
    n_city = len(group)
    delivered_city = int(group.delivered.sum())
    returned_city = int(group.returned.sum())
    breach_city = int(group.sla_breached.sum())
    low, high = wilson_interval(delivered_city, n_city)
    city_rows.append({
        "delivery_city": city,
        "orders": n_city,
        "delivered": delivered_city,
        "returned": returned_city,
        "lost": int(group.lost.sum()),
        "sla_breaches": breach_city,
        "success_rate": delivered_city / n_city,
        "success_wilson_95_low": low,
        "success_wilson_95_high": high,
        "return_rate": returned_city / n_city,
        "sla_breach_rate": breach_city / n_city,
    })
city_summary = pd.DataFrame(city_rows).sort_values("orders", ascending=False).reset_index(drop=True)
print("Delivery-city scorecard (Wilson intervals are descriptive and unadjusted):")
display(city_summary.assign(success_pct=100*city_summary.success_rate, success_ci=city_summary.apply(lambda r: f"{100*r.success_wilson_95_low:.1f}–{100*r.success_wilson_95_high:.1f}%", axis=1), return_pct=100*city_summary.return_rate, sla_pct=100*city_summary.sla_breach_rate)[["delivery_city", "orders", "delivered", "returned", "lost", "sla_breaches", "success_pct", "success_ci", "return_pct", "sla_pct"]].round(1))
save_table(city_summary, "table_06_city_scorecard")

fig, ax = plt.subplots(figsize=(9.2, 6.4))
plot_city = city_summary.sort_values("success_rate")
y = np.arange(len(plot_city))
lower = plot_city.success_rate - plot_city.success_wilson_95_low
upper = plot_city.success_wilson_95_high - plot_city.success_rate
ax.errorbar(plot_city.success_rate, y, xerr=np.vstack([lower, upper]), fmt="o", color=PALETTE["blue"], ecolor="#7893a8", capsize=3, markersize=5)
ax.axvline(analysis.delivered.mean(), color=PALETTE["Delivery"], linestyle="--", linewidth=1.2, label="Overall rate")
ax.set_yticks(y, plot_city.delivery_city)
ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.set_xlabel("Delivery success rate (95% Wilson interval)")
ax.set_ylabel("Delivery city")
ax.set_title("Delivery success by destination city")
ax.legend(loc="lower right")
ax.grid(axis="y", visible=False)
fig.tight_layout()
save_figure(fig, "figure_03_city_success_intervals")
plt.close(fig)'''
    ),
    markdown(
        """## 5. Closure duration and association test

The timestamp interval is called **order closure duration**, not delivery transit time, because the final timestamp is present for delivered, returned, and lost orders. The status association test permutes final-status labels across orders while preserving city sizes. The Monte Carlo p-value is a global test; city-specific intervals are descriptive and should not be interpreted as a ranking with multiplicity-adjusted significance.
"""
    ),
    code(
        '''duration_by_status = [analysis.loc[analysis.order_status.eq(status), "order_duration_hours"].dropna().to_numpy() for status in ["Delivery", "Return", "Lost"]]
fig, ax = plt.subplots(figsize=(7.5, 4.8))
bp = ax.boxplot(duration_by_status, tick_labels=["Delivery", "Return", "Lost"], patch_artist=True, showfliers=False, medianprops={"color": "#18364f", "linewidth": 1.5})
for patch, status in zip(bp["boxes"], ["Delivery", "Return", "Lost"]):
    patch.set_facecolor(PALETTE[status])
    patch.set_alpha(0.65)
ax.set_yscale("log")
ax.set_ylabel("Pickup-to-final-status duration (hours, log scale)")
ax.set_xlabel("Final status")
ax.set_title("Order closure duration by final outcome")
fig.tight_layout()
save_figure(fig, "figure_04_closure_duration")
plt.close(fig)

duration_summary = analysis.groupby("order_status").order_duration_hours.agg(
    orders="size", median_hours="median", q1_hours=lambda x: x.quantile(.25), q3_hours=lambda x: x.quantile(.75)
).reset_index()
display(duration_summary.round(2))
save_table(duration_summary, "table_07_closure_duration")

status_levels = sorted(analysis.order_status.dropna().unique())
city_levels = sorted(analysis.delivery_city_clean.dropna().unique())
city_codes = pd.Categorical(analysis.delivery_city_clean, categories=city_levels).codes
status_codes = pd.Categorical(analysis.order_status, categories=status_levels).codes
observed = np.bincount(city_codes * len(status_levels) + status_codes, minlength=len(city_levels)*len(status_levels)).reshape(len(city_levels), len(status_levels))
def chi_square_stat(table):
    expected = np.outer(table.sum(axis=1), table.sum(axis=0)) / table.sum()
    valid = expected > 0
    return float(np.sum(((table - expected) ** 2 / np.where(valid, expected, 1))[valid]))
observed_chi2 = chi_square_stat(observed)
permuted = np.empty(PERMUTATION_REPLICATES)
for i in range(PERMUTATION_REPLICATES):
    shuffled = rng.permutation(status_codes)
    table = np.bincount(city_codes * len(status_levels) + shuffled, minlength=len(city_levels)*len(status_levels)).reshape(len(city_levels), len(status_levels))
    permuted[i] = chi_square_stat(table)
permutation_p = (1 + np.count_nonzero(permuted >= observed_chi2)) / (PERMUTATION_REPLICATES + 1)
cramers_v = math.sqrt(observed_chi2 / (N * min(len(city_levels)-1, len(status_levels)-1)))
association = pd.DataFrame([{"test": "City × final status permutation chi-square", "orders": N, "cities": len(city_levels), "outcomes": len(status_levels), "chi_square": observed_chi2, "permutation_replicates": PERMUTATION_REPLICATES, "monte_carlo_p": permutation_p, "cramers_v": cramers_v}])
print("Global city/outcome association (Monte Carlo permutation test):")
display(association.round(4))
print("Interpretation: association only; this does not establish a city effect or causal mechanism.")
save_table(association, "table_08_city_status_association")'''
    ),
    markdown("## 6. Courier scorecard and event-log City Change cases"),
    code(
        '''courier_data = analysis.merge(delivery_men, left_on="delivery_man_id", right_on="id", how="left", validate="many_to_one")
courier_rows = []
for courier_id, group in courier_data.groupby("delivery_man_id"):
    n_courier = len(group)
    delivered_courier = int(group.delivered.sum())
    returned_courier = int(group.returned.sum())
    low, high = wilson_interval(returned_courier, n_courier)
    courier_rows.append({
        "delivery_man_id": courier_id,
        "name": group.name_y.iloc[0] if "name_y" in group else group["name"].iloc[0],
        "working_area": group.working_area.iloc[0],
        "orders": n_courier,
        "delivered": delivered_courier,
        "returned": returned_courier,
        "lost": int(group.lost.sum()),
        "return_rate": returned_courier / n_courier,
        "return_wilson_95_low": low,
        "return_wilson_95_high": high,
        "tenure_days_at_latest_order": int((analysis.order_delivery_date.max().normalize() - group.joining_date.iloc[0].normalize()).days),
    })
courier_summary = pd.DataFrame(courier_rows).sort_values(["orders", "return_rate"], ascending=[False, False]).reset_index(drop=True)
label_by_courier = {courier_id: f"Courier {index + 1:02d}" for index, courier_id in enumerate(sorted(courier_summary.delivery_man_id))}
courier_summary["courier_label"] = courier_summary.delivery_man_id.map(label_by_courier)
publication_courier_summary = courier_summary.drop(columns=["delivery_man_id", "name", "working_area", "lost", "tenure_days_at_latest_order"])
print("Courier performance (descriptive; low-volume estimates are imprecise):")
display(publication_courier_summary.head(15).assign(return_pct=100*publication_courier_summary.head(15).return_rate, return_ci=publication_courier_summary.head(15).apply(lambda r: f"{100*r.return_wilson_95_low:.1f}–{100*r.return_wilson_95_high:.1f}%", axis=1))[["courier_label", "orders", "delivered", "returned", "return_pct", "return_ci"]].round(1))
save_table(publication_courier_summary, "table_09_courier_scorecard_anonymized")

plot_couriers = courier_summary[courier_summary.orders >= 10].nlargest(20, "orders").sort_values("return_rate")
fig, ax = plt.subplots(figsize=(9, 7))
y = np.arange(len(plot_couriers))
lo = plot_couriers.return_rate - plot_couriers.return_wilson_95_low
hi = plot_couriers.return_wilson_95_high - plot_couriers.return_rate
ax.errorbar(plot_couriers.return_rate, y, xerr=np.vstack([lo, hi]), fmt="o", color=PALETTE["blue"], ecolor="#7893a8", capsize=2.5, markersize=4.5)
ax.axvline(analysis.returned.mean(), color=PALETTE["Return"], linestyle="--", linewidth=1.2, label="Overall return rate")
ax.set_yticks(y, [f"{label} ({n})" for label, n in zip(plot_couriers.courier_label, plot_couriers.orders)])
ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.set_xlabel("Return rate (95% Wilson interval)")
ax.set_ylabel("Delivery man (order count)")
ax.set_title("Courier return rates among personnel with ≥10 orders")
ax.legend(loc="lower right")
ax.grid(axis="y", visible=False)
fig.tight_layout()
save_figure(fig, "figure_05_courier_return_intervals")
plt.close(fig)

city_change_events = logs.loc[logs.description.astype("string").str.contains("City Change", case=False, na=False)].copy()
city_change_events = city_change_events.sort_values("log_creation_time").drop_duplicates("order_id", keep="first")
city_change = city_change_events.merge(analysis, on="order_id", how="left", validate="one_to_one")
city_change["city_change_reason"] = city_change.description.astype("string").str.extract(r"Reason:\\s*([^;|]+)", expand=False).fillna("Not stated in log description").str.strip()
city_change["aging_hours"] = (city_change.order_delivery_date - city_change.log_creation_time).dt.total_seconds() / 3600
city_change["sla_breached"] = city_change.sla_breached.fillna(False).astype(bool)
city_change_output = city_change[["order_id", "city_change_reason", "order_status", "aging_hours", "sla_breached", "log_creation_time", "order_delivery_date"]].rename(columns={"order_status": "final_status"}).sort_values("order_id")
print("City Change event summary:")
print("  Unique affected orders:", len(city_change_output))
print("  Ultimately returned:", int(city_change_output.final_status.eq("Return").sum()))
print("  Median event-to-final-status aging (hours):", round(city_change_output.aging_hours.median(), 2))
print("  SLA-breached cases:", int(city_change_output.sla_breached.sum()))
display(city_change_output.head(12).round({"aging_hours": 2}))
save_table(city_change_output, "table_10_city_change_cases")'''
    ),
    markdown(
        """## 7. Predictive experiment: delivery success at pickup time

This is an exploratory prediction experiment, not a deployment recommendation. A model that cannot outperform a simple baseline on the later time block has little operational value. The temporal holdout prevents future pickup records from entering training. Preprocessing is learned from training records only, and test metrics use a fixed 0.50 threshold. `Accuracy` is reported alongside balanced accuracy, precision, recall, specificity, F1, Matthews correlation, ROC AUC, average precision, and Brier score so class imbalance and calibration are visible.

With only 700 records and a short date span, even a strong holdout score can be unstable. Confidence intervals below resample the holdout orders and do not account for future distribution shift; the results are not evidence of transportability.
"""
    ),
    code(
        '''model_data = orders.merge(
    delivery_men[["id", "working_area", "joining_date"]],
    left_on="delivery_man_id", right_on="id", how="left", validate="many_to_one"
).copy()
model_data["target_success"] = model_data.order_status.eq("Delivery").astype(int)
model_data["same_city_feature"] = model_data.pickup_city.astype("string").str.strip().str.casefold().eq(model_data.delivery_city.astype("string").str.strip().str.casefold()).astype(int)
model_data["pickup_weekday"] = model_data.order_pickup_date.dt.day_name()
model_data["pickup_month"] = model_data.order_pickup_date.dt.month_name()
model_data["pickup_hour"] = model_data.order_pickup_date.dt.hour.astype(float)
model_data["tenure_days_at_pickup"] = (model_data.order_pickup_date.dt.normalize() - model_data.joining_date.dt.normalize()).dt.days.astype(float)
invalid_courier_tenure = int((model_data.tenure_days_at_pickup < 0).sum())
model_data = model_data.loc[model_data.tenure_days_at_pickup >= 0].copy()

CATEGORICAL_FEATURES = ["pickup_city", "delivery_city", "working_area", "pickup_weekday", "pickup_month"]
NUMERIC_FEATURES = ["same_city_feature", "pickup_hour", "tenure_days_at_pickup"]
FEATURE_POLICY = "Pre-pickup route, pickup calendar/time, courier working area, and courier tenure only. IDs and post-outcome fields excluded."
sorted_times = model_data.order_pickup_date.sort_values().reset_index(drop=True)
split_position = int(0.80 * len(sorted_times))
cutoff = sorted_times.iloc[split_position]
train_mask = model_data.order_pickup_date < cutoff
test_mask = ~train_mask
train_raw = model_data.loc[train_mask].copy().sort_values("order_pickup_date")
test_raw = model_data.loc[test_mask].copy().sort_values("order_pickup_date")
y_train = train_raw.target_success.to_numpy(dtype=float)
y_test = test_raw.target_success.to_numpy(dtype=int)
print("Prediction target: Delivery=1; Return/Lost=0")
print("Training rows:", len(train_raw), "Test rows:", len(test_raw), "Temporal cutoff:", cutoff)
print("Training positives:", int(y_train.sum()), "of", len(y_train), "| test positives:", int(y_test.sum()), "of", len(y_test))
print("Feature policy:", FEATURE_POLICY)
print("Model-only exclusions: courier joining date after pickup:", invalid_courier_tenure)
print("Eligible model rows after temporal-validity exclusion:", len(model_data))
if len(np.unique(y_train)) < 2 or len(np.unique(y_test)) < 2:
    raise ValueError("Both outcome classes must be present in chronological train and test partitions.")'''
    ),
    code(
        '''def encode_features(fit_frame, apply_frame):
    """Fit one-hot and numeric scaling on fit_frame only; align apply_frame to it."""
    cat_fit = pd.get_dummies(fit_frame[CATEGORICAL_FEATURES].fillna("Missing").astype(str), dtype=float)
    cat_apply = pd.get_dummies(apply_frame[CATEGORICAL_FEATURES].fillna("Missing").astype(str), dtype=float).reindex(columns=cat_fit.columns, fill_value=0.0)
    numeric_fit = fit_frame[NUMERIC_FEATURES].astype(float).copy()
    numeric_apply = apply_frame[NUMERIC_FEATURES].astype(float).copy()
    means = numeric_fit.mean()
    scales = numeric_fit.std(ddof=0).replace(0, 1).fillna(1)
    numeric_fit = (numeric_fit.fillna(means) - means) / scales
    numeric_apply = (numeric_apply.fillna(means) - means) / scales
    names = list(cat_fit.columns) + list(NUMERIC_FEATURES)
    x_fit = np.column_stack([cat_fit.to_numpy(), numeric_fit.to_numpy()])
    x_apply = np.column_stack([cat_apply.to_numpy(), numeric_apply.to_numpy()])
    x_fit = np.column_stack([np.ones(len(x_fit)), x_fit])
    x_apply = np.column_stack([np.ones(len(x_apply)), x_apply])
    return x_fit, x_apply, ["Intercept"] + names

def sigmoid(z):
    z = np.clip(z, -35, 35)
    return 1 / (1 + np.exp(-z))

def logistic_objective(x, y, weights, penalty):
    z = np.clip(x @ weights, -35, 35)
    return float(np.mean(np.logaddexp(0, z) - y*z) + 0.5 * np.sum(penalty * weights * weights))

def fit_logistic(x, y, l2=0.10, max_iter=80, tolerance=1e-7):
    """L2-regularized binary logistic regression by damped Newton updates."""
    weights = np.zeros(x.shape[1], dtype=float)
    penalty = np.ones(x.shape[1], dtype=float)
    penalty[0] = 0.0  # Do not penalize the intercept.
    penalty *= l2
    n = len(y)
    for iteration in range(max_iter):
        probability = sigmoid(x @ weights)
        gradient = (x.T @ (probability - y)) / n + penalty * weights
        curvature = probability * (1 - probability)
        hessian = (x.T * curvature) @ x / n + np.diag(penalty + 1e-9)
        step = np.linalg.solve(hessian, gradient)
        old_loss = logistic_objective(x, y, weights, penalty)
        rate = 1.0
        while rate > 1e-6:
            candidate = weights - rate * step
            if logistic_objective(x, y, candidate, penalty) <= old_loss:
                break
            rate *= 0.5
        weights = candidate
        if np.linalg.norm(rate * step) < tolerance:
            break
    return weights, iteration + 1

x_train, x_test, feature_names = encode_features(train_raw, test_raw)
model_weights, model_iterations = fit_logistic(x_train, y_train, l2=0.10)
train_probability = sigmoid(x_train @ model_weights)
test_probability = sigmoid(x_test @ model_weights)
print("Training converged in", model_iterations, "Newton iterations")
print("Encoded feature count (including intercept):", len(feature_names))
print("Training design:", x_train.shape, "Test design:", x_test.shape)'''
    ),
    code(
        '''def binary_metrics(y_true, probability, threshold=0.50):
    y_true = np.asarray(y_true, dtype=int)
    probability = np.asarray(probability, dtype=float)
    prediction = probability >= threshold
    tp = int(np.sum((y_true == 1) & prediction))
    tn = int(np.sum((y_true == 0) & ~prediction))
    fp = int(np.sum((y_true == 0) & prediction))
    fn = int(np.sum((y_true == 1) & ~prediction))
    accuracy = (tp + tn) / max(len(y_true), 1)
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    specificity = tn / max(tn + fp, 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-15)
    balanced = (recall + specificity) / 2
    denominator = math.sqrt(max((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn), 0))
    mcc = ((tp*tn - fp*fn) / denominator) if denominator else 0.0
    brier = float(np.mean((probability-y_true)**2))
    # Tie-aware threshold sweep for ROC and precision-recall curves.
    thresholds = np.r_[np.inf, np.unique(probability)[::-1], -np.inf]
    tpr, fpr, precision_curve, recall_curve = [], [], [], []
    positives = max(int(y_true.sum()), 1)
    negatives = max(int((1-y_true).sum()), 1)
    for cutoff_value in thresholds:
        pred = probability >= cutoff_value
        tp_i = int(np.sum((y_true == 1) & pred))
        fp_i = int(np.sum((y_true == 0) & pred))
        fn_i = int(np.sum((y_true == 1) & ~pred))
        tpr.append(tp_i / positives)
        fpr.append(fp_i / negatives)
        precision_curve.append(tp_i / max(tp_i + fp_i, 1))
        recall_curve.append(tp_i / positives)
    roc_auc = float(np.trapezoid(tpr, fpr))
    # Average precision: sum over recall increments, using precision at each threshold.
    average_precision = float(np.sum(np.diff(recall_curve) * np.asarray(precision_curve)[1:]))
    return {
        "accuracy": accuracy, "balanced_accuracy": balanced, "precision": precision,
        "recall_sensitivity": recall, "specificity": specificity, "f1": f1,
        "matthews_correlation": mcc, "roc_auc": roc_auc,
        "average_precision": average_precision, "brier_score": brier,
        "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "roc_fpr": np.asarray(fpr), "roc_tpr": np.asarray(tpr),
        "pr_recall": np.asarray(recall_curve), "pr_precision": np.asarray(precision_curve),
    }

majority_probability = np.full(len(y_test), y_train.mean())
model_result = binary_metrics(y_test, test_probability)
baseline_result = binary_metrics(y_test, majority_probability)
metric_names = ["accuracy", "balanced_accuracy", "precision", "recall_sensitivity", "specificity", "f1", "matthews_correlation", "roc_auc", "average_precision", "brier_score"]
model_metrics = pd.DataFrame([
    {"model": "Training-prevalence baseline", **{key: baseline_result[key] for key in metric_names}},
    {"model": "L2 logistic regression", **{key: model_result[key] for key in metric_names}},
])
print("Chronological holdout performance; threshold = 0.50, not tuned on test:")
display(model_metrics.round(3))
print("Confusion matrix (rows: actual non-delivery/delivery; columns: predicted non-delivery/delivery):")
confusion = np.array([[model_result["tn"], model_result["fp"]], [model_result["fn"], model_result["tp"]]])
display(pd.DataFrame(confusion, index=["Actual: not delivered", "Actual: delivered"], columns=["Predicted: not delivered", "Predicted: delivered"]))
if model_result["tn"] == 0 and model_result["fn"] == 0:
    print("Interpretation: at the fixed 0.50 threshold, the logistic model predicts every holdout order as delivered. Its accuracy therefore matches the prevalence baseline and it fails to identify any non-delivered orders.")
if model_result["roc_auc"] < 0.60:
    print("Discrimination is close to chance on this holdout; this model is not suitable for operational use.")
save_table(model_metrics.drop(columns=[]), "table_11_temporal_holdout_metrics")
save_table(pd.DataFrame(confusion, index=["Actual not delivered", "Actual delivered"], columns=["Predicted not delivered", "Predicted delivered"]).reset_index(names="actual"), "table_12_confusion_matrix")'''
    ),
    code(
        '''# Percentile bootstrap on the fixed temporal test set. This is conditional on this one time split.
test_rng = np.random.default_rng(RANDOM_SEED + 1)
bootstrap_metric_values = {key: [] for key in ["accuracy", "balanced_accuracy", "f1", "roc_auc", "average_precision", "brier_score"]}
for _ in range(BOOTSTRAP_REPLICATES):
    sample_idx = test_rng.integers(0, len(y_test), size=len(y_test))
    if len(np.unique(y_test[sample_idx])) < 2:
        continue
    sampled = binary_metrics(y_test[sample_idx], test_probability[sample_idx])
    for key in bootstrap_metric_values:
        bootstrap_metric_values[key].append(sampled[key])
metric_intervals = []
for key, values in bootstrap_metric_values.items():
    low, high = np.quantile(values, [0.025, 0.975])
    metric_intervals.append({"metric": key, "point_estimate": model_result[key], "bootstrap_95_low": low, "bootstrap_95_high": high, "valid_replicates": len(values)})
metric_intervals = pd.DataFrame(metric_intervals)
print("Holdout bootstrap uncertainty (does not include future distribution shift):")
display(metric_intervals.round(3))
save_table(metric_intervals, "table_13_holdout_metric_intervals")'''
    ),
    markdown("### Figure 6. Discrimination curves: ROC and precision-recall"),
    code(
        '''fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.4))
axes[0].plot(model_result["roc_fpr"], model_result["roc_tpr"], color=PALETTE["blue"], linewidth=2, label=f"Logistic (AUC={model_result['roc_auc']:.3f})")
axes[0].plot([0, 1], [0, 1], color="#8898a5", linestyle="--", linewidth=1, label="No-discrimination reference")
axes[0].set(xlabel="False-positive rate", ylabel="True-positive rate", title="ROC curve")
axes[0].xaxis.set_major_formatter(PercentFormatter(1)); axes[0].yaxis.set_major_formatter(PercentFormatter(1))
axes[0].legend(loc="lower right", fontsize=8)
prevalence = y_test.mean()
axes[1].plot(model_result["pr_recall"], model_result["pr_precision"], color=PALETTE["Delivery"], linewidth=2, label=f"Logistic (AP={model_result['average_precision']:.3f})")
axes[1].axhline(prevalence, color="#8898a5", linestyle="--", linewidth=1, label=f"Test prevalence={prevalence:.3f}")
axes[1].set(xlabel="Recall", ylabel="Precision", title="Precision-recall curve", xlim=(0, 1), ylim=(0, 1.02))
axes[1].xaxis.set_major_formatter(PercentFormatter(1)); axes[1].yaxis.set_major_formatter(PercentFormatter(1))
axes[1].legend(loc="lower left", fontsize=8)
fig.tight_layout()
save_figure(fig, "figure_06_roc_precision_recall")
plt.close(fig)
print("The precision-recall baseline is test-set delivery prevalence; PR performance is prevalence-sensitive.")'''
    ),
    markdown("### Figure 7. Calibration and learning behavior"),
    code(
        '''def calibration_bins(y_true, probability, bins=8):
    order = np.argsort(probability)
    groups = np.array_split(order, min(bins, len(order)))
    rows = []
    for group in groups:
        if len(group):
            rows.append({"mean_predicted": float(np.mean(probability[group])), "observed_fraction": float(np.mean(y_true[group])), "n": len(group)})
    return pd.DataFrame(rows)

calibration = calibration_bins(y_test, test_probability, bins=8)
fig, ax = plt.subplots(figsize=(5.8, 5.0))
ax.plot([0, 1], [0, 1], linestyle="--", color="#8797a4", label="Perfect calibration")
ax.plot(calibration.mean_predicted, calibration.observed_fraction, marker="o", color=PALETTE["blue"], linewidth=1.8, label="Logistic regression")
for row in calibration.itertuples():
    ax.annotate(f"n={row.n}", (row.mean_predicted, row.observed_fraction), xytext=(4, 4), textcoords="offset points", fontsize=7, color=PALETTE["muted"])
ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Mean predicted delivery probability", ylabel="Observed delivery fraction", title=f"Calibration (Brier={model_result['brier_score']:.3f})")
ax.legend(loc="upper left", fontsize=8)
fig.tight_layout()
save_figure(fig, "figure_07_calibration")
plt.close(fig)
save_table(calibration, "table_14_calibration_bins")

learning_rows = []
fractions = [0.20, 0.35, 0.50, 0.70, 0.85, 1.00]
for fraction in fractions:
    subset_size = max(40, int(len(train_raw) * fraction))
    subset = train_raw.iloc[:subset_size]
    y_subset = subset.target_success.to_numpy(dtype=float)
    if len(np.unique(y_subset)) < 2:
        continue
    x_subset, x_holdout, _ = encode_features(subset, test_raw)
    weights_subset, _ = fit_logistic(x_subset, y_subset, l2=0.10)
    p_subset = sigmoid(x_subset @ weights_subset)
    p_holdout = sigmoid(x_holdout @ weights_subset)
    learning_rows.append({
        "training_orders": len(subset),
        "training_accuracy": binary_metrics(y_subset, p_subset)["accuracy"],
        "holdout_accuracy": binary_metrics(y_test, p_holdout)["accuracy"],
        "training_roc_auc": binary_metrics(y_subset, p_subset)["roc_auc"],
        "holdout_roc_auc": binary_metrics(y_test, p_holdout)["roc_auc"],
    })
learning = pd.DataFrame(learning_rows)
fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.2))
for metric, ax, title in [("accuracy", axes[0], "Accuracy"), ("roc_auc", axes[1], "ROC AUC")]:
    ax.plot(learning.training_orders, learning[f"training_{metric}"], marker="o", color=PALETTE["muted"], label="Training")
    ax.plot(learning.training_orders, learning[f"holdout_{metric}"], marker="o", color=PALETTE["blue"], label="Fixed later holdout")
    ax.set(xlabel="Chronologically accumulated training orders", ylabel=title, title=f"Learning curve: {title}")
    if metric == "accuracy":
        ax.set_ylim(0, 1.02); ax.yaxis.set_major_formatter(PercentFormatter(1))
    else:
        ax.set_ylim(0, 1.02)
    ax.legend(fontsize=8)
fig.tight_layout()
save_figure(fig, "figure_08_learning_curves")
plt.close(fig)
display(learning.round(3))
save_table(learning, "table_15_learning_curve")'''
    ),
    markdown("### Figure 8. Exploratory model coefficients"),
    code(
        '''coefficient_table = pd.DataFrame({"feature": feature_names[1:], "coefficient": model_weights[1:]})
coefficient_table["odds_ratio"] = np.exp(np.clip(coefficient_table.coefficient, -10, 10))
coefficient_table["abs_coefficient"] = coefficient_table.coefficient.abs()
coefficient_top = coefficient_table.nlargest(18, "abs_coefficient").sort_values("coefficient")
fig, ax = plt.subplots(figsize=(8.6, 6.4))
colors = [PALETTE["Delivery"] if value > 0 else PALETTE["Return"] for value in coefficient_top.coefficient]
ax.barh(coefficient_top.feature, coefficient_top.coefficient, color=colors, alpha=0.8)
ax.axvline(0, color="#465d6e", linewidth=0.9)
ax.set_xlabel("Regularized logistic coefficient (log-odds scale)")
ax.set_ylabel("Encoded predictor")
ax.set_title("Largest absolute coefficients (exploratory, not causal)")
fig.tight_layout()
save_figure(fig, "figure_09_model_coefficients")
plt.close(fig)
save_table(coefficient_table.sort_values("abs_coefficient", ascending=False), "table_16_model_coefficients")
print("Positive coefficients correspond to higher estimated delivery odds relative to the encoded reference pattern; correlated features and the small sample limit interpretation.")'''
    ),
    markdown("## 8. Journal-style results summary"),
    code(
        '''overall_success = headline.loc[headline.measure.eq("Delivery success"), "rate"].iloc[0]
overall_return = headline.loc[headline.measure.eq("Return"), "rate"].iloc[0]
overall_sla = headline.loc[headline.measure.eq("SLA breach"), "rate"].iloc[0]
success_cluster = cluster_ci.loc[cluster_ci.measure.eq("Delivery success")].iloc[0]
best_city = city_summary.sort_values("success_rate", ascending=False).iloc[0]
worst_city = city_summary.sort_values("success_rate").iloc[0]
city_returned = int(city_change_output.final_status.eq("Return").sum())
print("RESULTS SUMMARY — replace with journal-specific style requirements before submission.")
print(f"The dataset contained {N:,} orders, {len(logs):,} order-log events, {len(delivery_men):,} delivery men, and {len(customers):,} customers.")
print(f"Overall delivery success was {overall_success:.1%} (95% day-cluster bootstrap CI {success_cluster.cluster_bootstrap_95_low:.1%}–{success_cluster.cluster_bootstrap_95_high:.1%}); return rate was {overall_return:.1%}; SLA breach rate was {overall_sla:.1%}.")
print(f"The global delivery-city × final-status permutation test gave chi-square={association.chi_square.iloc[0]:.2f}, Monte Carlo p={association.monte_carlo_p.iloc[0]:.3f}, and Cramér’s V={association.cramers_v.iloc[0]:.3f}; this sample provides little evidence of a global association.")
print(f"Delivery-city success ranged from {worst_city.success_rate:.1%} in {worst_city.delivery_city} (n={worst_city.orders}) to {best_city.success_rate:.1%} in {best_city.delivery_city} (n={best_city.orders}); these city estimates are descriptive.")
print(f"City Change was identified for {len(city_change_output)} unique orders, of which {city_returned} ended in Return.")
print(f"On the later chronological holdout (n={len(y_test)}), logistic accuracy={model_result['accuracy']:.3f}, balanced accuracy={model_result['balanced_accuracy']:.3f}, ROC AUC={model_result['roc_auc']:.3f}, average precision={model_result['average_precision']:.3f}, and Brier score={model_result['brier_score']:.3f}; majority baseline accuracy={baseline_result['accuracy']:.3f}.")
print("Predictive results are exploratory, single-split results on fictitious data and do not establish operational utility.")

abstract_results = pd.DataFrame([
    {"result": "N orders", "estimate": N},
    {"result": "Delivery success", "estimate": f"{overall_success:.1%}"},
    {"result": "Return rate", "estimate": f"{overall_return:.1%}"},
    {"result": "SLA breach rate", "estimate": f"{overall_sla:.1%}"},
    {"result": "City Change orders / returned", "estimate": f"{len(city_change_output)} / {city_returned}"},
    {"result": "Temporal holdout accuracy / ROC AUC", "estimate": f"{model_result['accuracy']:.3f} / {model_result['roc_auc']:.3f}"},
])
display(abstract_results)
save_table(abstract_results, "table_17_abstract_results")'''
    ),
    markdown(
        """## Discussion, limitations, and reproducibility checklist

### Interpretation guardrails

- `order_status` is the final closed-order outcome; results are not real-time service levels.
- The SLA interval ends at the recorded final order timestamp for every status. It is not a successful-delivery-only transit measure.
- City and courier confidence intervals are unadjusted descriptive intervals. Repeated orders, city/courier clustering, small group sizes, and multiple comparisons limit inferential use.
- The city/outcome permutation test evaluates a global association. It does not identify a causal city effect.
- The model has one chronological holdout and a short observation window. AUC, accuracy, and calibration may change materially on another period or deployment population.
- No customer IDs, courier IDs, order IDs, final status timestamps, event logs, or SLA outcomes enter the predictor matrix. This avoids common leakage paths but does not remove all confounding or drift.
- The order sample is fictitious assessment data, not a probability sample of actual consignments. Do not submit the numerical findings as evidence about CarryBee’s real operations.

### Reproducibility checklist

- [x] Fixed random seed and explicit source files.
- [x] Date parsing, key checks, duplicate/missingness profile, and foreign-key checks.
- [x] Outcome, SLA, event-deduplication, and City Change definitions documented.
- [x] Train/test split is chronological; preprocessing is fit on training data only.
- [x] Threshold fixed at 0.50; baseline and multiple complementary metrics reported.
- [x] ROC, PR, calibration, learning, operational trend, city interval, closure-duration, and courier interval figures exported as SVG and PNG.
- [x] Tables exported as CSV under `analysis/tables/`.
- [ ] Repeat evaluation on a larger, real, later external dataset before making deployment or causal claims.

### Publication and research-integrity checklist

- The assessment states that the case data are fictitious. This notebook is therefore a reproducible analytical demonstration, not evidence about actual CarryBee operations. Do not submit the numerical findings as a real-world company study.
- Before any external submission, obtain genuine authorized data, document the sampling frame and data-governance/ethics determination, define the study protocol, and perform independent temporal/external validation.
- Complete author contributions, funding, conflicts of interest, ethics/data-governance, and data-availability statements from verified facts; this notebook deliberately does not invent them.
- Courier-level output tables use pseudonymous labels and omit source names and IDs. Review all outputs for disclosure risk before sharing.
- Prediction-model reporting can be cross-checked against [TRIPOD+AI (BMJ 2024)](https://www.bmj.com/content/385/bmj-2023-078378); it was developed for clinical prediction models, so use it as a transparency prompt rather than claiming formal compliance in this logistics case. The related [PROBAST+AI appraisal tool (BMJ 2025)](https://www.bmj.com/content/388/bmj-2024-082505) is also healthcare-focused and is not applied as a formal risk-of-bias assessment here.

### Generated artifacts

Figures are in `analysis/figures/`; paper-ready tables are in `analysis/tables/`. SVG is preferred for manuscript editing; PNG copies are 300 dpi. Review labels, journal-specific figure dimensions, anonymization, and the journal’s reporting checklist before submission.
"""
    ),
]


figure_captions = {
    "figure_01_final_outcomes": "Figure 1. Distribution of final outcomes.",
    "figure_02_daily_trend": "Figure 2. Daily volume and pooled rolling delivery success.",
    "figure_03_city_success_intervals": "Figure 3. Destination-city delivery success with 95% Wilson intervals.",
    "figure_04_closure_duration": "Figure 4. Pickup-to-final-status duration by outcome; log-scaled vertical axis.",
    "figure_05_courier_return_intervals": "Figure 5. Courier return rates with 95% Wilson intervals (couriers with at least 10 orders).",
    "figure_06_roc_precision_recall": "Figure 6. ROC and precision-recall curves on the later chronological holdout.",
    "figure_07_calibration": "Figure 7. Holdout probability calibration; each point reports its bin size.",
    "figure_08_learning_curves": "Figure 8. Expanding chronological training-set learning curves.",
    "figure_09_model_coefficients": "Figure 9. Largest regularized logistic coefficients; associations are not causal effects.",
}
for index in range(len(cells) - 1, -1, -1):
    cell = cells[index]
    if cell["cell_type"] != "code":
        continue
    source = "".join(cell["source"])
    previews = [
        f"![{caption}](figures/{stem}.svg)\n\n*{caption}*"
        for stem, caption in figure_captions.items()
        if stem in source
    ]
    if previews:
        cells.insert(index + 1, markdown("\n\n".join(previews)))


namespace: dict = {"__name__": "__main__", "__file__": str(NOTEBOOK_PATH)}
execution_count = 0
for cell in cells:
    if cell["cell_type"] != "code":
        continue
    execution_count += 1
    source = "".join(cell["source"])
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            exec(compile(source, f"notebook-cell-{execution_count}", "exec"), namespace)
    except Exception:
        traceback.print_exc(file=output)
        cell["outputs"] = [{"output_type": "stream", "name": "stdout", "text": output.getvalue().splitlines(keepends=True)}]
        cell["execution_count"] = execution_count
        notebook = {
            "cells": cells,
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
            "nbformat": 4,
            "nbformat_minor": 5,
        }
        NOTEBOOK_PATH.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        raise
    cell["execution_count"] = execution_count
    text = output.getvalue()
    cell["outputs"] = [{"output_type": "stream", "name": "stdout", "text": text.splitlines(keepends=True)}] if text else []

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": platform.python_version()},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
NOTEBOOK_PATH.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"Wrote and executed {execution_count} notebook code cells: {NOTEBOOK_PATH}")
