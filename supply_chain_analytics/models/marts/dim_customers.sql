WITH staging AS (
    SELECT DISTINCT
        customer_id,
        customer_first_name,
        customer_last_name,
        customer_city,
        customer_country,
        customer_segment,
        customer_state,
        customer_street,
        customer_zipcode
    FROM {{ ref('stg_dataco_supply_chain') }}
)

SELECT
    customer_id,
    customer_first_name,
    customer_last_name,
    customer_city,
    customer_country,
    customer_segment,
    customer_state,
    customer_street,
    customer_zipcode
FROM staging
