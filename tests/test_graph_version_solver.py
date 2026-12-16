import json

from graph_version_solver import satisfies, solve
from graph_version_solver.cli import main

REGISTRY = {
    "app": {"2.0.0": {"lib": ">=2.0.0"}, "1.0.0": {"lib": ">=1.0.0,<2.0.0"}},
    "lib": {"1.5.0": {}, "1.0.0": {}},
}


def test_constraint_semantics():
    assert satisfies("1.5.0", ">=1.0.0,<2.0.0") is True
    assert satisfies("2.0.0", ">=1.0.0,<2.0.0") is False
    assert satisfies("1.2.9", "~>1.2.0") is True
    assert satisfies("1.3.0", "~>1.2.0") is False
    assert satisfies("5.0.0", "*") is True


def test_backtracking_solve():
    result = solve(REGISTRY, {"app": "*"})
    assert result["ok"] is True
    assert result["versions"]["app"] == "1.0.0"
    assert result["versions"]["lib"] == "1.5.0"


def test_conflict_trace():
    result = solve(REGISTRY, {"lib": ">=3.0.0"})
    assert result["ok"] is False
    assert result["trace"]


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
