"""The package stays free of surface, file access and sibling programs."""

import ast
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "stammbuch"
ALLOWED = {"__future__", "collections", "dataclasses", "datetime", "decimal", "enum", "re", "stammbuch", "unicodedata"}


def _imported_roots(path: Path) -> set[str]:
    """Return the top-level names of all modules imported by the file at *path*."""
    roots: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            roots |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            roots.add((node.module or "").split(".")[0])
    return roots


def test_only_pure_standard_modules_are_imported():
    """A new import must be allowed here on purpose."""
    assert ALLOWED - {"stammbuch"} <= sys.stdlib_module_names
    offenders = {path.name: extra for path in PACKAGE.rglob("*.py") if (extra := _imported_roots(path) - ALLOWED)}
    assert offenders == {}


def test_today_is_always_passed_in():
    """No module asks the clock, so every result is reproducible."""
    offenders = [p.name for p in PACKAGE.rglob("*.py") if ".today(" in (t := p.read_text(encoding="utf-8")) or ".now(" in t]
    assert offenders == []
