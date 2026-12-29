# Model Harness

Skeleton workspace for building and running custom LLM agents against **BIRD-CRITIC 1.0**, connected directly to the `llama-server` and `postgresql` containers in the root `docker-compose.yml`.

## Layout

```text
harness/
├── Dockerfile              # Python 3.12 runtime for the harness container
├── requirements.txt        # Python dependencies (openai client, psycopg2, pydantic, tqdm)
└── src/
    ├── config.py           # Environment-driven config (LLM endpoint, model, Postgres, paths)
    ├── llm.py              # OpenAI-compatible client wrapper for llama-server
    ├── agent.py            # Agent loop (prompt -> LLM -> tool calls -> SQL extraction)
    ├── run.py              # Batch CLI runner (JSONL input -> preds.jsonl output)
    ├── prompts/
    │   ├── system.py       # System prompt and SQL dialect hints
    │   └── templates.py    # Per-instance user message formatting
    └── tools/
        ├── registry.py     # Tool registration, OpenAI function schemas, and dispatch
        └── sql.py          # Starter PostgreSQL tools (list_tables, describe_table, run_sql)
```

## Quick Start

1. Start the full stack from the repo root:
   ```bash
   docker compose up -d
   ```

2. Run the harness inside the `model_harness` container:
   ```bash
   docker compose exec harness python -m src.run \
     --input /workspace/data/postgresql_300.jsonl \
     --output /workspace/results/dev/preds.jsonl \
     --model qwen3-8b \
     --limit 5
   ```

3. Evaluate the predictions inside `so_eval_env`:
   ```bash
   docker compose exec so_eval_env python /app/src/wrapper_evaluation_postgresql.py \
     --jsonl_file /workspace/results/dev/preds.jsonl \
     --logging save \
     --mode pred
   ```

## Where to Customize

- **Prompts**: Edit `src/prompts/system.py` and `src/prompts/templates.py`.
- **Tools**: Add or modify tools in `src/tools/sql.py` (or new modules under `src/tools/`) and register them in `ToolRegistry`.
- **Agent loop**: Customize multi-turn reasoning, retries, verification, or SQL extraction in `src/agent.py`.
- **Model selection**: Pass `--model <preset>` matching any preset in `llama-cpp/presets.ini` (`qwen3-8b`, `llama3.1-8b`, `gemma3-12b`, `mistral-7b`).
