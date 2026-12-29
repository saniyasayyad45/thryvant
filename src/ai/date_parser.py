
"""
THRYVANT date parser.

Extracts explicit year and month references from
natural-language business questions.

Initial supported formats:
- 2017
- in 2018
- January 2018
- March 2017
"""

import re
from datetime import date


MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}


def extract_date_range(user_question: str) -> dict | None:
    """
    Extract a calendar year or month from a question.

    Returns:
        {
            "start_date": date,
            "end_date": date
        }

    Returns None if no supported date reference is found.
    """

    if not user_question or not user_question.strip():
        return None

    question = user_question.lower()

    # Check for a month and year, e.g. January 2018.
    for month_name, month_number in MONTHS.items():

        pattern = rf"\b{month_name}\s+(20\d{{2}})\b"
        match = re.search(pattern, question)

        if match:
            year = int(match.group(1))

            start_date = date(year, month_number, 1)

            if month_number == 12:
                end_date = date(year + 1, 1, 1)
            else:
                end_date = date(year, month_number + 1, 1)

            return {
                "start_date": start_date,
                "end_date": end_date,
            }

    # Check for a full calendar year, e.g. 2018.
    year_match = re.search(r"\b(20\d{2})\b", question)

    if year_match:
        year = int(year_match.group(1))

        return {
            "start_date": date(year, 1, 1),
            "end_date": date(year + 1, 1, 1),
        }

    return None


if __name__ == "__main__":

    test_questions = [
        "What was our revenue in 2017?",
        "Show revenue during 2018.",
        "What was revenue in January 2018?",
        "Compare delivery performance in March 2017.",
        "What was our total revenue?",
    ]

    for question in test_questions:

        print("\nQUESTION:", question)

        date_range = extract_date_range(question)

        if date_range:
            print("START DATE:", date_range["start_date"])
            print("END DATE:", date_range["end_date"])
        else:
            print("DATE FILTER: None")
