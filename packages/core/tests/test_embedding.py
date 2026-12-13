import pytest

from infrawatch_core.embedding import DIMENSIONS, incident_text, runbook_text, vector_literal


def test_texts_carry_what_recurs() -> None:
    text = incident_text("checkout", "Errors high", "Orders fail", "Timeouts to payments")
    assert text.splitlines()[0] == "Errors high"
    assert "checkout" in text
    assert "Timeouts to payments" in text
    cause = runbook_text("dependency_or_third_party", "Provider down", "No retry", "Add retry")
    assert cause.startswith("Root cause (dependency or third party): Provider down")
    assert "Add retry" in cause


def test_a_vector_becomes_pgvector_text_of_the_right_size() -> None:
    literal = vector_literal([0.5] * DIMENSIONS)
    assert literal.startswith("[0.500000,")
    assert literal.count(",") == DIMENSIONS - 1
    with pytest.raises(ValueError, match="384"):
        vector_literal([0.0] * 3)
