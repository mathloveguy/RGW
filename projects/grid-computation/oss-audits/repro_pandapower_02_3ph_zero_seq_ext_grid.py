#!/usr/bin/env python3
"""Reproduction & impact quantification for pandapower Bug 2:
`runpp_3ph()` subtracts negative-sequence `(gs_eg, bs_eg)` from `ppci0` instead of
zero-sequence `(gs_eg0, bs_eg0)` before computing `res_ext_grid_3ph` and `res_bus_3ph`,
silently violating per-phase KCL and active/reactive power conservation whenever
`x0x_max != 1.0` or `r0x0_max != rx_max` (independent of grid short-circuit stiffness!).

Pinned upstream target: e2nIEE/pandapower @ 9860f086ccfa9b3a578b5a7c5c6a536e832fa183
Files:
  - pandapower/pf/runpp_3ph.py
  - pandapower/pd2ppc_zero.py

Usage:
  # On unpatched upstream HEAD (verifies bug reproduces, exits 0):
  python repro_pandapower_02_3ph_zero_seq_ext_grid.py

  # After applying patches/pandapower_02_3ph_zero_seq_ext_grid.patch (verifies fix, exits 0):
  python repro_pandapower_02_3ph_zero_seq_ext_grid.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandapower as pp
import pandapower.networks as pn
from pandapower.pf.runpp_3ph import runpp_3ph


def run_lv_feeder_case(s_sc_mva: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    net = pp.pandapowerNet(name="lv_feeder")
    b0, b1 = pp.create_buses(net, 2, vn_kv=0.4)
    pp.create_ext_grid(net, b0, vm_pu=1.0, s_sc_max_mva=s_sc_mva, rx_max=0.1, x0x_max=3.0, r0x0_max=0.5)
    pp.create_lines(
        net,
        [b0],
        [b1],
        [0.2],
        line_params={
            "r_ohm_per_km": 0.2,
            "x_ohm_per_km": 0.08,
            "c_nf_per_km": 200,
            "max_i_ka": 0.3,
            "r0_ohm_per_km": 0.8,
            "x0_ohm_per_km": 0.3,
            "c0_nf_per_km": 100,
        },
    )
    # 80 kW on Phase A (unbalanced single-phase EV/HP load), 10 kW on B and C
    pp.create_asymmetric_load(
        net, b1, p_a_mw=0.08, p_b_mw=0.01, p_c_mw=0.01, q_a_mvar=0.02, q_b_mvar=0.0, q_c_mvar=0.0
    )
    runpp_3ph(net)
    p_eg = net.res_ext_grid_3ph[["p_a_mw", "p_b_mw", "p_c_mw"]].values[0] * 1e3
    q_eg = net.res_ext_grid_3ph[["q_a_mvar", "q_b_mvar", "q_c_mvar"]].values[0] * 1e3
    p_ln = net.res_line_3ph[["p_a_from_mw", "p_b_from_mw", "p_c_from_mw"]].values[0] * 1e3
    q_ln = net.res_line_3ph[["q_a_from_mvar", "q_b_from_mvar", "q_c_from_mvar"]].values[0] * 1e3
    return p_eg, q_eg, p_ln, q_ln


def run_cigre_lv_case() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    net = pn.create_cigre_network_lv()
    net.line["r0_ohm_per_km"] = 3.0 * net.line["r_ohm_per_km"]
    net.line["x0_ohm_per_km"] = 3.0 * net.line["x_ohm_per_km"]
    net.line["c0_nf_per_km"] = 0.5 * net.line["c_nf_per_km"]
    net.ext_grid["s_sc_max_mva"] = 100.0
    net.ext_grid["rx_max"] = 0.1
    net.ext_grid["x0x_max"] = 3.0
    net.ext_grid["r0x0_max"] = 0.5
    net.trafo["vector_group"] = "YNyn"
    net.trafo["shift_degree"] = 0.0
    net.trafo["vk0_percent"] = net.trafo["vk_percent"]
    net.trafo["vkr0_percent"] = net.trafo["vkr_percent"]
    net.trafo["mag0_percent"] = 100.0
    net.trafo["mag0_rx"] = 0.0
    net.trafo["si0_hv_partial"] = 0.9
    for bus in net.load.bus.values[:5]:
        pp.create_asymmetric_load(net, bus, p_a_mw=0.015, p_b_mw=0.0, p_c_mw=0.0, q_a_mvar=0.003)

    runpp_3ph(net)
    p_eg = net.res_ext_grid_3ph[["p_a_mw", "p_b_mw", "p_c_mw"]].values[0] * 1e3
    q_eg = net.res_ext_grid_3ph[["q_a_mvar", "q_b_mvar", "q_c_mvar"]].values[0] * 1e3
    p_tr = net.res_trafo_3ph[["p_a_hv_mw", "p_b_hv_mw", "p_c_hv_mw"]].sum(axis=0).values * 1e3
    q_tr = net.res_trafo_3ph[["q_a_hv_mvar", "q_b_hv_mvar", "q_c_hv_mvar"]].sum(axis=0).values * 1e3
    return p_eg, q_eg, p_tr, q_tr


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert bug is fixed (run after applying pandapower_02_3ph_zero_seq_ext_grid.patch).",
    )
    args = parser.parse_args()

    print("=== pandapower Bug 2: runpp_3ph() zero-sequence ext_grid admittance mismatch ===")
    lv_results = {}
    for s_sc in (10.0, 1000.0, 10000.0):
        p_eg, q_eg, p_ln, q_ln = run_lv_feeder_case(s_sc)
        lv_results[s_sc] = (p_eg, q_eg, p_ln, q_ln)
        rel_p = (p_eg - p_ln) / p_ln * 100.0
        print(
            f"[LV Feeder s_sc={s_sc:7.1f} MVA] true line P_abc={np.round(p_ln, 3)} kW | "
            f"res_ext_grid_3ph P_abc={np.round(p_eg, 3)} kW | rel err={np.round(rel_p, 1)}%"
        )

    p_eg_c, q_eg_c, p_tr_c, q_tr_c = run_cigre_lv_case()
    rel_p_c = (p_eg_c - p_tr_c) / p_tr_c * 100.0
    print(
        f"[CIGRE LV YNyn]           true trafo P_abc={np.round(p_tr_c, 3)} kW | "
        f"res_ext_grid_3ph P_abc={np.round(p_eg_c, 3)} kW | rel err={np.round(rel_p_c, 2)}%"
    )

    if args.verify_fix:
        for s_sc, (p_eg, q_eg, p_ln, q_ln) in lv_results.items():
            np.testing.assert_allclose(p_eg, p_ln, rtol=1e-6, atol=1e-6)
            np.testing.assert_allclose(q_eg, q_ln, rtol=1e-6, atol=1e-6)
        np.testing.assert_allclose(p_eg_c, p_tr_c, rtol=1e-4, atol=1e-4)
        np.testing.assert_allclose(q_eg_c, q_tr_c, rtol=1e-4, atol=1e-4)
        print("[PASS] Fix verified: res_ext_grid_3ph satisfies per-phase active/reactive KCL.")
    else:
        p_eg_stiff, _, p_ln_stiff, _ = lv_results[10000.0]
        assert p_eg_stiff[2] < -50.0  # false reverse power flow of -58 kW on Phase C!
        assert np.max(np.abs(p_eg_stiff - p_ln_stiff)) > 60.0
        assert np.max(np.abs(p_eg_c - p_tr_c)) > 20.0
        print("[REPRODUCED] Bug confirmed on unpatched HEAD (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
