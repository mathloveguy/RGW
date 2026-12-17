#!/usr/bin/env python3
"""Reproducer for Bug 2 in oemof/oemof-solph:
GenericCHPBlock silently drops motoric CHP minimum flue-gas loss (H_L_FG_min_def,
Eq. 9) and minimum heat output / energy-balance (Q_min_res, Eq. 11) constraints
when configured via the documented v0.6 `custom_properties` API, and references
non-existent `.Q_CW_min` attribute instead of `.custom_properties["Q_CW_min"]`.

Realistic sector-coupled district-heating case (24-hour shoulder day):
- Motoric CHP (ICE gas engine, Mollenhauer et al. 2016):
    P_el in [10, 20] MW, eta_el in [0.36, 0.42], beta=0, Q_CW_min=0.0,
    H_L_FG_share_max=0.14 (max heat extraction), H_L_FG_share_min=0.24
    (min heat extraction).
    At min load (10 MW_el, 27.78 MW_fuel): Q_min = 11.11 MW_th.
    At full load (20 MW_el, 47.62 MW_fuel): Q in [16.19, 20.95] MW_th.
- District heating load (no emergency recooler / heat dump):
    12 warm midday hours at 4.0 MW_th (< 11.11 MW_th minimum CHP heat!),
    12 morning/evening hours at 22.0 MW_th.
- Clean electric heat pump (COP=3.5, grid electricity 70 EUR/MWh, EF=0.15 tCO2/MWh_el)
  competes with the gas motoric CHP (gas 35 EUR/MWh_th, EF=0.202 tCO2/MWh_th,
  electricity sale price 110 EUR/MWh).
- On unpatched HEAD: H_L_FG_min_def and Q_min_res are silently skipped (0 constraints!),
  so the motoric CHP violates the First Law of Thermodynamics during the 12 low-heat
  hours, running at full 20 MW_el while delivering only 4 MW_th (making 146.3 MWh_th/day
  of mandatory co-produced heat vanish!), burning +571.4 MWh/day of excess natural gas
  and emitting +113.4 tCO2/day of phantom emissions while crowding out the heat pump.

Usage:
    python repro_oemof_02_generic_chp_motoric_constraints.py            # confirms bug on unpatched HEAD
    python repro_oemof_02_generic_chp_motoric_constraints.py --verify-fix  # verifies fix after patching
"""

import argparse
import sys

import pandas as pd

from oemof import solph


EF_GAS = 0.202  # tCO2 / MWh_th (LHV natural gas)
EF_GRID_EL = 0.15  # tCO2 / MWh_el (low-carbon grid power for heat pump)


def run_district_heating_case(solver="highs"):
    n_hours = 24
    heat_demand = [22.0] * 6 + [4.0] * 12 + [22.0] * 6
    el_sell_price = [110.0] * n_hours
    ti = pd.date_range("2025-05-01", periods=n_hours + 1, freq="h")
    es = solph.EnergySystem(timeindex=ti, infer_last_interval=False)

    bgas = solph.Bus(label="natural_gas")
    bel_export = solph.Bus(label="electricity_export")
    bel_grid = solph.Bus(label="electricity_grid")
    bth = solph.Bus(label="district_heat")
    es.add(bgas, bel_export, bel_grid, bth)

    gas_src = solph.components.Source(
        label="gas_supply",
        outputs={bgas: solph.Flow(variable_costs=35.0)},
    )
    el_market = solph.components.Sink(
        label="power_market",
        inputs={
            bel_export: solph.Flow(
                variable_costs=[-p for p in el_sell_price]
            )
        },
    )
    grid_el = solph.components.Source(
        label="grid_electricity",
        outputs={bel_grid: solph.Flow(variable_costs=70.0)},
    )
    heat_pump = solph.components.Converter(
        label="electric_heat_pump",
        inputs={bel_grid: solph.Flow()},
        outputs={bth: solph.Flow(nominal_capacity=15.0)},
        conversion_factors={bth: 3.5},
    )
    heat_sink = solph.components.Sink(
        label="district_heat_demand",
        inputs={bth: solph.Flow(nominal_capacity=1.0, fix=heat_demand)},
    )

    chp = solph.components.GenericCHP(
        label="motoric_chp",
        fuel_input={
            bgas: solph.Flow(
                custom_properties={
                    "H_L_FG_share_max": pd.Series([0.14] * n_hours),
                    "H_L_FG_share_min": pd.Series([0.24] * n_hours),
                }
            )
        },
        electrical_output={
            bel_export: solph.Flow(
                custom_properties={
                    "P_max_woDH": pd.Series([20.0] * n_hours),
                    "P_min_woDH": pd.Series([10.0] * n_hours),
                    "Eta_el_max_woDH": pd.Series([0.42] * n_hours),
                    "Eta_el_min_woDH": pd.Series([0.36] * n_hours),
                }
            )
        },
        heat_output={
            bth: solph.Flow(
                custom_properties={"Q_CW_min": pd.Series([0.0] * n_hours)}
            )
        },
        beta=pd.Series([0.0] * n_hours),
        back_pressure=False,
    )
    es.add(gas_src, el_market, grid_el, heat_pump, heat_sink, chp)

    model = solph.Model(es)
    n_fg_min = len(model.GenericCHPBlock.H_L_FG_min_def)
    n_q_min = len(model.GenericCHPBlock.Q_min_res)

    res = model.solve(solver=solver)

    p_el = res["flow"][(chp, bel_export)]
    q_chp = res["flow"][(chp, bth)]
    h_f = res["flow"][(bgas, chp)]
    q_hp = res["flow"][(heat_pump, bth)]
    el_hp = res["flow"][(bel_grid, heat_pump)]

    # Check Eq. (11) violation at each hour: max(0, H_F*(1 - 0.24) - P_el - Q_chp)
    eq11_deficit = (h_f * (1.0 - 0.24) - p_el - q_chp).clip(lower=0.0)

    co2_chp = float(h_f.sum()) * EF_GAS
    co2_hp = float(el_hp.sum()) * EF_GRID_EL
    total_co2 = co2_chp + co2_hp

    return {
        "n_H_L_FG_min_def": n_fg_min,
        "n_Q_min_res": n_q_min,
        "chp_el_mwh": float(p_el.sum()),
        "chp_heat_mwh": float(q_chp.sum()),
        "chp_fuel_mwh": float(h_f.sum()),
        "hp_heat_mwh": float(q_hp.sum()),
        "vanished_heat_mwh": float(eq11_deficit.sum()),
        "total_cost_eur": float(res.solver["objective"]),
        "co2_chp_t": co2_chp,
        "co2_hp_t": co2_hp,
        "total_co2_t": total_co2,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    parser.add_argument("--solver", default="highs")
    args = parser.parse_args()

    r = run_district_heating_case(solver=args.solver)

    # Analytical true optimal (with Eq. 9 & Eq. 11 enforced):
    # - 12 high-heat hours (22 MW_th): CHP full load (P=20 MW, H_F=20/0.42=47.619048 MW,
    #   Q_max = 0.86*H_F - 20 = 20.952381 MW_th); HP supplies remaining 1.047619 MW_th.
    # - 12 low-heat hours (4 MW_th < Q_min_at_Pmin=11.111 MW_th): CHP OFF (P=0, Q=0, H_F=0);
    #   HP supplies all 4.0 MW_th.
    true_chp_el = 12.0 * 20.0
    true_chp_fuel = 12.0 * (20.0 / 0.42)
    true_chp_heat = 12.0 * (0.86 * (20.0 / 0.42) - 20.0)
    true_hp_heat = (12.0 * 22.0 - true_chp_heat) + 12.0 * 4.0
    true_hp_el = true_hp_heat / 3.5
    true_cost = true_chp_fuel * 35.0 - true_chp_el * 110.0 + true_hp_el * 70.0
    true_co2 = true_chp_fuel * EF_GAS + true_hp_el * EF_GRID_EL

    print("=== Bug 2: GenericCHPBlock silently drops motoric CHP Eq. 9 & Eq. 11 ===")
    print(f"  H_L_FG_min_def constraints : {r['n_H_L_FG_min_def']} (expected: 24)")
    print(f"  Q_min_res constraints      : {r['n_Q_min_res']} (expected: 24)")
    print(
        f"  CHP electricity generated  : {r['chp_el_mwh']:.2f} MWh/day "
        f"(true optimal: {true_chp_el:.2f} MWh/day; "
        f"distortion: {r['chp_el_mwh'] - true_chp_el:+.2f} MWh/day)"
    )
    print(
        f"  CHP natural gas burned     : {r['chp_fuel_mwh']:.2f} MWh/day "
        f"(true optimal: {true_chp_fuel:.2f} MWh/day; "
        f"distortion: {r['chp_fuel_mwh'] - true_chp_fuel:+.2f} MWh/day)"
    )
    print(
        f"  Heat pump thermal output   : {r['hp_heat_mwh']:.2f} MWh/day "
        f"(true optimal: {true_hp_heat:.2f} MWh/day; "
        f"distortion: {r['hp_heat_mwh'] - true_hp_heat:+.2f} MWh/day)"
    )
    print(
        f"  Eq. 11 vanished heat       : {r['vanished_heat_mwh']:.2f} MWh_th/day "
        f"(physical maximum allowed: 0.00 MWh_th/day)"
    )
    print(
        f"  Total CO2 emissions        : {r['total_co2_t']:.2f} tCO2/day "
        f"(true optimal: {true_co2:.2f} tCO2/day; "
        f"distortion: {r['total_co2_t'] - true_co2:+.2f} tCO2/day, "
        f"{(r['total_co2_t'] - true_co2) / true_co2 * 100:+.1f}%)"
    )
    print(
        f"  Net system objective cost  : {r['total_cost_eur']:.2f} EUR/day "
        f"(true optimal: {true_cost:.2f} EUR/day; "
        f"distortion: {r['total_cost_eur'] - true_cost:+.2f} EUR/day)"
    )

    if args.verify_fix:
        assert r["n_H_L_FG_min_def"] == 24, r
        assert r["n_Q_min_res"] == 24, r
        assert r["vanished_heat_mwh"] < 1e-5, r
        assert abs(r["chp_el_mwh"] - true_chp_el) < 1e-3, r
        assert abs(r["chp_fuel_mwh"] - true_chp_fuel) < 1e-3, r
        assert abs(r["hp_heat_mwh"] - true_hp_heat) < 1e-3, r
        assert abs(r["total_co2_t"] - true_co2) < 1e-2, r
        assert abs(r["total_cost_eur"] - true_cost) < 1e-1, r
        print("VERIFIED FIX: H_L_FG_min_def and Q_min_res strictly enforced; 0.00 MWh_th vanished.")
        return 0
    else:
        assert r["n_H_L_FG_min_def"] == 0, f"Expected bug (0 constraints), got {r}"
        assert r["n_Q_min_res"] == 0, f"Expected bug (0 constraints), got {r}"
        assert r["vanished_heat_mwh"] > 100.0, f"Expected thermodynamic violation, got {r}"
        print(
            f"CONFIRMED BUG: 0/24 motoric CHP Eq. 9/11 constraints built -> "
            f"{r['vanished_heat_mwh']:.2f} MWh_th/day vanished heat, "
            f"{r['total_co2_t'] - true_co2:+.2f} tCO2/day "
            f"({(r['total_co2_t'] - true_co2) / true_co2 * 100:+.1f}%) CO2 distortion."
        )
        return 0


if __name__ == "__main__":
    sys.exit(main())
