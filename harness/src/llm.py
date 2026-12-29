"""Thin OpenAI-compatible client wrapper for llama.cpp server."""

from __future__ import annotations

from typing import Any

from openai import OpenAI

from src.config import HarnessConfig


class LLMClient:
    """Wrapper around llama-server's OpenAI-compatible Chat Completions API."""

    def __init__(self, config: HarnessConfig, model: str | None = None) -> None:
        self.config = config
        self.model = model or config.default_model
        self.client = OpenAI(
            base_url=config.llama_base_url,
            api_key=config.llama_api_key,
        )

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> Any:
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": self.config.temperature if temperature is None else temperature,
            "max_tokens": self.config.max_tokens if max_tokens is None else max_tokens,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message

    def list_models(self) -> list[str]:
        return [m.id for m in self.client.models.list().data]
