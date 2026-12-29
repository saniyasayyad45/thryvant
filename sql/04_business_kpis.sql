
-- =====================================================
-- THRYVANT: Business KPI Layer
-- File: 04_business_kpis.sql
-- Dataset: Olist Brazilian E-Commerce
-- =====================================================

-- KPI 1: Total delivered item revenue
-- Includes item prices, excludes freight charges.
SELECT
    ROUND(SUM(oi.price), 2) AS delivered_item_revenue
FROM order_items oi
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- KPI 2: Total delivered orders
SELECT
    COUNT(*) AS total_delivered_orders
FROM orders
WHERE order_status = 'delivered';


-- KPI 3: Average Order Value (AOV)
-- AOV = delivered item revenue / delivered orders.
-- Aggregate items to order level before calculating AOV.
WITH order_revenue AS (
    SELECT
        o.order_id,
        SUM(oi.price) AS item_revenue
    FROM orders o
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.order_id
)
SELECT
    COUNT(*) AS delivered_orders,
    ROUND(SUM(item_revenue), 2) AS total_item_revenue,
    ROUND(AVG(item_revenue), 2) AS average_order_value
FROM order_revenue;


-- KPI 4: Monthly delivered item revenue
SELECT
    CAST(DATE_TRUNC('month', o.order_purchase_timestamp) AS DATE)
    AS order_month,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(SUM(oi.price), 2) AS monthly_item_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)
ORDER BY order_month;


-- KPI 5: Order status distribution
SELECT
    order_status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM orders),
        2
    ) AS percentage_of_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;
