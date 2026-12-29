
"""
Business logic validation for THRYVANT.

Checks whether generated SQL follows the intended
business metric and ranking direction.
"""

import re


def validate_business_logic(
    user_question: str,
    generated_sql: str
) -> tuple[bool, str]:
    """
    Check SQL against important business metric definitions.

    Returns:
        (True, message) when the SQL passes.
        (False, explanation) when a business logic issue is found.
    """

    question = user_question.lower()
    sql = generated_sql.lower()

    # --------------------------------------------------
    # RULE 1: Average revenue per delivered order (AOV)
    # --------------------------------------------------

    aov_keywords = [
        "average revenue per delivered order",
        "average revenue per order",
        "average order value",
        "aov",
    ]

    is_aov_question = any(
        keyword in question for keyword in aov_keywords
    )

    if is_aov_question:

        # AOV must use total revenue divided by total orders.
        has_revenue = "item_revenue" in sql
        has_orders = "delivered_orders" in sql

        has_division = "/" in sql

        if not (has_revenue and has_orders and has_division):
            return (
                False,
                "AOV must be calculated as total item revenue "
                "divided by total delivered orders."
            )

    # --------------------------------------------------
    # RULE 2: Worst delivery performance
    # --------------------------------------------------

    is_worst_delivery_question = (
        "worst" in question
        and "delivery" in question
    )

    if is_worst_delivery_question:

        if not re.search(
            r"order\s+by[\s\S]*?on_time_rate_pct\s+asc",
            sql
        ):
            return (
                False,
                "Worst delivery performance requires sorting "
                "on_time_rate_pct in ascending order."
            )

    return True, "Business logic validation passed."
