"""Standalone reproducer for VERAGRID-01: Cost0, startup_cost, and shut_down_cost missing / Sbase scaling.

Pinned repo: SanPen/VeraGrid @ master a46603c099c7d8303f79ad83bae6b7233e42c6cd
Locations:
- src/VeraGridEngine/Simulations/OPF/Formulations/Linear/linear_opf_generation.py:176, 178, 181, 184
- src/VeraGridEngine/Simulations/OPF/Formulations/Linear/linear_opf_storage_and_loads.py:92, 95, 130, 175

In VeraGrid's Linear OPF, `gen_vars.p` is in per-unit (`MW / Sbase`), so the objective
is scaled by `1 / Sbase` (`cost_1 * p_pu`, with `GenerationVars.get_values` multiplying
`cost` back by `Sbase`). However, `cost_0`, `startup_cost`, and `shut_down_cost` are added
without dividing by `Sbase`, inflating them by `Sbase` (100x at default `Sbase=100` MVA)
and flipping Unit Commitment decisions. Compare `ac_opf_derivatives.py:477` and
`ac_opf_problem.py:1249`, where `c0` is in absolute currency alongside `c1 * Pg * Sbase`.
"""
import sys
import numpy as np
import pandas as pd
import VeraGridEngine.api as gce
from VeraGridEngine.enumerations import OpfDispatchMode, MIPSolvers
from VeraGridEngine.Simulations.OPF.Formulations.Linear.linear_opf_ts import run_linear_opf_ts


def solve_uc(sbase: float):
    grid = gce.MultiCircuit(Sbase=sbase)
    bus = gce.Bus("B1", is_slack=True)
    grid.add_bus(bus)
    # G1 true cost at 50 MW: 100 + 10 * 50 = 600 EUR (MUST be chosen)
    # G2 true cost at 50 MW:   0 + 25 * 50 = 1250 EUR
    grid.add_generator(bus, gce.Generator("G1_cheap", Pmax=100.0, Cost0=100.0, Cost=10.0))
    grid.add_generator(bus, gce.Generator("G2_expensive", Pmax=100.0, Cost0=0.0, Cost=25.0))
    grid.add_load(bus, gce.Load("L1", P=50.0))
    grid.format_profiles(pd.date_range("2025-01-01", periods=1, freq="1h"))
    vars_v, _ = run_linear_opf_ts(
        grid,
        time_indices=np.array([0]),
        dispatch_mode=OpfDispatchMode.UnitCommitment,
        solver_type=MIPSolvers.HIGHS,
    )
    return vars_v


def main() -> int:
    v100 = solve_uc(100.0)
    v1 = solve_uc(1.0)
    p100 = v100.gen_vars.p[0]
    p1 = v1.gen_vars.p[0]
    c100 = v100.gen_vars.cost[0]
    c1 = v1.gen_vars.cost[0]
    print(f"Sbase=100.0 MVA: p={p100} MW, reported_cost={c100} EUR, fobj={v100.fobj_value}")
    print(f"Sbase=  1.0 MVA: p={p1} MW, reported_cost={c1} EUR, fobj={v1.fobj_value}")

    # Also check non-UC snapshot Cost0 scaling
    g_snap = gce.MultiCircuit(Sbase=100.0)
    b = gce.Bus("B1", is_slack=True)
    g_snap.add_bus(b)
    g_snap.add_generator(b, gce.Generator("G1", Pmax=100.0, Cost0=5.0, Cost=10.0))
    g_snap.add_load(b, gce.Load("L1", P=50.0))
    vs, _ = run_linear_opf_ts(g_snap, time_indices=None, solver_type=MIPSolvers.HIGHS)
    print(f"Snapshot (Sbase=100, Cost0=5, Cost=10, P=50): reported_cost={vs.gen_vars.cost[0, 0]:.2f} EUR (expected 505.00 EUR)")

    if not np.allclose(p100, [50.0, 0.0], atol=1e-4) or not np.isclose(vs.gen_vars.cost[0, 0], 505.0, atol=1e-4):
        print("FAIL: unscaled Cost0 flipped UC dispatch (G2 @ 1250 EUR chosen over G1 @ 600 EUR) and inflated snapshot Cost0 by Sbase.")
        return 1
    print("PASS: UC dispatch and Cost0 reporting are invariant to Sbase.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
