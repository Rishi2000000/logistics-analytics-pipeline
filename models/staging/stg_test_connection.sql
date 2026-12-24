-- Simple verification model to validate local dbt connection to Snowflake
select
    current_timestamp() as connected_at,
    current_warehouse() as warehouse_name,
    current_database()  as database_name,
    current_schema()    as schema_name,
    'Connection verified: Snowflake + dbt are fully operational!' as message
