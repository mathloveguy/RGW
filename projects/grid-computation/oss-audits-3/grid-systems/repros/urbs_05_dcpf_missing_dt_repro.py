"""Standalone reproducer for URBS-05: def_dc_power_flow_rule omits m.dt factor.

Pinned repo: tum-ens/urbs @ master 37487e67e905af3a21360f72c75be20c533ad9
Location: urbs/features/transmission.py:332-337

`res_transmission_input_by_capacity_rule` (line 359) bounds energy `e_tra_in <= m.dt * m.cap_tra`,
but `def_dc_power_flow_rule` equates `e_tra_in` directly to power `(dVa / 57.2958) * (1/x) * V^2`
without multiplying by `m.dt`. For `dt != 1`, DCPF flows are off by a factor of `1 / dt`.

Note: On unpatched HEAD, `urbs_01` (`m.tra_block_tuples`) crashes first; this reproducer
supplies `m.tra_block_tuples` in memory when absent so it directly checks line 333.
"""
import inspect
import os
import sys

URBS_REPO = os.environ.get("URBS_REPO", "/tmp/rgw_oss_3/grid-systems/urbs")
sys.path.insert(0, URBS_REPO)

import pyomo.environ as pyo
import urbs
import urbs.features.transmission as tr
import urbs.model as um


def maybe_shim_urbs_01():
    src = inspect.getsource(tr.add_transmission_dc)
    if "m.tra_block_tuples = " not in src:
        fixed_src = src.replace(
            "    m.tra_cap_unit =pyomo.Var(\n        m.tra_block_tuples,",
            "    m.tra_block_tuples = pyo_Set(within=m.stf*m.sit*m.sit*m.tra*m.com, initialize=[(stf,sit,sit_,tra,com) for (stf,sit,sit_,tra,com) in tuple(m.tra_block_dict.keys())])\n    m.tra_cap_unit = pyomo.Var(\n        m.tra_block_tuples,",
        )
        ns = dict(tr.__dict__)
        ns["pyo_Set"] = pyo.Set
        exec(fixed_src, ns)
        um.add_transmission_dc = ns["add_transmission_dc"]


def main() -> int:
    maybe_shim_urbs_01()
    data = urbs.read_input(os.path.join(URBS_REPO, "Input/single_year_example.xlsx"), year=2019)
    data = {k: v.copy() for k, v in data.items()}
    data["transmission"] = data["transmission"].copy()
    data["transmission"]["reactance"] = 0.1
    data["transmission"]["base_voltage"] = 380.0
    data["transmission"]["difflimit"] = 30.0
    m = urbs.create_model(data, dt=0.5, timesteps=range(0, 5))
    k0 = next(iter(m.def_dc_power_flow.keys()))
    expr = m.def_dc_power_flow[k0].expr
    # Evaluate RHS at voltage_angle[sin]=1.0, voltage_angle[sout]=0.0
    rhs_1deg = (1.0 / 57.2958) * (1.0 / 0.1) * (380.0 ** 2)
    m.voltage_angle[k0[0], k0[1], k0[2]].set_value(1.0)
    m.voltage_angle[k0[0], k0[1], k0[3]].set_value(0.0)
    m.e_tra_in[k0].set_value(0.0)
    actual_rhs = pyo.value(expr.args[1])
    expected_rhs = 0.5 * rhs_1deg
    print(f"dt=0.5: constraint={expr}")
    print(f"At dVa=1 deg: actual RHS={actual_rhs:.2f}, expected (with dt=0.5)={expected_rhs:.2f}")
    if abs(actual_rhs - expected_rhs) > 1e-2:
        print(f"FAIL: def_dc_power_flow_rule omits m.dt factor (off by {actual_rhs / expected_rhs:.2f}x at dt=0.5).")
        return 1
    print("PASS: def_dc_power_flow_rule scales linearly with m.dt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
