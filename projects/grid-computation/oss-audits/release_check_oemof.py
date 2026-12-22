#!/usr/bin/env python3
"""OEMOF-01 and OEMOF-02 against the released package (oemof.solph 0.6.7 from PyPI).

OEMOF-01. One bus, a fixed 100 MW demand for three hours and one source with
60 MW existing capacity, expandable at 500 per MW. The only difference between
the two runs is NonConvex operation. With existing capacity counted, both
should invest 40 MW.

OEMOF-02. A motoric GenericCHP configured as in the class docstring, with
custom_properties, including H_L_FG_share_min on the fuel flow. Count the
constraints built for the minimum flue gas loss (H_L_FG_min_def) and the
minimum heat restriction (Q_min_res) over 24 time steps.

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install oemof.solph==0.6.7 highspy

Exit status 0 when both observations match the recorded release behaviour.
"""
import sys

import pandas as pd
from oemof import solph

SOLVER = "highs"


def invest_case(nonconvex, hours=3):
    idx = pd.date_range("2026-01-01", periods=hours + 1, freq="h")
    es = solph.EnergySystem(timeindex=idx, infer_last_interval=False)
    bel = solph.buses.Bus(label="el")
    flow_kwargs = dict(
        nominal_capacity=solph.Investment(existing=60.0, maximum=100.0, ep_costs=500.0),
        variable_costs=10.0,
    )
    if nonconvex:
        flow_kwargs["min"] = 0.0
        flow_kwargs["nonconvex"] = solph.NonConvex()
    es.add(
        bel,
        solph.components.Source(label="plant", outputs={bel: solph.flows.Flow(**flow_kwargs)}),
        solph.components.Sink(label="demand", inputs={bel: solph.flows.Flow(
            nominal_capacity=100.0, fix=[1.0] * hours)}),
    )
    m = solph.Model(es)
    res = m.solve(solver=SOLVER)
    term = str(res.solver.termination_condition)
    blk = m.InvestNonConvexFlowBlock if nonconvex else m.InvestmentFlowBlock
    inv = sum(v.value for v in blk.invest.values())
    return term, float(inv)


def chp_counts(hours=24):
    idx = pd.date_range("2026-01-01", periods=hours + 1, freq="h")
    es = solph.EnergySystem(timeindex=idx, infer_last_interval=False)
    bel, bth, bgas = (solph.buses.Bus(label=x) for x in ("el", "th", "gas"))
    n = hours
    chp = solph.components.GenericCHP(
        label="motoric_chp",
        fuel_input={bgas: solph.flows.Flow(custom_properties={
            "H_L_FG_share_max": [0.18] * n, "H_L_FG_share_min": [0.41] * n})},
        electrical_output={bel: solph.flows.Flow(custom_properties={
            "P_max_woDH": [200.0] * n, "P_min_woDH": [100.0] * n,
            "Eta_el_max_woDH": [0.44] * n, "Eta_el_min_woDH": [0.40] * n})},
        heat_output={bth: solph.flows.Flow(custom_properties={"Q_CW_min": [0.0] * n})},
        beta=[0.0] * n,
        back_pressure=False,
    )
    es.add(bel, bth, bgas, chp,
           solph.components.Source(label="gas_src", outputs={bgas: solph.flows.Flow(variable_costs=30.0)}),
           solph.components.Sink(label="el_sink", inputs={bel: solph.flows.Flow(variable_costs=-60.0)}),
           solph.components.Sink(label="th_sink", inputs={bth: solph.flows.Flow()}))
    m = solph.Model(es)
    blk = m.GenericCHPBlock
    counts = {name: len(getattr(blk, name)) for name in
              ("H_L_FG_max_def", "Q_max_res", "H_L_FG_min_def", "Q_min_res")}
    return counts


def main():
    print(f"oemof.solph {solph.__version__}")
    ok = True

    print("\nOEMOF-01: 100 MW demand, 60 MW existing, Investment(maximum=100, ep_costs=500)")
    r = {nc: invest_case(nc) for nc in (False, True)}
    for nc, (term, inv) in r.items():
        print(f"  {'NonConvex' if nc else 'convex   '} operation: termination = {term}, new capacity = {inv:.3f} MW")
    ok &= abs(r[False][1] - 40.0) < 1e-6 and abs(r[True][1] - 100.0) < 1e-6

    print("\nOEMOF-02: motoric GenericCHP with custom_properties, 24 time steps")
    c = chp_counts()
    for k, v in c.items():
        print(f"  {k:<16} constraints built: {v}")
    ok &= c["H_L_FG_max_def"] == 24 and c["Q_max_res"] == 24 and c["H_L_FG_min_def"] == 0 and c["Q_min_res"] == 0

    print("\nrelease behaviour as recorded" if ok else "\nrelease behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
