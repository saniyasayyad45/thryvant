
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Add project root for Python imports.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.assistant import ask_thryvant


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="THRYVANT | Ask THRYVANT",
    page_icon="✨",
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

        div[data-testid="stTextArea"] textarea {
            background-color: #172235;
            color: #F8FAFC;
            border: 1px solid #344054;
            border-radius: 12px;
        }

        div[data-testid="stButton"] button {
            border-radius: 10px;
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

with st.sidebar:
    st.markdown("## THRYVANT")
    st.caption("Understand your data. Move business forward.")

    st.divider()

    st.markdown("### BUSINESS INTELLIGENCE")

    st.page_link("main.py", label="📊 Overview")
    st.page_link("pages/1_Revenue_Analytics.py", label="📈 Revenue Analytics")
    st.page_link("pages/2_Customer_Analytics.py", label="👥 Customer Analytics")
    st.page_link("pages/3_Category_Analytics.py", label="🛍️ Category Analytics")
    st.page_link("pages/4_Delivery_Analytics.py", label="🚚 Delivery Analytics")

    st.divider()

    st.markdown("### AI ASSISTANT")
    st.page_link("pages/5_Ask_THRYVANT.py", label="✨ Ask THRYVANT")

    st.divider()

    st.caption("PostgreSQL · Python · Streamlit · Plotly · Ollama")


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("✨ Ask THRYVANT")

st.markdown(
    """
    Ask questions about your e-commerce business in plain English.

    THRYVANT converts your question into SQL, validates it,
    queries PostgreSQL and presents the results.
    """
)

st.divider()


# --------------------------------------------------
# EXAMPLE QUESTIONS
# --------------------------------------------------

st.subheader("Try asking")

example_questions = [
    "Which are the top 5 product categories by revenue?",
    "What is our repeat customer rate?",
    "What is our overall on-time delivery rate?",
    "Which category sold the most items?",
    "Show monthly revenue trends.",
]

for question in example_questions:
    st.markdown(f"- {question}")


st.divider()


# --------------------------------------------------
# QUESTION INPUT
# --------------------------------------------------

st.subheader("Ask your business question")

user_question = st.text_area(
    "Enter your question",
    placeholder=(
        "Example: Which are the top 5 product categories by revenue?"
    ),
    height=100,
)

ask_button = st.button(
    "Ask THRYVANT ✨",
    type="primary",
    use_container_width=True,
)


# --------------------------------------------------
# PROCESS QUESTION
# --------------------------------------------------

if ask_button:

    if not user_question.strip():
        st.warning("Please enter a business question.")

    else:
        with st.spinner(
            "THRYVANT is analysing your question..."
        ):
            try:
                result = ask_thryvant(user_question)

                if not result["success"]:
                    st.error(result["message"])

                    if result.get("sql"):
                        with st.expander("Inspect generated SQL"):
                            st.code(
                                result["sql"],
                                language="sql",
                            )

                else:
                    result_df = result["data"]

                    st.success(
                        "Your question was answered successfully."
                    )

                    # Show generated SQL.
                    with st.expander("View generated SQL"):
                        st.code(
                            result["sql"],
                            language="sql",
                        )

                    # Show query results.
                    st.subheader("Query Results")

                    st.dataframe(
                        result_df,
                        use_container_width=True,
                        hide_index=True,
                    )

                    # Show row count.
                    st.caption(
                        f"{len(result_df):,} rows returned."
                    )

                    # Generate a simple chart for suitable results.
                    numeric_columns = result_df.select_dtypes(
                        include="number"
                    ).columns.tolist()

                    text_columns = result_df.select_dtypes(
                        exclude="number"
                    ).columns.tolist()

                    if numeric_columns and text_columns:
                        st.subheader("Visualisation")

                        chart_column = st.selectbox(
                            "Choose a metric",
                            options=numeric_columns,
                        )

                        label_column = text_columns[0]

                        chart_df = result_df.copy()

                        fig = px.bar(
                            chart_df,
                            x=label_column,
                            y=chart_column,
                            title=f"{chart_column} by {label_column}",
                            color=chart_column,
                            color_continuous_scale="Purples",
                        )

                        fig.update_layout(
                            template="plotly_dark",
                            paper_bgcolor="#0B1220",
                            plot_bgcolor="#111A2B",
                            height=450,
                            showlegend=False,
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True,
                        )

            except Exception as error:
                st.error(
                    "Something went wrong while processing your question."
                )
                st.exception(error)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "THRYVANT AI Assistant | Powered by Ollama, PostgreSQL and Python"
)
