# bird-bench

Workspace for testing custom agents on the **BIRD-CRITIC 1.0** benchmark while keeping the upstream evaluation harness unmodified.

## Directory Structure

```text
bird-bench/
├── docker-compose.yml  # Unified stack: llama-server, postgresql, so_eval_env, harness
├── .env.example        # Optional environment overrides for Docker Compose
├── harness/            # Model harness skeleton (prompts, tools, LLM client, agent loop)
├── llama-cpp/          # llama.cpp CUDA Dockerfile, presets.ini, and GGUF models
├── BIRD-CRITIC-1/      # Upstream benchmark repo (unmodified, gitignored)
├── scripts/
│   └── eval.py         # Local wrapper around BIRD-CRITIC-1 evaluation scripts
├── data/               # Local dataset JSONLs (gitignored)
├── results/            # Agent predictions, traces, and eval reports (gitignored)
└── explore.ipynb       # Scratchpad notebook
```

## Setup

### 1. Clone the BIRD-CRITIC-1 repository

The upstream benchmark repo is kept unmodified and gitignored under `BIRD-CRITIC-1/`:

```bash
git clone https://github.com/bird-bench/BIRD-CRITIC-1.git
```

### 2. Download the database dumps

1. Download the database dumps from the [BIRD-CRITIC Google Drive](https://drive.google.com/drive/folders/1nJReLrvZVVrnfgBYwwNEgYvLroPGbcPD?usp=sharing).
2. Unzip the PostgreSQL dump folder into `BIRD-CRITIC-1/evaluation/postgre_table_dumps/` (and optionally `mysql_table_dumps/`, `mssql_table_dumps/`, and `oracle_table_dumps/` for other dialects).

The `postgresql` service in `docker-compose.yml` mounts `BIRD-CRITIC-1/evaluation/postgre_table_dumps/` to initialize the template databases on first startup.

### 3. Download the test data

Place dataset JSONL files in `data/` (mounted at `/workspace/data` inside `harness` and `so_eval_env`):

- **Public datasets from HuggingFace** (`birdsql/bird-critic-1.0-open`, `birdsql/bird-critic-1.0-flash-exp`, `birdsql/bird-critic-1.0-postgresql`, `birdsql/bird-critic-1.0-sqlite`):
  To download `bird-critic-1.0-open`, merge schemas, and split by dialect into `data/` (creating `data/postgresql_300.jsonl`, `mysql_100.jsonl`, `mssql_100.jsonl`, `oracle_100.jsonl`):
  ```bash
  python BIRD-CRITIC-1/baseline/data/pull_data.py \
    --schema_path BIRD-CRITIC-1/baseline/data/open_schema.jsonl \
    --output_folder data
  ```
- **Full dataset with ground truth & test cases (for local evaluation)**:
  Public HuggingFace splits omit `sol_sql` and `test_cases`. To obtain the full dataset for local evaluation, email `bird.bench25@gmail.com` with the subject tag `[bird-critic-1 GT&Test Cases]` (auto-replied within ~30 minutes), then place the JSONL file(s) in `data/` (or pass `--input_path <path/to/file.jsonl>` to `pull_data.py` above to merge schemas and split by dialect).

### 4. Download GGUF model weights

Download the models configured in `llama-cpp/presets.ini` into `llama-cpp/models/`:

```bash
./llama-cpp/download-models.sh
```

### 5. Optional environment overrides

```bash
cp .env.example .env
```

## Unified Docker Stack

Start `llama-server`, `postgresql` (`bird_critic_postgresql`), `so_eval_env`, and `harness` together:

```bash
docker compose up -d
```

Check service health and logs:

```bash
docker compose ps
docker compose logs -f llama-server postgresql
```

## Running the Model Harness

Edit prompts (`harness/src/prompts/`), tools (`harness/src/tools/`), and the agent loop (`harness/src/agent.py`). The `harness/` directory is live-mounted into the `harness` container, so code edits apply immediately:

```bash
docker compose exec harness python -m src.run \
  --input /workspace/data/postgresql_300.jsonl \
  --output /workspace/results/dev/preds.jsonl \
  --model qwen3-8b \
  --limit 5
```

## Evaluation

Evaluate predictions inside `so_eval_env` against `bird_critic_postgresql`:

```bash
docker compose exec so_eval_env python /app/src/wrapper_evaluation_postgresql.py \
  --jsonl_file /workspace/results/dev/preds.jsonl \
  --logging save \
  --mode pred
```

Or run locally via `scripts/eval.py`:

```bash
python scripts/eval.py --dialect postgresql --input results/<run_name>/preds.jsonl
```
