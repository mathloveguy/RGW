#!/usr/bin/env python3
"""Reproduction & impact quantification for pandapower Bug 3:
`_get_trafo_results_3ph()` in `pandapower/results_branch.py` divides `ld_trafo` of shape
`(3, n_trafos)` by `net["trafo"]["sn_mva"].values[:, np.newaxis]` of shape `(n_trafos, 1)`
when `trafo_loading="power"`:
  - Crashes with `ValueError` for any `n_trafos not in {1, 3}` (e.g., CIGRE MV with 2 trafos).
  - For `n_trafos == 3` (literally CIGRE LV with 0.50 / 0.15 / 0.30 MVA transformers),
    silently broadcasts `(3, 3) / (3, 1)`, dividing Phase A of ALL 3 trafos by Trafo 0's rating,
    Phase B by Trafo 1's rating, and Phase C by Trafo 2's rating — hiding real overloads and
    fabricating >300% false overloads.

Pinned upstream target: e2nIEE/pandapower @ 9860f086ccfa9b3a578b5a7c5c6a536e832fa183
File: pandapower/results_branch.py (_get_trafo_results_3ph, line 411)

Usage:
  # On unpatched upstream HEAD (verifies bug reproduces, exits 0):
  python repro_pandapower_03_3ph_trafo_loading_power.py

  # After applying patches/pandapower_03_3ph_trafo_loading_power.patch (verifies fix, exits 0):
  python repro_pandapower_03_3ph_trafo_loading_power.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandapower as pp
import pandapower.networks as pn
from pandapower.pf.runpp_3ph import runpp_3ph


def prepare_cigre_lv() -> pp.pandapowerNet:
    net = pn.create_cigre_network_lv()
    net.line["r0_ohm_per_km"] = 3.0 * net.line["r_ohm_per_km"]
    net.line["x0_ohm_per_km"] = 3.0 * net.line["x_ohm_per_km"]
    net.line["c0_nf_per_km"] = 0.5 * net.line["c_nf_per_km"]
    net.ext_grid["s_sc_max_mva"] = 100.0
    net.ext_grid["rx_max"] = 0.1
    net.ext_grid["x0x_max"] = 1.0
    net.ext_grid["r0x0_max"] = 0.1
    net.trafo["vector_group"] = "Dyn"
    net.trafo["vk0_percent"] = net.trafo["vk_percent"]
    net.trafo["vkr0_percent"] = net.trafo["vkr_percent"]
    net.trafo["mag0_percent"] = 100.0
    net.trafo["mag0_rx"] = 0.0
    net.trafo["si0_hv_partial"] = 0.9
    for bus, pa, pb, pc in [
        (net.trafo.at[0, "lv_bus"], 0.06, 0.02, 0.02),
        (net.trafo.at[1, "lv_bus"], 0.02, 0.005, 0.005),
        (net.trafo.at[2, "lv_bus"], 0.01, 0.04, 0.01),
    ]:
        pp.create_asymmetric_load(net, bus, p_a_mw=pa, p_b_mw=pb, p_c_mw=pc)
    return net


def prepare_cigre_mv() -> pp.pandapowerNet:
    net = pn.create_cigre_network_mv()
    net.line["r0_ohm_per_km"] = 3.0 * net.line["r_ohm_per_km"]
    net.line["x0_ohm_per_km"] = 3.0 * net.line["x_ohm_per_km"]
    net.line["c0_nf_per_km"] = 0.5 * net.line["c_nf_per_km"]
    net.ext_grid["s_sc_max_mva"] = 5000.0
    net.ext_grid["rx_max"] = 0.1
    net.ext_grid["x0x_max"] = 1.0
    net.ext_grid["r0x0_max"] = 0.1
    net.trafo["vector_group"] = "Dyn"
    net.trafo["vk0_percent"] = net.trafo["vk_percent"]
    net.trafo["vkr0_percent"] = net.trafo["vkr_percent"]
    net.trafo["mag0_percent"] = 100.0
    net.trafo["mag0_rx"] = 0.0
    net.trafo["si0_hv_partial"] = 0.9
    return net


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert bug is fixed (run after applying pandapower_03_3ph_trafo_loading_power.patch).",
    )
    args = parser.parse_args()

    # Case 1: CIGRE LV (3 transformers: 0.50, 0.15, 0.30 MVA)
    net_lv = prepare_cigre_lv()
    runpp_3ph(net_lv, trafo_loading="power")
    res = net_lv.res_trafo_3ph
    sn = net_lv.trafo["sn_mva"].values
    names = net_lv.trafo["name"].values

    true_phases = {}
    for ph in ("a", "b", "c"):
        s_hv = np.hypot(res[f"p_{ph}_hv_mw"].values, res[f"q_{ph}_hv_mvar"].values)
        s_lv = np.hypot(res[f"p_{ph}_lv_mw"].values, res[f"q_{ph}_lv_mvar"].values)
        true_phases[ph] = np.maximum(s_hv, s_lv) / (sn / 3.0) * 100.0
    true_max = np.maximum.reduce([true_phases["a"], true_phases["b"], true_phases["c"]])
    rep_max = res["loading_percent"].values

    # Case 2: CIGRE MV (2 transformers)
    net_mv = prepare_cigre_mv()
    mv_crashed = False
    mv_err = None
    try:
        runpp_3ph(net_mv, trafo_loading="power")
    except ValueError as exc:
        mv_crashed = True
        mv_err = str(exc)

    print("=== pandapower Bug 3: _get_trafo_results_3ph(trafo_loading='power') broadcast bug ===")
    for i in range(3):
        print(
            f"[CIGRE LV Trafo {i} {names[i]} ({sn[i]:.2f} MVA)] "
            f"reported MAX={rep_max[i]:6.2f}% | true MAX={true_max[i]:6.2f}% | "
            f"err={rep_max[i] - true_max[i]:+7.2f} pp"
        )
    print(f"[CIGRE MV (2 trafos)] ValueError crash={mv_crashed} ({mv_err})")

    if args.verify_fix:
        for ph in ("a", "b", "c"):
            np.testing.assert_allclose(res[f"loading_{ph}_percent"].values, true_phases[ph], rtol=1e-6, atol=1e-6)
        np.testing.assert_allclose(rep_max, true_max, rtol=1e-6, atol=1e-6)
        assert not mv_crashed and net_mv.converged
        print("[PASS] Fix verified: CIGRE LV loading matches true S/(Sn/3) on every phase; CIGRE MV succeeds.")
    else:
        assert rep_max[0] > 300.0 and true_max[0] < 130.0  # false 322% vs true 118%
        assert rep_max[1] < 85.0 and true_max[1] > 100.0   # hidden overload: 79.7% vs true 105.5%!
        assert mv_crashed
        print("[REPRODUCED] Bug confirmed on unpatched HEAD (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
