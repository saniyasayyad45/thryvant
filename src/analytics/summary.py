
"""
THRYVANT - Business KPI Summary

Combines validated database metrics into
a single summary for the dashboard.
"""

import pandas as pd
from sqlalchemy import text

from src.database.connection import engine


def get_business_summary():
    """Retrieve headline business performance metrics."""

    query = """
        SELECT
            (SELECT SUM(item_revenue)
             FROM vw_monthly_revenue) AS total_item_revenue,

            (SELECT SUM(delivered_orders)
             FROM vw_monthly_revenue) AS delivered_orders,

            (SELECT ROUND(
                SUM(item_revenue)::NUMERIC
                / NULLIF(SUM(delivered_orders), 0),
                2
             )
             FROM vw_monthly_revenue) AS average_order_value,

            (SELECT unique_customers
             FROM vw_customer_metrics) AS unique_customers,

            (SELECT repeat_customers
             FROM vw_customer_metrics) AS repeat_customers,

            (SELECT repeat_customer_rate_pct
             FROM vw_customer_metrics) AS repeat_customer_rate_pct,

            (SELECT on_time_delivery_rate_pct
             FROM vw_delivery_performance) AS on_time_delivery_rate_pct
    """

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)
