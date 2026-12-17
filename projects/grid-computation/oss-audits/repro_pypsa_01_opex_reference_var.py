#!/usr/bin/env python3
"""Reproduction & impact quantification for PyPSA Bug 1:
`n.statistics.opex()` reads port-specific `dynamic[attr + port]` instead of
the reference operational variable for `Link` and `Process` components.

Pinned upstream target: PyPSA/PyPSA @ fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492
File: pypsa/statistics/expressions.py (StatisticsAccessor.opex)

Usage:
  # On unpatched upstream HEAD (verifies bug reproduces, exits 0):
  python repro_pypsa_01_opex_reference_var.py

  # After applying patches/pypsa_01_opex_reference_var.patch (verifies fix, exits 0):
  python repro_pypsa_01_opex_reference_var.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd
import pypsa


def build_and_solve_sector_coupled_network() -> tuple[pypsa.Network, dict[str, float]]:
    """Build a 24-hour sector-coupled electricity + heat + hydrogen system.

    Includes:
      - Gas CCGT modeled as `Process` (55% electric eff => rate0=-1/0.55, rate1=1.0)
      - Industrial air-source heat pump modeled as `Link` (COP = efficiency = 3.2)
      - PEM electrolyzer modeled as `Link` (efficiency = 0.68)
    """
    n = pypsa.Network()
    sns = pd.date_range("2025-07-01", periods=24, freq="h")
    n.set_snapshots(sns)

    n.add("Carrier", ["gas", "AC", "heat", "H2", "solar", "ccgt", "heat_pump", "electrolyzer"])
    n.add("Bus", "b_gas", carrier="gas")
    n.add("Bus", "b_el", carrier="AC")
    n.add("Bus", "b_heat", carrier="heat")
    n.add("Bus", "b_h2", carrier="H2")

    hours = np.arange(24)
    solar_cf = np.maximum(0.0, np.sin((hours - 6) * np.pi / 12))
    el_load = 80.0 + 30.0 * np.sin((hours - 8) * np.pi / 12)
    heat_load = 60.0 + 15.0 * np.cos(hours * np.pi / 12)
    h2_load = np.full(24, 34.0)  # 34 MW_H2 => 50 MW_el input at 0.68 efficiency

    n.add("Load", "el_load", bus="b_el", p_set=el_load)
    n.add("Load", "heat_load", bus="b_heat", p_set=heat_load)
    n.add("Load", "h2_load", bus="b_h2", p_set=h2_load)

    n.add(
        "Generator",
        "solar",
        bus="b_el",
        carrier="solar",
        p_nom=160.0,
        p_max_pu=solar_cf,
        marginal_cost=0.0,
    )
    n.add(
        "Generator",
        "gas_supply",
        bus="b_gas",
        carrier="gas",
        p_nom=500.0,
        marginal_cost=30.0,  # EUR/MWh_th
    )

    # CCGT as Process: 1 MW_el output requires 1/0.55 = 1.8182 MW_th gas input
    ccgt_eff = 0.55
    n.add(
        "Process",
        "ccgt",
        bus0="b_gas",
        bus1="b_el",
        rate0=-1.0 / ccgt_eff,
        rate1=1.0,
        carrier="ccgt",
        p_nom=250.0,
        capital_cost=0.0,
        marginal_cost=6.0,  # EUR/MWh_el variable O&M
    )

    # Heat pump as Link: COP = 3.2, variable O&M = 4.0 EUR/MWh_el, daily capex = 200 EUR/MW_el
    n.add(
        "Link",
        "heat_pump",
        bus0="b_el",
        bus1="b_heat",
        carrier="heat_pump",
        p_nom=40.0,
        efficiency=3.2,
        capital_cost=200.0,
        marginal_cost=4.0,
    )

    # Electrolyzer as Link: eff = 0.68, variable O&M = 5.0 EUR/MWh_el, daily capex = 300 EUR/MW_el
    n.add(
        "Link",
        "electrolyzer",
        bus0="b_el",
        bus1="b_h2",
        carrier="electrolyzer",
        p_nom=60.0,
        efficiency=0.68,
        capital_cost=300.0,
        marginal_cost=5.0,
    )

    status, cond = n.optimize(include_objective_constant=False, log_to_console=False)
    assert status == "ok" and cond == "optimal", f"Solve failed: {status}, {cond}"

    # Compute exact ground-truth OPEX from solver reference variables
    p_ccgt = n.c.processes.dynamic.p["ccgt"].sum()
    p_hp = n.c.links.dynamic.p["heat_pump"].sum()
    p_ely = n.c.links.dynamic.p["electrolyzer"].sum()
    p_gas = n.c.generators.dynamic.p["gas_supply"].sum()

    truth = {
        "ccgt_opex": float(p_ccgt * 6.0),
        "hp_opex": float(p_hp * 4.0),
        "ely_opex": float(p_ely * 5.0),
        "gas_opex": float(p_gas * 30.0),
        "total_opex": float(p_ccgt * 6.0 + p_hp * 4.0 + p_ely * 5.0 + p_gas * 30.0),
        "hp_capex": float(40.0 * 200.0),
        "ely_capex": float(60.0 * 300.0),
        "objective": float(n.objective),
    }
    assert np.isclose(truth["total_opex"], truth["objective"], rtol=1e-6)
    return n, truth


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert bug is fixed (run after applying pypsa_01_opex_reference_var.patch).",
    )
    args = parser.parse_args()

    n, truth = build_and_solve_sector_coupled_network()

    stat_opex_default = n.statistics.opex(round=6)
    stat_opex_heat = n.statistics.opex(bus_carrier="heat", round=6)
    stat_opex_h2 = n.statistics.opex(bus_carrier="H2", round=6)
    stat_opex_ac = n.statistics.opex(bus_carrier="AC", round=6)
    stat_syscost_heat = n.statistics.system_cost(bus_carrier="heat", round=6)
    expr_opex_heat = float(n.optimize.expressions.opex(bus_carrier="heat").solution.sum())
    expr_opex_default_ccgt = float(
        n.optimize.expressions.opex(components="Process").solution.sum()
    )

    rep_ccgt_default = float(stat_opex_default.loc[("Process", "ccgt")])
    rep_ccgt_ac = float(stat_opex_ac.loc[("Process", "ccgt")])
    rep_hp_heat = float(stat_opex_heat.loc[("Link", "heat_pump")])
    rep_ely_h2 = float(stat_opex_h2.loc[("Link", "electrolyzer")])
    rep_syscost_heat = float(stat_syscost_heat.loc[("Link", "heat_pump")])
    true_syscost_heat = truth["hp_capex"] + truth["hp_opex"]

    print("=== PyPSA Bug 1: statistics.opex() port-variable corruption ===")
    print(f"LP Objective (exact total OPEX):            {truth['objective']:10.2f} EUR")
    print(f"n.statistics.opex().sum() (default):        {stat_opex_default.sum():10.2f} EUR")
    print(f"CCGT Process true OPEX (expressions.opex):  {truth['ccgt_opex']:10.2f} EUR ({expr_opex_default_ccgt:.2f})")
    print(f"CCGT Process statistics.opex() DEFAULT:     {rep_ccgt_default:10.2f} EUR (error: {rep_ccgt_default - truth['ccgt_opex']:+.2f}, {(rep_ccgt_default / truth['ccgt_opex'] - 1) * 100:+.1f}%)")
    print(f"CCGT Process statistics.opex(AC):           {rep_ccgt_ac:10.2f} EUR")
    print(f"Heat pump Link true OPEX (expressions):     {truth['hp_opex']:10.2f} EUR ({expr_opex_heat:.2f})")
    print(f"Heat pump Link statistics.opex(heat):       {rep_hp_heat:10.2f} EUR (error: {rep_hp_heat - truth['hp_opex']:+.2f}, {(rep_hp_heat / truth['hp_opex'] - 1) * 100:+.1f}%)")
    print(f"Heat pump system_cost(heat) true vs rep:    {true_syscost_heat:10.2f} vs {rep_syscost_heat:10.2f} EUR ({(rep_syscost_heat / true_syscost_heat - 1) * 100:+.1f}%)")
    print(f"Electrolyzer Link true OPEX vs opex(H2):    {truth['ely_opex']:10.2f} vs {rep_ely_h2:10.2f} EUR ({(rep_ely_h2 / truth['ely_opex'] - 1) * 100:+.1f}%)")

    if args.verify_fix:
        assert np.isclose(rep_ccgt_default, truth["ccgt_opex"], rtol=1e-5)
        assert np.isclose(rep_ccgt_ac, truth["ccgt_opex"], rtol=1e-5)
        assert np.isclose(rep_hp_heat, truth["hp_opex"], rtol=1e-5)
        assert np.isclose(rep_ely_h2, truth["ely_opex"], rtol=1e-5)
        assert np.isclose(rep_syscost_heat, true_syscost_heat, rtol=1e-5)
        assert np.isclose(stat_opex_default.sum(), truth["objective"], rtol=1e-5)
        print("[PASS] Fix verified: all Process and Link opex/system_cost figures match LP objective and expressions.opex().")
    else:
        # Confirm all failure modes reproduce on unpatched HEAD
        assert np.isclose(rep_ccgt_default, truth["ccgt_opex"] / 0.55, rtol=1e-4)
        assert rep_ccgt_ac < 0 and np.isclose(rep_ccgt_ac, -truth["ccgt_opex"], rtol=1e-4)
        assert rep_hp_heat < 0 and np.isclose(rep_hp_heat, -3.2 * truth["hp_opex"], rtol=1e-4)
        assert rep_ely_h2 < 0 and np.isclose(rep_ely_h2, -0.68 * truth["ely_opex"], rtol=1e-4)
        assert rep_syscost_heat < true_syscost_heat
        print("[REPRODUCED] Bug confirmed on unpatched HEAD (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
