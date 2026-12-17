#!/usr/bin/env python3
"""Reproduction & impact quantification for PyPSA Bug 2:
`Store.cycles_max` omits `investment_period_weightings.years` in multi-investment-period
models (`define_store_cycle_constraints` and `optimize_with_rolling_horizon`), silently
relaxing battery lifetime cycle budgets by the period length (e.g., 5x-10x).

Pinned upstream target: PyPSA/PyPSA @ fe3ff3d7bc567b4c51e6bc747ed79d5b928a6492
Files:
  - pypsa/optimization/constraints.py (define_store_cycle_constraints)
  - pypsa/optimization/abstract.py (optimize_with_rolling_horizon)

Usage:
  # On unpatched upstream HEAD (verifies bug reproduces, exits 0):
  python repro_pypsa_02_cycles_max_multi_invest.py

  # After applying patches/pypsa_02_cycles_max_multi_invest.patch (verifies fix, exits 0):
  python repro_pypsa_02_cycles_max_multi_invest.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd
import pypsa


def build_20yr_solar_battery_network(extendable: bool, cycles_max: float = 4000.0) -> pypsa.Network:
    """20-year multi-investment-period solar + gas + LFP battery planning case.

    Two 10-year investment periods (2025, 2035; years=[10, 10]), each modeled over a full
    365-day year at 6-hour resolution (1,460 snapshots/yr, snapshot_weightings = 6.0 ->
    exact 8,760 h/yr). A 4,000-cycle LFP battery cycling ~0.9-1.0 full cycles/day over
    20 years accumulates ~6,500-7,300 lifetime cycles — exceeding its 4,000-cycle lifetime
    limit unless oversized (if extendable) or curtailed in cycling (if fixed).
    """
    hours = pd.date_range("2025-01-01", periods=365 * 4, freq="6h")
    n = pypsa.Network(snapshots=hours)
    n.snapshot_weightings.loc[:, :] = 6.0
    n.investment_periods = [2025, 2035]
    n.investment_period_weightings["years"] = [10.0, 10.0]
    n.investment_period_weightings["objective"] = [10.0, 10.0]

    n.add("Carrier", ["solar", "gas", "battery"], co2_emissions=[0.0, 0.2, 0.0])
    n.add("Bus", "grid")

    # 6h blocks: 00-06 (night), 06-12 (morning), 12-18 (afternoon), 18-24 (evening)
    solar_day = np.array([0.0, 0.55, 0.55, 0.0])
    solar_yr = np.tile(solar_day, 365)
    solar_profile = pd.Series(np.concatenate([solar_yr, solar_yr]), index=n.snapshots)
    load_profile = pd.Series(np.full(len(n.snapshots), 100.0), index=n.snapshots)  # 100 MW constant load (876 GWh/yr)

    n.add("Load", "demand", bus="grid", p_set=load_profile)
    n.add(
        "Generator",
        "solar",
        bus="grid",
        carrier="solar",
        p_nom=400.0,
        p_max_pu=solar_profile,
        marginal_cost=0.0,
        build_year=2025,
        lifetime=30,
    )
    n.add(
        "Generator",
        "gas_ccgt",
        bus="grid",
        carrier="gas",
        p_nom=150.0,
        efficiency=0.55,
        marginal_cost=70.0,  # $/MWh_el
        build_year=2025,
        lifetime=30,
    )
    n.add(
        "Store",
        "lfp_battery",
        bus="grid",
        carrier="battery",
        e_nom=1200.0,
        e_nom_extendable=extendable,
        e_nom_min=0.0,
        max_hours=12.0,
        efficiency_store=0.95,
        efficiency_dispatch=0.95,
        capital_cost=12_000.0,  # $/MWh/yr annualized
        e_cyclic_per_period=True,
        cycles_max=cycles_max,
        build_year=2025,
        lifetime=20,
    )
    return n


def compute_metrics(n: pypsa.Network) -> dict[str, float]:
    eh_unweighted = n.snapshot_weightings.stores
    eh_weighted = eh_unweighted.mul(n.investment_period_weightings.years, level=0)
    e_nom = float(n.c.stores.static.loc["lfp_battery", "e_nom_opt"])
    p_disp = n.c.stores.dynamic.p_dispatch["lfp_battery"]
    unweighted_cycles = float((p_disp * eh_unweighted).sum() / e_nom) if e_nom > 0 else 0.0
    lifetime_cycles = float((p_disp * eh_weighted).sum() / e_nom) if e_nom > 0 else 0.0

    gen_w = n.snapshot_weightings.generators.mul(n.investment_period_weightings.years, level=0)
    gas_mwh = float((n.c.generators.dynamic.p["gas_ccgt"] * gen_w).sum())
    co2_t = gas_mwh / 0.55 * 0.2  # tCO2 over 20 years
    return {
        "e_nom_opt_mwh": e_nom,
        "unweighted_cycles": unweighted_cycles,
        "lifetime_cycles": lifetime_cycles,
        "gas_gwh_20yr": gas_mwh / 1e3,
        "co2_kt_20yr": co2_t / 1e3,
        "objective_musd": float(n.objective) / 1e6,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Assert bug is fixed (run after applying pypsa_02_cycles_max_multi_invest.patch).",
    )
    args = parser.parse_args()

    cycles_limit = 4000.0

    # Case 1: Fixed 1200 MWh battery (operational / emissions distortion)
    n_fix = build_20yr_solar_battery_network(extendable=False, cycles_max=cycles_limit)
    status, cond = n_fix.optimize(
        multi_investment_periods=True, include_objective_constant=False, log_to_console=False
    )
    assert status == "ok" and cond == "optimal"
    m_fix = compute_metrics(n_fix)

    # Case 2: Extendable battery (capacity-expansion & cost distortion)
    n_ext = build_20yr_solar_battery_network(extendable=True, cycles_max=cycles_limit)
    status, cond = n_ext.optimize(
        multi_investment_periods=True, include_objective_constant=False, log_to_console=False
    )
    assert status == "ok" and cond == "optimal"
    m_ext = compute_metrics(n_ext)

    # Case 3: Rolling horizon with multi_investment_periods=True (1 period per window = 1,460 snapshots)
    n_rh = build_20yr_solar_battery_network(extendable=False, cycles_max=cycles_limit)
    n_rh.optimize.optimize_with_rolling_horizon(
        horizon=365 * 4,
        overlap=0,
        multi_investment_periods=True,
        include_objective_constant=False,
        log_to_console=False,
    )
    m_rh = compute_metrics(n_rh)

    print("=== PyPSA Bug 2: Store.cycles_max ignores investment_period_weightings.years ===")
    print(f"Configured lifetime limit: cycles_max = {cycles_limit:.0f} (20-yr horizon, years=[10, 10])")
    print(
        f"[Fixed 1200 MWh] unweighted={m_fix['unweighted_cycles']:.1f} | "
        f"true 20-yr lifetime cycles={m_fix['lifetime_cycles']:.1f} "
        f"({m_fix['lifetime_cycles'] / cycles_limit:.2f}x limit) | "
        f"20-yr CO2={m_fix['co2_kt_20yr']:.1f} ktCO2 | obj=${m_fix['objective_musd']:.1f}M"
    )
    print(
        f"[Extendable]     e_nom_opt={m_ext['e_nom_opt_mwh']:.1f} MWh | "
        f"true 20-yr lifetime cycles={m_ext['lifetime_cycles']:.1f} "
        f"({m_ext['lifetime_cycles'] / cycles_limit:.2f}x limit) | "
        f"20-yr CO2={m_ext['co2_kt_20yr']:.1f} ktCO2 | obj=${m_ext['objective_musd']:.1f}M"
    )
    print(
        f"[Rolling horiz.] true 20-yr lifetime cycles={m_rh['lifetime_cycles']:.1f} "
        f"({m_rh['lifetime_cycles'] / cycles_limit:.2f}x limit) | "
        f"20-yr CO2={m_rh['co2_kt_20yr']:.1f} ktCO2"
    )

    if args.verify_fix:
        assert m_fix["lifetime_cycles"] <= cycles_limit + 1e-3
        assert np.isclose(m_fix["lifetime_cycles"], cycles_limit, rtol=1e-4)
        assert m_ext["lifetime_cycles"] <= cycles_limit + 1e-3
        assert np.isclose(m_ext["lifetime_cycles"], cycles_limit, rtol=1e-4)
        assert m_rh["lifetime_cycles"] <= cycles_limit + 1e-3
        assert np.isclose(m_rh["lifetime_cycles"], cycles_limit, rtol=1e-4)
        print("[PASS] Fix verified: 20-year year-weighted lifetime cycles strictly respect cycles_max=4000.")
    else:
        assert m_fix["lifetime_cycles"] > 1.5 * cycles_limit
        assert m_ext["lifetime_cycles"] > 1.5 * cycles_limit
        assert m_rh["lifetime_cycles"] > 1.5 * cycles_limit
        print("[REPRODUCED] Bug confirmed on unpatched HEAD: battery exceeds lifetime cycles_max (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
