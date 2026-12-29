"""Fail-closed compile, import, and unittest gate.

This repository has no third-party linter or type checker. The gate uses the
standard library plus the existing unittest suite. Zero discovered tests fail.
"""

from __future__ import annotations

import ast
import compileall
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TREES = ("app", "agentic_loops", "tests")


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def compile_trees() -> None:
    for relative in TREES:
        target = ROOT / relative
        if not target.is_dir():
            fail(f"missing production tree: {relative}")
        ok = compileall.compile_dir(
            str(target),
            quiet=1,
            force=False,
            legacy=False,
        )
        if not ok:
            fail(f"compileall failed for {relative}")


def parse_trees() -> None:
    for relative in TREES:
        for path in sorted((ROOT / relative).rglob("*.py")):
            try:
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            except (OSError, SyntaxError) as exc:
                fail(f"AST parse failed for {path.relative_to(ROOT)}: {exc}")


def import_api() -> None:
    sys.path.insert(0, str(ROOT))
    try:
        import app.main  # noqa: F401
    except Exception as exc:
        fail(f"import app.main failed: {type(exc).__name__}: {exc}")


def run_unittests() -> None:
    suite = unittest.defaultTestLoader.discover(
        start_dir=str(ROOT / "tests"),
        pattern="test*.py",
    )
    if suite.countTestCases() == 0:
        fail("unittest discovered 0 tests")
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT,
        check=False,
    )
    if completed.returncode != 0:
        fail(f"unittest failed with exit {completed.returncode}")


def main() -> None:
    compile_trees()
    parse_trees()
    import_api()
    run_unittests()
    print("ci_verify: compile, import, and unittest passed")


if __name__ == "__main__":
    main()
