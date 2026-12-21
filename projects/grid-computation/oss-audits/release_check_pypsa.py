#!/usr/bin/env python3
"""PYPSA-01 and PYPSA-03 against the released package (pypsa 1.4.0 from PyPI), plus context for PYPSA-02.

PYPSA-01 (default statistic only; no bus_carrier filtering or allocation).
One gas Process converts fuel to electricity at 55% (rate0 = -1/0.55,
rate1 = 1) with a marginal cost of 6 per unit of its dispatch variable p.
Compare n.statistics.opex() for that Process with marginal_cost * p, the term
that enters the objective, and with the solved objective itself.

PYPSA-03 (transformer losses only; rolling windows are a separate question).
Generator at 380 kV, transformer to 110 kV, line to a 110 kV load, solved
with transmission_losses=3. For each branch compare p0 + p1 after the solve
with the solved loss variable, and check that generation minus load equals
the summed losses.

PYPSA-02 context. The finding concerns Store.cycles_max on the development
branch. Report whether this release defines that attribute, and how it
counts the comparable generator budget e_sum_max across investment periods:
two periods of four unit-weight snapshots, period years [10, 10], a cheap
generator with e_sum_max = 60 MWh and a 10 MW load.

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install pypsa==1.4.0 highspy

Exit status 0 when all three observations match the recorded release behaviour.
"""
import sys

import numpy as np
import pandas as pd
import pypsa


def opex_case():
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2026-01-01", periods=3, freq="h"))
    n.add("Bus", "gas", carrier="gas")
    n.add("Bus", "el", carrier="AC")
    n.add("Generator", "gas_supply", bus="gas", p_nom=1000.0, marginal_cost=30.0)
    n.add("Process", "ccgt", bus0="gas", bus1="el", rate0=-1.0 / 0.55, rate1=1.0,
          p_nom=200.0, marginal_cost=6.0)
    n.add("Load", "demand", bus="el", p_set=100.0)
    status, cond = n.optimize(log_to_console=False)
    assert (status, cond) == ("ok", "optimal"), (status, cond)
    p = n.c["Process"].dynamic["p"]["ccgt"]
    w = n.snapshot_weightings.objective
    reference = float((6.0 * p * w).sum())
    fuel = float((30.0 * n.c["Generator"].dynamic["p"]["gas_supply"] * w).sum())
    stat = n.statistics.opex()
    reported = float(stat.xs("Process", level=0).sum())
    return {"p": float(p.sum()), "reference": reference, "reported": reported,
            "objective": float(n.objective), "fuel": fuel,
            "p0": float(n.c["Process"].dynamic["p0"]["ccgt"].sum())}


def loss_case():
    n = pypsa.Network()
    n.set_snapshots(pd.date_range("2026-01-01", periods=2, freq="h"))
    n.add("Bus", "hv", v_nom=380.0)
    n.add("Bus", "mv", v_nom=110.0)
    n.add("Bus", "load", v_nom=110.0)
    n.add("Generator", "g", bus="hv", p_nom=500.0, marginal_cost=10.0)
    n.add("Transformer", "t", bus0="hv", bus1="mv", s_nom=400.0, x=0.1, r=0.01, model="t")
    n.add("Line", "l", bus0="mv", bus1="load", s_nom=400.0, x=4.0, r=2.0)
    n.add("Load", "d", bus="load", p_set=[150.0, 250.0])
    status, cond = n.optimize(transmission_losses=3, log_to_console=False)
    assert (status, cond) == ("ok", "optimal"), (status, cond)
    out = {}
    for c in ("Line", "Transformer"):
        name = n.c[c].static.index[0]
        ports = n.c[c].dynamic["p0"][name] + n.c[c].dynamic["p1"][name]
        loss = n.model[f"{c}-loss"].solution.to_pandas()
        loss = loss[name] if isinstance(loss, pd.DataFrame) else loss
        out[c] = (float(ports.sum()), float(loss.sum()))
    gen = float(n.c["Generator"].dynamic["p"]["g"].sum())
    load = float(n.c["Load"].dynamic["p"]["d"].sum())
    out["gen_minus_load"] = gen - load
    return out


def budget_case():
    n = pypsa.Network()
    n.set_snapshots(pd.MultiIndex.from_product([[2030, 2040], range(4)], names=["period", "timestep"]))
    n.investment_periods = [2030, 2040]
    n.investment_period_weightings["years"] = [10, 10]
    n.add("Bus", "b")
    n.add("Load", "d", bus="b", p_set=10)
    n.add("Generator", "cheap", bus="b", p_nom=10, marginal_cost=1, e_sum_max=60, build_year=2030, lifetime=100)
    n.add("Generator", "dear", bus="b", p_nom=10, marginal_cost=100, build_year=2030, lifetime=100)
    status, cond = n.optimize(multi_investment_periods=True, log_to_console=False)
    assert (status, cond) == ("ok", "optimal"), (status, cond)
    p = n.c["Generator"].dynamic["p"]["cheap"]
    years = n.investment_period_weightings["years"].reindex(p.index.get_level_values("period")).to_numpy()
    has_cycles = "cycles_max" in n.c["Store"].static.columns
    return has_cycles, float(p.sum()), float((p.to_numpy() * years).sum())


def main():
    print(f"pypsa {pypsa.__version__}")
    ok = True

    r = opex_case()
    print("\nPYPSA-01: Process at 55% efficiency, marginal_cost 6 on p, 100 MW for 3 h")
    print(f"  sum p = {r['p']:.3f}; sum p0 = {r['p0']:.3f}")
    print(f"  marginal_cost * p = {r['reference']:.3f}; n.statistics.opex() for Process = {r['reported']:.3f} "
          f"(ratio {r['reported'] / r['reference']:.4f}, 1/0.55 = {1 / 0.55:.4f})")
    print(f"  objective = {r['objective']:.3f} = fuel {r['fuel']:.3f} + Process {r['objective'] - r['fuel']:.3f}")
    ok &= np.isclose(r["objective"] - r["fuel"], r["reference"]) and np.isclose(
        abs(r["reported"]) / r["reference"], 1 / 0.55)

    s = loss_case()
    print("\nPYPSA-03: 380/110 kV transformer and a 110 kV line, transmission_losses=3")
    for c in ("Line", "Transformer"):
        ports, loss = s[c]
        print(f"  {c:<11} sum(p0 + p1) = {ports:.6f}; solved loss = {loss:.6f}")
    total_loss = s["Line"][1] + s["Transformer"][1]
    print(f"  generation - load = {s['gen_minus_load']:.6f}; solved line + transformer loss = {total_loss:.6f}")
    ok &= (np.isclose(s["Line"][0], s["Line"][1]) and abs(s["Transformer"][0]) < 1e-9
           and s["Transformer"][1] > 1e-3 and np.isclose(s["gen_minus_load"], total_loss))

    has_cycles, modelled, weighted = budget_case()
    print("\nPYPSA-02 context: investment-period weighting of energy budgets")
    print(f"  Store defines cycles_max: {has_cycles}")
    print(f"  e_sum_max 60 MWh; cheap output over modelled snapshots = {modelled:.3f}, "
          f"weighted by period years = {weighted:.3f}")
    ok &= (not has_cycles) and np.isclose(modelled, 60.0) and np.isclose(weighted, 600.0)

    print("\nrelease behaviour as recorded" if ok else "\nrelease behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
