
"""
THRYVANT - Business Intelligence Dashboard

Main Streamlit application.
Displays business KPIs, revenue trends,
category performance and delivery analytics.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.summary import get_business_summary
from src.analytics.queries import (
    get_monthly_revenue,
    get_category_revenue,
    get_delivery_performance,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="THRYVANT | Business Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM DARK THEME
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #0B1120;
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263244;
    }

    [data-testid="stSidebarNav"] {
        display: none;
    }

    [data-testid="stMetric"] {
        background-color: #151F30;
        border: 1px solid #263244;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC;
    }

    h1, h2, h3 {
        color: #F8FAFC;
    }

    .subtitle {
        color: #94A3B8;
        font-size: 14px;
    }

    hr {
        border-color: #263244;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:
    st.markdown("# THRYVANT")
    st.caption("Understand your data. Move business forward.")

    st.divider()

    st.markdown("### BUSINESS INTELLIGENCE")

    st.page_link(
        "main.py",
        label="📊 Overview",
    )

    st.page_link(
        "pages/1_Revenue_Analytics.py",
        label="📈 Revenue Analytics",
    )

    st.page_link(
        "pages/2_Customer_Analytics.py",
        label="👥 Customer Analytics",
    )

    st.page_link(
        "pages/3_Category_Analytics.py",
        label="🛍️ Category Analytics",
    )

    st.page_link(
        "pages/4_Delivery_Analytics.py",
        label="🚚 Delivery Analytics",
    )

    st.divider()

    st.markdown("### AI ASSISTANT")

    st.page_link(
        "pages/5_Ask_THRYVANT.py",
        label="✨ Ask THRYVANT",
    )

    st.divider()

    st.caption(
        "Built with PostgreSQL · Python · Streamlit · Plotly · Ollama"
    )


# --------------------------------------------------
# LOAD DATABASE DATA
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_dashboard_data():
    """Load dashboard metrics and chart data."""

    summary = get_business_summary()
    revenue = get_monthly_revenue()
    categories = get_category_revenue()
    delivery = get_delivery_performance()

    return summary, revenue, categories, delivery


try:
    summary, revenue, categories, delivery = load_dashboard_data()

    kpi = summary.iloc[0]
    delivery_kpi = delivery.iloc[0]

    # Calculate growth between the latest two consecutive months.
    revenue = revenue.sort_values(
        "order_month"
    ).reset_index(drop=True)

    latest_month = pd.to_datetime(
        revenue.iloc[-1]["order_month"]
    )

    previous_month = pd.to_datetime(
        revenue.iloc[-2]["order_month"]
    )

    latest_revenue = revenue.iloc[-1]["item_revenue"]
    previous_revenue = revenue.iloc[-2]["item_revenue"]

    # Only calculate MoM growth when months are consecutive.
    if (
        latest_month.to_period("M")
        - previous_month.to_period("M")
    ) == 1:

        mom_growth = (
            (latest_revenue - previous_revenue)
            / previous_revenue
        ) * 100

    else:
        mom_growth = None

except Exception as error:
    st.error("Unable to load dashboard data.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("# Business Overview")

st.markdown(
    '<p class="subtitle">'
    'Your e-commerce performance at a glance.'
    '</p>',
    unsafe_allow_html=True,
)

st.divider()


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.markdown("### Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Delivered Item Revenue",
    f"R$ {kpi['total_item_revenue'] / 1_000_000:.2f}M",
)

col2.metric(
    "Delivered Orders",
    f"{int(kpi['delivered_orders']):,}",
)

col3.metric(
    "Average Order Value",
    f"R$ {kpi['average_order_value']:,.2f}",
)

col4.metric(
    "Repeat Customer Rate",
    f"{kpi['repeat_customer_rate_pct']:.2f}%",
)


# --------------------------------------------------
# ADDITIONAL BUSINESS KPIs
# --------------------------------------------------

st.markdown("#### Business & Operations")

col5, col6 = st.columns(2)

col5.metric(
    "On-Time Delivery Rate",
    f"{delivery_kpi['on_time_delivery_rate_pct']:.2f}%",
)

col6.metric(
    "Latest Month Revenue Growth",
    (
        f"{mom_growth:+.2f}%"
        if mom_growth is not None
        else "N/A"
    ),
    help="Compared with the immediately preceding calendar month.",
)


# --------------------------------------------------
# REVENUE TREND
# --------------------------------------------------

st.markdown("### Revenue Performance")

revenue_chart = px.line(
    revenue,
    x="order_month",
    y="item_revenue",
    markers=True,
    labels={
        "order_month": "Order Month",
        "item_revenue": "Item Revenue (R$)",
    },
    template="plotly_dark",
)

revenue_chart.update_traces(
    line=dict(color="#3B82F6", width=3),
    marker=dict(size=7),
    hovertemplate=(
        "Month: %{x|%b %Y}<br>"
        "Revenue: R$ %{y:,.2f}"
        "<extra></extra>"
    ),
)

revenue_chart.update_layout(
    paper_bgcolor="#0B1120",
    plot_bgcolor="#151F30",
    font_color="#E2E8F0",
    margin=dict(l=10, r=10, t=20, b=10),
    height=400,
    hovermode="x unified",
)

st.plotly_chart(
    revenue_chart,
    use_container_width=True,
)


# --------------------------------------------------
# CATEGORY PERFORMANCE
# --------------------------------------------------

st.markdown("### Product Category Performance")

top_categories = categories.head(10).sort_values(
    "item_revenue",
    ascending=True,
)

category_chart = px.bar(
    top_categories,
    x="item_revenue",
    y="category",
    orientation="h",
    labels={
        "item_revenue": "Item Revenue (R$)",
        "category": "Product Category",
    },
    template="plotly_dark",
)

category_chart.update_traces(
    marker_color="#8B5CF6",
    hovertemplate=(
        "%{y}<br>"
        "Revenue: R$ %{x:,.2f}"
        "<extra></extra>"
    ),
)

category_chart.update_layout(
    paper_bgcolor="#0B1120",
    plot_bgcolor="#151F30",
    font_color="#E2E8F0",
    height=430,
    margin=dict(l=10, r=10, t=20, b=10),
    yaxis_title=None,
)

st.plotly_chart(
    category_chart,
    use_container_width=True,
)


# --------------------------------------------------
# DELIVERY PERFORMANCE
# --------------------------------------------------

st.markdown("### Delivery Performance")

d1, d2, d3 = st.columns(3)

d1.metric(
    "On-Time Delivery Rate",
    f"{delivery_kpi['on_time_delivery_rate_pct']:.2f}%",
)

d2.metric(
    "Late Deliveries",
    f"{int(delivery_kpi['late_orders']):,}",
)

d3.metric(
    "Average Delivery Duration",
    f"{delivery_kpi['avg_purchase_to_delivery_days']:.2f} days",
)


# --------------------------------------------------
# DATASET INFORMATION
# --------------------------------------------------

st.markdown("### Dataset Information")

info1, info2, info3 = st.columns(3)

info1.metric("Dataset", "Olist E-commerce")
info2.metric("Coverage Period", "2016–2018")

info3.metric(
    "Unique Customers",
    f"{int(kpi['unique_customers']):,}",
)


# --------------------------------------------------
# METRIC DEFINITIONS
# --------------------------------------------------

with st.expander("How are these metrics calculated?"):

    st.markdown(
        """
        **Delivered Item Revenue**

        Sum of item prices for delivered orders. Excludes freight charges.

        **Average Order Value (AOV)**

        Delivered item revenue divided by the number of delivered orders.

        **Repeat Customer Rate**

        Percentage of unique customers with more than one delivered order
        during the observed dataset period.

        **On-Time Delivery Rate**

        Percentage of eligible delivered orders received on or before
        their estimated delivery date.

        **Month-over-Month Revenue Growth**

        Percentage change in delivered item revenue compared with
        the immediately preceding calendar month.
        """
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "THRYVANT | AI-Powered E-commerce Analytics & Insights Assistant"
    " | Data source: Olist Brazilian E-Commerce Public Dataset"
)
