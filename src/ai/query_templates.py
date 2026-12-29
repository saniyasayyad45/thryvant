
"""
Verified SQL templates for common THRYVANT business questions.

These templates handle frequently asked business questions
using predefined, tested PostgreSQL queries.

Date-specific questions use parameterized filtering, which
is applied by the assistant using the date parser.
"""

import re


QUERY_TEMPLATES = [
    # Customer comparison: repeat vs one-time customers
    {
        "patterns": [
            r"compare.*average.*orders.*repeat.*one.time customers",
            r"average.*delivered orders.*repeat customers.*one.time customers",
            r"repeat customers.*versus.*one.time customers",
            r"repeat customers.*vs\.?.*one.time customers",
        ],
        "sql": """
            SELECT
                CASE
                    WHEN delivered_orders > 1
                        THEN 'Repeat Customers'
                    WHEN delivered_orders = 1
                        THEN 'One-Time Customers'
                END AS customer_segment,
                COUNT(*) AS customer_count,
                ROUND(
                    AVG(delivered_orders),
                    2
                ) AS avg_delivered_orders
            FROM vw_customer_revenue
            WHERE delivered_orders >= 1
            GROUP BY customer_segment
            ORDER BY avg_delivered_orders DESC
        """,
    },
    # 1. Top product categories by revenue
    {
        "patterns": [
            r"top\s+\d+.*categor(y|ies).*revenue",
            r"highest.*revenue.*categor(y|ies)",
            r"best.*performing.*categor(y|ies)",
        ],
        "sql": """
            SELECT
                category,
                item_revenue
            FROM vw_category_revenue
            ORDER BY item_revenue DESC
            LIMIT {limit}
        """,
    },
    # 2. Revenue contribution by product category
    {
        "patterns": [
            r"percentage.*revenue.*categor(y|ies)",
            r"categor(y|ies).*percentage.*revenue",
            r"revenue contribution.*categor(y|ies)",
            r"share.*total.*revenue.*categor(y|ies)",
            r"what percentage.*categor(y|ies).*revenue",
        ],
        "sql": """
            SELECT
                category,
                SUM(item_revenue) AS category_revenue,
                ROUND(
                    100.0 * SUM(item_revenue) /
                    NULLIF(SUM(SUM(item_revenue)) OVER (), 0),
                    2
                ) AS revenue_contribution_pct
            FROM vw_category_revenue
            GROUP BY category
            ORDER BY category_revenue DESC
        """,
    },

    # 2. Top product categories by items sold
    {
        "patterns": [
            r"categor(y|ies).*sold.*most.*items",
            r"top.*categor(y|ies).*items sold",
            r"best.selling.*categor(y|ies)",
            r"most.*items.*categor(y|ies)",
        ],
        "sql": """
            SELECT
                category,
                items_sold
            FROM vw_category_revenue
            ORDER BY items_sold DESC
            LIMIT {limit}
        """,
    },

    # 3. Average revenue per delivered order (AOV)
    {
        "patterns": [
            r"average revenue per (delivered )?order",
            r"average order value",
            r"\baov\b",
        ],
        "sql": """
            SELECT
                ROUND(
                    SUM(item_revenue) /
                    NULLIF(SUM(delivered_orders), 0),
                    2
                ) AS average_revenue_per_order
            FROM vw_monthly_revenue
        """,
    },

    # 4. Worst monthly delivery performance
    {
        "patterns": [
            r"worst.*delivery performance",
            r"lowest.*delivery performance",
            r"worst.*delivery.*month",
            r"month.*worst.*delivery",
        ],
        "sql": """
            SELECT
                order_month,
                eligible_orders,
                on_time_orders,
                on_time_rate_pct
            FROM vw_monthly_delivery_performance
            WHERE eligible_orders >= 1000
            ORDER BY on_time_rate_pct ASC
            LIMIT 1
        """,
    },

    # 5. Monthly revenue breakdown for a specified year
    {
        "patterns": [
            r"revenue.*(by|for|each|every)\s+month",
            r"(monthly|month-wise)\s+revenue",
            r"revenue.*month.*20\d{2}",
            r"how much revenue.*each month",
        ],
        "sql": """
            SELECT
                order_month,
                item_revenue
            FROM vw_monthly_revenue
            ORDER BY order_month ASC
        """,
    },

    # 6. Highest revenue month for a specified year
    {
        "patterns": [
            r"(which|what).*month.*(highest|most).*(revenue)",
            r"(highest|maximum|most).*revenue.*month",
            r"month.*generated.*most.*revenue",
        ],
        "sql": """
            SELECT
                order_month,
                item_revenue
            FROM vw_monthly_revenue
            ORDER BY item_revenue DESC
            LIMIT 1
        """,
    },

    # 5. Revenue for a specified month or year.
    # The assistant applies the extracted date range.
    {
        "patterns": [
            r"\b(revenue|sales)\b.*\b(in|during|for)\b.*\b20\d{2}\b",
            r"\bwhat was\b.*\b(revenue|sales)\b.*\b20\d{2}\b",
            r"\bhow much\b.*\b(revenue|sales)\b.*\b20\d{2}\b",
        ],
        "sql": """
            SELECT
                ROUND(SUM(item_revenue), 2) AS total_revenue
            FROM vw_monthly_revenue
        """,
    },

    # 6. Total delivered item revenue
    {
        "patterns": [
            r"total delivered item revenue",
            r"total revenue",
            r"total sales",
        ],
        "sql": """
            SELECT
                SUM(item_revenue) AS total_item_revenue
            FROM vw_monthly_revenue
        """,
    },

    # 7. Repeat customer count
    {
        "patterns": [
            r"how many repeat customers",
            r"number of repeat customers",
            r"count of repeat customers",
        ],
        "sql": """
            SELECT
                repeat_customers
            FROM vw_customer_metrics
        """,
    },

    # 8. Repeat customer rate
    {
        "patterns": [
            r"repeat customer rate",
            r"customer repeat rate",
        ],
        "sql": """
            SELECT
                unique_customers,
                repeat_customers,
                one_time_customers,
                repeat_customer_rate_pct
            FROM vw_customer_metrics
        """,
    },

    # 9. Overall delivery performance
    {
        "patterns": [
            r"on.time delivery rate",
            r"delivery performance overall",
        ],
        "sql": """
            SELECT
                eligible_orders,
                on_time_orders,
                late_orders,
                on_time_delivery_rate_pct,
                avg_purchase_to_delivery_days,
                avg_delay_days
            FROM vw_delivery_performance
        """,
    },
]


def get_template_query(user_question: str):
    """
    Return a verified SQL template when the question matches.

    Supports dynamic TOP N limits and date-specific revenue
    questions. Date parameters are applied by the assistant.

    Returns None when no template matches.
    """

    if not user_question or not user_question.strip():
        return None

    question = user_question.lower().strip()

    for template in QUERY_TEMPLATES:

        for pattern in template["patterns"]:

            if re.search(pattern, question):

                # Extract TOP N when present.
                match = re.search(
                    r"\btop\s+(\d+)\b",
                    question
                )

                limit = int(match.group(1)) if match else 10

                # Keep requested limits within safe bounds.
                limit = min(max(limit, 1), 100)

                return template["sql"].format(
                    limit=limit
                ).strip()

    return None


if __name__ == "__main__":

    test_questions = [
        "Which are the top 5 product categories by revenue?",
        "Which product categories sold the most items?",
        "What was our average revenue per delivered order?",
        "Which month had the worst delivery performance?",
        "How much did we make?",
        "How many repeat customers?",
        "What is the repeat customer rate?",
        "What is the overall on-time delivery rate?",
        "What was our revenue in January 2018?",
        "What was our revenue in June 2018?",
        "What was our total revenue in 2017?",
        "Show revenue during 2018.",
    ]

    for question in test_questions:

        print("\nQUESTION:", question)

        query = get_template_query(question)

        if query:
            print("VERIFIED TEMPLATE MATCHED")
            print(query)
        else:
            print("NO TEMPLATE MATCHED")
