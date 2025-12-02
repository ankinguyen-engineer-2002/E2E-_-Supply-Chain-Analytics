WITH staging AS (
    SELECT DISTINCT
        shipping_mode
    FROM {{ ref('stg_dataco_supply_chain') }}
)

SELECT
    {{ dbt_utils.generate_surrogate_key(['shipping_mode']) }} as shipping_key,
    shipping_mode
FROM staging
