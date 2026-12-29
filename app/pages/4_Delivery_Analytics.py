
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.queries import (
    get_delivery_performance,
    get_monthly_delivery_performance,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="THRYVANT | Delivery Analytics",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
        .stApp {
            background-color: #0B1220;
            color: #F1F5F9;
        }

        [data-testid="stSidebar"] {
            background-color: #111A2B;
        }

        [data-testid="stSidebarNav"] {
            display: none;
        }

        h1, h2, h3 {
            color: #F1F5F9;
        }

        div[data-testid="stMetric"] {
            background-color: #172235;
            border: 1px solid #29364A;
            padding: 20px;
            border-radius: 14px;
        }

        div[data-testid="stMetricLabel"] {
            color: #A5B4C7;
        }

        div[data-testid="stMetricValue"] {
            color: #F8FAFC;
        }

        hr {
            border-color: #344054;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:
    st.markdown("## THRYVANT")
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
# LOAD DELIVERY DATA
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_delivery_data():
    """Load overall and monthly delivery metrics from PostgreSQL."""
    overall = get_delivery_performance()
    monthly = get_monthly_delivery_performance()

    return overall, monthly


try:
    delivery_df, monthly_df = load_delivery_data()

    if delivery_df.empty or monthly_df.empty:
        st.warning("Delivery data is not available.")
        st.stop()

except Exception as error:
    st.error("Unable to load delivery analytics.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

delivery = delivery_df.iloc[0]

monthly_df["order_month"] = pd.to_datetime(
    monthly_df["order_month"]
)

monthly_df = monthly_df.sort_values("order_month").copy()

monthly_df["on_time_rate_pct"] = pd.to_numeric(
    monthly_df["on_time_rate_pct"],
    errors="coerce",
)

monthly_df["eligible_orders"] = pd.to_numeric(
    monthly_df["eligible_orders"],
    errors="coerce",
)

monthly_df["on_time_orders"] = pd.to_numeric(
    monthly_df["on_time_orders"],
    errors="coerce",
)

monthly_df["late_orders"] = (
    monthly_df["eligible_orders"] - monthly_df["on_time_orders"]
)

monthly_df["month_label"] = monthly_df[
    "order_month"
].dt.strftime("%b %Y")

eligible_orders = int(delivery["eligible_orders"])
on_time_orders = int(delivery["on_time_orders"])
late_orders = int(delivery["late_orders"])

on_time_rate = float(delivery["on_time_delivery_rate_pct"])
avg_delivery_days = float(delivery["avg_purchase_to_delivery_days"])
avg_delay_days = float(delivery["avg_delay_days"])

overall_late_rate = (
    late_orders / eligible_orders * 100
    if eligible_orders else 0
)

# Identify the weakest month only among months with at least 100 eligible orders.
meaningful_months = monthly_df[
    monthly_df["eligible_orders"] >= 100
]

worst_month = meaningful_months.loc[
    meaningful_months["on_time_rate_pct"].idxmin()
]


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("Delivery Analytics")

st.markdown(
    "Evaluate delivery reliability, late orders and monthly "
    "fulfilment performance."
)

st.caption(
    "Olist Brazilian E-Commerce Dataset | Brazil | 2016–2018"
)

st.divider()


# --------------------------------------------------
# DELIVERY PERFORMANCE KPIs
# --------------------------------------------------

st.subheader("Delivery Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "On-Time Delivery Rate",
    f"{on_time_rate:.2f}%",
)

col2.metric(
    "Late Orders",
    f"{late_orders:,}",
)

col3.metric(
    "Average Delivery Time",
    f"{avg_delivery_days:.2f} days",
)

col4.metric(
    "Average Late Delay",
    f"{avg_delay_days:.2f} days",
)

st.caption(
    f"Based on {eligible_orders:,} eligible delivered orders."
)

st.divider()


# --------------------------------------------------
# ON-TIME VS LATE ORDERS
# --------------------------------------------------

st.subheader("On-Time vs Late Deliveries")

status_df = pd.DataFrame(
    {
        "Delivery Status": ["On Time", "Late"],
        "Orders": [on_time_orders, late_orders],
    }
)

fig_status = px.pie(
    status_df,
    names="Delivery Status",
    values="Orders",
    hole=0.58,
    color="Delivery Status",
    color_discrete_map={
        "On Time": "#10B981",
        "Late": "#EF4444",
    },
)

fig_status.update_traces(
    textposition="inside",
    textinfo="percent+label",
)

fig_status.update_layout(
    template="plotly_dark",
    height=420,
    paper_bgcolor="#0B1220",
    plot_bgcolor="#111A2B",
    margin=dict(l=20, r=20, t=30, b=20),
    legend_title="Delivery Status",
)

st.plotly_chart(
    fig_status,
    use_container_width=True,
)


# --------------------------------------------------
# MONTHLY ON-TIME DELIVERY TREND
# --------------------------------------------------

st.subheader("Monthly On-Time Delivery Performance")

fig_monthly = go.Figure()

fig_monthly.add_trace(
    go.Scatter(
        x=monthly_df["month_label"],
        y=monthly_df["on_time_rate_pct"],
        mode="lines+markers",
        name="On-Time Rate",
        line=dict(color="#8B5CF6", width=3),
        marker=dict(size=8),
        hovertemplate=(
            "%{x}<br>"
            "On-time rate: %{y:.2f}%<extra></extra>"
        ),
    )
)

fig_monthly.add_hline(
    y=on_time_rate,
    line_dash="dash",
    line_color="#F59E0B",
    annotation_text=f"Overall rate: {on_time_rate:.2f}%",
    annotation_position="bottom right",
)

fig_monthly.update_layout(
    template="plotly_dark",
    height=480,
    paper_bgcolor="#0B1220",
    plot_bgcolor="#111A2B",
    xaxis_title="Order Purchase Month",
    yaxis_title="On-Time Delivery Rate (%)",
    yaxis=dict(range=[0, 105]),
    margin=dict(l=20, r=30, t=40, b=80),
    hovermode="x unified",
)

fig_monthly.update_xaxes(
    tickangle=-45,
    showgrid=False,
)

fig_monthly.update_yaxes(
    gridcolor="#29364A",
)

st.plotly_chart(
    fig_monthly,
    use_container_width=True,
)

st.caption(
    "The dashed line represents the overall on-time delivery rate. "
    "Monthly percentages are based on each month's eligible orders."
)

st.divider()


# --------------------------------------------------
# MONTHLY ORDER VOLUME
# --------------------------------------------------

st.subheader("Monthly Delivery Volume")

volume_df = monthly_df.melt(
    id_vars=["month_label"],
    value_vars=["on_time_orders", "late_orders"],
    var_name="Delivery Status",
    value_name="Orders",
)

volume_df["Delivery Status"] = volume_df[
    "Delivery Status"
].map(
    {
        "on_time_orders": "On Time",
        "late_orders": "Late",
    }
)

fig_volume = px.bar(
    volume_df,
    x="month_label",
    y="Orders",
    color="Delivery Status",
    barmode="stack",
    color_discrete_map={
        "On Time": "#10B981",
        "Late": "#EF4444",
    },
    labels={
        "month_label": "Order Purchase Month",
        "Orders": "Eligible Orders",
    },
)

fig_volume.update_layout(
    template="plotly_dark",
    height=450,
    paper_bgcolor="#0B1220",
    plot_bgcolor="#111A2B",
    margin=dict(l=20, r=20, t=30, b=80),
    xaxis_tickangle=-45,
    legend_title="Delivery Status",
)

fig_volume.update_xaxes(showgrid=False)
fig_volume.update_yaxes(gridcolor="#29364A")

st.plotly_chart(
    fig_volume,
    use_container_width=True,
)


# --------------------------------------------------
# MONTHLY DELIVERY DETAILS
# --------------------------------------------------

st.subheader("Monthly Delivery Details")

monthly_display = monthly_df[
    [
        "month_label",
        "eligible_orders",
        "on_time_orders",
        "late_orders",
        "on_time_rate_pct",
    ]
].copy()

monthly_display.columns = [
    "Month",
    "Eligible Orders",
    "On-Time Orders",
    "Late Orders",
    "On-Time Rate (%)",
]

st.dataframe(
    monthly_display,
    hide_index=True,
    use_container_width=True,
    column_config={
        "On-Time Rate (%)": st.column_config.NumberColumn(
            format="%.2f%%"
        ),
    },
)


# --------------------------------------------------
# BUSINESS OBSERVATIONS
# --------------------------------------------------

st.divider()

st.subheader("Business Observations")

st.markdown(
    f"""
    - **Overall reliability:** {on_time_rate:.2f}% of eligible
      delivered orders arrived on time.

    - **Late deliveries:** {late_orders:,} orders were delivered
      after their estimated delivery dates.

    - **Average delay:** Late orders were delayed by an average
      of {avg_delay_days:.2f} days.

    - **Weakest high-volume month:** {worst_month['month_label']}
      recorded an on-time delivery rate of
      {worst_month['on_time_rate_pct']:.2f}% across
      {int(worst_month['eligible_orders']):,} eligible orders.
    """
)

st.info(
    "These results describe delivery outcomes. They do not establish "
    "the causes of delays. Further analysis of seller location, customer "
    "location and logistics data would be needed to investigate causes."
)


# --------------------------------------------------
# METRIC DEFINITIONS
# --------------------------------------------------

with st.expander("Delivery metric definitions"):
    st.markdown(
        """
        **Eligible Orders:** Delivered orders with the required delivery
        timestamps and valid delivery chronology.

        **On-Time Orders:** Eligible orders delivered on or before their
        estimated delivery dates.

        **Late Orders:** Eligible orders delivered after their estimated
        delivery dates.

        **On-Time Delivery Rate:** On-time orders divided by eligible orders.

        **Average Delivery Time:** Average number of days between purchase
        and customer delivery.

        **Average Late Delay:** Average number of days between the estimated
        delivery date and actual customer delivery date, for late orders.

        **Monthly Performance:** Delivery performance grouped by the
        order purchase month.

        **Data Quality:** Orders with missing required timestamps or
        inconsistent delivery chronology are excluded from the eligible
        delivery population.
        """
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "THRYVANT | Delivery Analytics | PostgreSQL · Python · Streamlit · Plotly"
)
