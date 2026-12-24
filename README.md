# Logistics & Fleet Intelligence: Snowflake + dbt Analytics Pipeline

> **Live Executive SLA Dashboard:** [https://rishikumar-sudo.github.io/demos/logistics-analytics-pipeline/](https://rishikumar-sudo.github.io/demos/logistics-analytics-pipeline/)

Production-style Medallion analytics engineering platform (**RAW -> STAGING -> MARTS**) built with **Snowflake, dbt Core, Python, SQL, and GitHub Actions CI**, modeling **9,994 shipments** across **5,009 orders**.

## Architecture & Highlights
- **Bronze (`RAW`):** Python chunked loader (`ingestion/load_raw_data.py`) ingesting immutable delivery records into Snowflake.
- **Silver (`STAGING`):** Standardized `stg_deliveries.sql` view enforcing typed dates, lead-time calculation, and SLA breach flags with schema tests (`stg_deliveries.yml`).
- **Gold (`MARTS`):** Kimball star schema (`fct_deliveries.sql`, `dim_customer.sql`, `dim_date.sql`) powered by reusable SLA macro (`macros/classify_sla.sql`) and singular quality test (`tests/assert_valid_shipping_days.sql`).
- **Verified KPIs (Local SQLite Mirror):** **67.26%** overall SLA compliance, **3.96 days** average lead time, **$2,297,200.86** GMV, and **0** negative shipping-day violations (`PASS (0 violations)`).

## Security Note
All Snowflake configuration templates (`.env.example`, `docs/snowflake_setup.md`) use sanitized placeholders only.

## Run Locally
```bash
pip install -r requirements.txt
python src/sla_dashboard_metrics.py
```
