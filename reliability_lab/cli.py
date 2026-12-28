"""Command-line interface for Agent Reliability Lab."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .analysis import analyze_attempts


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        with path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                try:
                    value = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"{path}:{line_number}: invalid JSON: {exc.msg}"
                    ) from exc
                if not isinstance(value, dict):
                    raise ValueError(f"{path}:{line_number}: expected a JSON object")
                records.append(value)
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc

    if not records:
        raise ValueError(f"{path}: no attempt records found")
    return records


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-reliability-lab",
        description="Analyse repeated evaluations of AI agents from JSONL attempts.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyse = subparsers.add_parser("analyse", help="calculate reliability metrics")
    analyse.add_argument("input", type=Path, help="JSONL file containing attempt records")
    analyse.add_argument("--k", type=int, default=1, help="pass@k sample count (default: 1)")
    analyse.add_argument("--seed", type=int, default=0, help="bootstrap random seed")
    analyse.add_argument("--output", type=Path, help="write JSON report to this path")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        report = analyze_attempts(read_jsonl(args.input), k=args.k, seed=args.seed)
        rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
