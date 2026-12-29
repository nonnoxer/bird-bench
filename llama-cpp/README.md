# llama.cpp Docker Setup (Titan X Pascal / `sm_61`)

This directory runs `llama-server` in **router mode** with per-model presets, compiled specifically for **NVIDIA Titan X (Pascal, compute capability `6.1`)** using **CUDA 12.6**.

## Files

- [Dockerfile](Dockerfile): Multi-stage CUDA 12.6 build with `-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES="61"`.
- [docker-compose.yml](docker-compose.yml): Runs `llama-server` in router mode with GPU passthrough, OpenAI-compatible API on port `8080`, `--models-max 1`, and `--models-memory-margin 512`.
- [presets.ini](presets.ini): Per-model preset names, context sizes, and GPU layer counts.
- [download-models.sh](download-models.sh): Resumable download script for the 4 `Q4_K_M` GGUF models (~20.1 GiB total).

## Available Presets

| Model ID | File | Context | Size |
| :--- | :--- | ---: | ---: |
| `qwen3-8b` | `Qwen3-8B-Q4_K_M.gguf` | `8192` | 4.68 GiB |
| `llama3.1-8b` | `Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf` | `8192` | 4.58 GiB |
| `gemma3-12b` | `gemma-3-12b-it-Q4_K_M.gguf` | `4096` | 6.80 GiB |
| `mistral-7b` | `Mistral-7B-Instruct-v0.3-Q4_K_M.gguf` | `8192` | 4.07 GiB |

## Usage

Start the router server:

```bash
cd llama-cpp
docker compose up -d
```

List available models:

```bash
curl http://localhost:8080/v1/models
```

Send a request to any preset (it automatically unloads the previous model and loads the requested one):

```bash
curl http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3-8b",
    "messages": [{"role": "user", "content": "Write a SQL query to count users."}],
    "max_tokens": 128
  }'
```

Switch to another model just by changing `"model"`:

```bash
curl http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma3-12b",
    "messages": [{"role": "user", "content": "Hello!"}],
    "max_tokens": 64
  }'
```

Check health and logs:

```bash
curl http://localhost:8080/health
docker compose logs -f
```

Stop the server:

```bash
docker compose down
```
