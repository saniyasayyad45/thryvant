
-- THRYVANT: Data Quality Checks

-- 1. Duplicate customer IDs
SELECT COUNT(*) AS duplicate_customer_ids
FROM (
    SELECT customer_id
    FROM customers
    GROUP BY customer_id
    HAVING COUNT(*) > 1
) duplicates;

-- 2. Duplicate order IDs
SELECT COUNT(*) AS duplicate_order_ids
FROM (
    SELECT order_id
    FROM orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
) duplicates;

-- 3. Orders without matching customers
SELECT COUNT(*) AS orders_without_customers
FROM orders o
LEFT JOIN customers c
    ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

-- 4. Order items without matching products
SELECT COUNT(*) AS items_without_products
FROM order_items oi
LEFT JOIN products p
    ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;

-- 5. Order items without matching sellers
SELECT COUNT(*) AS items_without_sellers
FROM order_items oi
LEFT JOIN sellers s
    ON oi.seller_id = s.seller_id
WHERE s.seller_id IS NULL;

-- 6. Distribution of order statuses
SELECT
    order_status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- 7. Missing delivery dates by order status
SELECT
    order_status,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN order_delivered_customer_date IS NULL THEN 1
            ELSE 0
        END
    ) AS missing_delivery_dates
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;