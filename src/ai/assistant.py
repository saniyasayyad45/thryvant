
"""
THRYVANT assistant orchestration.

Workflow:
1. Accept a business question.
2. Extract an optional date range.
3. Generate SQL using verified templates or Ollama.
4. Apply supported date filters.
5. Validate business logic.
6. Validate SQL syntax and safety.
7. Execute the query with safely bound parameters.
8. Return SQL and actual database results.
"""

import sqlglot
from sqlglot import exp

from src.ai.sql_generator import generate_sql
from src.ai.business_validator import validate_business_logic
from src.ai.sql_validator import validate_sql
from src.ai.sql_executor import execute_sql
from src.ai.date_parser import extract_date_range


# Views that support filtering by purchase month.
DATE_FILTERABLE_VIEWS = {
    "vw_monthly_revenue",
    "vw_monthly_delivery_performance",
}


def apply_date_filter(
    sql_query: str,
    date_range: dict | None,
) -> tuple[str, dict]:
    """
    Add a parameterized date filter to a supported analytics query.

    Returns:
        Updated SQL and parameter dictionary.
    """

    if date_range is None:
        return sql_query, {}

    try:
        query = sqlglot.parse_one(
            sql_query,
            read="postgres",
        )
    except sqlglot.errors.ParseError as error:
        raise ValueError(
            f"Could not prepare date-filtered SQL: {error}"
        ) from error

    # Identify the analytics views referenced by the query.
    referenced_views = {
        table.name.lower()
        for table in query.find_all(exp.Table)
    }

    # Only monthly revenue and monthly delivery views
    # currently support date filtering.
    if not referenced_views.intersection(DATE_FILTERABLE_VIEWS):
        raise ValueError(
            "Date filtering is not currently supported for "
            "this type of analytics question. Try a revenue "
            "or monthly delivery question."
        )

    # Ensure every referenced view supports the date filter.
    if not referenced_views.issubset(DATE_FILTERABLE_VIEWS):
        raise ValueError(
            "Date filtering across these analytics views "
            "is not currently supported."
        )

    # Build a parameterized date condition.
    date_condition = exp.and_(
        exp.GTE(
            this=exp.column("order_month"),
            expression=exp.Placeholder(this="start_date"),
        ),
        exp.LT(
            this=exp.column("order_month"),
            expression=exp.Placeholder(this="end_date"),
        ),
    )

    # Append the date condition without removing existing filters.
    query = query.where(
        date_condition,
        append=True,
    )

    updated_sql = query.sql(dialect="postgres")

    params = {
        "start_date": date_range["start_date"],
        "end_date": date_range["end_date"],
    }

    return updated_sql, params


def ask_thryvant(user_question: str) -> dict:
    """Process a business question through THRYVANT."""

    if not user_question or not user_question.strip():
        raise ValueError("Please enter a business question.")

    # STEP 1: Extract an optional date range.
    date_range = extract_date_range(user_question)

    # STEP 2: Generate SQL.
    generated_sql = generate_sql(user_question)

    if generated_sql == "CANNOT_ANSWER":
        return {
            "success": False,
            "question": user_question,
            "sql": None,
            "data": None,
            "message": (
                "I cannot answer this question using the "
                "currently approved analytics views."
            ),
        }

    # STEP 3: Apply date filtering when a date is specified.
    try:
        generated_sql, query_params = apply_date_filter(
            generated_sql,
            date_range,
        )

    except ValueError as error:
        return {
            "success": False,
            "question": user_question,
            "sql": generated_sql,
            "data": None,
            "message": str(error),
        }

    # STEP 4: Validate business logic.
    business_valid, business_message = validate_business_logic(
        user_question,
        generated_sql,
    )

    if not business_valid:
        return {
            "success": False,
            "question": user_question,
            "sql": generated_sql,
            "data": None,
            "message": (
                "Business logic validation failed: "
                f"{business_message}"
            ),
        }

    # STEP 5: Validate SQL syntax and safety.
    is_valid, validation_result = validate_sql(generated_sql)

    if not is_valid:
        return {
            "success": False,
            "question": user_question,
            "sql": generated_sql,
            "data": None,
            "message": (
                "The generated SQL did not pass validation: "
                f"{validation_result}"
            ),
        }

    # STEP 6: Execute validated SQL with bound parameters.
    try:
        result_df = execute_sql(
            validation_result,
            params=query_params,
        )

    except (ValueError, RuntimeError) as error:
        return {
            "success": False,
            "question": user_question,
            "sql": validation_result,
            "data": None,
            "message": str(error),
        }

    # STEP 7: Return actual database results.
    return {
        "success": True,
        "question": user_question,
        "sql": validation_result,
        "data": result_df,
        "message": "Query executed successfully.",
        "date_range": date_range,
    }


if __name__ == "__main__":

    questions = [
        "What is the average revenue per delivered order?",
        "Which month had the worst delivery performance?",
        "Which product categories sold the most items?",
        "What was our revenue in January 2018?",
        "What was our total revenue in 2017?",
        "What was our revenue in June 2018?",
    ]

    for question in questions:

        print("\n" + "=" * 70)
        print("QUESTION:", question)

        result = ask_thryvant(question)

        print("STATUS:", result["success"])
        print("MESSAGE:", result["message"])

        if result.get("date_range"):
            print("DATE RANGE:", result["date_range"])

        if result["sql"]:
            print("\nSQL:")
            print(result["sql"])

        if result["success"]:
            print("\nRESULT:")
            print(result["data"].to_string(index=False))
