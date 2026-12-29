
-- THRYVANT: Customer Revenue Analytics

CREATE OR REPLACE VIEW vw_customer_revenue AS
SELECT
    c.customer_unique_id,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(SUM(oi.price)::NUMERIC, 2) AS item_revenue
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id;
