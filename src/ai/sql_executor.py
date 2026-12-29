
"""
Safe SQL execution layer for THRYVANT.

Only validated SELECT queries are executed.
Supports safely bound parameters for dynamic filtering.
Queries run inside read-only transactions with a timeout.
"""

import pandas as pd
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.database.connection import engine
from src.ai.sql_validator import validate_sql


def execute_sql(
    sql_query: str,
    params: dict | None = None
) -> pd.DataFrame:
    """
    Validate and execute a SQL query.

    Args:
        sql_query: SQL SELECT statement.
        params: Optional dictionary of bound parameters.

    Returns:
        Query results as a Pandas DataFrame.
    """

    # Validate SQL before execution.
    is_valid, validation_result = validate_sql(sql_query)

    if not is_valid:
        raise ValueError(
            f"SQL validation failed: {validation_result}"
        )

    safe_query = validation_result
    query_params = params or {}

    try:
        with engine.connect() as connection:

            with connection.begin():

                # Enforce read-only database access.
                connection.execute(
                    text("SET TRANSACTION READ ONLY")
                )

                # Stop queries running longer than 5 seconds.
                connection.execute(
                    text("SET LOCAL statement_timeout = '5s'")
                )

                # Execute SQL with safely bound parameters.
                result = connection.execute(
                    text(safe_query),
                    query_params
                )

                rows = result.fetchall()
                columns = result.keys()

                return pd.DataFrame(
                    rows,
                    columns=columns
                )

    except SQLAlchemyError as error:
        raise RuntimeError(
            f"Database query execution failed: {error}"
        ) from error


if __name__ == "__main__":

    # Test dynamic date filtering for 2018.
    test_query = """
        SELECT
            order_month,
            item_revenue
        FROM vw_monthly_revenue
        WHERE order_month >= :start_date
          AND order_month < :end_date
        ORDER BY order_month
    """

    test_params = {
        "start_date": "2018-01-01",
        "end_date": "2019-01-01",
    }

    print("Testing parameterized date filtering...")

    try:
        result_df = execute_sql(
            test_query,
            params=test_params
        )

        print("\nQuery results:")
        print(result_df.to_string(index=False))

    except (ValueError, RuntimeError) as error:
        print("Execution error:", error)
