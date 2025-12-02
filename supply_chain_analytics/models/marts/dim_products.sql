WITH staging AS (
    SELECT DISTINCT
        product_id,
        product_name,
        category_id,
        category_name,
        department_id,
        department_name,
        product_price,
        product_status
    FROM {{ ref('stg_dataco_supply_chain') }}
)

SELECT
    product_id,
    product_name,
    category_id,
    category_name,
    department_id,
    department_name,
    product_price,
    product_status
FROM staging
