
"""
SQL validation and safety checks for THRYVANT.

Only read-only SELECT queries against approved analytics views
are permitted.
"""

import re
import sqlglot
from sqlglot import exp

from src.ai.schema import APPROVED_SCHEMA


# Approved analytics views.
APPROVED_VIEWS = set(APPROVED_SCHEMA.keys())


# Approved columns for each analytics view.
APPROVED_COLUMNS = {
    view: set(details["columns"])
    for view, details in APPROVED_SCHEMA.items()
}


def validate_sql(sql_query: str) -> tuple[bool, str]:
    """
    Validate a generated SQL query.

    Checks:
    1. SQL is not empty.
    2. Only one SQL statement is allowed.
    3. Only SELECT queries are permitted.
    4. Only approved analytics views can be accessed.
    5. Only approved columns can be referenced.
    6. SELECT * and unsafe clauses are rejected.
    7. Calculated SELECT aliases are supported.
    8. COUNT(*) is permitted.
    9. Named parameters remain compatible with SQLAlchemy.

    Returns:
        tuple: (validation_status, validated_sql_or_error_message)
    """

    # 1. Check for empty SQL.
    if not sql_query or not sql_query.strip():
        return False, "SQL query is empty."

    # 2. Parse SQL using PostgreSQL dialect.
    try:
        statements = sqlglot.parse(
            sql_query,
            read="postgres",
        )

    except sqlglot.errors.ParseError as error:
        return False, f"SQL syntax error: {error}"

    # 3. Allow only one SQL statement.
    if len(statements) != 1 or statements[0] is None:
        return False, "Only one SQL statement is allowed."

    query = statements[0]

    # 4. Only SELECT queries are permitted.
    if not isinstance(query, exp.Select):
        return False, "Only SELECT queries are permitted."

    # 5. Prevent SELECT INTO.
    if query.args.get("into") is not None:
        return False, "SELECT INTO is not permitted."

    # 6. Prevent row-locking clauses.
    if query.args.get("locks"):
        return False, "Row-locking clauses are not permitted."

    # 7. Reject SELECT * while allowing COUNT(*).
    for star in query.find_all(exp.Star):

        parent = star.parent

        if isinstance(parent, exp.Count):
            continue

        return False, (
            "SELECT * is not permitted. Specify columns."
        )

    # 8. Identify referenced tables and views.
    tables = list(query.find_all(exp.Table))

    if not tables:
        return False, (
            "Query must reference an approved analytics view."
        )

    # 9. Map table aliases to approved views.
    alias_to_view = {}

    for table in tables:

        view_name = table.name.lower()

        # Reject schema-qualified references.
        if table.db or table.catalog:
            return False, (
                "Schema-qualified references are not permitted."
            )

        # Reject table functions.
        if not isinstance(table.this, exp.Identifier):
            return False, "Table functions are not permitted."

        # Check whether the view is approved.
        if view_name not in APPROVED_VIEWS:
            return False, (
                f"Unapproved view or table: {view_name}"
            )

        alias_to_view[table.alias_or_name.lower()] = view_name

    # 10. Identify calculated aliases in the SELECT clause.
    select_aliases = {
        projection.alias.lower()
        for projection in query.expressions
        if isinstance(projection, exp.Alias)
    }

    # 11. Validate every referenced column.
    for column in query.find_all(exp.Column):

        column_name = column.name.lower()

        # Reject wildcard columns.
        if column_name == "*":
            return False, (
                "Wildcard columns are not permitted."
            )

        # Allow calculated SELECT aliases when unqualified.
        if not column.table and column_name in select_aliases:
            continue

        # Validate columns with table aliases.
        if column.table:

            qualifier = column.table.lower()

            if qualifier not in alias_to_view:
                return False, (
                    f"Unknown table alias: {qualifier}"
                )

            view_name = alias_to_view[qualifier]

            if column_name not in APPROVED_COLUMNS[view_name]:
                return False, (
                    f"Column '{column_name}' is not approved "
                    f"for view '{view_name}'."
                )

        # Validate unqualified physical columns.
        else:

            available_in_all = all(
                column_name in APPROVED_COLUMNS[view_name]
                for view_name in alias_to_view.values()
            )

            if not available_in_all:
                return False, (
                    f"Unknown or ambiguous column: {column_name}"
                )

    # 12. Convert SQLGlot output into SQLAlchemy-compatible SQL.
    cleaned_sql = query.sql(dialect="postgres")

    cleaned_sql = re.sub(
        r"%\((\w+)\)s",
        r":\1",
        cleaned_sql,
    )

    return True, cleaned_sql


# Run validation tests when this file is executed directly.
if __name__ == "__main__":

    print("Testing THRYVANT SQL validator...\n")

    # Test 1: Standard SELECT query.
    test_query = """
        SELECT
            category,
            item_revenue
        FROM vw_category_revenue
        ORDER BY item_revenue DESC
        LIMIT 5
    """

    valid, result = validate_sql(test_query)

    print("Test 1: Standard SQL")
    print("Valid:", valid)
    print("Result:", result)

    # Test 2: Parameterized date query.
    date_query = """
        SELECT
            order_month,
            item_revenue
        FROM vw_monthly_revenue
        WHERE order_month >= :start_date
          AND order_month < :end_date
        ORDER BY order_month
    """

    valid, result = validate_sql(date_query)

    print("\nTest 2: Parameterized SQL")
    print("Valid:", valid)
    print("Result:", result)

    # Test 3: Reject an unapproved table.
    unsafe_query = """
        SELECT category
        FROM customers
    """

    valid, result = validate_sql(unsafe_query)

    print("\nTest 3: Unapproved table")
    print("Valid:", valid)
    print("Result:", result)

    # Test 4: COUNT(*) should be permitted.
    count_query = """
        SELECT COUNT(*) AS customer_count
        FROM vw_customer_revenue
    """

    valid, result = validate_sql(count_query)

    print("\nTest 4: COUNT(*)")
    print("Valid:", valid)
    print("Result:", result)
