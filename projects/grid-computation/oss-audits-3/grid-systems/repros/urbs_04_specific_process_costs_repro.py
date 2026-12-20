"""Standalone reproducer for URBS-04: Start-up tuple crash in def_specific_process_costs_rule (+ Revenue/Purchase duplication).

Pinned repo: tum-ens/urbs @ master 37487e67e905af3a21360f72c75be20c533ad9
Location: urbs/model.py:939, 942, 946

1. Line 946: `m.start_up[(tm,) + stf, sit, pro]` raises
   `TypeError: can only concatenate tuple (not "int") to tuple` whenever `m.mode['onoff']`
   is True (should be `m.start_up[tm, stf, sit, pro]`).
2. Lines 939, 942: `Revenue` and `Purchase` copy system-wide `revenue_costs(m)` /
   `purchase_costs(m)` to every single process (25x inflation on `single_year_example.xlsx`:
   126,609,375 vs 5,064,375).
"""
import os
import sys

URBS_REPO = os.environ.get("URBS_REPO", "/tmp/rgw_oss_3/grid-systems/urbs")
sys.path.insert(0, URBS_REPO)

import pyomo.environ as pyo
import urbs


def main() -> int:
    base = urbs.read_input(os.path.join(URBS_REPO, "Input/single_year_example.xlsx"), year=2019)
    failed = False

    # Part 1: Revenue / Purchase duplication across all processes
    m_base = urbs.create_model(base, dt=1, timesteps=range(0, 5))
    pyo.SolverFactory("appsi_highs").solve(m_base)
    sys_pur = pyo.value(m_base.costs["Purchase"])
    pur_entries = [pyo.value(m_base.process_costs[k]) for k in m_base.process_costs if k[3] == "Purchase"]
    sum_pur = sum(pur_entries)
    print(f"System Purchase={sys_pur:.2f}, sum(process_costs[*, 'Purchase'])={sum_pur:.2f} ({len(pur_entries)} processes)")
    if sum_pur > 1e-6:
        print(f"FAIL (Purchase): duplicated {sum_pur / sys_pur:.1f}x across processes.")
        failed = True
    else:
        print("PASS (Purchase): process-level Purchase is 0.0 (commodity-site total stays in m.costs['Purchase']).")

    # Part 2: Start-up TypeError when m.mode['onoff'] is True
    d_su = {k: v.copy() for k, v in base.items()}
    d_su["process"] = d_su["process"].copy()
    d_su["process"]["min-fraction"] = 0.2
    d_su["process"]["start-up-cost"] = 100.0
    d_su["process"]["on-off"] = 1
    try:
        m_su = urbs.create_model(d_su, dt=1, timesteps=range(0, 5))
        print(f"PASS (Start-up): onoff model created cleanly (mode['onoff']={m_su.mode['onoff']}).")
    except TypeError as exc:
        print(f"FAIL (Start-up): TypeError in def_specific_process_costs_rule: {exc}")
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
