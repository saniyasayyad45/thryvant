
"""
THRYVANT database schema context.

Provides the local LLM with approved views, column meanings,
data grain and business definitions for grounded SQL generation.
"""

APPROVED_SCHEMA = {
    "vw_monthly_revenue": {
        "grain": "One row per purchase month.",
        "description": (
            "Monthly performance of delivered orders. "
            "Item revenue excludes freight."
        ),
        "columns": {
            "order_month": "Purchase month of the orders.",
            "delivered_orders": "Number of delivered orders.",
            "item_revenue": "Sum of delivered product item prices in BRL.",
        },
    },

    "vw_customer_metrics": {
        "grain": "One aggregated row for the complete dataset period.",
        "description": (
            "Overall customer metrics based on customer_unique_id "
            "and delivered orders."
        ),
        "columns": {
            "unique_customers": "Distinct customers with delivered orders.",
            "repeat_customers": "Customers with more than one delivered order.",
            "one_time_customers": "Customers with exactly one delivered order.",
            "repeat_customer_rate_pct": (
                "Repeat customers divided by all unique customers, "
                "expressed as a percentage."
            ),
        },
    },
    "vw_customer_revenue": {
        "grain": "One row per unique customer.",
        "description": (
            "Customer-level delivered order counts and item revenue. "
            "Use this view for customer segmentation and customer-level analysis."
        ),
        "columns": {
            "customer_unique_id": "Unique customer identifier.",
            "delivered_orders": "Number of delivered orders per customer.",
            "item_revenue": "Total delivered item revenue per customer in BRL.",
        },
    },
    "vw_category_revenue": {
        "grain": "One row per product category.",
        "description": (
            "Delivered product category performance. "
            "An order can contain multiple product categories."
        ),
        "columns": {
            "category": "Product category name.",
            "delivered_orders": (
                "Distinct delivered orders containing the category. "
                "Counts can overlap across categories."
            ),
            "items_sold": "Total quantity of delivered items.",
            "item_revenue": "Delivered item revenue in BRL, excluding freight.",
        },
    },

    "vw_delivery_performance": {
        "grain": "One aggregated row for all eligible delivered orders.",
        "description": (
            "Overall delivery performance using orders with valid "
            "required timestamps and delivery chronology."
        ),
        "columns": {
            "eligible_orders": "Number of eligible delivered orders.",
            "on_time_orders": "Eligible orders delivered on or before estimate.",
            "late_orders": "Eligible orders delivered after estimate.",
            "on_time_delivery_rate_pct": (
                "On-time orders divided by eligible orders, as a percentage."
            ),
            "avg_purchase_to_delivery_days": (
                "Average days from purchase to customer delivery."
            ),
            "avg_delay_days": (
                "Average delay in days among late delivered orders."
            ),
        },
    },

    "vw_monthly_delivery_performance": {
        "grain": "One row per purchase month.",
        "description": (
            "Monthly delivery performance for eligible delivered orders."
        ),
        "columns": {
            "order_month": "Purchase month of the orders.",
            "eligible_orders": "Number of eligible delivered orders.",
            "on_time_orders": "Number of eligible orders delivered on time.",
            "on_time_rate_pct": (
                "On-time orders divided by eligible orders, as a percentage."
            ),
        },
    },
}



BUSINESS_RULES = [
    "Use only the approved analytics views and documented columns.",
    "Generate read-only PostgreSQL SELECT queries only.",
    "Never access raw database tables.",
    "Delivered item revenue excludes freight charges.",
    "All revenue values are denominated in Brazilian Real (BRL).",
    "The dataset contains historical Brazilian e-commerce data from 2016 to 2018.",
    "Repeat customers are identified using customer_unique_id.",
    "Repeat customer rate uses the complete observed dataset period.",
    "Category order counts can overlap across categories.",
    "Eligible delivery orders exclude missing required timestamps "
    "and inconsistent delivery chronology.",
    "Average late delay applies only to late delivered orders.",
    "Monthly revenue and delivery views are grouped by purchase month.",
    "Customer metrics and overall delivery metrics each contain one row.",
    "Use SUM(item_revenue) / SUM(delivered_orders) for overall AOV.",
    "Never use AVG(item_revenue) to calculate AOV.",
    "For monthly trends, return order_month and the requested metric.",
    "For highest or lowest monthly performance, order by the requested "
    "metric and return the relevant month.",
    "Apply explicit year and month filters using parameterized date conditions.",
    "Do not aggregate an already aggregated metric incorrectly.",
    "Do not invent columns, views, metrics, relationships or business definitions.",
    "Do not join aggregated views unless their grains make the operation valid.",
    "Do not claim profitability because cost data is unavailable.",
    "Do not claim marketing ROI because advertising spend data is unavailable.",
    "If the requested information cannot be derived reliably, "
    "return CANNOT_ANSWER.",
]




def get_schema_context():
    """Return the approved schema and business rules as readable text."""

    schema_text = []

    for view_name, details in APPROVED_SCHEMA.items():
        column_text = "\n".join(
            f"  - {column}: {description}"
            for column, description in details["columns"].items()
        )

        schema_text.append(
            f"""
View: {view_name}
Grain: {details["grain"]}
Description: {details["description"]}
Columns:
{column_text}
"""
        )

    rules_text = "\n".join(
        f"- {rule}" for rule in BUSINESS_RULES
    )

    return (
        "APPROVED DATABASE SCHEMA\n"
        + "\n".join(schema_text)
        + "\nBUSINESS RULES\n"
        + rules_text
    )


if __name__ == "__main__":
    print(get_schema_context())
