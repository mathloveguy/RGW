"""Standalone reproducer for URBS-03: specific_transmission_cost ignores TP/DC split.

Pinned repo: tum-ens/urbs @ master 37487e67e905af3a21360f72c75be20c533ad9
Location: urbs/features/transmission.py:459-469

Unlike `transmission_cost()` (lines 422-432), `specific_transmission_cost()` unconditionally
adds `m.e_tra_in + m.e_tra_abs` for every transmission line when `m.mode['dpf']` is True:
- Mixed TP+DC models crash with `KeyError` because `e_tra_abs` is only indexed on `m.tra_tuples_dc`.
- Pure DC lines report `2 * e_tra_in` on positive flows and `0` on negative flows.

Note: On unpatched HEAD, `urbs_01` (`m.tra_block_tuples`) crashes first; this reproducer
supplies `m.tra_block_tuples` in memory when absent so it directly exercises line 465.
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
    base = urbs.read_input(os.path.join(URBS_REPO, "Input/single_year_example.xlsx"), year=2019)

    # Case A: Mixed TP + DC -> KeyError on e_tra_abs
    d_mix = {k: v.copy() for k, v in base.items()}
    d_mix["transmission"] = d_mix["transmission"].copy()
    d_mix["transmission"]["reactance"] = float("nan")
    d_mix["transmission"]["base_voltage"] = float("nan")
    d_mix["transmission"]["difflimit"] = float("nan")
    d_mix["transmission"].loc[d_mix["transmission"].index[0], ["reactance", "base_voltage", "difflimit"]] = [0.1, 380.0, 30.0]
    try:
        m_mix = urbs.create_model(d_mix, dt=1, timesteps=range(0, 5))
    except KeyError as exc:
        print(f"FAIL (mixed TP+DC): KeyError in def_specific_transmission_cost: {exc}")
        return 1

    # Case B: Pure DC constraint expression check
    d_dc = {k: v.copy() for k, v in base.items()}
    d_dc["transmission"] = d_dc["transmission"].copy()
    d_dc["transmission"]["reactance"] = 0.1
    d_dc["transmission"]["base_voltage"] = 380.0
    d_dc["transmission"]["difflimit"] = 30.0
    d_dc["transmission"]["var-cost"] = 10.0
    m_dc = urbs.create_model(d_dc, dt=1, timesteps=range(0, 5))
    k0 = next(iter(m_dc.tra_tuples_dc))
    expr = str(m_dc.def_specific_transmission_cost[k0 + ("Variable",)].expr)
    if "e_tra_in[" in expr and "e_tra_abs[" in expr:
        print(f"FAIL (pure DC): specific_transmission_cost mixes e_tra_in + e_tra_abs: {expr}")
        return 1
    print(f"PASS: mixed TP+DC built ({len(m_mix.tra_tuples_tp)} TP, {len(m_mix.tra_tuples_dc)} DC) and pure DC Variable uses e_tra_abs only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
