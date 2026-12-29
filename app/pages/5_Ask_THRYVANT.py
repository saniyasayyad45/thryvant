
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
        with st.spinner("THRYVANT is analysing your question..."):

            result = ask_thryvant(user_question)

        # Display successful query results.
        if result.get("success"):

            st.success(
                result.get(
                    "message",
                    "Query executed successfully."
                )
            )

            data = result.get("data")

            if isinstance(data, pd.DataFrame):

                if not data.empty:
                    st.subheader("Analysis Results")

                    st.dataframe(
                        data,
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info("The query returned no results.")

            # Allow users to inspect the generated SQL.
            if result.get("sql"):
                with st.expander("Inspect generated SQL"):
                    st.code(
                        result["sql"],
                        language="sql",
                    )

        # Handle unsupported questions and failures.
        else:

            message = result.get("message", "")

            if (
                message == (
                    "I cannot answer this question using the "
                    "currently approved analytics views."
                )
                or message == "CANNOT_ANSWER"
            ):
                st.info(
                    """
                    **THRYVANT could not generate a reliable response.**

                    The requested analysis may fall outside the
                    available dataset, approved business metrics,
                    or supported analytical capabilities.

                    Please refine your question or explore the
                    metrics available in the analytics dashboards.
                    """
                )

            else:
                st.error(message)

            if result.get("sql"):
                with st.expander("Inspect generated SQL"):
                    st.code(
                        result["sql"],
                        language="sql",
                    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "THRYVANT AI Assistant | Powered by Ollama, PostgreSQL and Python"
)
