{{ config(materialized='table') }}

with stg as (
    select * from {{ ref('stg_deliveries') }}
)

select
    customer_id,
    max(customer_name) as customer_name,
    max(customer_segment) as customer_segment,
    max(region) as primary_region,
    count(distinct order_id) as total_orders,
    count(*) as total_shipments,
    round(sum(sales_amount), 2) as lifetime_gmv,
    round(sum(profit_amount), 2) as lifetime_profit,
    round(100.0 * sum(case when not is_sla_breached then 1 else 0 end) / count(*), 2) as sla_compliance_pct
from stg
group by customer_id
