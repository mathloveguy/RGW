#!/usr/bin/env python3
"""Standalone reproducer for PP-09 (regression of merged PR #3175 on develop).

Merged PR #3175 (2026-10-05, fixing closed issue #3105) added `/ baseMVA` and
`* baseMVA` conversions for `DC_PD`, `DC_IF`, and `DC_IT` in
`pandapower/pf/run_dc_pf.py` and `pandapower/pypower/newtonpf.py`, but all five
lines are absent on `develop @ 9860f086` (no regression test was added):
- `pandapower/pf/run_dc_pf.py:108`: `-bus_dc[:, DC_PD]` (omits `/ baseMVA`)
- `pandapower/pf/run_dc_pf.py:156-157`: `DC_IF`/`DC_IT` omit `/ baseMVA`
- `pandapower/pypower/newtonpf.py:286`: `-bus_dc[..., DC_PD]` (omits `/ baseMVA`)
- `pandapower/pypower/newtonpf.py:861`: `bus_dc[..., DC_PD] = Pbus_dc` (omits `* baseMVA`)

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import math
import sys

from pandapower import pandapowerNet
from pandapower.create import (
    create_bus,
    create_bus_dc,
    create_ext_grid,
    create_line_dc_from_parameters,
    create_line_from_parameters,
    create_load,
    create_load_dc,
    create_source_dc,
)
from pandapower.run import rundcpp, runpp


def build_dc_load_net(sn_mva: float, p_dc_mw: float = 10.0) -> pandapowerNet:
    net = pandapowerNet(name="pp09_repro", sn_mva=sn_mva)
    create_bus(net, 380.0)
    create_bus(net, 380.0)
    create_ext_grid(net, bus=0, vm_pu=1.0)
    create_load(net, bus=1, p_mw=15.0)
    create_line_from_parameters(net, 0, 1, 1.0, 0.0487, 0.13823, 160.0, 0.664)
    create_bus_dc(net, 380.0, "DC0")
    create_bus_dc(net, 380.0, "DC1")
    create_line_dc_from_parameters(net, 0, 1, length_km=10.0, r_ohm_per_km=0.0212, max_i_ka=0.963)
    create_source_dc(net, bus_dc=0, vm_pu=1.0)
    create_load_dc(net, bus_dc=1, p_dc_mw=p_dc_mw)
    return net


def main() -> int:
    failed = False
    sn = 100.0
    p_load = 10.0
    expected_i_ka = p_load / 380.0

    # 1. rundcpp
    net_dc = build_dc_load_net(sn_mva=sn, p_dc_mw=p_load)
    rundcpp(net_dc)
    p_from_dc = float(net_dc.res_line_dc.at[0, "p_from_mw"])
    i_from_dc = float(net_dc.res_line_dc.at[0, "i_from_ka"])
    ok_dc = math.isclose(p_from_dc, p_load, rel_tol=1e-6) and math.isclose(i_from_dc, expected_i_ka, rel_tol=1e-4)
    print(
        f"rundcpp (sn_mva={sn}, load_dc={p_load} MW): "
        f"p_from_mw={p_from_dc:.4f} (expected {p_load:.4f}), "
        f"i_from_ka={i_from_dc:.6f} (expected {expected_i_ka:.6f}) -> {'OK' if ok_dc else 'FAIL'}"
    )
    if not ok_dc:
        failed = True

    # 2. runpp
    net_ac = build_dc_load_net(sn_mva=sn, p_dc_mw=p_load)
    try:
        runpp(net_ac)
        p_from_ac = float(net_ac.res_line_dc.at[0, "p_from_mw"])
        i_from_ac = float(net_ac.res_line_dc.at[0, "i_from_ka"])
        p_src_ac = float(net_ac.res_source_dc.at[0, "p_dc_mw"])
        # Small positive line loss (~0.000147 MW) means p_from_mw ~= p_src_ac ~= 10.00 MW
        ok_ac = (
            math.isclose(p_from_ac, p_load, rel_tol=1e-3)
            and math.isclose(p_src_ac, p_load, rel_tol=1e-3)
            and math.isclose(i_from_ac, expected_i_ka, rel_tol=1e-3)
            and math.isclose(p_from_ac, p_src_ac, rel_tol=1e-6)
        )
        print(
            f"runpp   (sn_mva={sn}, load_dc={p_load} MW): "
            f"p_from_mw={p_from_ac:.6f} (expected ~{p_load:.4f}), "
            f"i_from_ka={i_from_ac:.6f} (expected ~{expected_i_ka:.6f}), "
            f"source_dc.p_dc_mw={p_src_ac:.6f} -> {'OK' if ok_ac else 'FAIL'}"
        )
        if not ok_ac:
            failed = True
    except Exception as exc:
        print(f"runpp   (sn_mva={sn}, load_dc={p_load} MW): FAIL {type(exc).__name__}: {exc}")
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
