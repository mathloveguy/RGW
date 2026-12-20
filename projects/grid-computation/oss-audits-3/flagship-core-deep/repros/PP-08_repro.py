"""Reproducer for PP-08: ward_generation.py divides p.u. shunt admittance by vm_pu**2."""
import copy
import sys

from pandapower.create import create_buses, create_ext_grid, create_lines, create_shunt
from pandapower.grid_equivalents import get_equivalent
from pandapower.network import pandapowerNet
from pandapower.run import runpp


def build_passive_net():
    net = pandapowerNet(name="pp08_passive")
    create_buses(net, 4, 110.0)
    create_ext_grid(net, 0, vm_pu=0.90)
    params = {"r_ohm_per_km": 0.1, "x_ohm_per_km": 0.4, "c_nf_per_km": 0, "max_i_ka": 1}
    create_lines(net, 0, 1, 10.0, line_params=params)
    create_lines(net, 0, 3, 10.0, line_params=params)
    create_lines(net, 1, 2, 10.0, line_params=params)
    create_lines(net, 3, 2, 10.0, line_params=params)
    create_shunt(net, 2, q_mvar=-40.0, p_mw=10.0)
    runpp(net)
    return net


def main() -> int:
    net = build_passive_net()
    eq_w = get_equivalent(net, eq_type="ward", boundary_buses=[1, 3], internal_buses=[0], adapt_va_degree=True)
    eq_x = get_equivalent(net, eq_type="xward", boundary_buses=[1, 3], internal_buses=[0], adapt_va_degree=True)

    ps_w = float(eq_w.ward["ps_mw"].abs().max())
    qs_w = float(eq_w.ward["qs_mvar"].abs().max())
    ps_x = float(eq_x.xward["ps_mw"].abs().max())

    net_hi = copy.deepcopy(net)
    net_hi.ext_grid.loc[0, "vm_pu"] = 1.10
    runpp(net_hi)
    eq_w_hi = copy.deepcopy(eq_w)
    eq_w_hi.ext_grid.loc[0, "vm_pu"] = 1.10
    runpp(eq_w_hi)
    dp = float(eq_w_hi.res_ext_grid.at[0, "p_mw"] - net_hi.res_ext_grid.at[0, "p_mw"])
    dq = float(eq_w_hi.res_ext_grid.at[0, "q_mvar"] - net_hi.res_ext_grid.at[0, "q_mvar"])

    print(f"ward max|ps_mw|={ps_w:.6f}, max|qs_mvar|={qs_w:.6f} (expected 0 on passive external net)")
    print(f"xward max|ps_mw|={ps_x:.6f} (expected 0 on passive external net)")
    print(f"at V0=1.10 p.u.: delta_P={dp:.6f} MW, delta_Q={dq:.6f} Mvar")
    if ps_w > 1e-6 or qs_w > 1e-6 or ps_x > 1e-6 or abs(dp) > 1e-6 or abs(dq) > 1e-6:
        print("FAIL: ward/xward shunt admittance divided by vm_pu**2.")
        return 1
    print("PASS: ward/xward shunt admittance matches Schur complement.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
