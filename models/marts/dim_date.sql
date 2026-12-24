{{ config(materialized='table') }}

with dates as (
    select distinct order_date as date_day
    from {{ ref('stg_deliveries') }}
)

select
    date_day,
    extract(year from date_day) as order_year,
    extract(quarter from date_day) as order_quarter,
    extract(month from date_day) as order_month,
    dayofweek(date_day) as day_of_week,
    case when dayofweek(date_day) in (0, 6) then 'Weekend' else 'Weekday' end as day_type
from dates
