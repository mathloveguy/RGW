#!/usr/bin/env python3
"""Standard IEEE 14-bus AC + 2-terminal HVDC corridor benchmark for PP-04.

Attaches a 200 MW P-mode VSC HVDC link across buses 0 and 13 of pandapower's
built-in `case14()` (`sn_mva=100.0` default) to separate reported `res_vsc`
distortion from internal AC/DC DC-power-flow angles and line flows.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def run_benchmark(repo: Path) -> dict:
    sys.path.insert(0, str(repo))
    from pandapower.create import create_buses_dc, create_lines_dc_from_parameters, create_vsc
    from pandapower.network import pandapowerNet
    from pandapower.networks.power_system_test_cases import case14
    from pandapower.run import rundcpp

    net = case14()
    if "vsc" in net and net["vsc"].empty:
        net["vsc"] = pandapowerNet(name="schema_tmp")["vsc"].copy()
    if "bus_dc" in net and net["bus_dc"].empty:
        net["bus_dc"] = pandapowerNet(name="schema_tmp")["bus_dc"].copy()
    if "line_dc" in net and net["line_dc"].empty:
        net["line_dc"] = pandapowerNet(name="schema_tmp")["line_dc"].copy()
    b_dc0, b_dc1 = create_buses_dc(net, 2, vn_kv=500.0)
    create_lines_dc_from_parameters(
        net, [b_dc0], [b_dc1], length_km=250.0, r_ohm_per_km=0.015, max_i_ka=2.0
    )
    # 200 MW HVDC transfer from bus 0 (slack side) to bus 13 (load side).
    create_vsc(
        net, bus=0, bus_dc=b_dc0, r_ohm=0.0, x_ohm=0.1, r_dc_ohm=0.0,
        control_mode_ac="vm_pu", control_value_ac=1.0,
        control_mode_dc="vm_pu", control_value_dc=1.0,
    )
    create_vsc(
        net, bus=13, bus_dc=b_dc1, r_ohm=0.0, x_ohm=0.1, r_dc_ohm=0.0,
        control_mode_ac="vm_pu", control_value_ac=1.0,
        control_mode_dc="p_mw", control_value_dc=200.0,
    )
    rundcpp(net)
    return {
        "sn_mva": float(net.sn_mva),
        "vsc0_p_mw": float(net.res_vsc.at[0, "p_mw"]),
        "vsc0_p_dc_mw": float(net.res_vsc.at[0, "p_dc_mw"]),
        "vsc1_p_mw": float(net.res_vsc.at[1, "p_mw"]),
        "vsc1_p_dc_mw": float(net.res_vsc.at[1, "p_dc_mw"]),
        "dc_line_p_from_mw": float(net.res_line_dc.at[0, "p_from_mw"]),
        "bus13_va_degree": float(net.res_bus.at[13, "va_degree"]),
        "ac_line0_p_from_mw": float(net.res_line.at[0, "p_from_mw"]),
        "ac_max_line_loading_mw": float(net.res_line["p_from_mw"].abs().max()),
        "ac_sum_abs_line_mw": float(net.res_line["p_from_mw"].abs().sum()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(args.repo), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
