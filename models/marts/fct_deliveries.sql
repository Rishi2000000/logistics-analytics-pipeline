{{ config(materialized='table') }}

with staging as (
    select * from {{ ref('stg_deliveries') }}
)

select
    row_id,
    order_id,
    customer_id,
    order_date,
    ship_date,
    ship_mode,
    region,
    state,
    city,
    product_category,
    product_subcategory,
    shipping_days,
    {{ classify_sla_target('ship_mode') }} as target_sla_days,
    greatest(shipping_days - {{ classify_sla_target('ship_mode') }}, 0) as sla_delay_days,
    is_sla_breached,
    sla_status,
    sales_amount,
    order_quantity,
    discount_rate,
    profit_amount,
    case
        when sales_amount > 0 then round((profit_amount / sales_amount) * 100, 2)
        else 0
    end as profit_margin_pct,
    ingested_at
from staging
