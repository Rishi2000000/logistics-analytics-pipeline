-- Singular dbt test: shipping_days must never be negative (ship_date >= order_date)
select
    row_id,
    order_id,
    order_date,
    ship_date,
    shipping_days
from {{ ref('fct_deliveries') }}
where shipping_days < 0
