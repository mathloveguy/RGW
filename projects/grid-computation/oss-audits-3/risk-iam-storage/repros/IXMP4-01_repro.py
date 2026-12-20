"""Reproducer for IXMP4-01: iiasa/ixmp4 numpy_to_pytype uses identity check `value is np.nan`.

Target: iiasa/ixmp4 @ d9c99d05eca97dc20d4e79c8749da5751520e866
File:   ixmp4/core/meta.py:154-163

Note: ixmp4's full runtime stack (SQLAlchemy, psycopg, litestar, scse-toolkit) is
not installed in the lean audit environment; this reproducer parses and executes
the real `numpy_to_pytype` AST node directly from `ixmp4/core/meta.py` (no mocks
of the function body).

Run with:
  /tmp/rgw_oss_3/risk-iam-storage/venv-cydets/bin/python IXMP4-01_repro.py [repo_path]
Exits 1 on unpatched code, 0 on patched code.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path
from typing import Any, cast

import numpy as np


def _load_numpy_to_pytype(meta_py: Path):
    source = meta_py.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(meta_py))
    fn_node = None
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "numpy_to_pytype":
            fn_node = node
            break
    if fn_node is None:
        raise RuntimeError(f"Could not find numpy_to_pytype in {meta_py}")
    mod = ast.Module(body=[fn_node], type_ignores=[])
    ns: dict[str, Any] = {"np": np, "cast": cast, "MetaValueType": Any}
    exec(compile(mod, str(meta_py), "exec"), ns)
    return ns["numpy_to_pytype"]


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_3/risk-iam-storage/ixmp4")
    numpy_to_pytype = _load_numpy_to_pytype(repo / "ixmp4" / "core" / "meta.py")

    cases = [
        ("np.nan", np.nan),
        ("float('nan')", float("nan")),
        ("np.float64('nan')", np.float64("nan")),
        ("np.float32('nan')", np.float32("nan")),
    ]
    failures = []
    for label, val in cases:
        got = numpy_to_pytype(val)
        if got is not None:
            failures.append(f"{label} -> {got!r} (type={type(got).__name__}), expected None")

    # Sanity checks for non-NaN values
    for label, val, expected in [
        ("np.float64(1.5)", np.float64(1.5), 1.5),
        ("np.int64(7)", np.int64(7), 7),
        ("'foo'", "foo", "foo"),
        ("None", None, None),
        ("True", True, True),
    ]:
        got = numpy_to_pytype(val)
        if got != expected or type(got) is not type(expected):
            failures.append(f"sanity {label} -> {got!r} ({type(got).__name__}), expected {expected!r}")

    if failures:
        for f in failures:
            print("FAIL:", f)
        return 1

    print("PASS: all NaN representations map to None and non-NaN values are preserved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
