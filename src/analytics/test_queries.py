
"""
THRYVANT - Analytics Query Tests

Checks whether Python can retrieve data
from all five PostgreSQL analytics views.
"""

from src.analytics.queries import (
    get_monthly_revenue,
    get_customer_metrics,
    get_category_revenue,
    get_delivery_performance,
    get_monthly_delivery_performance,
)


def main():

    print("\n========== MONTHLY REVENUE ==========")
    print(get_monthly_revenue().head())

    print("\n========== CUSTOMER METRICS ==========")
    print(get_customer_metrics())

    print("\n========== CATEGORY REVENUE ==========")
    print(get_category_revenue().head(10))

    print("\n========== DELIVERY PERFORMANCE ==========")
    print(get_delivery_performance())

    print("\n========== MONTHLY DELIVERY ==========")
    print(get_monthly_delivery_performance().head())


if __name__ == "__main__":
    main()
