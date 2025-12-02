WITH staging AS (
    SELECT *
    FROM {{ ref('stg_dataco_supply_chain') }}
)

SELECT
    order_item_id,
    order_id,
    order_date,
    shipping_date,
    customer_id,
    product_id,
    {{ dbt_utils.generate_surrogate_key(['market', 'order_region', 'order_country', 'order_state', 'order_city', 'order_zipcode']) }} as location_key,
    shipping_mode,
    delivery_status,
    late_delivery_risk,
    days_for_shipping_real,
    days_for_shipping_scheduled,
    sales,
    quantity,
    discount_amount,
    discount_rate,
    profit_ratio,
    profit,
    sales_per_customer
FROM staging
