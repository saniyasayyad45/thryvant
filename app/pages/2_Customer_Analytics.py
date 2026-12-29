
"""
THRYVANT - Customer Analytics
"""

import sys
from pathlib import Path

import streamlit as st
import plotly.express as px

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.queries import (
    get_customer_metrics,
    get_customer_revenue,
)

st.set_page_config(
    page_title="THRYVANT | Customer Analytics",
    page_icon="👥",
    layout="wide",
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
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------
# SIDEBAR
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
        icon="📈",
    )

    st.page_link(
        "pages/2_Customer_Analytics.py",
        label="Customer Analytics",
        icon="👥",
    )

    st.page_link(
        "pages/3_Category_Analytics.py",
        label="Category Analytics",
        icon="🛍️",
    )

    st.page_link(
        "pages/4_Delivery_Analytics.py",
        label="Delivery Analytics",
        icon="🚚",
    )

    st.divider()
    st.markdown("### AI ASSISTANT")

    st.page_link(
        "pages/5_Ask_THRYVANT.py",
        label="Ask THRYVANT",
        icon="✨",
    )

    st.divider()
    st.caption("PostgreSQL · Python · Streamlit · Plotly · Ollama")
# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_customer_data():
    return (
        get_customer_metrics(),
        get_customer_revenue(),
    )


try:
    customer_metrics, customer_revenue = load_customer_data()

    metrics = customer_metrics.iloc[0]

except Exception as error:
    st.error("Unable to load customer analytics.")
    st.exception(error)
    st.stop()

if customer_revenue.empty:
    st.warning("No customer revenue data is available.")
    st.stop()

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("Customer Analytics")

st.caption(
    "Understand customer purchasing behaviour, "
    "repeat purchases and revenue contribution."
)

st.caption("Olist Brazilian E-Commerce Dataset | Brazil | 2016–2018")

st.divider()

# --------------------------------------------------
# CUSTOMER KPIs
# --------------------------------------------------

st.markdown("### Customer Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Unique Customers",
    f"{int(metrics['unique_customers']):,}",
)

c2.metric(
    "Repeat Customers",
    f"{int(metrics['repeat_customers']):,}",
)

c3.metric(
    "One-Time Customers",
    f"{int(metrics['one_time_customers']):,}",
)

c4.metric(
    "Repeat Customer Rate",
    f"{metrics['repeat_customer_rate_pct']:.2f}%",
)

st.divider()

# --------------------------------------------------
# CUSTOMER SEGMENTATION
# --------------------------------------------------

st.markdown("### Customer Segmentation")

segment_data = customer_revenue.copy()

segment_data["customer_segment"] = segment_data[
    "delivered_orders"
].apply(
    lambda orders: (
        "Repeat Customer" if orders > 1
        else "One-Time Customer"
    )
)

segment_summary = (
    segment_data.groupby("customer_segment")
    .agg(
        customers=("customer_unique_id", "count"),
        revenue=("item_revenue", "sum"),
    )
    .reset_index()
)

segment_chart = px.pie(
    segment_summary,
    names="customer_segment",
    values="customers",
    hole=0.65,
    template="plotly_dark",
    color="customer_segment",
    color_discrete_map={
        "Repeat Customer": "#3B82F6",
        "One-Time Customer": "#8B5CF6",
    },
)

segment_chart.update_layout(
    paper_bgcolor="#0B1120",
    font_color="#E2E8F0",
    height=400,
    margin=dict(l=10, r=10, t=20, b=10),
    legend_title_text="Customer Segment",
)

st.plotly_chart(
    segment_chart,
    use_container_width=True,
)

# --------------------------------------------------
# REVENUE CONTRIBUTION
# --------------------------------------------------

st.markdown("### Revenue Contribution by Customer Segment")

segment_revenue_chart = px.bar(
    segment_summary,
    x="customer_segment",
    y="revenue",
    color="customer_segment",
    color_discrete_map={
        "Repeat Customer": "#3B82F6",
        "One-Time Customer": "#8B5CF6",
    },
    labels={
        "customer_segment": "Customer Segment",
        "revenue": "Delivered Item Revenue (R$)",
    },
    template="plotly_dark",
)

segment_revenue_chart.update_layout(
    paper_bgcolor="#0B1120",
    plot_bgcolor="#151F30",
    font_color="#E2E8F0",
    height=380,
    showlegend=False,
)

st.plotly_chart(
    segment_revenue_chart,
    use_container_width=True,
)

# --------------------------------------------------
# TOP CUSTOMERS
# --------------------------------------------------

st.markdown("### Top 10 Customers by Delivered Item Revenue")

top_customers = customer_revenue.head(10).copy()

top_customers["customer_id_short"] = (
    top_customers["customer_unique_id"].str[:8]
)

top_chart = px.bar(
    top_customers.sort_values("item_revenue"),
    x="item_revenue",
    y="customer_id_short",
    orientation="h",
    labels={
        "item_revenue": "Delivered Item Revenue (R$)",
        "customer_id_short": "Customer Reference",
    },
    template="plotly_dark",
)

top_chart.update_traces(
    marker_color="#10B981",
    hovertemplate=(
        "Customer: %{y}<br>"
        "Revenue: R$ %{x:,.2f}"
        "<extra></extra>"
    ),
)

top_chart.update_layout(
    paper_bgcolor="#0B1120",
    plot_bgcolor="#151F30",
    font_color="#E2E8F0",
    height=430,
    margin=dict(l=10, r=10, t=20, b=10),
)

st.plotly_chart(
    top_chart,
    use_container_width=True,
)

# --------------------------------------------------
# CUSTOMER TABLE
# --------------------------------------------------

st.markdown("### Customer Revenue Details")

st.dataframe(
    customer_revenue.head(20),
    use_container_width=True,
    hide_index=True,
    column_config={
        "customer_unique_id": st.column_config.TextColumn(
            "Customer Reference"
        ),
        "delivered_orders": st.column_config.NumberColumn(
            "Delivered Orders"
        ),
        "item_revenue": st.column_config.NumberColumn(
            "Item Revenue (R$)",
            format="R$ %.2f",
        ),
    },
)

# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

with st.expander("Customer metric definitions"):
    st.markdown(
        """
        **Unique Customers:** Distinct customer identities based
        on `customer_unique_id`.

        **Repeat Customers:** Customers with more than one
        delivered order during the observed dataset period.

        **One-Time Customers:** Customers with exactly one
        delivered order during the observed dataset period.

        **Repeat Customer Rate:** Repeat customers divided by
        all unique customers with delivered orders.

        **Revenue Contribution:** Sum of delivered item prices
        attributed to each customer segment. Freight is excluded.
        """
    )

st.divider()

st.caption(
    "THRYVANT | Customer Analytics | "
    "PostgreSQL · Python · Streamlit · Plotly"
)
