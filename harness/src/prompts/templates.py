"""User message templates for formatting BIRD-CRITIC-1 instances."""

from __future__ import annotations

from typing import Any


def build_user_prompt(instance: dict[str, Any]) -> str:
    """Format a benchmark instance into the initial user message.

    Customize this to include schema snippets, hints, issue descriptions,
    or few-shot examples depending on your experiment.
    """
    db_id = instance.get("db_id", "unknown")
    query = instance.get("query") or instance.get("question") or ""
    schema = instance.get("preprocess_schema") or instance.get("schema") or ""

    parts = [f"Database: `{db_id}`", f"Task:\n{query}"]
    if schema:
        parts.append(f"Schema:\n```sql\n{schema}\n```")

    return "\n\n".join(parts)
