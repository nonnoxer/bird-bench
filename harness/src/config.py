"""Environment-driven configuration for the model harness."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class HarnessConfig:
    # llama.cpp OpenAI-compatible server
    llama_base_url: str = os.getenv("LLAMA_BASE_URL", "http://llama-server:8080/v1")
    llama_api_key: str = os.getenv("LLAMA_API_KEY", "not-needed")
    default_model: str = os.getenv("DEFAULT_MODEL", "qwen3-8b")
    temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.0"))
    max_tokens: int = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    max_steps: int = int(os.getenv("AGENT_MAX_STEPS", "6"))

    # PostgreSQL database service
    pg_host: str = os.getenv("PG_HOST", "bird_critic_postgresql")
    pg_port: int = int(os.getenv("PG_PORT", "5432"))
    pg_user: str = os.getenv("PG_USER", "root")
    pg_password: str = os.getenv("PG_PASSWORD", "123123")

    # Shared workspace mounts
    data_dir: Path = Path(os.getenv("DATA_DIR", "/workspace/data"))
    results_dir: Path = Path(os.getenv("RESULTS_DIR", "/workspace/results"))


def load_config() -> HarnessConfig:
    return HarnessConfig()
