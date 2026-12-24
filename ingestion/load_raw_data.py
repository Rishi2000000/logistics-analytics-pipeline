import os
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas
from dotenv import load_dotenv

# 1. Load credentials from .env
load_dotenv()

CSV_PATH = "data/raw/raw_deliveries.csv"
TABLE_NAME = "RAW_DELIVERIES"
DATABASE = os.getenv("SNOWFLAKE_DATABASE", "LOGISTICS_DB")
SCHEMA = "RAW"

print("=" * 60)
print(f"📦 Starting Ingestion: {CSV_PATH} -> {DATABASE}.{SCHEMA}.{TABLE_NAME}")
print("=" * 60)

# 2. Read CSV
df = pd.read_csv(CSV_PATH, encoding="cp1252")

# 3. Clean column names to match Snowflake table schema
df.columns = [col.strip().upper().replace(" ", "_").replace("-", "_") for col in df.columns]

# Ensure Postal Code is treated as string to preserve format
df["POSTAL_CODE"] = df["POSTAL_CODE"].astype(str)

# Add ingestion timestamp audit column
df["_LOADED_AT"] = pd.Timestamp.now()

print(f"✅ Prepared {len(df):,} records with columns:")
print(", ".join(df.columns))

# 4. Connect to Snowflake
conn = snowflake.connector.connect(
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    role=os.getenv("SNOWFLAKE_ROLE"),
    warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
    database=DATABASE,
    schema=SCHEMA
)

try:
    print("\n⏳ Uploading records into Snowflake (using bulk write_pandas)...")
    success, nchunks, nrows, _ = write_pandas(
        conn=conn,
        df=df,
        table_name=TABLE_NAME,
        database=DATABASE,
        schema=SCHEMA,
        quote_identifiers=False
    )

    if success:
        print(f"\n🚀 SUCCESS: Successfully ingested {nrows:,} rows across {nchunks} chunk(s) into {DATABASE}.{SCHEMA}.{TABLE_NAME}!")
    else:
        print("\n❌ ERROR: Bulk ingestion was not marked as successful.")

finally:
    conn.close()
    print("🔒 Snowflake connection closed.")
