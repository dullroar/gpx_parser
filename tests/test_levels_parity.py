#!/usr/bin/env python3
"""Check that test-levels.toml matches the hosted workflow. Usage: python3 tests/test_levels_parity.py

Standard library only. This file holds plain functions, not unittest cases, so `unittest discover` adds
no test IDs to the suite. Run the file directly.

Known differences between the workflow and the full level:
1. The workflow runs `secret_guard.py --tracked` in two jobs. The full level lists it once.
2. The workflow runs `secret_guard.py --range` only on a pull request. The level lists it in `ci_only`.
"""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN = re.compile(r"^\s*(?:-\s*)?run:\s*(.*?)\s*$")


def workflow_commands(text: str) -> list[str]:
    """Return the one-line `run:` commands of a workflow, in order. Raise ValueError on a block scalar."""
    found = []
    for line in text.splitlines():
        m = RUN.match(line)
        if not m:
            continue
        value = m.group(1)
        if not value or value[0] in "|>":
            raise ValueError(f"block scalar in run: {line.strip()!r}")
        found.append(value)
    return found


def compare(workflow: list[str], level: dict) -> list[str]:
    """Return the differences between the workflow commands and the full level, after the known ones."""
    expected = set(level.get("commands", [])) | set(level.get("ci_only", []))
    actual = set(workflow)  # known difference 1: a command that repeats counts once
    problems = [f"workflow command not in the level: {c}" for c in sorted(actual - expected)]
    problems += [f"level command not in the workflow: {c}" for c in sorted(expected - actual)]
    both = set(level.get("commands", [])) & set(level.get("ci_only", []))
    problems += [f"command in both commands and ci_only: {c}" for c in sorted(both)]
    return problems


def path_problems(declaration: dict, root: Path) -> list[str]:
    problems = []
    for i, rule in enumerate(declaration.get("escalate", [])):
        for path in rule.get("paths", []):
            if not (root / path.rstrip("/")).exists():
                problems.append(f"escalate[{i}]: path does not exist: {path}")
        if not rule.get("reason"):
            problems.append(f"escalate[{i}]: reason is missing")
    return problems


def declaration_problems(declaration: dict) -> list[str]:
    problems = []
    full = declaration.get("levels", {}).get("full")
    if not isinstance(full, dict):
        return ["levels.full is missing"]
    if full.get("exclusive") is not True:
        problems.append("levels.full.exclusive must be true")
    for key in ("commands", "ci_workflow"):
        if not full.get(key):
            problems.append(f"levels.full.{key} is missing")
    if "bash scripts/test_docker.sh" not in full.get("commands", []):
        problems.append("levels.full.commands must run bash scripts/test_docker.sh")
    return problems


def check(root: Path) -> list[str]:
    declaration = tomllib.loads((root / "test-levels.toml").read_text(encoding="utf-8"))
    problems = declaration_problems(declaration)
    if problems:
        return problems
    full = declaration["levels"]["full"]
    workflow = workflow_commands((root / full["ci_workflow"]).read_text(encoding="utf-8"))
    return compare(workflow, full) + path_problems(declaration, root)


def test_compare_detects_differences() -> None:
    level = {"commands": ["a", "b"], "ci_only": ["c"]}
    assert compare(["a", "b", "c", "a"], level) == []
    assert compare(["a", "b", "c2"], level) == [
        "workflow command not in the level: c2",
        "level command not in the workflow: c",
    ]  # a changed command
    assert compare(["a", "b", "c", "d"], level) == ["workflow command not in the level: d"]  # a new command
    assert compare(["a", "c"], level) == ["level command not in the workflow: b"]  # a removed command
    assert compare(["a", "b"], {"commands": ["a", "b"], "ci_only": ["b"]}) == [
        "command in both commands and ci_only: b"]


def test_workflow_parse() -> None:
    assert workflow_commands("steps:\n  - name: x\n    run: a b\n  - run: c\n") == ["a b", "c"]
    try:
        workflow_commands("    run: |\n      a\n")
    except ValueError:
        return
    raise AssertionError("block scalar was accepted")


def test_paths_and_declaration() -> None:
    assert path_problems({"escalate": [{"reason": "r", "paths": ["no/such/file"]}]}, ROOT) == [
        "escalate[0]: path does not exist: no/such/file"]
    assert declaration_problems({"levels": {"full": {"commands": ["x"], "ci_workflow": "w"}}}) == [
        "levels.full.exclusive must be true",
        "levels.full.commands must run bash scripts/test_docker.sh"]


def main() -> int:
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    problems = check(ROOT)
    for p in problems:
        print(f"parity: {p}", file=sys.stderr)
    if not problems:
        print("parity: ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
