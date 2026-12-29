
"""
THRYVANT natural-language-to-SQL generator.

Uses verified SQL templates for common questions.
Ollama fallback can be disabled for public deployment.
"""

import os

import streamlit as st

from src.ai.prompts import build_sql_prompt
from src.ai.llm import generate_response
from src.ai.query_templates import get_template_query
from src.ai.question_normalizer import normalize_question


def template_only_mode() -> bool:
    """Check whether the application should use verified templates only."""

    setting = os.getenv("THRYVANT_TEMPLATE_ONLY")

    if setting is None:
        try:
            setting = st.secrets.get("THRYVANT_TEMPLATE_ONLY", "false")
        except Exception:
            setting = "false"

    return str(setting).lower() in ("true", "1", "yes")


def generate_sql(user_question: str) -> str:
    """Convert a business question into SQL."""

    if not user_question or not user_question.strip():
        raise ValueError("Please enter a business question.")

    # Step 1: Normalize the user's question.
    question = normalize_question(user_question)

    print("Original question:", user_question)
    print("Normalized question:", question)

    # Step 2: Check verified SQL templates.
    template_query = get_template_query(question)

    if template_query:
        print("Using verified SQL template.")
        return template_query

    # Step 3: Check whether Ollama fallback is enabled.
    if template_only_mode():
        print("Template-only mode enabled. Ollama fallback skipped.")
        return "CANNOT_ANSWER"

    # Step 4: Fall back to Ollama for local development.
    print("Using local Ollama model.")

    prompt = build_sql_prompt(question)
    response = generate_response(prompt)

    cleaned_response = (
        response
        .replace("```sql", "")
        .replace("```", "")
        .strip()
    )

    if cleaned_response.upper() == "CANNOT_ANSWER":
        return "CANNOT_ANSWER"

    return cleaned_response


if __name__ == "__main__":
    question = "Which are the top 5 product categories by revenue?"

    print("\nBusiness question:")
    print(question)

    print("\nGenerating SQL...")

    sql_query = generate_sql(question)

    print("\nGenerated SQL:")
    print(sql_query)
