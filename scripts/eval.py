"""Wrapper script to run BIRD-CRITIC-1 evaluation against agent predictions.

Usage:
    python scripts/eval.py --dialect postgresql --input results/<run>/preds.jsonl
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
EVAL_SRC_DIR = ROOT_DIR / "BIRD-CRITIC-1" / "evaluation" / "src"
SUPPORTED_DIALECTS = ("postgresql", "mysql", "mssql", "oracle", "sqlite")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate predictions using BIRD-CRITIC-1's evaluation scripts."
    )
    parser.add_argument(
        "--dialect",
        required=True,
        choices=SUPPORTED_DIALECTS,
        help="SQL dialect evaluator to invoke.",
    )
    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Path to prediction JSONL (must contain instance_id and pred_sqls, plus GT fields for local eval).",
    )
    parser.add_argument(
        "--mode",
        default="pred",
        choices=("pred", "gold"),
        help="Evaluation mode (default: pred).",
    )
    parser.add_argument(
        "--logging",
        default="save",
        choices=("false", "save", "true"),
        help="Logging level passed to BIRD-CRITIC-1 evaluator (default: save).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional limit on number of instances to evaluate.",
    )
    args = parser.parse_args()

    wrapper = EVAL_SRC_DIR / f"wrapper_evaluation_{args.dialect}.py"
    if not wrapper.exists():
        print(f"Evaluator script not found: {wrapper}", file=sys.stderr)
        return 1

    input_path = args.input.resolve()
    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    cmd = [
        sys.executable,
        str(wrapper),
        "--jsonl_file",
        str(input_path),
        "--logging",
        args.logging,
        "--mode",
        args.mode,
    ]
    if args.limit is not None:
        cmd.extend(["--limit", str(args.limit)])

    print(f"Running: {' '.join(cmd)}")
    return subprocess.call(cmd, cwd=str(EVAL_SRC_DIR))


if __name__ == "__main__":
    raise SystemExit(main())
