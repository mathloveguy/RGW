"""First-principles physics, volumetric cargo-penalty economics, N2O/CH4 slip
accounting, and voyage-range crossover model for zero-carbon maritime shipping.

Baseline anchored to IMO Fourth GHG Study (2020; 1,076 Mt CO2e total, 740 Mt CO2
international voyage-based) and FuelEU Maritime (EU 2023/1805):
  - LNG dual-fuel LPDF Otto CH4 slip: 3.1% (FuelEU Maritime default; IMO 4th used 3.5%).
  - LH2 (-253 C): ~4.3x neat fluid volume ratio vs MGO (36.4/8.5), ~6.17x tanked
    system volume ratio (incl. Type C insulation & PEM FC 54% vs 48% ICE eff).

Fuels compared on 1.000 MWh_shaft (propeller shaft energy) basis, linking
directly to verified 2035 Pilbara green NH3 LP (best-site lower bound;
Pohang $768.7/t, Sweden SE1 $827.3/t).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

# Physical & AR6 constants (WGI Table 7.15)
GWP100_CH4_FOSSIL = 29.8
GWP20_CH4_FOSSIL = 82.5
GWP100_N2O = 273.0
N2O_PER_N = 44.0 / 28.0
CO2_PER_CH4 = 44.0095 / 16.0425
M_NH3 = 17.03052
M_N = 14.0067
N_FRAC_NH3 = M_N / M_NH3  # 0.822447
TCRE_C_PER_GT_CO2 = 0.00045
GLOBAL_SHIPPING_GT_YR = 1.05  # IMO 4th GHG Study (~1.076 Gt CO2e total, rounded 1.05)

PROJECTS = Path(__file__).resolve().parents[1]


def load_pilbara_green_nh3() -> float:
    p = PROJECTS / "nitrogen-cycle" / "results" / "nh3_dispatch_lp.csv"
    if p.exists():
        with p.open() as f:
            for r in csv.DictReader(f):
                if r["site"] == "pilbara" and r["year"] == "2035" and r["mode"] == "FLEX_HB_TANK":
                    return float(r["total_usd_t_nh3"])
    return 590.60


@dataclass(frozen=True)
class MarineFuel:
    name: str
    lhv_mj_kg: float
    vol_mj_l_tanked: float          # EFFECTIVE energy density INCL. tank + insulation volume
    mass_frac_tank_over_fuel: float # tank + structural mass / fuel mass
    engine_eff: float               # tank-to-propeller shaft efficiency
    fuel_usd_t: float               # delivered bunkering fuel cost ($/t fuel, 2035)
    capex_adder_usd_mwh: float      # amortized engine + tank adder vs VLSFO ($/MWh_shaft)
    ttw_co2_g_mj_fuel: float        # full-combustion TTW CO2 (fossil only; biogenic/DAC = 0 net)
    wtt_co2_g_mj_fuel: float        # WTT CO2 (green e-fuels = 0 on zero-EF RE)
    ch4_slip_frac: float            # fraction of CH4 fuel unburned (LNG only)
    n2o_n_slip_frac: float          # fraction of fuel N emitted as N2O-N
    n_frac_mass: float              # explicit nitrogen mass fraction (0.82245 for NH3)
    pilot_mgo_frac: float           # pilot diesel energy share (5% for dual-fuel CI)
    note: str


def eval_fuel(f: MarineFuel) -> dict:
    """Compute $/MWh_shaft, gCO2e/kWh_shaft (no CH4 carbon double-count), and tank ratios."""
    mj_fuel_per_mwh_shaft = 3600.0 / f.engine_eff
    mj_main = mj_fuel_per_mwh_shaft * (1.0 - f.pilot_mgo_frac)
    mj_pilot = mj_fuel_per_mwh_shaft * f.pilot_mgo_frac

    t_main = (mj_main / f.lhv_mj_kg) / 1000.0
    t_pilot = (mj_pilot / 42.7) / 1000.0
    fuel_usd_mwh = t_main * f.fuel_usd_t + t_pilot * 700.0
    tot_usd_mwh = fuel_usd_mwh + f.capex_adder_usd_mwh

    # Exclude unburned CH4 slip from TTW CO2 (prevents carbon double-counting!)
    ch4_kg = t_main * 1000.0 * f.ch4_slip_frac
    co2_ttw_main = mj_main * f.ttw_co2_g_mj_fuel * (1.0 - f.ch4_slip_frac) / 1000.0
    co2_wtt_main = mj_main * f.wtt_co2_g_mj_fuel / 1000.0
    co2_pilot = mj_pilot * (75.1 + 14.4) / 1000.0  # FuelEU MGO TTW 75.1 + WTT 14.4 g/MJ

    ch4_co2e100 = ch4_kg * GWP100_CH4_FOSSIL
    ch4_co2e20 = ch4_kg * GWP20_CH4_FOSSIL

    n_kg = t_main * 1000.0 * f.n_frac_mass
    n2o_kg = n_kg * f.n2o_n_slip_frac * N2O_PER_N
    n2o_co2e100 = n2o_kg * GWP100_N2O

    co2_only = co2_ttw_main + co2_wtt_main + co2_pilot
    tot_g_kwh_100 = co2_only + ch4_co2e100 + n2o_co2e100
    tot_g_kwh_20 = co2_only + ch4_co2e20 + n2o_co2e100

    vol_l_mwh = mj_main / f.vol_mj_l_tanked + mj_pilot / 34.0
    mass_t_mwh = t_main * (1.0 + f.mass_frac_tank_over_fuel) + t_pilot * 1.08

    vlsfo_vol_l = (3600.0 / 0.48) / 34.0
    vlsfo_mass_t = (3600.0 / 0.48 / 42.7 / 1000.0) * 1.08
    extra_vol_m3_per_mwh = max(0.0, (vol_l_mwh - vlsfo_vol_l) / 1000.0)

    return {
        "fuel": f.name,
        "engine_eff": f.engine_eff,
        "fuel_usd_t": round(f.fuel_usd_t, 1),
        "fuel_usd_mwh_shaft": round(fuel_usd_mwh, 2),
        "capex_adder_usd_mwh": round(f.capex_adder_usd_mwh, 2),
        "total_usd_mwh_shaft": round(tot_usd_mwh, 2),
        "co2_only_g_kwh": round(co2_only, 1),
        "slip_n2o_ch4_g_kwh_100": round(ch4_co2e100 + n2o_co2e100, 1),
        "total_g_kwh_100": round(tot_g_kwh_100, 1),
        "total_g_kwh_20": round(tot_g_kwh_20, 1),
        "tank_vol_l_mwh": round(vol_l_mwh, 1),
        "vol_ratio_vs_vlsfo": round(vol_l_mwh / vlsfo_vol_l, 2),
        "tank_mass_t_mwh": round(mass_t_mwh, 3),
        "mass_ratio_vs_vlsfo": round(mass_t_mwh / vlsfo_mass_t, 2),
        "extra_m3_per_mwh_shaft": round(extra_vol_m3_per_mwh, 3),
        "note": f.note,
    }


def battery_range_wall(pack_kwh_kg: float = 0.17, pack_usd_kwh: float = 120.0, dod: float = 0.85) -> list[dict]:
    """Compute battery mass as % of DWT for coastal ferry (2 MW), feeder (6 MW),
    and realistic 80,000 DWT Kamsarmax bulk carrier (9.0 MW avg, 14 kn, eta=0.90).
    Omits battery volume and displacement-feedback penalty (conservative lower bound)."""
    rows = []
    vessels = [
        ("COASTAL_FERRY_2MW", 500.0, 2.0, 12.0, [20, 50, 100, 250]),
        ("FEEDER_SHIP_6MW", 15000.0, 6.0, 13.0, [100, 300, 800, 2000]),
        ("KAMSARMAX_BULK_9MW", 80000.0, 9.0, 14.0, [500, 1500, 5500, 10500]),
    ]
    for vname, dwt, mw, spd, rngs in vessels:
        for nm in rngs:
            hrs = nm / spd
            shaft_mwh = mw * hrs
            batt_mwh = shaft_mwh / (0.90 * dod)
            batt_mass_t = (batt_mwh * 1000.0) / (pack_kwh_kg * 1000.0)
            pct_dwt = 100.0 * batt_mass_t / dwt
            capex_m = batt_mwh * pack_usd_kwh / 1000.0
            rows.append({
                "vessel": vname,
                "dwt_t": dwt,
                "range_nm": nm,
                "hours": round(hrs, 1),
                "batt_mwh": round(batt_mwh, 1),
                "batt_mass_t": round(batt_mass_t, 1),
                "batt_pct_of_dwt": round(pct_dwt, 1),
                "batt_capex_m_usd": round(capex_m, 1),
                "feasible_lt_25pct_dwt": pct_dwt < 25.0,
            })
    return rows


def main() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    nh3_2035 = load_pilbara_green_nh3()
    nh3_bunker = nh3_2035 + 40.0
    # e-MeOH synthesis: 0.191 t H2/t (@ $2.6/kg) + 1.373 t CO2/t (stoich; purge adds ~$5-15/t) + $180/t loop/bunker
    meoh_dac = 0.191 * 2600.0 + 1.373 * 200.0 + 180.0
    meoh_ps = 0.191 * 2600.0 + 1.373 * 60.0 + 180.0
    lh2_bunker = 4800.0

    fuels = [
        MarineFuel("VLSFO_MGO_ICE", 42.7, 34.0, 0.08, 0.48, 700.0, 0.0, 74.1, 13.5, 0.0, 0.0, 0.0, 0.0,
                   "2025 baseline blend ($700/t, omits ~8 g/kWh trace N2O/CH4); 48% 2-stroke eff"),
        MarineFuel("LNG_OTTO_SLIP_3P1", 50.0, 14.5, 0.42, 0.46, 650.0, 14.0, 56.1, 16.5, 0.031, 0.0, 0.0, 0.015,
                   "LNG dual-fuel LPDF Otto (3.1% CH4 slip, FuelEU Maritime default; IMO 4th 3.5%)"),
        MarineFuel("LNG_HPDI_SLIP_0P2", 50.0, 14.5, 0.42, 0.49, 650.0, 18.0, 56.1, 16.5, 0.002, 0.0, 0.0, 0.015,
                   "LNG high-pressure diesel-cycle (0.2% CH4 slip; -$80/t vs VLSFO on fuel price)"),
        MarineFuel("E_NH3_ULTRA_0P02", 18.6, 8.9, 0.35, 0.47, nh3_bunker, 18.0, 0.0, 0.0, 0.0, 0.0002, N_FRAC_NH3, 0.05,
                   "Green e-NH3 w/ 0.02% N-to-N2O + 5% MGO pilot (61.2 g/kWh, +82% above e-MeOH!)"),
        MarineFuel("E_NH3_LOW_N2O_0P1", 18.6, 8.9, 0.35, 0.47, nh3_bunker, 16.0, 0.0, 0.0, 0.0, 0.001, N_FRAC_NH3, 0.05,
                   "Green e-NH3 + SCR (0.1% N slip -> still +138 g/kWh N2O!)"),
        MarineFuel("E_NH3_MID_N2O_0P5", 18.6, 8.9, 0.35, 0.47, nh3_bunker, 14.0, 0.0, 0.0, 0.0, 0.005, N_FRAC_NH3, 0.05,
                   "Green e-NH3, 0.5% N-to-N2O slip (ALREADY +10% WORSE than VLSFO!)"),
        MarineFuel("E_NH3_HIGH_N2O_2P0", 18.6, 8.9, 0.35, 0.47, nh3_bunker, 12.0, 0.0, 0.0, 0.0, 0.020, N_FRAC_NH3, 0.05,
                   "Green e-NH3, 2.0% N-to-N2O trap (4.25x WORSE than VLSFO!)"),
        MarineFuel("E_MEOH_PS_CO2", 19.9, 14.8, 0.14, 0.47, meoh_ps, 9.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.05,
                   "Green e-MeOH w/ $60/t point-source/bio CO2 (5% MGO pilot)"),
        MarineFuel("E_MEOH_DAC_CO2", 19.9, 14.8, 0.14, 0.47, meoh_dac, 9.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.05,
                   "Green e-MeOH w/ $200/t DAC CO2 (scalable zero-fossil carbon, 5% MGO pilot)"),
        MarineFuel("LH2_CRYO_FC", 120.0, 4.9, 1.35, 0.54, lh2_bunker, 42.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                   "LH2 (-253 C) + PEM FC: 6.17x tanked vol vs VLSFO (Type C tank 1.0-2.3x mass)"),
    ]

    vlsfo = eval_fuel(fuels[0])
    frows = []
    for f in fuels:
        r = eval_fuel(f)
        d_em = (vlsfo["total_g_kwh_100"] - r["total_g_kwh_100"]) / 1000.0
        d_cost = r["total_usd_mwh_shaft"] - vlsfo["total_usd_mwh_shaft"]
        r["avoided_pct_100"] = round(100.0 * d_em / (vlsfo["total_g_kwh_100"] / 1000.0), 1)
        r["avoided_pct_20"] = round(100.0 * (vlsfo["total_g_kwh_20"] - r["total_g_kwh_20"]) / vlsfo["total_g_kwh_20"], 1)
        if f.name == "VLSFO_MGO_ICE":
            r["usd_per_tco2e100"] = 0.0
        elif d_em > 0.01:
            r["usd_per_tco2e100"] = round(d_cost / d_em, 1)
        else:
            r["usd_per_tco2e100"] = ""  # net emissions increase (no positive abatement)
        frows.append(r)
        print(
            f"[MAR] {r['fuel']:20s} ${r['total_usd_mwh_shaft']:6.1f}/MWh | "
            f"GHG100={r['total_g_kwh_100']:6.1f} ({r['avoided_pct_100']:+6.1f}%) | "
            f"GHG20={r['total_g_kwh_20']:5.1f} | Vol={r['vol_ratio_vs_vlsfo']:4.2f}x | $/t={str(r['usd_per_tco2e100']):>6s}"
        )

    with (out_dir / "marine_fuels.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(frows[0].keys()))
        w.writeheader()
        w.writerows(frows)

    brows = battery_range_wall()
    with (out_dir / "battery_range_wall.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(brows[0].keys()))
        w.writeheader()
        w.writerows(brows)

    def _cum(e30: float, e50: float) -> float:
        return sum(e30 + min(1.0, (y - 2030.0) / 20.0) * (e50 - e30) for y in range(2030, 2061))

    bau_cum = _cum(GLOBAL_SHIPPING_GT_YR, GLOBAL_SHIPPING_GT_YR)
    lrows = []
    for key, label, is_ch4_slcp in [
        ("VLSFO_MGO_ICE", "BAU_VLSFO", False),
        ("LNG_OTTO_SLIP_3P1", "LNG_LPDF_TRAP", True),
        ("E_NH3_MID_N2O_0P5", "E_NH3_0P5_N2O_TRAP", False),
        ("E_NH3_LOW_N2O_0P1", "E_NH3_0P1_SCR", False),
        ("E_NH3_ULTRA_0P02", "E_NH3_0P02_ULTRA_SCR", False),
        ("E_MEOH_DAC_CO2", "E_MEOH_DAC", False),
    ]:
        row = [r for r in frows if r["fuel"] == key][0]
        frac = row["total_g_kwh_100"] / vlsfo["total_g_kwh_100"]
        e50 = GLOBAL_SHIPPING_GT_YR * frac
        cum = _cum(GLOBAL_SHIPPING_GT_YR, e50)
        av = bau_cum - cum
        lrows.append({
            "scenario": label,
            "em_2030_gt_yr": round(GLOBAL_SHIPPING_GT_YR, 3),
            "em_2050_2060_gt_yr": round(e50, 3),
            "cum_2030_2060_gt_co2e": round(cum, 2),
            "avoided_vs_bau_gt_co2e": round(av, 2),
            "avoided_pct": round(100.0 * av / bau_cum, 1),
            "tcre_warming_avoided_c": "" if is_ch4_slcp else round(av * TCRE_C_PER_GT_CO2, 4),
        })
    with (out_dir / "maritime_global_ledger.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lrows[0].keys()))
        w.writeheader()
        w.writerows(lrows)
    print(f"Saved marine_fuels.csv, battery_range_wall.csv, maritime_global_ledger.csv (Pilbara 2035 NH3=${nh3_2035:.2f}/t)")


if __name__ == "__main__":
    main()
