
-- =====================================================
-- THRYVANT: Delivery Performance Analytics
-- =====================================================

-- Common eligibility rules:
-- Delivered status
-- Actual, estimated and carrier timestamps available
-- Actual delivery must not precede carrier handover


-- KPI 1: Overall delivery performance

WITH eligible_deliveries AS (
    SELECT
        order_id,
        order_purchase_timestamp,
        order_delivered_carrier_date,
        order_delivered_customer_date,
        order_estimated_delivery_date
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
      AND order_delivered_carrier_date IS NOT NULL
      AND order_estimated_delivery_date IS NOT NULL
      AND order_delivered_customer_date >= order_delivered_carrier_date
)
SELECT
    COUNT(*) AS eligible_orders,

    SUM(
        CASE
            WHEN order_delivered_customer_date
                 <= order_estimated_delivery_date
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,

    SUM(
        CASE
            WHEN order_delivered_customer_date
                 > order_estimated_delivery_date
            THEN 1 ELSE 0
        END
    ) AS late_orders,

    ROUND(
        SUM(
            CASE
                WHEN order_delivered_customer_date
                     <= order_estimated_delivery_date
                THEN 1 ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS on_time_delivery_rate_pct

FROM eligible_deliveries;


-- KPI 2: Average delivery duration

SELECT
    ROUND(
        AVG(
            EXTRACT(
                EPOCH FROM (
                    order_delivered_customer_date
                    - order_purchase_timestamp
                )
            ) / 86400.0
        )::NUMERIC,
        2
    ) AS avg_purchase_to_delivery_days,

    ROUND(
        AVG(
            EXTRACT(
                EPOCH FROM (
                    order_delivered_customer_date
                    - order_delivered_carrier_date
                )
            ) / 86400.0
        )::NUMERIC,
        2
    ) AS avg_carrier_to_customer_days

FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_delivered_customer_date >= order_delivered_carrier_date;


-- KPI 3: Average delay among late deliveries

SELECT
    COUNT(*) AS late_orders,

    ROUND(
        AVG(
            EXTRACT(
                EPOCH FROM (
                    order_delivered_customer_date
                    - order_estimated_delivery_date
                )
            ) / 86400.0
        )::NUMERIC,
        2
    ) AS avg_delay_days

FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_delivered_customer_date >= order_delivered_carrier_date
  AND order_delivered_customer_date > order_estimated_delivery_date;


-- KPI 4: Monthly on-time delivery performance

SELECT
    CAST(
        DATE_TRUNC('month', order_purchase_timestamp)
        AS DATE
    ) AS order_month,

    COUNT(*) AS eligible_orders,

    SUM(
        CASE
            WHEN order_delivered_customer_date
                 <= order_estimated_delivery_date
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        SUM(
            CASE
                WHEN order_delivered_customer_date
                     <= order_estimated_delivery_date
                THEN 1 ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS on_time_rate_pct

FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_delivered_carrier_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL
  AND order_delivered_customer_date >= order_delivered_carrier_date
GROUP BY CAST(
    DATE_TRUNC('month', order_purchase_timestamp)
    AS DATE
)
ORDER BY order_month;
