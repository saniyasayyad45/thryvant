
"""
THRYVANT - Analytics Queries

Fetches business analytics from PostgreSQL views
and returns the results as Pandas DataFrames.
"""

import pandas as pd
from sqlalchemy import text

from src.database.connection import engine


def get_monthly_revenue():
    """Fetch monthly delivered item revenue."""

    query = """
        SELECT
            order_month,
            delivered_orders,
            item_revenue
        FROM vw_monthly_revenue
        ORDER BY order_month;
    """

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)


def get_customer_metrics():
    """Fetch unique and repeat customer metrics."""

    query = """
        SELECT *
        FROM vw_customer_metrics;
    """

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)


def get_category_revenue():
    """Fetch revenue by product category."""

    query = """
        SELECT
            category,
            delivered_orders,
            items_sold,
            item_revenue
        FROM vw_category_revenue
        ORDER BY item_revenue DESC;
    """

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)


def get_delivery_performance():
    """Fetch overall delivery performance."""

    query = """
        SELECT *
        FROM vw_delivery_performance;
    """

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)


def get_monthly_delivery_performance():
    """Fetch monthly on-time delivery trends."""

    query = """
        SELECT *
        FROM vw_monthly_delivery_performance
        ORDER BY order_month;
    """

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)

def get_customer_revenue():
    """Fetch customer-level delivered revenue and order counts."""

    query = """
        SELECT
            customer_unique_id,
            delivered_orders,
            item_revenue
        FROM vw_customer_revenue
        ORDER BY item_revenue DESC;
    """

    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)
