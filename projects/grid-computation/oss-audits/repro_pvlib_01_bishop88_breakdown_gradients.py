#!/usr/bin/env python3
"""Reproduction & impact quantification for pvlib Bug 1:
`bishop88(..., gradients=True)` in `pvlib/singlediode.py` omits the chain-rule factor
`-1 / breakdown_voltage` from both `grad_i_brk` (dI_brk/dVd) and `grad2i_brk` (d2I_brk/dVd2):
  1. Violates dimensional homogeneity (adds Volts to dimensionless terms in `grad_i_brk`).
  2. Distorts reverse-bias gradients by 5x-780x (e.g., at cell Vd=-10 V, Vbr=-15 V: dI/dVd off
     by 5.34x, d2P/dV/dVd off by 116.98x), degrading Newton convergence in reverse-bias hot-spot
     solvers (`bishop88_i_from_v(..., method='newton')`).
  3. Even in normal forward bias for a 60-cell module (`Vbr=-900 V`), flips the sign of `dI/dV`
     from negative (`-0.0055 A/V`) to positive (`+0.0252 A/V`) and shifts `bishop88_mpp` across
     ALL 3 root-finders (`newton`, `brentq`, `chandrupatla`) by up to `+2.06 V` and `-5.14%` P_mp.

Pinned upstream target: pvlib/pvlib-python @ dc8ff6c47911b01d9653ba18e86fdc908c5e3c7c
File: pvlib/singlediode.py (bishop88, lines 186-190)

Usage:
  # On unpatched upstream HEAD (verifies bug reproduces, exits 0):
  python repro_pvlib_01_bishop88_breakdown_gradients.py

  # After applying patches/pvlib_01_bishop88_breakdown_gradients.patch (verifies fix, exits 0):
  python repro_pvlib_01_bishop88_breakdown_gradients.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
from pvlib.singlediode import bishop88, bishop88_i_from_v, bishop88_mpp, estimate_voc


def finite_diff_gradients(vd: float, params: dict) -> tuple[float, float, float, float, float]:
    eps = 1e-6 * max(1.0, abs(vd))
    ip, vp, pp = bishop88(vd + eps, **params)
    im, vm, pm = bishop88(vd - eps, **params)
    di = (ip - im) / (2 * eps)
    dv = (vp - vm) / (2 * eps)
    didv = di / dv
    dpdv = (pp - pm) / (vp - vm)

    def true_dpdv(x: float) -> float:
        h = 1e-5
        ip2, vp2, pp2 = bishop88(x + h, **params)
        im2, vm2, pm2 = bishop88(x - h, **params)
        return (pp2 - pm2) / (vp2 - vm2)

    eps2 = 1e-4
    d2p = (true_dpdv(vd + eps2) - true_dpdv(vd - eps2)) / (2 * eps2)
    return di, dv, didv, dpdv, d2p


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert bug is fixed (run after applying pvlib_01_bishop88_breakdown_gradients.patch).",
    )
    args = parser.parse_args()

    # Case 1: Single Si cell in reverse bias (hot-spot / partial-shading regime, Vbr=-15 V)
    cell_params = dict(
        photocurrent=8.0,
        saturation_current=1e-9,
        resistance_series=0.005,
        resistance_shunt=50.0,
        nNsVth=0.03,
        breakdown_factor=2e-3,
        breakdown_voltage=-15.0,
        breakdown_exp=3.28,
    )
    vd_rev = -10.0
    _, _, _, di_a, dv_a, didv_a, dpdv_a, d2p_a = bishop88(vd_rev, **cell_params, gradients=True)
    di_fd, dv_fd, didv_fd, dpdv_fd, d2p_fd = finite_diff_gradients(vd_rev, cell_params)

    # Reverse-bias Newton iteration count near breakdown (V=-14.0 V)
    i_rev, (_, root_res) = bishop88_i_from_v(
        -14.0, **cell_params, method="newton", method_kwargs={"full_output": True}
    )
    newton_iters = int(root_res.iterations)

    # Case 2: 60-cell Si module in normal forward bias (low irradiance IL=1.0 A, Vbr=-900 V)
    mod_params = dict(
        photocurrent=1.0,
        saturation_current=1e-9,
        resistance_series=0.3,
        resistance_shunt=200.0,
        nNsVth=1.8,
        breakdown_factor=0.1,
        breakdown_voltage=-900.0,
        breakdown_exp=3.28,
    )
    _, _, _, _, _, didv_fwd_a, _, _ = bishop88(20.52, **mod_params, gradients=True)
    _, _, didv_fwd_fd, _, _ = finite_diff_gradients(20.52, mod_params)

    voc = estimate_voc(mod_params["photocurrent"], mod_params["saturation_current"], mod_params["nNsVth"])
    vd_grid = np.linspace(0.0, voc, 100001)
    _, v_grid, p_grid = bishop88(vd_grid, **mod_params)
    idx = int(np.argmax(p_grid))
    v_true, p_true = float(v_grid[idx]), float(p_grid[idx])

    mpp_results = {}
    for meth in ("newton", "brentq", "chandrupatla"):
        _, vm, pm = bishop88_mpp(**mod_params, method=meth)
        mpp_results[meth] = (float(vm), float(pm))

    print("=== pvlib Bug 1: bishop88(..., gradients=True) missing -1/Vbr chain rule ===")
    print(
        f"[Cell rev Vd=-10 V, Vbr=-15 V] "
        f"dI/dVd={di_a:.6f} vs FD={di_fd:.6f} ({di_a / di_fd:.2f}x) | "
        f"d2P/dV/dVd={d2p_a:.6f} vs FD={d2p_fd:.6f} ({d2p_a / d2p_fd:.2f}x)"
    )
    print(f"[Cell rev V=-14 V Newton]      I={i_rev:.4f} A in {newton_iters} iterations")
    print(
        f"[60-cell fwd Vd=20.52 V]       "
        f"dI/dV={didv_fwd_a:+.6f} vs FD={didv_fwd_fd:+.6f} A/V"
    )
    for meth, (vm, pm) in mpp_results.items():
        print(
            f"[60-cell MPP ({meth:12s})]  "
            f"P_mp={pm:.3f} vs true {p_true:.3f} W ({(pm - p_true) / p_true * 100:+.3f}%) | "
            f"V_mp={vm:.3f} vs true {v_true:.3f} V ({vm - v_true:+.3f} V)"
        )

    if args.verify_fix:
        assert np.isclose(di_a, di_fd, rtol=1e-5)
        assert np.isclose(d2p_a, d2p_fd, rtol=1e-4)
        assert np.isclose(didv_fwd_a, didv_fwd_fd, rtol=1e-5) and didv_fwd_a < 0
        assert newton_iters <= 5
        for meth, (vm, pm) in mpp_results.items():
            assert np.isclose(pm, p_true, rtol=1e-5), f"{meth} P_mp mismatch"
            assert np.isclose(vm, v_true, rtol=1e-3), f"{meth} V_mp mismatch"
        print("[PASS] Fix verified: analytic gradients match FD, forward dI/dV < 0, MPP exact across all 3 solvers.")
    else:
        assert abs(di_a / di_fd) > 5.0
        assert abs(d2p_a / d2p_fd) > 100.0
        assert didv_fwd_a > 0 and didv_fwd_fd < 0  # sign flip in forward bias!
        for meth, (vm, pm) in mpp_results.items():
            assert (pm - p_true) / p_true < -0.05  # >5% P_mp error
            assert vm - v_true > 2.0
        print("[REPRODUCED] Bug confirmed on unpatched HEAD (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
