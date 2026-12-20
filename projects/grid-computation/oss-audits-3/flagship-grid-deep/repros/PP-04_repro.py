#!/usr/bin/env python3
"""Standalone reproducer for PP-04.

Bug: e2nIEE/pandapower pandapower/pf/run_dc_pf.py:148-150 writes
`VSC_VALUE_DC` (stored in p.u. on `baseMVA`) into `vsc[:, VSC_P]` without
multiplying by `baseMVA`, distorting `res_vsc.p_ac_mw` and `res_vsc.p_dc_mw`
by `1 / sn_mva` in `rundcpp`.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def run_case(sn_mva: float) -> tuple[float, float, float, float]:
    from pandapower.create import (
        create_buses,
        create_buses_dc,
        create_ext_grid,
        create_lines_dc_from_parameters,
        create_vsc,
    )
    from pandapower.network import pandapowerNet
    from pandapower.run import rundcpp

    net = pandapowerNet(name="pp04", sn_mva=sn_mva)
    b_ac0, b_ac1 = create_buses(net, 2, vn_kv=380.0)
    create_ext_grid(net, b_ac0, vm_pu=1.0)
    create_ext_grid(net, b_ac1, vm_pu=1.0)
    b_dc0, b_dc1 = create_buses_dc(net, 2, vn_kv=500.0)
    create_lines_dc_from_parameters(
        net, [b_dc0], [b_dc1], length_km=100.0, r_ohm_per_km=0.01, max_i_ka=2.0
    )
    create_vsc(
        net,
        bus=b_ac0,
        bus_dc=b_dc0,
        r_ohm=0.0,
        x_ohm=0.1,
        r_dc_ohm=0.0,
        control_mode_ac="vm_pu",
        control_value_ac=1.0,
        control_mode_dc="vm_pu",
        control_value_dc=1.0,
    )
    create_vsc(
        net,
        bus=b_ac1,
        bus_dc=b_dc1,
        r_ohm=0.0,
        x_ohm=0.1,
        r_dc_ohm=0.0,
        control_mode_ac="vm_pu",
        control_value_ac=1.0,
        control_mode_dc="p_mw",
        control_value_dc=10.0,
    )
    rundcpp(net)
    return (
        float(net.res_vsc.at[0, "p_mw"]),
        float(net.res_vsc.at[1, "p_mw"]),
        float(net.res_vsc.at[1, "p_dc_mw"]),
        float(net.res_line_dc.at[0, "p_from_mw"]),
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("/tmp/rgw_oss_3/flagship-grid-deep/pandapower"),
    )
    args = parser.parse_args()
    sys.path.insert(0, str(args.repo))

    failures = []
    for sn_mva in (1.0, 10.0, 100.0):
        vsc0_p_mw, vsc1_p_mw, vsc1_p_dc, dc_line_p = run_case(sn_mva)
        err_pct = 100.0 * (abs(vsc1_p_mw) - 10.0) / 10.0
        print(
            f"sn_mva={sn_mva:5.1f}: vsc0.p_mw={vsc0_p_mw:+6.2f}, "
            f"vsc1.p_mw={vsc1_p_mw:+6.2f} (expected -10.00, err={err_pct:+6.1f}%), "
            f"vsc1.p_dc_mw={vsc1_p_dc:+6.2f}, dc_line.p_from_mw={dc_line_p:+6.2f}"
        )
        if abs(vsc1_p_mw - (-10.0)) > 1e-6 or abs(vsc1_p_dc - 10.0) > 1e-6:
            failures.append(sn_mva)

    if failures:
        print(f"FAIL: VSC P-mode DC power results missing baseMVA scaling for sn_mva={failures}.")
        return 1
    print("PASS: VSC P-mode DC power results match 10.0 MW setpoint across all sn_mva.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
