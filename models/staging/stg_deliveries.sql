with source as (

    select * from {{ source('raw', 'raw_deliveries') }}

),

renamed_and_casted as (

    select
        -- Primary & Business Keys
        row_id,
        order_id,

        -- Timestamps & Dates
        to_date(order_date, 'MM/DD/YYYY') as order_date,
        to_date(ship_date, 'MM/DD/YYYY') as ship_date,

        -- Logistics & Shipping Details
        trim(ship_mode) as ship_mode,
        datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) as shipping_days,

        -- SLA Target by Tier
        case
            when trim(ship_mode) = 'Same Day' then 0
            when trim(ship_mode) = 'First Class' then 2
            when trim(ship_mode) = 'Second Class' then 3
            when trim(ship_mode) = 'Standard Class' then 5
            else 5
        end as target_sla_days,

        -- SLA Performance Evaluation
        case
            when trim(ship_mode) = 'Same Day' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 0 then true
            when trim(ship_mode) = 'First Class' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 2 then true
            when trim(ship_mode) = 'Second Class' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 3 then true
            when trim(ship_mode) = 'Standard Class' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 5 then true
            else false
        end as is_sla_breached,

        case
            when trim(ship_mode) = 'Same Day' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 0 then 'SLA Breached'
            when trim(ship_mode) = 'First Class' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 2 then 'SLA Breached'
            when trim(ship_mode) = 'Second Class' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 3 then 'SLA Breached'
            when trim(ship_mode) = 'Standard Class' and datediff('day', to_date(order_date, 'MM/DD/YYYY'), to_date(ship_date, 'MM/DD/YYYY')) > 5 then 'SLA Breached'
            else 'Within SLA'
        end as sla_status,

        -- Customer Attributes
        customer_id,
        customer_name,
        segment as customer_segment,

        -- Geographic Attributes
        country,
        city,
        state,
        postal_code,
        region,

        -- Product Attributes
        product_id,
        category as product_category,
        sub_category as product_subcategory,
        product_name,

        -- Commercial & Financial Metrics
        round(sales::float, 2) as sales_amount,
        quantity::int as order_quantity,
        round(discount::float, 2) as discount_rate,
        round(profit::float, 2) as profit_amount,

        -- Audit Metadata
        _loaded_at as ingested_at

    from source

)

select * from renamed_and_casted
