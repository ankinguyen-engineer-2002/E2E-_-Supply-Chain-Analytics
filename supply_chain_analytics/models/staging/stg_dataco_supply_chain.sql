WITH source AS (
    SELECT * FROM {{ source('raw', 'dataco_supply_chain') }}
),

renamed AS (
    SELECT
        -- IDs
        "Order Id" AS order_id,
        "Order Item Id" AS order_item_id,
        "Customer Id" AS customer_id,
        "Product Card Id" AS product_id,
        "Category Id" AS category_id,
        "Department Id" AS department_id,

        -- Date & Time
        "Order date (DateOrders)"::TIMESTAMP AS order_date,
        "Shipping date (DateOrders)"::TIMESTAMP AS shipping_date,
        "Days for shipping (real)" AS days_for_shipping_real,
        "Days for shipment (scheduled)" AS days_for_shipping_scheduled,

        -- Customer Info
        "Customer Fname" AS customer_first_name,
        "Customer Lname" AS customer_last_name,
        "Customer City" AS customer_city,
        "Customer Country" AS customer_country,
        "Customer Segment" AS customer_segment,
        "Customer State" AS customer_state,
        "Customer Street" AS customer_street,
        "Customer Zipcode" AS customer_zipcode,

        -- Order Info
        "Order City" AS order_city,
        "Order Country" AS order_country,
        "Order Region" AS order_region,
        "Order State" AS order_state,
        "Order Zipcode" AS order_zipcode,
        "Order Status" AS order_status,
        "Market" AS market,
        "Shipping Mode" AS shipping_mode,
        "Delivery Status" AS delivery_status,
        "Late_delivery_risk"::BOOLEAN AS late_delivery_risk,

        -- Product Info
        "Product Name" AS product_name,
        "Category Name" AS category_name,
        "Department Name" AS department_name,
        "Product Price" AS product_price,
        "Product Status" AS product_status,

        -- Metrics
        "Sales" AS sales,
        "Order Item Quantity" AS quantity,
        "Order Item Discount" AS discount_amount,
        "Order Item Discount Rate" AS discount_rate,
        "Order Item Profit Ratio" AS profit_ratio,
        "Order Item Total" AS order_item_total,
        "Benefit per order" AS profit,
        "Sales per customer" AS sales_per_customer

    FROM source
)

SELECT * FROM renamed
