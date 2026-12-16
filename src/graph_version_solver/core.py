"""PubGrub-inspired dependency version solver with conflict traces."""

from __future__ import annotations

import re


def parse_version(text):
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", str(text).strip())
    if not match:
        raise ValueError(f"invalid version: {text}")
    return tuple(int(v) for v in match.groups())


def format_version(version):
    return ".".join(str(v) for v in version)


def satisfies(version, constraint):
    version = parse_version(version) if isinstance(version, str) else version
    constraint = str(constraint).strip()
    if constraint in {"*", ""}:
        return True
    for part in constraint.split(","):
        part = part.strip()
        op_match = re.match(r"(>=|<=|==|!=|>|<|~>|\^)?\s*(.+)$", part)
        op = op_match.group(1) or "=="
        target_text = op_match.group(2).strip()
        if op == "~>" and target_text.count(".") == 1:
            major, minor = (int(x) for x in target_text.split("."))
            low, high = (major, minor, 0), (major, minor + 1, 0)
        elif op == "~>" or op == "^":
            target = parse_version(target_text)
            low = target
            high = (target[0] + 1, 0, 0) if op == "^" else (target[0], target[1] + 1, 0)
        else:
            target = parse_version(target_text)
            low = high = target
        if op in ("~>", "^"):
            if not (low <= version < high):
                return False
        elif (
            op == ">="
            and not version >= low
            or op == "<="
            and not version <= low
            or op == ">"
            and not version > low
            or op == "<"
            and not version < low
            or op == "!="
            and version == low
            or op == "=="
            and version != low
        ):
            return False
    return True


def _candidates(registry, package, constraints):
    versions = sorted(registry.get(package, {}), key=parse_version, reverse=True)
    return [v for v in versions if all(satisfies(v, c) for c in constraints)]


def solve(registry, requirements, root="root"):
    """Backtracking PubGrub-lite solver.

    registry: {package: {version: {dep: constraint}}}
    requirements: {package: constraint}
    """
    assignment = {}
    trace = []

    def conflicting(package, constraints):
        options = _candidates(registry, package, constraints)
        return not options

    def search(pending):
        # pick most-constrained pending package first
        if not pending:
            return True
        package = min(pending, key=lambda p: len(_candidates(registry, p, [pending[p]])))
        constraint = pending.pop(package)
        versions = _candidates(registry, package, [constraint])
        if not versions:
            trace.append(f"no version of {package} satisfies {constraint} (required by {root})")
            return False
        for version in versions:
            assignment[package] = version
            deps = registry.get(package, {}).get(version, {}) or {}
            new_pending = dict(pending)
            conflict = None
            for dep, dep_constraint in deps.items():
                if dep in assignment:
                    if not satisfies(assignment[dep], dep_constraint):
                        conflict = (
                            f"{package} {version} requires {dep} "
                            f"{dep_constraint}, but {dep} "
                            f"{assignment[dep]} is selected"
                        )
                        break
                    continue
                if dep in new_pending:
                    merged = f"{new_pending[dep]},{dep_constraint}"
                    new_pending[dep] = merged
                else:
                    new_pending[dep] = dep_constraint
            if conflict:
                trace.append(conflict)
                del assignment[package]
                continue
            if search(new_pending):
                return True
            del assignment[package]
        trace.append(f"backtracked from {package} ({constraint})")
        return False

    initial = {str(k): str(v) for k, v in (requirements or {}).items()}
    if search(initial):
        return {"ok": True, "versions": dict(sorted(assignment.items())), "trace": trace}
    return {"ok": False, "versions": {}, "trace": trace}
