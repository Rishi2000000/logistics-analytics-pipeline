"""Local SQLite + Pandas mirror of the Snowflake/dbt Logistics Marts logic.

Executes the exact SLA tier rules from models/staging/stg_deliveries.sql and
models/marts/fct_deliveries.sql against data/raw/raw_deliveries.csv to verify
data quality assertions and export KPI summaries for the Executive SLA Dashboard.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "raw" / "raw_deliveries.csv"
OUT_DIR = ROOT / "outputs"

SLA_TARGETS = {
    "Same Day": 0,
    "First Class": 2,
    "Second Class": 3,
    "Standard Class": 5,
}


def run_sla_pipeline() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_PATH, encoding="cp1252")
    df.columns = [c.strip().lower().replace(" ", "_").replace("-", "_") for c in df.columns]

    df["order_dt"] = pd.to_datetime(df["order_date"], format="%m/%d/%Y")
    df["ship_dt"] = pd.to_datetime(df["ship_date"], format="%m/%d/%Y")
    df["shipping_days"] = (df["ship_dt"] - df["order_dt"]).dt.days
    df["target_sla_days"] = df["ship_mode"].str.strip().map(SLA_TARGETS).fillna(5).astype(int)
    df["sla_delay_days"] = (df["shipping_days"] - df["target_sla_days"]).clip(lower=0)
    df["is_sla_breached"] = df["shipping_days"] > df["target_sla_days"]

    # Quality assertion mirroring tests/assert_valid_shipping_days.sql
    neg_days = int((df["shipping_days"] < 0).sum())
    assert neg_days == 0, f"Found {neg_days} records with negative shipping_days"

    # Verify aggregation in SQLite
    conn = sqlite3.connect(":memory:")
    df[["row_id", "order_id", "ship_mode", "region", "segment", "shipping_days", "sla_delay_days", "is_sla_breached", "sales", "profit"]].to_sql(
        "fct_deliveries", conn, index=False, if_exists="replace"
    )
    total_shipments, unique_orders, breached, avg_lead = conn.execute(
        """
        SELECT
            COUNT(*),
            COUNT(DISTINCT order_id),
            SUM(CASE WHEN is_sla_breached THEN 1 ELSE 0 END),
            ROUND(AVG(shipping_days), 2)
        FROM fct_deliveries
        """
    ).fetchone()

    by_mode = pd.read_sql_query(
        """
        SELECT
            ship_mode,
            COUNT(*) AS shipments,
            ROUND(AVG(shipping_days), 2) AS avg_lead_days,
            ROUND(100.0 * SUM(CASE WHEN NOT is_sla_breached THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_compliance_pct,
            ROUND(SUM(sales), 2) AS gmv
        FROM fct_deliveries
        GROUP BY ship_mode
        ORDER BY shipments DESC
        """,
        conn,
    )

    by_region = pd.read_sql_query(
        """
        SELECT
            region,
            COUNT(*) AS shipments,
            ROUND(100.0 * SUM(CASE WHEN NOT is_sla_breached THEN 1 ELSE 0 END) / COUNT(*), 2) AS sla_compliance_pct,
            ROUND(SUM(profit), 2) AS total_profit,
            ROUND(SUM(sales), 2) AS total_gmv
        FROM fct_deliveries
        GROUP BY region
        ORDER BY total_gmv DESC
        """,
        conn,
    )

    compliance_pct = round((total_shipments - breached) / total_shipments * 100, 2)
    total_gmv = round(float(df["sales"].sum()), 2)
    total_profit = round(float(df["profit"].sum()), 2)

    summary = {
        "total_shipments": int(total_shipments),
        "unique_orders": int(unique_orders),
        "sla_breached_count": int(breached),
        "sla_compliance_pct": compliance_pct,
        "avg_shipping_days": float(avg_lead),
        "total_gmv": total_gmv,
        "total_profit": total_profit,
        "negative_shipping_days_test": "PASS (0 violations)",
        "by_ship_mode": by_mode.to_dict(orient="records"),
        "by_region": by_region.to_dict(orient="records"),
    }
    (OUT_DIR / "logistics_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    conn.close()
    return summary


if __name__ == "__main__":
    print(json.dumps({k: v for k, v in run_sla_pipeline().items() if not isinstance(v, list)}, indent=2))
