"""System prompts and dialect-specific hints."""

from __future__ import annotations

BASE_SYSTEM_PROMPT = """\
You are an expert SQL engineer solving database tasks on BIRD-CRITIC 1.0.

Instructions:
- Inspect the database schema and sample data using the available tools before finalizing your SQL.
- Verify that your SQL is syntactically valid and directly answers the user's request.
- When you are ready to answer, output your final SQL statement(s) inside a ```sql ... ``` code block.
"""

DIALECT_HINTS: dict[str, str] = {
    "postgresql": (
        "Target dialect: PostgreSQL 14.\n"
        "- Quote identifiers only when needed (mixed case or reserved words).\n"
        "- Prefer standard PostgreSQL functions and explicit casts."
    ),
}


def build_system_prompt(dialect: str = "postgresql") -> str:
    hint = DIALECT_HINTS.get(dialect.lower(), f"Target dialect: {dialect}.")
    return f"{BASE_SYSTEM_PROMPT}\n{hint}\n"
