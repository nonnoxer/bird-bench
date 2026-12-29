#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODELS_DIR="${SCRIPT_DIR}/models"
mkdir -p "${MODELS_DIR}"

download() {
  local filename="$1"
  local url="$2"
  local dest="${MODELS_DIR}/${filename}"

  echo "==> Downloading ${filename}"
  curl -fL -C - --retry 3 --retry-delay 5 -o "${dest}" "${url}"
  echo "==> Done: ${dest} ($(du -h "${dest}" | cut -f1))"
  echo
}

download "Qwen3-8B-Q4_K_M.gguf" \
  "https://huggingface.co/Qwen/Qwen3-8B-GGUF/resolve/main/Qwen3-8B-Q4_K_M.gguf"

download "Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf" \
  "https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/main/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf"

download "gemma-3-12b-it-Q4_K_M.gguf" \
  "https://huggingface.co/unsloth/gemma-3-12b-it-GGUF/resolve/main/gemma-3-12b-it-Q4_K_M.gguf"

download "Mistral-7B-Instruct-v0.3-Q4_K_M.gguf" \
  "https://huggingface.co/bartowski/Mistral-7B-Instruct-v0.3-GGUF/resolve/main/Mistral-7B-Instruct-v0.3-Q4_K_M.gguf"

echo "All models downloaded to ${MODELS_DIR}:"
ls -lh "${MODELS_DIR}"
