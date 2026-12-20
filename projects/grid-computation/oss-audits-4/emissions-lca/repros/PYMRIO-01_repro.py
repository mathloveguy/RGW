"""Standalone reproducer for PYMRIO-01 (IndEcol/pymrio).

Pinned HEAD: ed59ca6ca3960f358af07a5c53c719461e976a61
Location: pymrio/core/mriosystem.py:978-990, 3182-3237
Bug: D_imp and D_exp are not recomputed when IOSystem.aggregate merges regions,
so former intra-regional trade is linearly summed into international imports and
exports (global aggregation keeps 100% of pre-aggregation trade instead of 0.0).

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/pymrio \
      /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/PYMRIO-01_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import numpy as np
import pymrio


def main() -> int:
    io = pymrio.load_test().calc_all()
    io_global = io.aggregate(region_agg="global", inplace=False)
    g_imp = io_global.emissions.D_imp_reg.to_numpy().ravel()
    g_exp = io_global.emissions.D_exp_reg.to_numpy().ravel()
    print(f"global D_imp_reg={g_imp.tolist()} (expected [0.0, 0.0])")
    print(f"global D_exp_reg={g_exp.tolist()} (expected [0.0, 0.0])")

    io_ab = io.aggregate(region_agg=["A", "A", "A", "B", "B", "B"], inplace=False)
    io_ab_fresh = io_ab.copy()
    io_ab_fresh.reset_extensions()
    io_ab_fresh.calc_all()
    ratios = io_ab.emissions.D_imp_reg / io_ab_fresh.emissions.D_imp_reg
    print("2-region D_imp_reg actual/fresh ratios:")
    print(ratios.to_string())

    ok_global = np.allclose(g_imp, 0.0) and np.allclose(g_exp, 0.0)
    ok_ab = np.allclose(
        io_ab.emissions.D_imp_reg.to_numpy(), io_ab_fresh.emissions.D_imp_reg.to_numpy()
    ) and np.allclose(
        io_ab.emissions.D_exp_reg.to_numpy(), io_ab_fresh.emissions.D_exp_reg.to_numpy()
    )
    return 0 if (ok_global and ok_ab) else 1


if __name__ == "__main__":
    sys.exit(main())
