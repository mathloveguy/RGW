#!/usr/bin/env python3
"""Standalone reproducer for PP-05.

Bug: e2nIEE/pandapower pandapower/control/controller/station_control.py:
- Line 1100 (overvoltage branch with deadband): double negative
  `self.q_set_mvar_bsc - (self.ub_voltage - self.vm_pu) * self.q_droop_mvar`
  inverts droop sign (injects Q during overvoltage).
- Line 1112 (no-deadband branch): `self.q_set_mvar + (self.q_set_mvar_bsc - self.vm_pu) * self.q_droop_mvar`
  crashes with TypeError (`self.q_set_mvar` is None) and mixes Mvar with p.u.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def make_net(pp_mod):
    from pandapower.create import (
        create_buses,
        create_ext_grid,
        create_line_from_parameters,
        create_sgen,
    )
    from pandapower.network import pandapowerNet

    net = pandapowerNet(name="pp05")
    create_buses(net, 2, vn_kv=110.0)
    create_ext_grid(net, 0, vm_pu=1.0)
    create_line_from_parameters(
        net, 0, 1, length_km=1.0, r_ohm_per_km=0.1, x_ohm_per_km=0.4, c_nf_per_km=0.0, max_i_ka=1.0
    )
    create_sgen(net, 1, p_mw=0.0, q_mvar=0.0)
    import pandas as pd

    net["res_bus"] = pd.DataFrame({"vm_pu": [1.0, 1.0]}, index=[0, 1])
    net["res_line"] = pd.DataFrame({"q_from_mvar": [0.0]}, index=[0])
    return net


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("/tmp/rgw_oss_3/flagship-grid-deep/pandapower"),
    )
    args = parser.parse_args()
    sys.path.insert(0, str(args.repo))

    import pandapower as pp
    from pandapower.control.controller.station_control import BinarySearchControl, DroopControl

    failures = []

    # Case A: Deadband overvoltage sign inversion
    net_a = make_net(pp)
    bsc_a = BinarySearchControl(
        net_a,
        ctrl_in_service=True,
        output_element="sgen",
        output_variable="q_mvar",
        output_element_index=0,
        output_values_distribution=1,
        output_element_in_service=True,
        input_element="res_line",
        input_variable="q_from_mvar",
        input_element_index=0,
        set_point=0.0,
        control_modus="Q_ctrl_V_droop",
    )
    dc_a = DroopControl(
        net_a,
        q_droop_mvar=100.0,
        bus_idx=1,
        vm_set_pu=1.0,
        vm_set_lb=0.98,
        vm_set_ub=1.02,
        controller_idx=bsc_a.index,
        control_modus="Q_ctrl_V_droop",
    )
    for vm, expected_q in ((0.96, 2.0), (1.00, 0.0), (1.04, -2.0)):
        net_a.res_bus.at[1, "vm_pu"] = vm
        dc_a._droop_control_step(net_a)
        got = float(dc_a.q_set_mvar)
        print(f"deadband vm={vm:.2f}: q_set_mvar={got:+6.2f} Mvar (expected {expected_q:+6.2f} Mvar)")
        if abs(got - expected_q) > 1e-9:
            failures.append(f"deadband_vm_{vm}")

    # Case B: No-deadband crash and dimensional mismatch
    net_b = make_net(pp)
    bsc_b = BinarySearchControl(
        net_b,
        ctrl_in_service=True,
        output_element="sgen",
        output_variable="q_mvar",
        output_element_index=0,
        output_values_distribution=1,
        output_element_in_service=True,
        input_element="res_line",
        input_variable="q_from_mvar",
        input_element_index=0,
        set_point=0.0,
        control_modus="Q_ctrl_V_droop",
    )
    dc_b = DroopControl(
        net_b,
        q_droop_mvar=100.0,
        bus_idx=1,
        vm_set_pu=1.0,
        vm_set_lb=None,
        vm_set_ub=None,
        controller_idx=bsc_b.index,
        control_modus="Q_ctrl_V_droop",
    )
    net_b.res_bus.at[1, "vm_pu"] = 1.04
    try:
        dc_b._droop_control_step(net_b)
        got_b = float(dc_b.q_set_mvar)
        print(f"no_deadband vm=1.04: q_set_mvar={got_b:+6.2f} Mvar (expected  -4.00 Mvar)")
        if abs(got_b - (-4.0)) > 1e-9:
            failures.append("no_deadband_value")
    except Exception as exc:
        print(f"no_deadband vm=1.04: RAISED {type(exc).__name__}: {exc}")
        failures.append("no_deadband_crash")

    if failures:
        print(f"FAIL: DroopControl failed cases: {failures}")
        return 1
    print("PASS: DroopControl deadband and no-deadband Q-V droop signs/values are correct.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
