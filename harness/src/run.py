"""CLI entrypoint to run the model harness over a BIRD-CRITIC-1 JSONL dataset.

Example:
    python -m src.run \
        --input /workspace/data/postgresql_300.jsonl \
        --output /workspace/results/dev/preds.jsonl \
        --model qwen3-8b \
        --limit 5
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from tqdm import tqdm

from src.agent import SQLAgent
from src.config import load_config
from src.llm import LLMClient


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the BIRD-CRITIC-1 model harness.")
    parser.add_argument("--input", required=True, type=Path, help="Input dataset JSONL path.")
    parser.add_argument("--output", required=True, type=Path, help="Output predictions JSONL path.")
    parser.add_argument("--model", default=None, help="Model preset ID on llama-server.")
    parser.add_argument("--dialect", default="postgresql", help="Target SQL dialect.")
    parser.add_argument("--no-tools", action="store_true", help="Disable DB tool calling.")
    parser.add_argument("--limit", type=int, default=None, help="Optional max instances to run.")
    parser.add_argument(
        "--save-traces",
        action="store_true",
        help="Also save full message traces alongside predictions.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_config()
    llm = LLMClient(config=config, model=args.model)
    agent = SQLAgent(
        config=config,
        llm=llm,
        dialect=args.dialect,
        use_tools=not args.no_tools,
    )

    with args.input.open("r", encoding="utf-8") as f:
        instances = [json.loads(line) for line in f if line.strip()]

    if args.limit is not None:
        instances = instances[: args.limit]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    traces_path = args.output.with_suffix(".traces.jsonl")

    with args.output.open("w", encoding="utf-8") as pred_f:
        trace_f = traces_path.open("w", encoding="utf-8") if args.save_traces else None
        try:
            for instance in tqdm(instances, desc=f"Running {llm.model}"):
                result = agent.solve(instance)
                record = {**instance, "pred_sqls": result.pred_sqls}
                pred_f.write(json.dumps(record, ensure_ascii=False) + "\n")
                pred_f.flush()

                if trace_f is not None:
                    trace_f.write(
                        json.dumps(
                            {
                                "instance_id": result.instance_id,
                                "pred_sqls": result.pred_sqls,
                                "messages": result.messages,
                            },
                            ensure_ascii=False,
                        )
                        + "\n"
                    )
                    trace_f.flush()
        finally:
            if trace_f is not None:
                trace_f.close()

    print(f"Wrote {len(instances)} predictions to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
