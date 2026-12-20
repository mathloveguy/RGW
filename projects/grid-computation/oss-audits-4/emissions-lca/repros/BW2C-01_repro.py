"""Standalone reproducer for BW2C-01 (brightway-lca/brightway2-calc).

Pinned HEAD: 98c9293dd46c357fc21713078a2efa323fe03f94
Location: src/bw2calc/caching_lca.py:19, 34 (CachingLCA)
Bug:
  1. lci() calls self.cache.add(key, ...) instead of [key] -> TypeError.
  2. __next__() calls super().__next__(self) -> TypeError.
  3. Zero demand (value == 0) divides by zero, poisoning cache with inf/NaN.

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/brightway2-calc/src \
      /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/BW2C-01_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import bw_processing as bwp
import numpy as np
from bw2calc.caching_lca import CachingLCA


def main() -> int:
    dp = bwp.create_datapackage(name="test_cache", sequential=True)
    dp.add_persistent_array(
        matrix="technosphere_matrix",
        indices_array=np.array([(0, 0)], dtype=bwp.INDICES_DTYPE),
        data_array=np.array([[2.0, 4.0]]),
    )
    dp.add_persistent_vector(
        matrix="biosphere_matrix",
        indices_array=np.array([(0, 0)], dtype=bwp.INDICES_DTYPE),
        data_array=np.array([4.0]),
    )

    failed = False
    try:
        lca = CachingLCA({0: 2.0}, data_objs=[dp], use_arrays=True)
        lca.lci()
        print(f"lci(2.0): supply={lca.supply_array.tolist()}, cache[0]={lca.cache[0].tolist()}")
        assert np.allclose(lca.supply_array, [1.0]) and np.allclose(lca.cache[0], [0.5])
    except Exception as exc:
        print(f"lci(2.0) FAILED: {type(exc).__name__}: {exc}")
        failed = True

    try:
        lca_zero = CachingLCA({0: 0.0}, data_objs=[dp], use_arrays=True)
        lca_zero.lci()
        print(f"lci(0.0): supply={lca_zero.supply_array.tolist()}, in_cache={0 in lca_zero.cache}")
        assert np.allclose(lca_zero.supply_array, [0.0]) and 0 not in lca_zero.cache
    except Exception as exc:
        print(f"lci(0.0) FAILED: {type(exc).__name__}: {exc}")
        failed = True

    try:
        lca_iter = CachingLCA({0: 4.0}, data_objs=[dp], use_arrays=True)
        lca_iter.lci()
        next(lca_iter)
        print(f"next(): supply={lca_iter.supply_array.tolist()}, cache[0]={lca_iter.cache[0].tolist()}")
        assert np.allclose(lca_iter.supply_array, [1.0]) and np.allclose(lca_iter.cache[0], [0.25])
    except Exception as exc:
        print(f"next() FAILED: {type(exc).__name__}: {exc}")
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
