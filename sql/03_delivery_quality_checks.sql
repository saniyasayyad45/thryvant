
-- THRYVANT: Investigate delivered orders with missing dates

-- 1. Inspect the eight delivered orders
SELECT
    order_id,
    order_purchase_timestamp,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NULL;

-- 2. Check for delivery dates earlier than purchase dates
SELECT COUNT(*) AS invalid_delivery_date_sequence
FROM orders
WHERE order_delivered_customer_date IS NOT NULL
  AND order_purchase_timestamp IS NOT NULL
  AND order_delivered_customer_date < order_purchase_timestamp;

-- 3. Check for actual delivery before carrier handover
SELECT COUNT(*) AS delivery_before_carrier_handover
FROM orders
WHERE order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_delivered_customer_date < order_delivered_carrier_date;

-- 4. Count delivered orders eligible for delivery analysis
SELECT
    COUNT(*) AS delivered_orders,
    SUM(
        CASE
            WHEN order_delivered_customer_date IS NOT NULL
             AND order_estimated_delivery_date IS NOT NULL
            THEN 1
            ELSE 0
        END
    ) AS eligible_for_delivery_analysis
FROM orders
WHERE order_status = 'delivered';

-- 5. Inspect delivery timestamps recorded before carrier handover
SELECT
    order_id,
    order_purchase_timestamp,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    EXTRACT(
        EPOCH FROM (
            order_delivered_customer_date
            - order_delivered_carrier_date
        )
    ) / 3600 AS timestamp_difference_hours
FROM orders
WHERE order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_delivered_customer_date < order_delivered_carrier_date
ORDER BY timestamp_difference_hours;