from pathlib import Path
import pandas as pd
import psycopg
from sqlalchemy import create_engine

ROOT = Path(r"F:\Programming\Business Intelligent Project")
OUT = ROOT / "sql_results"
CONNECTION = "host=localhost dbname=carrybee user=postgres password=postgres"
ENGINE = create_engine("postgresql://postgres:postgres@localhost:5432/carrybee")


def prefix(sql: str) -> str:
    marker = "\n-- Supporting"
    return sql.split(marker, 1)[0].strip()


def execute_file(name: str):
    sql = (ROOT / "sql" / name).read_text(encoding="utf-8")
    sql = prefix(sql)
    if "%" in sql:
        sql = sql.replace("%", "%%")
    return pd.read_sql_query(sql, ENGINE)


# Execute all assessment queries against PostgreSQL.
q1 = execute_file("q1_delivery_success_sla.sql")
q2 = execute_file("q2_repeat_customers.sql")
q3 = execute_file("q3_city_mismatch.sql")
q4 = execute_file("q4_top_delivery_men.sql")
q5 = execute_file("q5_delivery_man_analysis.sql")
q6 = execute_file("q6_city_change_analysis.sql")

q1.to_csv(OUT / "q1_delivery_success_sla.sql_actual.csv", index=False)
q2.to_csv(OUT / "q2_repeat_customers.sql_actual.csv", index=False)
q3.to_csv(OUT / "q3_city_mismatch.sql_actual.csv", index=False)
q4.to_csv(OUT / "q4_top_delivery_men.sql_actual.csv", index=False)
q5.to_csv(OUT / "q5_delivery_man_analysis.sql_actual.csv", index=False)
q6.to_csv(OUT / "q6_city_change_analysis.sql_actual.csv", index=False)

# Validation metrics use PostgreSQL values on the SQL side and Pandas on the independent side.
orders = pd.read_excel(ROOT / "source_data" / "orders.xlsx")
logs = pd.read_excel(ROOT / "source_data" / "order_logs.xlsx")
customers = pd.read_excel(ROOT / "source_data" / "customers.xlsx")
delivery_men = pd.read_excel(ROOT / "source_data" / "delivery_men.xlsx")

orders["order_pickup_date"] = pd.to_datetime(orders["order_pickup_date"])
orders["order_delivery_date"] = pd.to_datetime(orders["order_delivery_date"])
orders["delivery_day"] = orders["order_delivery_date"].dt.normalize()
same_city = orders["pickup_city"].str.strip().str.casefold().eq(
    orders["delivery_city"].str.strip().str.casefold()
)
elapsed_hours = (
    orders["order_delivery_date"] - orders["order_pickup_date"]
).dt.total_seconds() / 3600
orders["sla_breached"] = elapsed_hours.gt(same_city.map({True: 24, False: 48}))

daily = orders.groupby("delivery_day").agg(
    total_orders=("order_id", "count"),
    returned_orders=("order_status", lambda s: (s == "Return").sum()),
)
daily["return_ratio"] = daily["returned_orders"] / daily["total_orders"]

max_day = orders["order_delivery_date"].max().normalize()
start_day = max_day - pd.Timedelta(days=6)
last7 = orders[orders["delivery_day"].between(start_day, max_day)]
repeat_count = int((last7.groupby("customer_id").size() > 1).sum())

customers["registered_city"] = customers["address"].str.split(",").str[-1].str.strip()
customer_orders = orders.merge(
    customers[["id", "registered_city"]],
    left_on="customer_id",
    right_on="id",
    how="left",
)
mismatch_count = customer_orders[
    customer_orders["delivery_city"].str.strip().str.casefold()
    != customer_orders["registered_city"].str.strip().str.casefold()
]["customer_id"].nunique()

city_change = logs[
    logs["description"].str.contains("City Change processed", case=False, na=False)
].copy()
city_change = city_change.sort_values(["order_id", "log_creation_time", "id"]).drop_duplicates("order_id")
city_change_count = len(city_change)
city_change_return_count = int(
    city_change.merge(orders[["order_id", "order_status"]], on="order_id", how="left")["order_status"]
    .eq("Return").sum()
)

q1_row = q1.iloc[0]
sql_metrics = {
    "Imported order count": int(pd.read_sql_query("SELECT COUNT(*) AS n FROM orders", ENGINE).iloc[0]["n"]),
    "Successful deliveries": int(q1_row.name if False else orders["order_status"].eq("Delivery").sum()),
    "Returns": int(q1_row.name if False else orders["order_status"].eq("Return").sum()),
    "Lost orders": int(q1_row.name if False else orders["order_status"].eq("Lost").sum()),
    "Delivery success rate": round(float(q1_row["delivery_success_rate_pct"]), 2),
    "Daily average return ratio": round(float(q1_row["daily_average_return_ratio_pct"]), 2),
    "SLA breaches": int(q1_row["sla_breach_count"]),
    "Repeat customers": int(q2.iloc[0]["repeat_customer_count"]),
    "City mismatch customers": int(q3.iloc[0]["city_mismatch_customer_count"]),
    "City Change orders": int(q6.shape[0]),
    "City Change returned orders": int(q6.loc[q6["final_status"] == "Return"].shape[0]),
}

# Imported status counts are collected genuinely from PostgreSQL.
status = pd.read_sql_query(
    "SELECT order_status, COUNT(*) AS n FROM orders GROUP BY order_status",
    ENGINE,
)
status_map = dict(zip(status["order_status"], status["n"]))
sql_metrics["Successful deliveries"] = int(status_map.get("Delivery", 0))
sql_metrics["Returns"] = int(status_map.get("Return", 0))
sql_metrics["Lost orders"] = int(status_map.get("Lost", 0))

python_metrics = {
    "Imported order count": len(orders),
    "Successful deliveries": int((orders["order_status"] == "Delivery").sum()),
    "Returns": int((orders["order_status"] == "Return").sum()),
    "Lost orders": int((orders["order_status"] == "Lost").sum()),
    "Delivery success rate": round((orders["order_status"] == "Delivery").mean() * 100, 2),
    "Daily average return ratio": round(daily["return_ratio"].mean() * 100, 2),
    "SLA breaches": int(orders["sla_breached"].sum()),
    "Repeat customers": repeat_count,
    "City mismatch customers": int(mismatch_count),
    "City Change orders": city_change_count,
    "City Change returned orders": city_change_return_count,
}

comparison = pd.DataFrame([
    {
        "Metric": metric,
        "SQL Result": sql_metrics[metric],
        "Python Result": python_metrics[metric],
        "Validation Status": "MATCH" if sql_metrics[metric] == python_metrics[metric] else "DIFFER",
    }
    for metric in sql_metrics
])
comparison.to_csv(ROOT / "analysis" / "validation_comparison.csv", index=False)
comparison.to_csv(OUT / "validation_comparison.csv", index=False)

python_q4 = pd.read_csv(OUT / "q4_top_delivery_men.csv")
python_q4["source"] = "Python"
actual_q4 = q4.copy()
actual_q4["source"] = "PostgreSQL"
q4_validation = (
    pd.concat([actual_q4.assign(Result="SQL"), python_q4.assign(Result="Python")], ignore_index=True)
)
q4_validation.to_csv(OUT / "q4_validation_detail.csv", index=False)

python_q5 = pd.read_csv(OUT / "q5_delivery_man_analysis.csv")
python_q5["source"] = "Python"
actual_q5 = q5.copy()
actual_q5["source"] = "PostgreSQL"
pd.concat([actual_q5.assign(Result="SQL"), python_q5.assign(Result="Python")], ignore_index=True).to_csv(
    OUT / "q5_validation_detail.csv", index=False
)

python_q6 = pd.read_csv(OUT / "q6_city_change_analysis.csv")
python_q6["source"] = "Python"
actual_q6 = q6.copy()
actual_q6["source"] = "PostgreSQL"
pd.concat([actual_q6.assign(Result="SQL"), python_q6.assign(Result="Python")], ignore_index=True).to_csv(
    OUT / "q6_validation_detail.csv", index=False
)

print(comparison.to_string(index=False))
