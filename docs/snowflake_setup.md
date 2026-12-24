# ❄️ Snowflake & CLI Configuration Guide

This document describes the 3-tier Medallion architecture, RBAC structure, and CLI setup for the **Logistics Analytics Pipeline**.

> [!NOTE]
> All connection identifiers and credentials below are sanitized placeholders. Configure your local `.env` (git-ignored) and `~/.dbt/profiles.yml` with your own Snowflake trial account values.

## 1. Snowflake Infrastructure Overview

- **Warehouse:** `LOGISTICS_WH` (`X-SMALL`, Auto-suspend: `60s`, Auto-resume: Enabled)
- **Database:** `LOGISTICS_DB`
  - `RAW` (Bronze): Immutable ingested delivery data
  - `STAGING` (Silver): Standardized dbt views (`stg_deliveries`)
  - `MARTS` (Gold): Kimball star schema (`fct_deliveries`, `dim_customer`, `dim_date`)
- **Role / Service User:** Least-privilege `TRANSFORMER` role scoped to `LOGISTICS_DB`

## 2. Environment Configuration

Copy `.env.example` to `.env` and populate your Snowflake parameters:

```ini
SNOWFLAKE_ACCOUNT=<YOUR_ORG>-<YOUR_ACCOUNT>
SNOWFLAKE_USER=<YOUR_DBT_USER>
SNOWFLAKE_PASSWORD=<YOUR_PASSWORD>
SNOWFLAKE_ROLE=TRANSFORMER
SNOWFLAKE_WAREHOUSE=LOGISTICS_WH
SNOWFLAKE_DATABASE=LOGISTICS_DB
SNOWFLAKE_SCHEMA=STAGING
```

## 3. CLI & dbt Verification

```powershell
# Configure Snowflake CLI connection interactively
snow connection add --connection-name default

# Verify live connection & dbt profile
snow connection test
dbt debug
dbt build
```
