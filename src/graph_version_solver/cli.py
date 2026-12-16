"""CLI for graph-version-solver."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import solve


def build_parser():
    p = argparse.ArgumentParser(
        prog="graph-version-solver", description="Solve dependency version constraints."
    )
    p.add_argument(
        "problem",
        nargs="?",
        type=Path,
        default=None,
        help="JSON {registry, requirements} (demo if omitted)",
    )
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.problem:
            data = json.loads(args.problem.read_text(encoding="utf-8"))
            result = solve(data.get("registry", {}), data.get("requirements", {}))
        else:
            registry = {
                "app": {"1.0.0": {"lib": ">=1.0.0,<2.0.0"}},
                "lib": {"1.5.0": {}, "1.0.0": {}},
            }
            result = solve(registry, {"app": "==1.0.0"})
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"ok={result['ok']} versions={result['versions']}"
        )
        return 0 if result["ok"] else 1
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
