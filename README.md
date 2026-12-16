# graph-version-solver

PubGrub-inspired backtracking dependency solver with SemVer constraints (`>=`, `<`, `~>`, `^`) and human-readable conflict traces. Written in Python for graph algorithms, solvers, and knowledge graphs, it runs locally and its test suite is fully testable offline.

## Problem

Version resolution is constraint solving, not greedy picking. This solver backtracks from conflicts while recording why each branch failed.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Solve the demo dependency graph:

```bash
graph-version-solver --json
```

3. Custom problem file:

```bash
graph-version-solver problem.json --json
```

## Architecture

Candidates filter by all accumulated constraints; the most-constrained package branches first, highest versions preferred. Conflicts append readable trace lines naming the requirer and constraint.

## Usage

```python
from graph_version_solver import solve

result = solve(registry, {"app": "*"})
print(result["versions"])
```

CLI flags: optional positional `problem`, and `--json`. Exit `1` when unsatisfiable.

## License

Apache-2.0. See [LICENSE](LICENSE).
