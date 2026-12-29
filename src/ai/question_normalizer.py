
"""
THRYVANT question normalizer.

Maps common business language to consistent terminology
before SQL template matching or LLM generation.

This does not generate SQL or change the requested filters.
"""

import re


BUSINESS_TERMS = {
    # Revenue
    r"\bhow much did we make\b": "total delivered item revenue",
    r"\bhow much money did we make\b": "total delivered item revenue",
    r"\btotal sales\b": "total delivered item revenue",

    # Average order value
    r"\baverage order value\b": "average revenue per delivered order",
    r"\baov\b": "average revenue per delivered order",

    # Product categories
    r"\bproducts? moved the most\b": "categories sold the most items",
    r"\bbest selling categories\b": "categories sold the most items",

    # Delivery
    r"\bwhere did delivery perform worst\b": "worst monthly delivery performance",
    r"\bworst delivery month\b": "worst monthly delivery performance",

    # Customers
    r"\bcustomers came back\b": "repeat customers",
    r"\breturning customers\b": "repeat customers",
}


def normalize_question(user_question: str) -> str:
    """
    Normalize recognized business phrases while preserving
    the remaining question context.
    """

    if not user_question or not user_question.strip():
        raise ValueError("Please enter a business question.")

    normalized = user_question.strip()

    for pattern, replacement in BUSINESS_TERMS.items():
        normalized = re.sub(
            pattern,
            replacement,
            normalized,
            flags=re.IGNORECASE
        )

    return normalized


if __name__ == "__main__":

    test_questions = [
        "How much did we make?",
        "What was our AOV?",
        "Which products moved the most?",
        "Where did delivery perform worst?",
        "How many customers came back?",
    ]

    for question in test_questions:
        print("\nOriginal:", question)
        print("Normalized:", normalize_question(question))
