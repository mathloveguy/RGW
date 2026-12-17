#!/usr/bin/env python3
"""Reproducer for Bug 1 in oemof/oemof-solph:
InvestNonConvexFlowBlock ignores Investment.existing (and multi-period
relevant_periods) in status_nominal linearization and gradient limits.

Realistic planning case (24-hour regional electricity dispatch & expansion):
- Case A (Brownfield CCGT + Coal grid, 24 h):
    Existing 60 MW gas CCGT (variable_costs=45 EUR/MWh, 0.38 tCO2/MWh_el,
    min part-load 40%, startup_costs=1500 EUR, ramp limit 25%/h, expandable
    up to +80 MW at ep_costs=1200 EUR/MW-day) competes against an existing
    100 MW coal fleet (variable_costs=70 EUR/MWh, 0.90 tCO2/MWh_el) serving
    a 24 h load of 1,560 MWh (55-75 MW).
    Because InvestNonConvexFlowBlock omits `existing` from `status_nominal`,
    the optimizer treats the existing 60 MW CCGT as 0 MW available unless
    paid for as brand-new capacity (1200 EUR/MW > 24h fuel spread 600 EUR/MW),
    so it completely abandons the existing clean CCGT and burns 100% coal!
- Case B (Forced redundant capacity expansion, 24 h):
    Peak demand 100 MW supplied by existing 60 MW CCGT (expandable up to
    +100 MW at ep_costs=500 EUR/MW-day). Expected new build = 40 MW; unpatched
    HEAD forces 100 MW of brand-new build (+60 MW / +150% phantom CAPEX).

Usage:
    python repro_oemof_01_invest_nonconvex_existing.py            # confirms bug on unpatched HEAD
    python repro_oemof_01_invest_nonconvex_existing.py --verify-fix  # verifies fix after patching
"""

import argparse
import sys

import pandas as pd

from oemof import solph


EF_CCGT = 0.38  # tCO2 / MWh_el
EF_COAL = 0.90  # tCO2 / MWh_el


def run_case_a_brownfield_dispatch(solver="highs"):
    """Existing 60 MW clean CCGT (expandable) vs existing 100 MW coal."""
    # 24-hour realistic load profile: 12 off-peak hrs at 55 MW, 12 peak hrs at 75 MW
    # Total energy = 12*55 + 12*75 = 1,560 MWh/day.
    load_mw = [55.0] * 12 + [75.0] * 12
    ti = pd.date_range("2025-01-15", periods=len(load_mw) + 1, freq="h")
    es = solph.EnergySystem(timeindex=ti, infer_last_interval=False)

    bel = solph.Bus(label="electricity")
    demand = solph.components.Sink(
        label="demand",
        inputs={bel: solph.Flow(nominal_capacity=1, fix=load_mw)},
    )
    ccgt = solph.components.Source(
        label="ccgt_existing_plus_expand",
        outputs={
            bel: solph.Flow(
                nominal_capacity=solph.Investment(
                    existing=60.0,
                    maximum=80.0,
                    ep_costs=1200.0,
                    nonconvex=False,
                ),
                minimum=0.4,
                variable_costs=45.0,
                nonconvex=solph.NonConvex(
                    startup_costs=1500.0,
                    positive_gradient_limit=0.25,
                ),
            )
        },
    )
    coal = solph.components.Source(
        label="coal_existing",
        outputs={
            bel: solph.Flow(
                nominal_capacity=100.0,
                variable_costs=70.0,
            )
        },
    )
    es.add(bel, demand, ccgt, coal)

    model = solph.Model(es)
    res = model.solve(solver=solver)

    ccgt_gen = float(res["flow"][(ccgt, bel)].sum())
    coal_gen = float(res["flow"][(coal, bel)].sum())
    ccgt_invest = float(res["invest"][(ccgt, bel)].iloc[0])
    total_cost = float(res.solver["objective"])
    total_co2 = ccgt_gen * EF_CCGT + coal_gen * EF_COAL

    return {
        "demand_mwh": sum(load_mw),
        "ccgt_invest_mw": ccgt_invest,
        "ccgt_gen_mwh": ccgt_gen,
        "coal_gen_mwh": coal_gen,
        "total_cost_eur": total_cost,
        "total_co2_t": total_co2,
    }


def run_case_b_forced_overbuild(solver="highs"):
    """Peak 100 MW with existing 60 MW CCGT expandable up to +100 MW."""
    load_mw = [60.0, 80.0, 100.0, 70.0]
    ti = pd.date_range("2025-01-15", periods=len(load_mw) + 1, freq="h")
    es = solph.EnergySystem(timeindex=ti, infer_last_interval=False)

    bel = solph.Bus(label="electricity")
    demand = solph.components.Sink(
        label="demand",
        inputs={bel: solph.Flow(nominal_capacity=1, fix=load_mw)},
    )
    ccgt = solph.components.Source(
        label="ccgt",
        outputs={
            bel: solph.Flow(
                nominal_capacity=solph.Investment(
                    existing=60.0,
                    maximum=100.0,
                    ep_costs=500.0,
                    nonconvex=False,
                ),
                minimum=0.4,
                variable_costs=45.0,
                nonconvex=solph.NonConvex(startup_costs=1500.0),
            )
        },
    )
    es.add(bel, demand, ccgt)

    model = solph.Model(es)
    res = model.solve(solver=solver)

    return {
        "invest_mw": float(res["invest"][(ccgt, bel)].iloc[0]),
        "capex_eur": float(res["invest"][(ccgt, bel)].iloc[0]) * 500.0,
        "total_cost_eur": float(res.solver["objective"]),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    parser.add_argument("--solver", default="highs")
    args = parser.parse_args()

    a = run_case_a_brownfield_dispatch(solver=args.solver)
    b = run_case_b_forced_overbuild(solver=args.solver)

    # Analytical true optimal for Case A (existing 60 MW CCGT available):
    # CCGT runs 55 MW (12h) + 60 MW (12h) = 1,380 MWh; coal supplies 15 MW * 12h = 180 MWh.
    # Startup at t=0: 1,500 EUR (initial_status=0).
    # True cost = 1380*45 + 180*70 + 1500 = 62,100 + 12,600 + 1,500 = 76,200 EUR/day.
    # True CO2  = 1380*0.38 + 180*0.90 = 524.4 + 162.0 = 686.4 tCO2/day.
    # Buggy unpatched optimum: CCGT=0 MWh, coal=1,560 MWh -> 109,200 EUR/day, 1,404.0 tCO2/day.
    true_a_ccgt_mwh = 1380.0
    true_a_coal_mwh = 180.0
    true_a_cost = 76200.0
    true_a_co2 = 686.4

    # Analytical true optimal for Case B: invest = 40 MW (not 100 MW), CAPEX = 20,000 EUR.
    true_b_invest = 40.0
    true_b_capex = 20000.0

    print("=== Bug 1: InvestNonConvexFlowBlock ignores Investment.existing ===")
    print("[Case A: 24h Brownfield Grid (60 MW existing CCGT vs 100 MW coal)]")
    print(f"  CCGT new invest  : {a['ccgt_invest_mw']:.2f} MW (true optimal: 0.00 MW)")
    print(f"  CCGT generation  : {a['ccgt_gen_mwh']:.2f} MWh (true optimal: {true_a_ccgt_mwh:.2f} MWh)")
    print(f"  Coal generation  : {a['coal_gen_mwh']:.2f} MWh (true optimal: {true_a_coal_mwh:.2f} MWh)")
    print(
        f"  Total cost       : {a['total_cost_eur']:.2f} EUR/day "
        f"(true optimal: {true_a_cost:.2f} EUR/day; "
        f"distortion: {a['total_cost_eur'] - true_a_cost:+.2f} EUR/day)"
    )
    print(
        f"  Total CO2        : {a['total_co2_t']:.2f} tCO2/day "
        f"(true optimal: {true_a_co2:.2f} tCO2/day; "
        f"distortion: {a['total_co2_t'] - true_a_co2:+.2f} tCO2/day, "
        f"{(a['total_co2_t'] - true_a_co2) / true_a_co2 * 100:+.1f}%)"
    )
    print("[Case B: Peak 100 MW with 60 MW existing CCGT]")
    print(
        f"  New build invest : {b['invest_mw']:.2f} MW "
        f"(true optimal: {true_b_invest:.2f} MW; "
        f"phantom overbuild: {b['invest_mw'] - true_b_invest:+.2f} MW, "
        f"{(b['invest_mw'] - true_b_invest) / true_b_invest * 100:+.1f}%)"
    )
    print(
        f"  New build CAPEX  : {b['capex_eur']:.2f} EUR "
        f"(true optimal: {true_b_capex:.2f} EUR; "
        f"distortion: {b['capex_eur'] - true_b_capex:+.2f} EUR)"
    )

    if args.verify_fix:
        assert abs(a["ccgt_invest_mw"] - 0.0) < 1e-4, a
        assert abs(a["ccgt_gen_mwh"] - true_a_ccgt_mwh) < 1e-3, a
        assert abs(a["coal_gen_mwh"] - true_a_coal_mwh) < 1e-3, a
        assert abs(a["total_cost_eur"] - true_a_cost) < 1e-2, a
        assert abs(a["total_co2_t"] - true_a_co2) < 1e-2, a
        assert abs(b["invest_mw"] - true_b_invest) < 1e-4, b
        assert abs(b["capex_eur"] - true_b_capex) < 1e-2, b
        print("VERIFIED FIX: existing capacity properly accounted for in both cases.")
        return 0
    else:
        assert a["ccgt_gen_mwh"] < 1e-3, f"Expected bug (CCGT abandoned), got {a}"
        assert abs(a["coal_gen_mwh"] - 1560.0) < 1e-3, a
        assert abs(b["invest_mw"] - 100.0) < 1e-4, f"Expected bug (100 MW overbuild), got {b}"
        print(
            "CONFIRMED BUG: existing 60 MW CCGT ignored -> +717.6 tCO2/day "
            "(+104.5%) & +33,000 EUR/day in Case A; +60 MW (+150%) phantom CAPEX in Case B."
        )
        return 0


if __name__ == "__main__":
    sys.exit(main())
