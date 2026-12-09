"""Import the authoritative Excel files into PostgreSQL when available."""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(r"F:\Programming\Business Intelligent Project")


def main():
    url = os.getenv("CARRYBEE_DATABASE_URL")
    if not url:
        raise RuntimeError(
            "Set CARRYBEE_DATABASE_URL, for example "
            "postgresql://user:password@localhost:5432/carrybee"
        )
    engine = create_engine(url)
    data = {
        "customers": pd.read_excel(ROOT / "source_data" / "customers.xlsx"),
        "delivery_men": pd.read_excel(ROOT / "source_data" / "delivery_men.xlsx"),
        "orders": pd.read_excel(ROOT / "source_data" / "orders.xlsx"),
        "order_logs": pd.read_excel(ROOT / "source_data" / "order_logs.xlsx"),
    }
    for table in ("customers", "delivery_men", "orders", "order_logs"):
        data[table].to_sql(table, engine, if_exists="append", index=False)
    expected = {
        "customers": 180,
        "delivery_men": 48,
        "orders": 700,
        "order_logs": 4052,
    }
    with engine.begin() as con:
        for table, count in expected.items():
            actual = con.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
            print(f"{table}: imported={actual}, expected={count}")
            if actual != count:
                raise RuntimeError(f"Row-count mismatch for {table}")


if __name__ == "__main__":
    main()
