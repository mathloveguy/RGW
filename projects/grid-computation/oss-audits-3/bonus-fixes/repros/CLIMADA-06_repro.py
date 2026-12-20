#!/usr/bin/env python3
"""Standalone reproducer for CLIMADA-06.

`climada/util/yearsets.py:315-317` (`calculate_correction_fac`) divides
`imp_eai / yimp_eai` without guarding `yimp_eai == 0`. Whenever all sampled
years have zero impact (e.g., rare-event Poisson draw, zero-impact scenario,
or explicit `lam=0` with default `correction_fac=True`), `calculate_correction_fac`
returns `inf` or `nan`, and `impact_yearset_from_sampling_vect` computes
`0.0 * inf = nan` (or `0.0 * nan = nan`), silently turning every sampled year
into `NaN`.

Loads `climada/util/yearsets.py` directly with minimal stubs for
`climada.util.dates_times` and `climada.engine.Impact` so it runs cleanly in
a lean venv without heavy GIS dependencies.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import numpy as np


def _load_yearsets(repo: Path):
    pkg_climada = types.ModuleType("climada")
    pkg_util = types.ModuleType("climada.util")
    pkg_engine = types.ModuleType("climada.engine")
    mod_dt = types.ModuleType("climada.util.dates_times")
    mod_dt.str_to_date = lambda xs: list(xs)

    class _FakeImpact:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    pkg_engine.Impact = _FakeImpact
    saved = {k: sys.modules.get(k) for k in ("climada", "climada.util", "climada.util.dates_times", "climada.engine")}
    sys.modules["climada"] = pkg_climada
    sys.modules["climada.util"] = pkg_util
    sys.modules["climada.util.dates_times"] = mod_dt
    sys.modules["climada.engine"] = pkg_engine
    try:
        spec = importlib.util.spec_from_file_location("climada_yearsets_under_test", repo / "climada" / "util" / "yearsets.py")
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod, _FakeImpact
    finally:
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_3/bonus-fixes/climada_python")
    yearsets, Impact = _load_yearsets(repo)

    failed = False
    # Case 1: Positive-frequency impact, all sampled years empty (rare-event draw or lam=0)
    imp_pos = Impact(at_event=np.array([10.0, 20.0]), frequency=np.array([0.01, 0.01]), unit="USD", haz_type="TC")
    empty_sv = [np.array([], dtype=int) for _ in range(5)]
    fac_pos = yearsets.calculate_correction_fac(np.zeros(5), imp_pos)
    yimp_pos = yearsets.impact_yearset_from_sampling_vect(imp_pos, list(range(2000, 2005)), empty_sv, correction_fac=True)
    ok1 = np.isfinite(fac_pos) and fac_pos == 1.0 and np.all(yimp_pos.at_event == 0.0) and np.all(np.isfinite(yimp_pos.at_event))
    print(f"Case 1 (imp_eai=0.30, yimp_eai=0.0): fac={fac_pos}, at_event={yimp_pos.at_event} -> {'OK' if ok1 else 'FAIL'}")
    if not ok1:
        failed = True

    # Case 2: Zero-impact scenario (0.0 / 0.0 -> nan)
    imp_zero = Impact(at_event=np.array([0.0, 0.0]), frequency=np.array([0.5, 0.5]), unit="USD", haz_type="TC")
    fac_zero = yearsets.calculate_correction_fac(np.zeros(5), imp_zero)
    yimp_zero = yearsets.impact_yearset_from_sampling_vect(imp_zero, list(range(2000, 2005)), empty_sv, correction_fac=True)
    ok2 = np.isfinite(fac_zero) and fac_zero == 1.0 and np.all(yimp_zero.at_event == 0.0) and np.all(np.isfinite(yimp_zero.at_event))
    print(f"Case 2 (imp_eai=0.00, yimp_eai=0.0): fac={fac_zero}, at_event={yimp_zero.at_event} -> {'OK' if ok2 else 'FAIL'}")
    if not ok2:
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
