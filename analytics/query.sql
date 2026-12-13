WITH ProductItems AS (
    SELECT
        product.ArrayValue.product_id AS product_id,
        product.ArrayValue.product_name AS product_name,
        product.ArrayValue.quantity AS quantity,
        product.ArrayValue.subtotal AS subtotal
    FROM [order-eventsordersinput] AS e TIMESTAMP BY eventTime
    CROSS APPLY GetArrayElements(e.items) AS product
    WHERE e.eventType = 'OrderCreated'
),

ProductSummary AS (
    SELECT
        CONCAT('product-', CAST(product_id AS nvarchar(max)), '-', CAST(System.Timestamp() AS nvarchar(max))) AS id,
        'ProductSummary' AS recordType,
        System.Timestamp() AS windowEnd,
        0 AS orders_created,
        CAST(0 AS float) AS revenue,
        0 AS orders_fulfilled,
        CAST(product_id AS nvarchar(max)) AS product_id,
        CAST(product_name AS nvarchar(max)) AS product_name,
        SUM(CAST(quantity AS bigint)) AS quantity_sold,
        SUM(CAST(subtotal AS float)) AS product_revenue
    FROM ProductItems
    GROUP BY product_id, product_name, TumblingWindow(minute, 5)
)

SELECT
    CONCAT('orders-', CAST(System.Timestamp() AS nvarchar(max))) AS id,
    'OrderSummary' AS recordType,
    System.Timestamp() AS windowEnd,
    COUNT(*) AS orders_created,
    SUM(CAST(total AS float)) AS revenue,
    0 AS orders_fulfilled,
    '' AS product_id,
    '' AS product_name,
    0 AS quantity_sold,
    CAST(0 AS float) AS product_revenue
INTO [Analytics]
FROM [order-eventsordersinput] TIMESTAMP BY eventTime
WHERE eventType = 'OrderCreated'
GROUP BY TumblingWindow(minute, 5)

UNION ALL

SELECT
    CONCAT('fulfillment-', CAST(System.Timestamp() AS nvarchar(max))) AS id,
    'FulfillmentSummary' AS recordType,
    System.Timestamp() AS windowEnd,
    0 AS orders_created,
    CAST(0 AS float) AS revenue,
    COUNT(*) AS orders_fulfilled,
    '' AS product_id,
    '' AS product_name,
    0 AS quantity_sold,
    CAST(0 AS float) AS product_revenue
FROM [order-eventsordersinput] TIMESTAMP BY eventTime
WHERE eventType = 'OrderFulfilled'
GROUP BY TumblingWindow(minute, 5)

UNION ALL

SELECT * FROM ProductSummary
