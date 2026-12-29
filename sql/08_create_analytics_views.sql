
-- =====================================================
-- THRYVANT: Reusable Analytics Views
-- =====================================================


-- 1. Monthly Revenue

CREATE OR REPLACE VIEW vw_monthly_revenue AS
SELECT
    DATE_TRUNC('month', o.order_purchase_timestamp)::DATE AS order_month,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(SUM(oi.price)::NUMERIC, 2) AS item_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY 1;


-- 2. Customer Metrics

CREATE OR REPLACE VIEW vw_customer_metrics AS
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS delivered_orders,
        SUM(oi.price) AS item_revenue
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    JOIN order_items oi
        ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
customer_summary AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT delivered_orders) AS order_count,
        SUM(item_revenue) AS item_revenue
    FROM customer_orders
    GROUP BY customer_unique_id
)
SELECT
    COUNT(*) AS unique_customers,
    COUNT(*) FILTER (WHERE order_count > 1) AS repeat_customers,
    COUNT(*) FILTER (WHERE order_count = 1) AS one_time_customers,
    ROUND(
        COUNT(*) FILTER (WHERE order_count > 1) * 100.0
        / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_rate_pct
FROM customer_summary;


-- 3. Category Revenue

CREATE OR REPLACE VIEW vw_category_revenue AS
SELECT
    COALESCE(
        ct.product_category_name_english,
        p.product_category_name,
        'unknown'
    ) AS category,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    COUNT(*) AS items_sold,
    ROUND(SUM(oi.price)::NUMERIC, 2) AS item_revenue
FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN products p
    ON oi.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY 1;


-- 4. Overall Delivery Performance

CREATE OR REPLACE VIEW vw_delivery_performance AS
SELECT
    COUNT(*) AS eligible_orders,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date
              <= order_estimated_delivery_date
    ) AS on_time_orders,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date
              > order_estimated_delivery_date
    ) AS late_orders,

    ROUND(
        COUNT(*) FILTER (
            WHERE order_delivered_customer_date
                  <= order_estimated_delivery_date
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_delivery_rate_pct,

    ROUND(
        AVG(
            EXTRACT(EPOCH FROM (
                order_delivered_customer_date
                - order_purchase_timestamp
            )) / 86400.0
        )::NUMERIC,
        2
    ) AS avg_purchase_to_delivery_days,

    ROUND(
        AVG(
            EXTRACT(EPOCH FROM (
                order_delivered_customer_date
                - order_estimated_delivery_date
            )) / 86400.0
        ) FILTER (
            WHERE order_delivered_customer_date
                  > order_estimated_delivery_date
        )::NUMERIC,
        2
    ) AS avg_delay_days

FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_delivered_customer_date >= order_delivered_carrier_date;


-- 5. Monthly Delivery Performance

CREATE OR REPLACE VIEW vw_monthly_delivery_performance AS
SELECT
    DATE_TRUNC('month', order_purchase_timestamp)::DATE AS order_month,
    COUNT(*) AS eligible_orders,

    COUNT(*) FILTER (
        WHERE order_delivered_customer_date
              <= order_estimated_delivery_date
    ) AS on_time_orders,

    ROUND(
        COUNT(*) FILTER (
            WHERE order_delivered_customer_date
                  <= order_estimated_delivery_date
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_rate_pct

FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_delivered_customer_date >= order_delivered_carrier_date
GROUP BY 1;
