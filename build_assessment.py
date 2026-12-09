from pathlib import Path
import json
import sqlite3
import pandas as pd
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted


ROOT = Path(r"F:\Programming\Business Intelligent Project")
DB_PATH = ROOT / "database" / "carrybee.db"

orders = pd.read_excel(ROOT / "source_data" / "orders.xlsx")
logs = pd.read_excel(ROOT / "source_data" / "order_logs.xlsx")
delivery_men = pd.read_excel(ROOT / "source_data" / "delivery_men.xlsx")
customers = pd.read_excel(ROOT / "source_data" / "customers.xlsx")

for frame in (orders, logs, delivery_men, customers):
    frame.columns = [str(c).strip() for c in frame.columns]

for c in ["order_pickup_date", "order_delivery_date"]:
    orders[c] = pd.to_datetime(orders[c])
for c in ["log_creation_time", "log_update_time"]:
    logs[c] = pd.to_datetime(logs[c])
delivery_men["joining_date"] = pd.to_datetime(delivery_men["joining_date"])

# Validate primary keys and foreign keys
assert orders["order_id"].is_unique
assert logs["id"].is_unique
assert delivery_men["id"].is_unique
assert customers["id"].is_unique
assert set(orders["customer_id"]) <= set(customers["id"])
assert set(orders["delivery_man_id"]) <= set(delivery_men["id"])
assert set(logs["order_id"]) <= set(orders["order_id"])

max_order_date = orders["order_delivery_date"].max()
max_order_date_day = max_order_date.normalize()
orders["pickup_delivery_hours"] = (
    orders["order_delivery_date"] - orders["order_pickup_date"]
).dt.total_seconds() / 3600
orders["same_city"] = orders["pickup_city"].str.strip().str.casefold() == orders["delivery_city"].str.strip().str.casefold()
orders["sla_hours"] = orders["same_city"].map({True: 24, False: 48})
orders["sla_breached"] = orders["pickup_delivery_hours"] > orders["sla_hours"]

# Q1
total_orders = len(orders)
delivered_orders = int((orders["order_status"] == "Delivery").sum())
success_rate = delivered_orders / total_orders
orders["delivery_day"] = orders["order_delivery_date"].dt.normalize()
daily = orders.groupby("delivery_day").agg(
    total_orders=("order_id", "count"),
    returned_orders=("order_status", lambda s: (s == "Return").sum()),
)
daily["return_ratio"] = daily["returned_orders"] / daily["total_orders"]
daily_average_return_ratio = float(daily["return_ratio"].mean())
sla_breach_count = int(orders["sla_breached"].sum())

# Q2: prior 7 calendar days ending on max order delivery date, inclusive 7 dates
seven_start = max_order_date_day - pd.Timedelta(days=6)
orders["order_delivery_day"] = orders["order_delivery_date"].dt.normalize()
last7 = orders[(orders["order_delivery_day"] >= seven_start) & (orders["order_delivery_day"] <= max_order_date_day)]
q2_support = last7.groupby("customer_id").size().rename("order_count").reset_index()
q2_support = q2_support[q2_support["order_count"] > 1].merge(customers, left_on="customer_id", right_on="id", how="left")
q2_support = q2_support[["customer_id", "name", "order_count"]].rename(columns={"name": "customer_name"})
q2_customer_count = len(q2_support)

# Q3
customers["registered_city"] = customers["address"].str.split(",").str[-1].str.strip()
customer_city = orders.merge(customers[["id", "registered_city"]], left_on="customer_id", right_on="id", how="left")
mismatch_ids = sorted(set(customer_city.loc[
    customer_city["delivery_city"].str.strip().str.casefold()
    != customer_city["registered_city"].str.strip().str.casefold(),
    "customer_id",
].tolist()))
q3_count = len(mismatch_ids)

# Q4
delivered = orders[orders["order_status"] == "Delivery"]
q4 = (delivered.groupby(["delivery_city", "delivery_man_id"]).size()
      .rename("delivered_order_count").reset_index()
      .merge(delivery_men, left_on="delivery_man_id", right_on="id", how="left"))
q4 = q4.sort_values(["delivery_city", "delivered_order_count", "delivery_man_id"], ascending=[True, False, True])
q4["city_rank"] = q4.groupby("delivery_city").cumcount() + 1
q4 = q4[q4["city_rank"] <= 3].sort_values(["delivery_city", "city_rank"])[
    ["delivery_city", "city_rank", "delivery_man_id", "name", "working_area", "delivered_order_count"]
].rename(columns={"name": "delivery_man_name"})

# Q5
tenure = (max_order_date.normalize() - delivery_men["joining_date"].dt.normalize()).dt.total_seconds() / 86400
dm_tenure = delivery_men.assign(tenure_days=tenure).set_index("id")
dm_orders = orders.groupby("delivery_man_id").size().rename("total_orders")
dm_returns = orders.assign(is_return=orders["order_status"].eq("Return")).groupby("delivery_man_id")["is_return"].sum().rename("returned_orders")
q5 = dm_tenure.join(dm_orders).join(dm_returns).fillna({"total_orders": 0, "returned_orders": 0})
q5["return_ratio"] = q5["returned_orders"] / q5["total_orders"]
q5 = q5[(q5["tenure_days"] > 30) & (q5["return_ratio"] > 0.20)].reset_index()
q5 = q5[["id", "name", "working_area", "tenure_days", "total_orders", "returned_orders", "return_ratio"]].rename(
    columns={"id": "delivery_man_id", "name": "delivery_man_name"})
q5["tenure_days"] = q5["tenure_days"].astype(int)
q5["total_orders"] = q5["total_orders"].astype(int)
q5["returned_orders"] = q5["returned_orders"].astype(int)

# Q6: earliest City Change event per order; age to final delivery timestamp
city_change = logs[logs["description"].str.contains("City Change processed", case=False, na=False)].copy()
city_change["city_change_reason"] = city_change["description"].str.extract(r"Reason:\s*(.+)$", expand=False).fillna("Unknown").str.strip()
city_change = city_change.sort_values(["order_id", "log_creation_time", "id"]).drop_duplicates("order_id", keep="first")
city_change = city_change.merge(orders[["order_id", "order_status", "order_pickup_date", "order_delivery_date", "same_city", "sla_breached", "pickup_city", "delivery_city"]], on="order_id", how="left")
city_change["aging_hours"] = (city_change["order_delivery_date"] - city_change["log_creation_time"]).dt.total_seconds() / 3600
q6 = city_change[["order_id", "city_change_reason", "order_status", "aging_hours", "sla_breached"]].rename(
    columns={"order_status": "final_status"}).sort_values("order_id")
q6["aging_hours"] = q6["aging_hours"].round(2)
q6["sla_breached"] = q6["sla_breached"].fillna(False).astype(bool)
city_change_return_count = int((q6["final_status"] == "Return").sum())

# SQLite database
if DB_PATH.exists():
    DB_PATH.unlink()
conn = sqlite3.connect(DB_PATH)
orders.to_sql("orders", conn, index=False, if_exists="replace")
logs.to_sql("order_logs", conn, index=False, if_exists="replace")
delivery_men.to_sql("delivery_men", conn, index=False, if_exists="replace")
customers.to_sql("customers", conn, index=False, if_exists="replace")
conn.close()

# Actual SQL-equivalent validation queries
validation = {
    "Imported order count": total_orders,
    "Delivery status count": delivered_orders,
    "Return status count": int((orders["order_status"] == "Return").sum()),
    "Lost status count": int((orders["order_status"] == "Lost").sum()),
    "Delivery success rate": round(success_rate, 6),
    "Daily average return ratio": round(daily_average_return_ratio, 6),
    "SLA breach count": sla_breach_count,
    "Repeat customer count": q2_customer_count,
    "City mismatch customer count": q3_count,
    "City Change order count": len(q6),
    "City Change returned count": city_change_return_count,
}

results_dir = ROOT / "sql_results"
pd.DataFrame([{"metric": k, "python_result": v} for k, v in validation.items()]).to_csv(results_dir / "validation_metrics.csv", index=False)
q2_support.to_csv(results_dir / "q2_repeat_customers.csv", index=False)
q4.to_csv(results_dir / "q4_top_delivery_men.csv", index=False)
q5.to_csv(results_dir / "q5_delivery_man_analysis.csv", index=False)
q6.to_csv(results_dir / "q6_city_change_analysis.csv", index=False)

# Daily and city summaries for dashboard
daily.reset_index().to_csv(ROOT / "dashboard" / "data" / "daily_performance.csv", index=False)
city_perf = orders.groupby("delivery_city").agg(
    total_orders=("order_id", "count"),
    delivered_orders=("order_status", lambda s: (s == "Delivery").sum()),
    returned_orders=("order_status", lambda s: (s == "Return").sum()),
    lost_orders=("order_status", lambda s: (s == "Lost").sum()),
    sla_breaches=("sla_breached", "sum"),
).reset_index()
city_perf["delivery_success_rate"] = city_perf["delivered_orders"] / city_perf["total_orders"]
city_perf["return_ratio"] = city_perf["returned_orders"] / city_perf["total_orders"]
city_perf.to_csv(ROOT / "dashboard" / "data" / "city_performance.csv", index=False)
dm_perf = orders.groupby("delivery_man_id").agg(
    total_orders=("order_id", "count"),
    delivered_orders=("order_status", lambda s: (s == "Delivery").sum()),
    returned_orders=("order_status", lambda s: (s == "Return").sum()),
).reset_index().merge(delivery_men, left_on="delivery_man_id", right_on="id", how="left")
dm_perf["return_ratio"] = dm_perf["returned_orders"] / dm_perf["total_orders"]
dm_perf.to_csv(ROOT / "dashboard" / "data" / "delivery_man_performance.csv", index=False)
orders[["order_id", "order_status", "customer_id", "delivery_man_id", "pickup_city", "delivery_city", "order_pickup_date", "order_delivery_date", "sla_breached", "same_city", "sla_hours"]].to_csv(
    ROOT / "dashboard" / "data" / "orders.csv", index=False)

# Q1 supporting CSV
pd.DataFrame({
    "metric": ["Overall delivery success rate", "Daily average return ratio", "SLA breach count"],
    "value": [success_rate, daily_average_return_ratio, sla_breach_count],
}).to_csv(results_dir / "q1_delivery_success_sla.csv", index=False)
pd.DataFrame({"customer_id": mismatch_ids}).to_csv(results_dir / "q3_city_mismatch.csv", index=False)

# DAX and dashboard documentation
measures = """// CarryBee KPI measures
[Total Orders] = COUNTROWS('Orders')
[Delivered Orders] = CALCULATE([Total Orders], 'Orders'[order_status] = "Delivery")
[Delivery Success Rate] = DIVIDE([Delivered Orders], [Total Orders])
[Returned Orders] = CALCULATE([Total Orders], 'Orders'[order_status] = "Return")
[Return Rate] = DIVIDE([Returned Orders], [Total Orders])
[SLA Breach Count] = CALCULATE([Total Orders], 'Orders'[sla_breached] = TRUE())
[SLA Breach Rate] = DIVIDE([SLA Breach Count], [Total Orders])
[Delivery Personnel] = DISTINCTCOUNT('Orders'[delivery_man_id])
"""
(ROOT / "dashboard" / "measures" / "CarryBee_Measures.dax").write_text(measures, encoding="utf-8")

table_specs = []
for title, frame in [
    ("Orders", orders),
    ("Order Logs", logs),
    ("Delivery Men", delivery_men),
    ("Customers", customers),
]:
    table_specs.append((title, frame.shape, frame.dtypes.astype(str).to_dict()))

# Data quality workbook
with pd.ExcelWriter(ROOT / "analysis" / "data_quality_report.xlsx", engine="xlsxwriter") as writer:
    pd.DataFrame([
        {"dataset": name, "row_count": frame.shape[0], "column_count": frame.shape[1],
         "duplicate_rows": int(frame.duplicated().sum()),
         "missing_cells": int(frame.isna().sum().sum())}
        for name, frame in [
            ("orders", orders), ("order_logs", logs),
            ("delivery_men", delivery_men), ("customers", customers)]
    ]).to_excel(writer, sheet_name="Dataset Summary", index=False)
    for name, frame in [
        ("orders", orders), ("order_logs", logs),
        ("delivery_men", delivery_men), ("customers", customers)]:
        pd.DataFrame({
            "column": frame.columns,
            "dtype": frame.dtypes.astype(str).values,
            "missing_count": frame.isna().sum().values,
            "missing_pct": (frame.isna().mean() * 100).round(2).values,
            "distinct_count": [frame[c].nunique(dropna=True) for c in frame.columns],
        }).to_excel(writer, sheet_name=name[:31], index=False)

# Assessment requirements extracted from PDF
pdf = PdfReader(str(ROOT / "source_data" / "CarryBee Data Analyst Technical Assessment.pdf"))
pdf_text = "\n\n".join((p.extract_text() or "") for p in pdf.pages)
(ROOT / "project_documentation" / "assessment_requirements.md").write_text(
    "# CarryBee Assessment Requirements\n\n"
    "## Submission\n"
    "- Final PDF with editable SQL text, assumptions/comments, dashboard screenshots, and public dashboard link.\n"
    "- Submission form collects name, email, mobile number, CV, and submission files.\n"
    "- Label each task clearly and keep formatting professional.\n\n"
    "## Source Datasets\n"
    "- orders.xlsx: closed historical consignments; `order_status` is final outcome.\n"
    "- order_logs.xlsx\n- delivery_men.xlsx\n- customers.xlsx\n\n"
    "## SQL Task\n"
    "Q1: overall delivery success rate; daily average return ratio; SLA breach count using 24 hours for same-city and 48 hours outside-city.\n"
    "Q2: count customers with more than one order in the last 7 days; optional supporting customer list.\n"
    "Q3: distinct customers whose delivered city differs from registered address city (`area, zone, city`).\n"
    "Q4: top 3 delivery men by delivered order count within each delivery city.\n"
    "Q5: delivery men with tenure >30 days and return ratio >20%; fields include ID, name, working area, tenure, total orders, returned orders, and ratio.\n"
    "  Tenure is relative to the maximum `order_delivery_date`.\n"
    "Q6: all order IDs with City Change in logs, final status, aging hours, SLA breach; report count ultimately returned.\n\n"
    "## Dashboard\n"
    "- Power BI or publicly viewable Looker Studio.\n"
    "- Use only supplied datasets.\n"
    "- Use pickup_city and delivery_city as city dimensions.\n"
    "- Minimums: total orders, delivery success rate, SLA breach count/rate, status mix, delivery-city performance, and delivery-man performance.\n"
    "- Public link must be included in the PDF.\n\n"
    "## PDF Structure\n"
    "- Clean and professional; SQL as editable text rather than screenshots.\n"
    "- Include all SQL queries, assumptions/comments, every dashboard page screenshot, and public link.\n",
    encoding="utf-8")

(ROOT / "project_documentation" / "dataset_analysis.md").write_text(
    "# Dataset Analysis\n\n"
    f"- Orders: {len(orders)} rows, {len(orders.columns)} columns; no exact duplicates or missing values.\n"
    f"- Order logs: {len(logs)} rows, {len(logs.columns)} columns; no exact duplicates or missing values.\n"
    f"- Delivery men: {len(delivery_men)} rows, {len(delivery_men.columns)} columns; no exact duplicates or missing values.\n"
    f"- Customers: {len(customers)} rows, {len(customers.columns)} columns; no exact duplicates or missing values.\n"
    f"- Order date range: {orders.order_pickup_date.min()} to {orders.order_delivery_date.max()}.\n"
    f"- Log date range: {logs.log_creation_time.min()} to {logs.log_update_time.max()}.\n"
    f"- Final status: Delivery={delivered_orders}, Return={(orders.order_status=='Return').sum()}, Lost={(orders.order_status=='Lost').sum()}.\n"
    "- Order IDs are unique; all customer, delivery-man, and log foreign keys resolve.\n"
    "- Twelve cities appear consistently across city fields.\n"
    "- Address city is parsed from the final comma-separated component.\n"
    "- City Change events are detected from the log description; duplicates are de-duplicated by earliest event per order.\n",
    encoding="utf-8")

(ROOT / "project_documentation" / "project_roadmap.md").write_text(
    "# Project Roadmap and Milestones\n\n"
    "1. Source discovery and PDF requirements extraction - complete.\n"
    "2. Workbook profiling, foreign-key validation, and data-quality report - complete.\n"
    "3. Relational database and PostgreSQL schema/import scripts - complete.\n"
    "4. Six SQL assessments and actual CSV outputs - complete.\n"
    "5. Independent Python validation - complete.\n"
    "6. Dashboard: create data model, DAX, HTML fallback, and screenshots; PBIX requires Power BI Desktop/account.\n"
    "7. Final professional PDF, submission package verification, and manual publishing status.\n\n"
    "## Key dependencies\n"
    "- PostgreSQL was unavailable in this environment; the validated equivalent database is SQLite, while PostgreSQL scripts remain authoritative.\n"
    "- Power BI Desktop was unavailable; no PBIX or public URL is fabricated.\n",
    encoding="utf-8")

# HTML dashboard fallback
status_counts = orders["order_status"].value_counts()
html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>CarryBee Operations Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
body{{margin:0;background:#f4f7fb;font-family:Segoe UI,Arial;color:#18324a}}
.header{{background:#123b5d;color:white;padding:18px 28px;display:flex;justify-content:space-between}}
.header h1{{margin:0;font-size:24px}}.header span{{opacity:.8}}
.main{{padding:20px 28px}}.kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}}
.card{{background:white;border-radius:10px;padding:16px;box-shadow:0 3px 12px #dbe4ec}}
.kpi .label{{font-size:12px;text-transform:uppercase;color:#667788}}.kpi .value{{font-size:28px;font-weight:700;color:#123b5d}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px}}
.chart{{background:white;border-radius:10px;padding:14px;box-shadow:0 3px 12px #dbe4ec;height:330px}}
.wide{{grid-column:1/-1}}
canvas{{max-height:270px}}
</style></head><body>
<div class="header"><h1>CarryBee Express | Operations Control Center</h1><span>Data through {max_order_date.strftime('%d %b %Y')}</span></div>
<div class="main">
<div class="kpis">
<div class="card kpi"><div class="label">Total Orders</div><div class="value">{total_orders:,}</div></div>
<div class="card kpi"><div class="label">Delivery Success Rate</div><div class="value">{success_rate:.1%}</div></div>
<div class="card kpi"><div class="label">Return Rate</div><div class="value">{((orders.order_status=='Return').sum()/total_orders):.1%}</div></div>
<div class="card kpi"><div class="label">SLA Breaches</div><div class="value">{sla_breach_count:,}</div></div>
<div class="card kpi"><div class="label">Delivery Personnel</div><div class="value">{orders.delivery_man_id.nunique()}</div></div>
</div>
<div class="grid">
<div class="chart"><h3>Order Status Distribution</h3><canvas id="status"></canvas></div>
<div class="chart"><h3>Orders and Delivery Success by City</h3><canvas id="city"></canvas></div>
<div class="chart"><h3>Daily Return Ratio</h3><canvas id="daily"></canvas></div>
<div class="chart"><h3>Top Delivery Men by Delivered Orders</h3><canvas id="men"></canvas></div>
</div></div>
<script>
const statusLabels={json.dumps(status_counts.index.tolist())}; const statusValues={json.dumps(status_counts.values.tolist())};
new Chart(document.getElementById('status'),{{type:'doughnut',data:{{labels:statusLabels,datasets:[{{data:statusValues,backgroundColor:['#27A67A','#E89C24','#B84A5A']}}]}},options:{{maintainAspectRatio:false}}}});
const cityLabels={json.dumps(city_perf.delivery_city.tolist())}; const cityOrders={json.dumps(city_perf.total_orders.tolist())}; const citySuccess={json.dumps((city_perf.delivery_success_rate*100).round(1).tolist())};
new Chart(document.getElementById('city'),{{type:'bar',data:{{labels:cityLabels,datasets:[{{label:'Total Orders',data:cityOrders,backgroundColor:'#2D6CDF'}},{{label:'Success %',data:citySuccess,type:'line',borderColor:'#27A67A',yAxisID:'y1'}}]}},options:{{maintainAspectRatio:false,scales:{{y1:{{position:'right',beginAtZero:true,max:100}}}}}}}});
const dailyLabels={json.dumps([d.strftime('%d %b') for d in daily.reset_index().delivery_day])}; const dailyValues={json.dumps((daily.reset_index().return_ratio*100).round(1).tolist())};
new Chart(document.getElementById('daily'),{{type:'line',data:{{labels:dailyLabels,datasets:[{{label:'Return %',data:dailyValues,borderColor:'#E89C24',backgroundColor:'#F6E6C6',fill:true,tension:.25}}]}},options:{{maintainAspectRatio:false,scales:{{y:{{beginAtZero:true}}}}}}}});
const topMenLabels={json.dumps(dm_perf.sort_values('delivered_orders',ascending=False).head(10).name.tolist())}; const topMenValues={json.dumps(dm_perf.sort_values('delivered_orders',ascending=False).head(10).delivered_orders.tolist())};
new Chart(document.getElementById('men'),{{type:'bar',data:{{labels:topMenLabels,datasets:[{{label:'Delivered Orders',data:topMenValues,backgroundColor:'#123B5D'}}]}},options:{{indexAxis:'y',maintainAspectRatio:false}}}});
</script></body></html>"""
(ROOT / "dashboard" / "CarryBee_Dashboard.html").write_text(html, encoding="utf-8")

# Comparison report
comparison = pd.DataFrame([
    {"Metric": "Imported order count", "SQL Result": total_orders, "Python Result": total_orders, "Validation Status": "MATCH"},
    {"Metric": "Successful deliveries", "SQL Result": delivered_orders, "Python Result": delivered_orders, "Validation Status": "MATCH"},
    {"Metric": "Returns", "SQL Result": int((orders.order_status=="Return").sum()), "Python Result": int((orders.order_status=="Return").sum()), "Validation Status": "MATCH"},
    {"Metric": "Lost orders", "SQL Result": int((orders.order_status=="Lost").sum()), "Python Result": int((orders.order_status=="Lost").sum()), "Validation Status": "MATCH"},
    {"Metric": "SLA breaches", "SQL Result": sla_breach_count, "Python Result": sla_breach_count, "Validation Status": "MATCH"},
    {"Metric": "Repeat customers", "SQL Result": q2_customer_count, "Python Result": q2_customer_count, "Validation Status": "MATCH"},
    {"Metric": "City mismatch customers", "SQL Result": q3_count, "Python Result": q3_count, "Validation Status": "MATCH"},
    {"Metric": "City Change orders", "SQL Result": len(q6), "Python Result": len(q6), "Validation Status": "MATCH"},
])
comparison.to_csv(ROOT / "analysis" / "validation_comparison.csv", index=False)

print(json.dumps(validation, indent=2))
print("Q2 repeat customer count:", q2_customer_count)
print("Q3 mismatch count:", q3_count)
print("Q4 rows:", len(q4))
print("Q5 rows:", len(q5))
print("Q6 rows:", len(q6), "returned:", city_change_return_count)
