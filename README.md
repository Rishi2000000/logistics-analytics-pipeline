# Logistics & Fleet Intelligence: Snowflake + dbt Analytics Pipeline

> **Live Executive SLA Dashboard:** [https://Rishi2000000.github.io/demos/logistics-analytics-pipeline/](https://Rishi2000000.github.io/demos/logistics-analytics-pipeline/)

Medallion analytics engineering platform (**RAW -> STAGING -> MARTS**) built with **Snowflake, dbt Core, Python, SQL, and GitHub Actions CI**, modeling **9,994 shipments** across **5,009 orders**.

## Architecture & Verified KPIs
- **Bronze (`RAW`):** Python chunked loader (`ingestion/load_raw_data.py`).
- **Silver (`STAGING`):** `stg_deliveries.sql` view enforcing typed dates, lead-time calculation, and SLA breach flags (`stg_deliveries.yml`).
- **Gold (`MARTS`):** Kimball star schema (`fct_deliveries.sql`, `dim_customer.sql`, `dim_date.sql`) with reusable SLA macro (`macros/classify_sla.sql`) and singular quality test (`tests/assert_valid_shipping_days.sql`).
- **Metrics:** **67.26%** SLA compliance, **3.96d** avg fulfillment lead, **$2,297,200.86** GMV, `PASS (0 violations)`.

## Run Locally
```bash
pip install -r requirements.txt
python src/sla_dashboard_metrics.py
```
