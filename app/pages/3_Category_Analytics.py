
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Add the project root so Python can import our analytics functions.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.queries import get_category_revenue


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="THRYVANT | Category Analytics",
    page_icon="🛍️",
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
# LOAD CATEGORY DATA
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_category_data():
    """Load validated category-level metrics from PostgreSQL."""
    return get_category_revenue()


try:
    category_df = load_category_data()

    if category_df.empty:
        st.warning("No category data is available.")
        st.stop()

except Exception as error:
    st.error("Unable to load category analytics.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

category_df["category"] = (
    category_df["category"]
    .fillna("Unknown")
    .str.replace("_", " ")
    .str.title()
)

category_df["item_revenue"] = pd.to_numeric(
    category_df["item_revenue"], errors="coerce"
)

category_df["delivered_orders"] = pd.to_numeric(
    category_df["delivered_orders"], errors="coerce"
)

category_df["items_sold"] = pd.to_numeric(
    category_df["items_sold"], errors="coerce"
)

category_df = category_df.dropna(
    subset=["item_revenue", "delivered_orders", "items_sold"]
)

category_df = category_df.sort_values(
    "item_revenue", ascending=False
).reset_index(drop=True)

total_revenue = category_df["item_revenue"].sum()
total_items = int(category_df["items_sold"].sum())
total_categories = len(category_df)

top_category = category_df.iloc[0]
bottom_category = category_df.loc[
    category_df["item_revenue"].idxmin()
]

top_10_revenue = category_df.head(10)["item_revenue"].sum()
top_10_share = (
    top_10_revenue / total_revenue * 100
    if total_revenue else 0
)

category_df["revenue_share_pct"] = (
    category_df["item_revenue"] / total_revenue * 100
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("Category Analytics")

st.markdown(
    "Understand product category performance, revenue contribution "
    "and sales distribution."
)

st.caption(
    "Olist Brazilian E-Commerce Dataset | Brazil | 2016–2018"
)

st.divider()


# --------------------------------------------------
# CATEGORY PERFORMANCE KPIs
# --------------------------------------------------

st.subheader("Category Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Item Revenue",
    f"R$ {total_revenue / 1_000_000:.2f}M",
)

col2.metric(
    "Product Categories",
    f"{total_categories:,}",
)

col3.metric(
    "Items Sold",
    f"{total_items:,}",
)

col4.metric(
    "Top 10 Revenue Share",
    f"{top_10_share:.2f}%",
)

st.divider()


# --------------------------------------------------
# REVENUE BY CATEGORY
# --------------------------------------------------

st.subheader("Top 10 Categories by Revenue")

top_10 = category_df.head(10).sort_values(
    "item_revenue", ascending=True
)

fig_top = px.bar(
    top_10,
    x="item_revenue",
    y="category",
    orientation="h",
    text="item_revenue",
    labels={
        "item_revenue": "Delivered Item Revenue (R$)",
        "category": "Product Category",
    },
)

fig_top.update_traces(
    marker_color="#8B5CF6",
    texttemplate="R$ %{x:,.0f}",
    textposition="outside",
    cliponaxis=False,
)

fig_top.update_layout(
    template="plotly_dark",
    height=500,
    showlegend=False,
    margin=dict(l=10, r=80, t=20, b=40),
    xaxis=dict(showgrid=True, gridcolor="#29364A"),
    yaxis=dict(showgrid=False),
)

st.plotly_chart(fig_top, use_container_width=True)


# --------------------------------------------------
# REVENUE CONTRIBUTION
# --------------------------------------------------

st.subheader("Revenue Contribution by Category")

top_10_share_df = category_df.head(10).copy()

fig_share = px.pie(
    top_10_share_df,
    names="category",
    values="item_revenue",
    hole=0.55,
)

fig_share.update_traces(
    textposition="inside",
    textinfo="percent",
)

fig_share.update_layout(
    template="plotly_dark",
    height=500,
    legend_title="Product Category",
    margin=dict(l=10, r=10, t=30, b=10),
)

st.plotly_chart(fig_share, use_container_width=True)

st.caption(
    "This chart shows the revenue distribution within the top 10 categories, "
    "not their share of the entire business."
)


# --------------------------------------------------
# ITEMS SOLD BY CATEGORY
# --------------------------------------------------

st.subheader("Items Sold by Category")

top_items = category_df.nlargest(10, "items_sold").sort_values(
    "items_sold", ascending=True
)

fig_items = px.bar(
    top_items,
    x="items_sold",
    y="category",
    orientation="h",
    labels={
        "items_sold": "Items Sold",
        "category": "Product Category",
    },
)

fig_items.update_traces(marker_color="#3B82F6")

fig_items.update_layout(
    template="plotly_dark",
    height=450,
    showlegend=False,
    margin=dict(l=10, r=30, t=20, b=40),
)

st.plotly_chart(fig_items, use_container_width=True)


# --------------------------------------------------
# TOP AND BOTTOM PERFORMERS
# --------------------------------------------------

st.subheader("Category Performance Comparison")

left, right = st.columns(2)

with left:
    st.markdown("**Top 5 Categories by Revenue**")

    top_5 = category_df.head(5)[
        ["category", "item_revenue", "revenue_share_pct"]
    ].copy()

    top_5["item_revenue"] = top_5["item_revenue"].map(
        lambda value: f"R$ {value:,.2f}"
    )

    top_5["revenue_share_pct"] = top_5["revenue_share_pct"].map(
        lambda value: f"{value:.2f}%"
    )

    st.dataframe(
        top_5,
        hide_index=True,
        use_container_width=True,
    )

with right:
    st.markdown("**Bottom 5 Categories by Revenue**")

    bottom_5 = category_df.tail(5).sort_values(
        "item_revenue", ascending=True
    )[
        ["category", "item_revenue", "revenue_share_pct"]
    ].copy()

    bottom_5["item_revenue"] = bottom_5["item_revenue"].map(
        lambda value: f"R$ {value:,.2f}"
    )

    bottom_5["revenue_share_pct"] = bottom_5["revenue_share_pct"].map(
        lambda value: f"{value:.2f}%"
    )

    st.dataframe(
        bottom_5,
        hide_index=True,
        use_container_width=True,
    )


# --------------------------------------------------
# CATEGORY REVENUE DETAILS
# --------------------------------------------------

st.subheader("Category Revenue Details")

display_df = category_df[
    [
        "category",
        "delivered_orders",
        "items_sold",
        "item_revenue",
        "revenue_share_pct",
    ]
].copy()

display_df.columns = [
    "Product Category",
    "Delivered Orders",
    "Items Sold",
    "Item Revenue (R$)",
    "Revenue Share (%)",
]

st.dataframe(
    display_df,
    hide_index=True,
    use_container_width=True,
    column_config={
        "Item Revenue (R$)": st.column_config.NumberColumn(
            format="R$ %.2f"
        ),
        "Revenue Share (%)": st.column_config.NumberColumn(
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
    - **Leading category:** {top_category['category']} generated
      R$ {top_category['item_revenue']:,.2f} in delivered item revenue.

    - **Lowest-revenue category:** {bottom_category['category']}
      generated R$ {bottom_category['item_revenue']:,.2f}.

    - **Revenue concentration:** The top 10 categories contributed
      {top_10_share:.2f}% of total category-level item revenue.
    """
)

st.info(
    "These are descriptive findings, not profitability measurements. "
    "The dataset does not contain product costs, margins or marketing spend."
)


# --------------------------------------------------
# METRIC DEFINITIONS
# --------------------------------------------------

with st.expander("Category metric definitions"):
    st.markdown(
        """
        **Item Revenue:** Sum of product item prices for delivered orders.
        Freight is excluded.

        **Delivered Orders:** Number of distinct delivered orders containing
        at least one item from the category. An order may appear in multiple
        categories.

        **Items Sold:** Total quantity of delivered items in the category.

        **Revenue Share:** Category item revenue divided by total
        category-level item revenue.

        **Top 10 Revenue Share:** Combined item revenue of the ten
        highest-revenue categories divided by total item revenue.

        **Important:** Category order counts overlap because a single order
        can contain products from multiple categories.
        """
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "THRYVANT | Category Analytics | PostgreSQL · Python · Streamlit · Plotly"
)
