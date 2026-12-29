
"""
THRYVANT - Revenue Analytics

Analyses monthly revenue, delivered orders,
average order value and revenue growth.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

# --------------------------------------------------
# PROJECT IMPORTS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.queries import get_monthly_revenue

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="THRYVANT | Revenue Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------
# DARK THEME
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

    st.page_link("main.py", label="Overview", icon="📊")

    st.page_link(
        "pages/1_Revenue_Analytics.py",
        label="Revenue Analytics",
        icon="📈"
    )

    st.page_link(
        "pages/2_Customer_Analytics.py",
        label="Customer Analytics",
        icon="👥"
    )

    st.page_link(
        "pages/3_Category_Analytics.py",
        label="Category Analytics",
        icon="🛍️"
    )

    st.page_link(
        "pages/4_Delivery_Analytics.py",
        label="Delivery Analytics",
        icon="🚚"
    )

    st.divider()

    st.markdown("### AI ASSISTANT")

    st.page_link(
        "pages/5_Ask_THRYVANT.py",
        label="Ask THRYVANT",
        icon="✨"
    )

    st.divider()

    st.caption(
        "Built with PostgreSQL · Python · "
        "Streamlit · Plotly · Ollama"
    )
# --------------------------------------------------
# LOAD REVENUE DATA
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_revenue_data():
    """Retrieve monthly revenue data from PostgreSQL."""
    return get_monthly_revenue()


try:
    revenue = load_revenue_data()

    revenue = revenue.copy()

    revenue["order_month"] = pd.to_datetime(
        revenue["order_month"]
    )

    revenue = revenue.sort_values(
        "order_month"
    ).reset_index(drop=True)

except Exception as error:
    st.error("Unable to load revenue data.")
    st.exception(error)
    st.stop()

if revenue.empty:
    st.warning("No revenue data is available.")
    st.stop()

# --------------------------------------------------
# CALCULATE REVENUE METRICS
# --------------------------------------------------

total_revenue = revenue["item_revenue"].sum()

total_orders = revenue["delivered_orders"].sum()

overall_aov = (
    total_revenue / total_orders
    if total_orders > 0
    else 0
)

# Calculate month-over-month growth.
revenue["previous_month_revenue"] = (
    revenue["item_revenue"].shift(1)
)

revenue["mom_growth_pct"] = (
    (
        revenue["item_revenue"]
        - revenue["previous_month_revenue"]
    )
    / revenue["previous_month_revenue"]
) * 100

# Only compare consecutive calendar months.
month_numbers = (
    revenue["order_month"].dt.year * 12
    + revenue["order_month"].dt.month
)

previous_month_numbers = month_numbers.shift(1)

consecutive_months = (
    month_numbers - previous_month_numbers
) == 1

revenue.loc[
    ~consecutive_months,
    "mom_growth_pct"
] = float("nan")

latest_month = revenue.iloc[-1]["order_month"]

latest_growth = revenue.iloc[-1]["mom_growth_pct"]

# Monthly average order value.
revenue["monthly_aov"] = (
    revenue["item_revenue"]
    / revenue["delivered_orders"]
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("Revenue Analytics")

st.caption(
    "Understand revenue trends, order performance "
    "and average order value."
)

st.caption(
    "Olist Brazilian E-Commerce Public Dataset | Brazil | 2016–2018"
)

st.divider()

# --------------------------------------------------
# REVENUE KPI CARDS
# --------------------------------------------------

st.markdown("### Revenue Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Delivered Item Revenue",
    f"R$ {total_revenue / 1_000_000:.2f}M",
)

col2.metric(
    "Delivered Orders",
    f"{int(total_orders):,}",
)

col3.metric(
    "Overall Average Order Value",
    f"R$ {overall_aov:,.2f}",
)

col4.metric(
    "Latest Month Revenue Growth",
    (
        f"{latest_growth:+.2f}%"
        if pd.notna(latest_growth)
        else "N/A"
    ),
    help=(
        "Compared with the immediately preceding "
        "calendar month."
    ),
)

st.divider()

# --------------------------------------------------
# MONTHLY REVENUE TREND
# --------------------------------------------------

st.markdown("### Monthly Revenue Trend")

revenue_chart = px.line(
    revenue,
    x="order_month",
    y="item_revenue",
    markers=True,
    labels={
        "order_month": "Month",
        "item_revenue": "Item Revenue (R$)",
    },
    template="plotly_dark",
)

revenue_chart.update_traces(
    line=dict(
        color="#3B82F6",
        width=3,
    ),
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
    height=420,
    margin=dict(
        l=10,
        r=10,
        t=20,
        b=10,
    ),
    hovermode="x unified",
)

st.plotly_chart(
    revenue_chart,
    use_container_width=True,
)

# --------------------------------------------------
# DELIVERED ORDERS TREND
# --------------------------------------------------

st.markdown("### Delivered Orders by Month")

orders_chart = px.bar(
    revenue,
    x="order_month",
    y="delivered_orders",
    labels={
        "order_month": "Month",
        "delivered_orders": "Delivered Orders",
    },
    template="plotly_dark",
)

orders_chart.update_traces(
    marker_color="#8B5CF6",
    hovertemplate=(
        "Month: %{x|%b %Y}<br>"
        "Orders: %{y:,}"
        "<extra></extra>"
    ),
)

orders_chart.update_layout(
    paper_bgcolor="#0B1120",
    plot_bgcolor="#151F30",
    font_color="#E2E8F0",
    height=380,
    margin=dict(
        l=10,
        r=10,
        t=20,
        b=10,
    ),
)

st.plotly_chart(
    orders_chart,
    use_container_width=True,
)

# --------------------------------------------------
# AVERAGE ORDER VALUE TREND
# --------------------------------------------------

st.markdown("### Average Order Value by Month")

aov_chart = px.line(
    revenue,
    x="order_month",
    y="monthly_aov",
    markers=True,
    labels={
        "order_month": "Month",
        "monthly_aov": "Average Order Value (R$)",
    },
    template="plotly_dark",
)

aov_chart.update_traces(
    line=dict(
        color="#10B981",
        width=3,
    ),
    marker=dict(size=7),
    hovertemplate=(
        "Month: %{x|%b %Y}<br>"
        "AOV: R$ %{y:,.2f}"
        "<extra></extra>"
    ),
)

aov_chart.update_layout(
    paper_bgcolor="#0B1120",
    plot_bgcolor="#151F30",
    font_color="#E2E8F0",
    height=380,
    margin=dict(
        l=10,
        r=10,
        t=20,
        b=10,
    ),
)

st.plotly_chart(
    aov_chart,
    use_container_width=True,
)

# --------------------------------------------------
# MONTHLY REVENUE TABLE
# --------------------------------------------------

st.markdown("### Monthly Revenue Details")

display_data = revenue[
    [
        "order_month",
        "delivered_orders",
        "item_revenue",
        "monthly_aov",
        "mom_growth_pct",
    ]
].copy()

display_data.columns = [
    "Order Month",
    "Delivered Orders",
    "Item Revenue (R$)",
    "Average Order Value (R$)",
    "MoM Revenue Growth (%)",
]

display_data["Order Month"] = (
    display_data["Order Month"].dt.strftime("%b %Y")
)

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Item Revenue (R$)": st.column_config.NumberColumn(
            format="R$ %.2f"
        ),
        "Average Order Value (R$)": st.column_config.NumberColumn(
            format="R$ %.2f"
        ),
        "MoM Revenue Growth (%)": st.column_config.NumberColumn(
            format="%.2f%%"
        ),
    },
)

# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

with st.expander("Revenue metric definitions"):

    st.markdown(
        """
        **Delivered Item Revenue**

        Sum of item prices for delivered orders.
        Freight charges are excluded.

        **Average Order Value (AOV)**

        Delivered item revenue divided by delivered orders.

        **Month-over-Month Revenue Growth**

        Percentage change in item revenue compared with
        the immediately preceding calendar month.

        Months without a preceding calendar month in the
        dataset are not assigned a growth percentage.
        """
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "THRYVANT | Revenue Analytics | "
    "PostgreSQL · Python · Streamlit · Plotly"
)
