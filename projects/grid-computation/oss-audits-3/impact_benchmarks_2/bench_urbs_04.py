#!/usr/bin/env python3
"""Realistic 168-h (1-week) benchmark on urbs's own single_year_example.xlsx for URBS-04.

Runs `urbs`'s bundled multi-site, multi-commodity `Input/single_year_example.xlsx`
with `timesteps=range(0, 169)` (168 h) via `appsi_highs`, comparing:
- `m.costs['Purchase']` (true system purchase cost)
- `sum(m.process_costs)` `Purchase` and `Revenue` across all process tuples
  (duplicated across every process on unpatched HEAD!)
- `total_cost` objective.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pyomo.environ as pyo


def run_benchmark(repo: Path, n_hours: int = 168) -> dict:
    import urbs

    input_file = str(repo / "Input" / "single_year_example.xlsx")
    data = urbs.read_input(input_file, year=2019)
    timesteps = range(0, n_hours + 1)
    m = urbs.create_model(data, dt=1.0, timesteps=timesteps)
    solver = pyo.SolverFactory("appsi_highs")
    res = solver.solve(m)
    assert res.solver.termination_condition == pyo.TerminationCondition.optimal

    true_purchase = float(pyo.value(m.costs["Purchase"]))
    true_revenue = float(pyo.value(m.costs["Revenue"]))
    # Extract exact process-level Purchase/Revenue entries written by process_costs
    pro_purchase = sum(
        float(pyo.value(m.process_costs[k]))
        for k in m.process_costs
        if k[-1] == "Purchase"
    )
    pro_revenue = sum(
        float(pyo.value(m.process_costs[k]))
        for k in m.process_costs
        if k[-1] == "Revenue"
    )
    n_pro_tuples = sum(1 for k in m.process_costs if k[-1] == "Purchase")
    # Also sum total system cost from m.costs vs sum(process_costs)
    obj_comp = next(m.component_data_objects(pyo.Objective, active=True))
    total_obj = float(pyo.value(obj_comp))
    sum_all_costs = sum(float(pyo.value(m.costs[k])) for k in m.costs)
    sum_all_process_costs = sum(float(pyo.value(m.process_costs[k])) for k in m.process_costs)
    return {
        "n_hours": n_hours,
        "n_process_tuples": n_pro_tuples,
        "objective_total_cost": total_obj,
        "sum_m_costs": sum_all_costs,
        "sum_m_process_costs": sum_all_process_costs,
        "system_purchase_cost": true_purchase,
        "sum_process_purchase_cost": pro_purchase,
        "purchase_inflation_ratio": (pro_purchase / true_purchase) if true_purchase else 0.0,
        "system_revenue_cost": true_revenue,
        "sum_process_revenue_cost": pro_revenue,
        "revenue_inflation_ratio": (pro_revenue / true_revenue) if true_revenue else 0.0,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--hours", type=int, default=168)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(args.repo, n_hours=args.hours), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
