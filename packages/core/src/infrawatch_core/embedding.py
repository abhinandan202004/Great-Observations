"""What is embedded for similar-incident search (ADR 0026), shared by the worker and the API.

The model is fixed in code: vectors are stored per model in a ``vector(384)`` column, so a new
model is a code change and a migration, and its vectors are made afresh by the worker.
"""

MODEL = "BAAI/bge-small-en-v1.5"
DIMENSIONS = 384


def incident_text(service: str, title: str, impact: str, description: str) -> str:
    return f"{title}\nService: {service}\nImpact: {impact}\n{description}"


def runbook_text(
    category: str, root_cause: str, contributing_factors: str, remediation: str
) -> str:
    # The timeline and workaround describe one occasion; the cause and its fix are what recur.
    return (
        f"Root cause ({category.replace('_', ' ')}): {root_cause}\n"
        f"Contributing factors: {contributing_factors}\nRemediation: {remediation}"
    )


def vector_literal(vector: list[float]) -> str:
    """pgvector's text form, so vectors pass through SQL without a client-side type."""
    if len(vector) != DIMENSIONS:
        raise ValueError(f"expected {DIMENSIONS} dimensions, got {len(vector)}")
    return "[" + ",".join(f"{x:.6f}" for x in vector) + "]"
