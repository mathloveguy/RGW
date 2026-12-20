"""Standalone reproducer for PYMRIO-02 (IndEcol/pymrio).

Pinned HEAD: ed59ca6ca3960f358af07a5c53c719461e976a61
Location: pymrio/tools/iomath.py:171, 212, 298 (calc_A, calc_B, calc_G)
Bug: recix[recix == np.inf] = 0 leaves -np.inf from 1.0 / (-0.0) uncleared,
contaminating calc_A, calc_B, calc_G (and calc_S / calc_S_Y via calc_A) with NaN/-inf.

Run:
    PYTHONPATH=/tmp/rgw_oss_4/emissions-lca/pymrio \
      /tmp/rgw_oss_4/emissions-lca/venv_np2/bin/python -B \
      projects/grid-computation/oss-audits-4/emissions-lca/repros/PYMRIO-02_repro.py

Exit code: 1 if buggy (unpatched), 0 if fixed (patched).
"""

import sys

import numpy as np
from pymrio.tools.iomath import calc_A, calc_B, calc_G


def main() -> int:
    Z = np.array([[10.0, 0.0], [5.0, 0.0]])
    x = np.array([[20.0], [-0.0]])
    L = np.eye(2)

    A = calc_A(Z, x)
    B = calc_B(Z, x)
    G = calc_G(B=None, L=L, x=x)

    print("calc_A:\n", A)
    print("calc_B:\n", B)
    print("calc_G:\n", G)

    ok = (
        np.isfinite(A).all()
        and np.isfinite(B).all()
        and np.isfinite(G).all()
        and np.allclose(A[:, 1], 0.0)
        and np.allclose(B[1, :], 0.0)
        and np.allclose(G[1, :], 0.0)
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
