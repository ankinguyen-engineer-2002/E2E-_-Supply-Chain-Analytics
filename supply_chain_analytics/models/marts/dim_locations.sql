WITH staging AS (
    SELECT DISTINCT
        market,
        order_region,
        order_country,
        order_state,
        order_city,
        order_zipcode
    FROM {{ ref('stg_dataco_supply_chain') }}
)

SELECT
    {{ dbt_utils.generate_surrogate_key(['market', 'order_region', 'order_country', 'order_state', 'order_city', 'order_zipcode']) }} as location_key,
    market,
    order_region,
    order_country,
    order_state,
    order_city,
    order_zipcode
FROM staging
