"""Public smoke tests for csvquery (not Harbor scoring tests)."""

import subprocess
import sys


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "csvquery.cli", *args],
        capture_output=True,
        text=True,
        env={**__import__("os").environ, "PYTHONPATH": "lib"},
    )


def test_help_lists_subcommands():
    r = _run("--help")
    assert r.returncode == 0
    assert "select" in r.stdout
    assert "schema" in r.stdout
