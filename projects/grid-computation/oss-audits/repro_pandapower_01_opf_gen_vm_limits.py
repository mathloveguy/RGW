#!/usr/bin/env python3
"""Reproduction & impact quantification for pandapower Bug 1:
`_check_gen_vm_limits()` in `pandapower/build_gen.py` has two coupled OPF voltage-limit bugs:
  1. NaN entries in `net.gen.max_vm_pu` / `min_vm_pu` overwrite `ppc["bus"][gen_buses, VMAX/VMIN]`
     with NaN, which `_replace_nans_with_default_limits()` replaces with 2.0 / 0.0 pu — silently
     disabling bus voltage limits on every other generator bus.
  2. Line 174 indexes LHS with `gen_buses[~v_max_bound]` and RHS with `[~v_min_bound]`, causing
     a ValueError crash when violation counts differ or silently swapping `min_vm_pu` onto the
     wrong generator bus when counts match.

Pinned upstream target: e2nIEE/pandapower @ 9860f086ccfa9b3a578b5a7c5c6a536e832fa183
File: pandapower/build_gen.py (_check_gen_vm_limits)

Usage:
  # On unpatched upstream HEAD (verifies bugs reproduce, exits 0):
  python repro_pandapower_01_opf_gen_vm_limits.py

  # After applying patches/pandapower_01_opf_gen_vm_limits.patch (verifies fix, exits 0):
  python repro_pandapower_01_opf_gen_vm_limits.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandapower as pp
import pandapower.networks as pn
from pandapower.pypower.idx_bus import VMAX, VMIN


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert bug is fixed (run after applying pandapower_01_opf_gen_vm_limits.patch).",
    )
    args = parser.parse_args()

    # Case 1: IEEE 14-bus — NaN in gen.max_vm_pu resets other gen buses' VMAX to 2.0 pu
    net14 = pn.case14()
    net14.gen.loc[0, "max_vm_pu"] = 1.04
    pp.runopp(net14)
    gb14 = net14._pd2ppc_lookups["bus"][net14.gen.bus.values]
    vmax14_ppc = net14._ppc_opf["bus"][gb14, VMAX]
    vm14_res = net14.res_bus.loc[net14.gen.bus, "vm_pu"].values
    bus_vmax14 = net14.bus.loc[net14.gen.bus, "max_vm_pu"].values

    # Case 2: IEEE 39-bus — NaN in gen.max_vm_pu causes grid-code voltage violation
    net39 = pn.case39()
    net39.gen.loc[0, "max_vm_pu"] = 1.04
    pp.runopp(net39)
    gb39 = net39._pd2ppc_lookups["bus"][net39.gen.bus.values]
    vmax39_ppc = net39._ppc_opf["bus"][gb39, VMAX]
    vm39_res = net39.res_bus.loc[net39.gen.bus, "vm_pu"].values
    bus_vmax39 = net39.bus.loc[net39.gen.bus, "max_vm_pu"].values

    # Case 3: IEEE 118-bus — 52/53 gen buses reset to 2.0 pu (diverges unpatched)
    net118 = pn.case118()
    net118.gen.loc[0, "max_vm_pu"] = 1.05
    case118_converged = False
    case118_err = None
    try:
        pp.runopp(net118)
        case118_converged = bool(net118.OPF_converged)
    except Exception as exc:
        case118_err = f"{type(exc).__name__}: {exc}"
    gb118 = net118._pd2ppc_lookups["bus"][net118.gen.bus.values]
    vmax118_ppc = net118._ppc_opf["bus"][gb118, VMAX]
    n_reset_118 = int((vmax118_ppc > 1.5).sum())

    # Case 4: IEEE 14-bus — ~v_max_bound vs ~v_min_bound silent cross-bus VMIN swap
    net14_swap = pn.case14()
    net14_swap.gen["min_vm_pu"] = [0.90, 1.05, 0.96, 0.96]
    net14_swap.gen["max_vm_pu"] = [1.06, 1.10, 1.06, 1.06]
    pp.runopp(net14_swap)
    gb_swap = net14_swap._pd2ppc_lookups["bus"][net14_swap.gen.bus.values]
    vmin_swap_ppc = net14_swap._ppc_opf["bus"][gb_swap, VMIN]
    vm_swap_res = net14_swap.res_bus.loc[net14_swap.gen.bus, "vm_pu"].values

    # Case 5: IEEE 30-bus — ~v_max_bound vs ~v_min_bound ValueError crash
    net30 = pn.case30()
    net30.gen["min_vm_pu"] = [0.90, 0.98, 0.98, 0.98, 0.98]
    net30.gen["max_vm_pu"] = [1.05, 1.05, 1.10, 1.10, 1.05]
    case30_crashed = False
    case30_err = None
    try:
        pp.runopp(net30)
    except ValueError as exc:
        case30_crashed = True
        case30_err = str(exc)

    print("=== pandapower Bug 1: _check_gen_vm_limits() NaN wipeout & ~v_max_bound swap ===")
    print(f"[IEEE 14 NaN]  ppc VMAX={np.round(vmax14_ppc, 3).tolist()} | vm_pu={np.round(vm14_res, 5).tolist()} (bus max=1.06)")
    print(f"[IEEE 39 NaN]  max vm_pu={vm39_res.max():.5f} (bus max={bus_vmax39[np.argmax(vm39_res - bus_vmax39)]:.2f})")
    print(f"[IEEE 118 NaN] gen buses reset to 2.0 pu={n_reset_118}/{len(vmax118_ppc)} | converged={case118_converged} ({case118_err})")
    print(f"[IEEE 14 swap] ppc VMIN={np.round(vmin_swap_ppc, 3).tolist()} (expected [0.94, 1.05, 0.96, 0.96]) | Gen1 vm={vm_swap_res[1]:.5f}")
    print(f"[IEEE 30 mask] crashed_with_ValueError={case30_crashed} ({case30_err})")

    if args.verify_fix:
        np.testing.assert_allclose(vmax14_ppc, [1.04, 1.06, 1.06, 1.06])
        assert (vm14_res <= np.array([1.04, 1.06, 1.06, 1.06]) + 1e-4).all()
        assert (vm39_res <= np.minimum(bus_vmax39, np.where(np.isnan(net39.gen.max_vm_pu.values), np.inf, net39.gen.max_vm_pu.values)) + 1e-4).all()
        assert n_reset_118 == 0 and case118_converged
        np.testing.assert_allclose(vmin_swap_ppc, [0.94, 1.05, 0.96, 0.96])
        assert vm_swap_res[1] >= 1.05 - 1e-4
        assert not case30_crashed and net30.OPF_converged
        print("[PASS] Fix verified: bus limits preserved across NaN gen entries, no VMIN swap, IEEE 30/118 converge.")
    else:
        assert np.allclose(vmax14_ppc[1:], 2.0) and vm14_res.max() > 1.08
        assert vm39_res.max() > 1.08
        assert n_reset_118 == 52
        assert np.isclose(vmin_swap_ppc[0], 1.05) and np.isclose(vmin_swap_ppc[1], 0.94)
        assert vm_swap_res[1] < 1.04
        assert case30_crashed
        print("[REPRODUCED] Bug confirmed on unpatched HEAD (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
