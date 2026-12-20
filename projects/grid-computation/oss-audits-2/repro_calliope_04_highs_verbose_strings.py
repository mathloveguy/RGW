"""Minimal reproducer for calliope-project/calliope CALLIOPE-04.

Pinned commit: d871ceeeed7a724ee26b9b1fd45cac3a7e91c3e2 (0.7.0)

Root cause:
    In src/calliope/backend/highs_backend_model.py:387,
    `HighsBackendModel.verbose_strings()` calls
    `da.coords[i].str.replace(" ", "_")` on every coordinate dimension, which
    raises `ValueError: invalid literal for int() with base 10: '_'` whenever
    a dimension has integer dtype (such as `clusters` in `storage_inter_cluster`).

Usage:
    python -B repro_calliope_04_highs_verbose_strings.py
    python -B repro_calliope_04_highs_verbose_strings.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import calliope


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    m = calliope.read_yaml(
        "/tmp/rgw_oss_2/calliope/tests/common/test_model/model.yaml",
        scenario="simple_storage,inter_cluster_storage",
        override_dict={
            "config.init.extra_math": ["storage_inter_cluster"],
            "config.build.backend": "highs",
            "config.solve.solver": "highs",
        },
    )
    m.build()
    try:
        m.backend.verbose_strings()
        err = None
    except ValueError as exc:
        err = str(exc)

    print(f"verbose_strings() err={err!r}")
    if args.verify_fix:
        assert err is None
        print("RESULT: FIX VERIFIED")
    else:
        assert err is not None and "invalid literal for int()" in err
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
