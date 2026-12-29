
import pytest

from src.ai import sql_generator


def test_empty_question_is_rejected():
    """THRYVANT should reject empty questions."""

    with pytest.raises(ValueError):
        sql_generator.generate_sql("")


def test_verified_template_is_used(monkeypatch):
    """A supported question should use a verified SQL template."""

    monkeypatch.setenv("THRYVANT_TEMPLATE_ONLY", "true")

    query = sql_generator.generate_sql(
        "Which are the top 5 product categories by revenue?"
    )

    assert "vw_category_revenue" in query
    assert "ORDER BY item_revenue DESC" in query
    assert "LIMIT 5" in query


def test_unsupported_question_in_template_only_mode(monkeypatch):
    """Unsupported questions should not trigger Ollama."""

    monkeypatch.setenv("THRYVANT_TEMPLATE_ONLY", "true")

    def unexpected_ollama_call(prompt):
        raise AssertionError("Ollama should not be called!")

    monkeypatch.setattr(
        sql_generator,
        "generate_response",
        unexpected_ollama_call,
    )

    result = sql_generator.generate_sql(
        "What is the customer lifetime value?"
    )

    assert result == "CANNOT_ANSWER"
