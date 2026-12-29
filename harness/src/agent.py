"""Skeleton agent loop combining prompts, LLM client, and tool execution."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from src.config import HarnessConfig
from src.llm import LLMClient
from src.prompts import build_system_prompt, build_user_prompt
from src.tools import ToolRegistry, register_sql_tools

SQL_BLOCK_RE = re.compile(r"```sql\s*(.*?)```", re.IGNORECASE | re.DOTALL)


def extract_sql_blocks(text: str) -> list[str]:
    """Extract ```sql ... ``` fenced blocks from the model's final response."""
    blocks = [match.strip() for match in SQL_BLOCK_RE.findall(text) if match.strip()]
    return blocks if blocks else ([text.strip()] if text.strip() else [])


@dataclass
class AgentResult:
    instance_id: str
    pred_sqls: list[str]
    messages: list[dict[str, Any]] = field(default_factory=list)


class SQLAgent:
    """Minimal multi-turn tool-using SQL agent skeleton."""

    def __init__(
        self,
        config: HarnessConfig,
        llm: LLMClient,
        dialect: str = "postgresql",
        use_tools: bool = True,
    ) -> None:
        self.config = config
        self.llm = llm
        self.dialect = dialect
        self.use_tools = use_tools

    def _build_registry(self, instance: dict[str, Any]) -> ToolRegistry:
        registry = ToolRegistry()
        if self.use_tools and self.dialect == "postgresql":
            db_id = instance.get("db_id", "")
            if db_id:
                template_db = db_id if db_id.endswith("_template") else f"{db_id}_template"
                register_sql_tools(registry, self.config, db_name=template_db)
        return registry

    def solve(self, instance: dict[str, Any]) -> AgentResult:
        instance_id = str(instance.get("instance_id", "unknown"))
        registry = self._build_registry(instance)
        tool_schemas = registry.schemas() if self.use_tools else None

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": build_system_prompt(self.dialect)},
            {"role": "user", "content": build_user_prompt(instance)},
        ]

        final_content = ""
        for _ in range(self.config.max_steps):
            msg = self.llm.chat(messages=messages, tools=tool_schemas)
            assistant_entry: dict[str, Any] = {
                "role": "assistant",
                "content": msg.content or "",
            }
            if msg.tool_calls:
                assistant_entry["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ]
            messages.append(assistant_entry)

            if not msg.tool_calls:
                final_content = msg.content or ""
                break

            for tc in msg.tool_calls:
                output = registry.execute(tc.function.name, tc.function.arguments)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": output,
                    }
                )
        else:
            # Reached max_steps without a final text response.
            final_content = messages[-1].get("content", "")

        return AgentResult(
            instance_id=instance_id,
            pred_sqls=extract_sql_blocks(final_content),
            messages=messages,
        )
