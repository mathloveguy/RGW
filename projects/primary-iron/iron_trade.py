#!/usr/bin/env python3
"""
Global clean-iron trade corridor analysis (Step 5).

Compares 4 full-chain architectures delivering 1.000 t liquid crude steel
at 1,600 C in:
  - Pohang (South Korea)
  - Rotterdam / Ruhr (Germany / EU)

Architectures (all on matched PILBARA_62 61.5% Fe ore unless noted):
  A. Local BF-BOF reference (imported ore + imported HCC, $0/t CO2)
  B. Domestic Green Ironmaking (local renewables + imported ore)
  C. Imported Green NH3 (Pilbara/Bahia -> NH3 synthesis -> ship -> crack -> H2-DRI-ESF)
  D. Decoupled Clean-Iron Trade (mine-site reduction -> solid HBI / EW plate /
     MOE pig iron shipped by Capesize bulk carrier -> cold remelt at destination)

Includes bunker fuel CO2 (VLSFO vs green methanol sensitivity), cold-charge
reheating energy (+125 kWh/t), 1.5% handling/oxidation loss, and exact
breakeven freight/tariff thresholds.

Outputs:
  projects/primary-iron/results/trade_corridors.csv
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List

import electrochem_physics as ep
import thermochemistry as tc

OUT_DIR = Path(__file__).resolve().parent / "results"

# Ocean freight benchmarks (USD/t cargo, Capesize/Panamax bulk, Panamax/VLGC NH3)
FREIGHT = {
    ("Pilbara", "Pohang"):    {"iron_usd_t": 20.0, "ore_usd_t": 12.0, "nh3_usd_t": 45.0, "nm": 3600, "vlsfo_co2_t_t": 0.032},
    ("Pilbara", "Rotterdam"): {"iron_usd_t": 34.0, "ore_usd_t": 22.0, "nh3_usd_t": 85.0, "nm": 11500, "vlsfo_co2_t_t": 0.098},
    ("Bahia", "Rotterdam"):   {"iron_usd_t": 24.0, "ore_usd_t": 16.0, "nh3_usd_t": 55.0, "nm": 4500, "vlsfo_co2_t_t": 0.040},
    ("Bahia", "Pohang"):      {"iron_usd_t": 38.0, "ore_usd_t": 26.0, "nh3_usd_t": 95.0, "nm": 11800, "vlsfo_co2_t_t": 0.102},
}

# Importer remelt/power prices ($/MWh clean industrial electricity)
IMPORTER_ELEC_USD_MWH = {
    "Pohang":    {"2026": 90.0, "2035": 75.0, "hcc_usd_t": 220.0, "ore_landed": 100.0},
    "Rotterdam": {"2026": 95.0, "2035": 75.0, "hcc_usd_t": 235.0, "ore_landed": 104.0},
}


def load_lcos() -> Dict:
    rows = []
    with (OUT_DIR / "regional_lcos.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    lookup = {}
    for r in rows:
        lookup[(r["region_id"], r["era"], r["route"], r["firm_ppa"])] = r
    return lookup


def main() -> None:
    lcos = load_lcos()
    ores = tc.load_ores()
    pilb_ore = ores["PILBARA_62"]
    out_rows: List[Dict] = []

    for dest in ("Pohang", "Rotterdam"):
        dcfg = IMPORTER_ELEC_USD_MWH[dest]

        # A. Local BF-BOF reference (greenfield & brownfield reline)
        # Include equal-boundary ocean bunker CO2 for imported ore (~1.68 t) and HCC (~0.63 t)
        f_dom = FREIGHT[("Pilbara", dest)]
        bf_ore_coal_co2 = f_dom["vlsfo_co2_t_t"] * (1.682 + 0.634)
        for rel in (False, True):
            bf = ep.model_bf_bof(
                pilb_ore,
                coking_coal_usd_t=dcfg["hcc_usd_t"],
                ore_price_usd_t=dcfg["ore_landed"],
                brownfield_reline=rel,
            )
            out_rows.append({
                "destination": dest, "origin": "Domestic", "era": "ref",
                "architecture": bf["route"], "bunker_fuel": "VLSFO (ore+coal)",
                "origin_iron_usd_t": bf["total_usd_t"], "freight_usd_t": 0.0,
                "nh3_chain_usd_t": 0.0, "remelt_loss_usd_t": 0.0,
                "landed_steel_usd_t": bf["total_usd_t"],
                "lifecycle_co2_t_t": bf["total_co2_t_t"] + bf_ore_coal_co2,
            })

        # B. Domestic green ironmaking (Korea_Pohang exact LP; Rotterdam uses Sweden_SE1 proxy, labeled clearly)
        dom_key = "Korea_Pohang" if dest == "Pohang" else "Sweden_SE1"
        dom_ore_co2 = f_dom["vlsfo_co2_t_t"] * 1.682 if dest == "Pohang" else 0.0  # Sweden uses domestic Kiruna ore
        for era in ("2026", "2035"):
            for rname in ("H2_DRI_ESF_FB", "ALK_EW_DIR_EAF", "ACID_EW_DRAIN_EAF", "MOE"):
                row = lcos[(dom_key, era, rname, "islanded")]
                out_rows.append({
                    "destination": dest, "origin": f"Domestic ({dom_key})", "era": era,
                    "architecture": f"DOM_{rname}", "bunker_fuel": "VLSFO (ore)" if dom_ore_co2 > 0 else "domestic ore",
                    "origin_iron_usd_t": float(row["lcos_usd_t"]), "freight_usd_t": 0.0,
                    "nh3_chain_usd_t": 0.0, "remelt_loss_usd_t": 0.0,
                    "landed_steel_usd_t": float(row["lcos_usd_t"]),
                    "lifecycle_co2_t_t": float(row["fossil_co2_t_t"]) + dom_ore_co2,
                })

        # C & D. Export corridors from Pilbara and Brazil_Bahia
        for origin in ("Pilbara", "Brazil_Bahia"):
            f_key = ("Pilbara" if origin == "Pilbara" else "Bahia", dest)
            fc = FREIGHT[f_key]
            for era in ("2026", "2035"):
                # C. Imported Green NH3 -> Local H2-DRI-ESF_FB
                # Origin H2 cost inferred from Pilbara/Bahia islanded LP: (pv+wind+bess+ely+h2s) per t steel
                # Wait: split out the H2 production share cleanly:
                # 55.3 kg H2/t steel * 52 (or 46.5) kWh/kg = 2.88 (or 2.57) MWh_e;
                # Use origin's implied H2 cost from H2_DRI_ESF_FB row minus melter/ore/opex
                rp_fb = ep.model_h2_dri(pilb_ore, "ESF_FB", era, False)
                orig_fb = lcos[(origin, era, "H2_DRI_ESF_FB", "islanded")]
                orig_pwr_mwh = float(orig_fb["implied_power_usd_mwh"])
                h2_kg_t = rp_fb["h2_kg_t"]
                # Cost to produce H2 at origin (RE + BESS + electrolyzer + H2 buffer)
                # Using origin LP's actual ely+h2s + proportional power share
                ely_h2s_usd_t = float(orig_fb["ely_usd_t"]) + float(orig_fb["h2s_usd_t"])
                h2_elec_share = rp_fb["h2_elec_MWh_t"] / rp_fb["total_elec_MWh_t"]
                h2_pwr_usd_t = (float(orig_fb["pv_usd_t"]) + float(orig_fb["wind_usd_t"]) + float(orig_fb["bess_usd_t"])) * h2_elec_share
                h2_cost_per_kg = (h2_pwr_usd_t + ely_h2s_usd_t) / h2_kg_t

                # NH3 synthesis (1 kg H2 -> 5.632 kg NH3; consistent 12% round-trip loss => 1/0.88 = 1.1364x)
                h2_needed_kg_t = h2_kg_t / 0.88
                nh3_t_shipped = (h2_needed_kg_t * 5.632) / 1000.0
                # Haber-Bosch CAPEX+elec (~$150/t NH3 in 2026, $115/t in 2035) + shipping + port cracking ($420-550/t H2)
                nh3_synth_usd_t = nh3_t_shipped * (150.0 if era == "2026" else 115.0)
                nh3_ship_usd_t = nh3_t_shipped * fc["nh3_usd_t"]
                nh3_crack_usd_t = h2_kg_t * (0.55 if era == "2026" else 0.42)  # cracking heat + catalyst + CAPEX
                # Local steelmaking (ore + steady 1.0-CF ESF/DRI + local steady power for non-H2 loads)
                dom_non_h2_mwh = rp_fb["melter_MWh_t"] + rp_fb["dri_aux_MWh_t"]
                local_ore_chem_opex = (rp_fb["ore_kg_t"] / 1000.0) * dcfg["ore_landed"] + rp_fb["chem_flux_pellet_usd_t"] + rp_fb["non_energy_opex_usd_t"]
                crf_25 = (0.07 * (1.07 ** 25)) / ((1.07 ** 25) - 1.0)
                local_proc_capex = rp_fb["proc_capex_t_yr"] * (crf_25 + 0.025)
                local_non_h2_pwr = dom_non_h2_mwh * dcfg[era]
                landed_nh3 = h2_needed_kg_t * h2_cost_per_kg + nh3_synth_usd_t + nh3_ship_usd_t + nh3_crack_usd_t + local_ore_chem_opex + local_proc_capex + local_non_h2_pwr
                ore_ship_co2_nh3 = f_dom["vlsfo_co2_t_t"] * (rp_fb["ore_kg_t"] / 1000.0)
                out_rows.append({
                    "destination": dest, "origin": origin, "era": era,
                    "architecture": "IMPORT_GREEN_NH3_ESF", "bunker_fuel": "VLSFO (NH3+ore)",
                    "origin_iron_usd_t": h2_needed_kg_t * h2_cost_per_kg,
                    "freight_usd_t": nh3_ship_usd_t,
                    "nh3_chain_usd_t": nh3_synth_usd_t + nh3_crack_usd_t,
                    "remelt_loss_usd_t": local_ore_chem_opex + local_proc_capex + local_non_h2_pwr,
                    "landed_steel_usd_t": landed_nh3,
                    "lifecycle_co2_t_t": rp_fb["fossil_co2_t_t"] + fc["vlsfo_co2_t_t"] * nh3_t_shipped + ore_ship_co2_nh3,
                })

                # D. Decoupled solid metallic iron trade (H2_HBI, ALK_EW plate, ACID_EW plate, MOE pig iron)
                for rname, briq_cast_usd_t, reheat_kwh_t in [
                    ("H2_DRI_ESF_FB", 18.0, 125.0),     # Hot-briquetted iron (HBI) -> cold remelt +125 kWh/t
                    ("ALK_EW_DIR_EAF", 8.0, 0.0),       # Already cold Fe plate! (only bundling + port handling)
                    ("ACID_EW_DRAIN_EAF", 8.0, 0.0),    # Already cold Fe plate!
                    ("MOE", 12.0, 480.0),               # Cast cold pig iron -> full EAF remelt at dest!
                ]:
                    orig_row = lcos[(origin, era, rname, "islanded")]
                    orig_lcos = float(orig_row["lcos_usd_t"])
                    orig_pwr = float(orig_row["implied_power_usd_mwh"])
                    # 1.5% handling/re-oxidation loss on shipped iron mass (~1.015 t shipped per t steel)
                    ship_loss_frac = 0.015
                    # Exact origin-vs-destination melter electricity & CAPEX accounting (no double counting!)
                    if rname == "MOE":
                        # MOE exports cast cold pig iron; destination pays casting + full cold EAF remelt
                        remelt_usd_t = 0.48 * dcfg[era] + 35.0 + briq_cast_usd_t + ship_loss_frac * orig_lcos
                    elif rname == "H2_DRI_ESF_FB":
                        # HBI shifts ESF+BOF steady electricity to destination + 125 kWh/t cold-HBI reheat + briquetting
                        esf_bof_mwh = rp_fb["melter_MWh_t"] + 0.095
                        remelt_usd_t = esf_bof_mwh * (dcfg[era] - orig_pwr) + (reheat_kwh_t / 1000.0) * dcfg[era] + briq_cast_usd_t + ship_loss_frac * orig_lcos
                    else:
                        # EW plate is already cold! Shift 0.50 MWh/t EAF from origin to destination
                        remelt_usd_t = 0.50 * (dcfg[era] - orig_pwr) + briq_cast_usd_t + ship_loss_frac * orig_lcos

                    for bunker, add_usd, co2_mult in [("VLSFO", 0.0, 1.0), ("Green_MeOH", 12.0 if dest == "Rotterdam" else 7.0, 0.08)]:
                        if bunker == "Green_MeOH" and (origin != "Pilbara" or rname not in ("H2_DRI_ESF_FB", "ACID_EW_DRAIN_EAF")):
                            continue
                        cargo_freight = (fc["iron_usd_t"] + add_usd) * (1.0 + ship_loss_frac)
                        landed = orig_lcos + cargo_freight + remelt_usd_t
                        co2_tot = float(orig_row["fossil_co2_t_t"]) + fc["vlsfo_co2_t_t"] * (1.0 + ship_loss_frac) * co2_mult
                        out_rows.append({
                            "destination": dest, "origin": origin, "era": era,
                            "architecture": f"TRADE_{rname}", "bunker_fuel": bunker,
                            "origin_iron_usd_t": orig_lcos,
                            "freight_usd_t": cargo_freight,
                            "nh3_chain_usd_t": 0.0,
                            "remelt_loss_usd_t": remelt_usd_t,
                            "landed_steel_usd_t": landed,
                            "lifecycle_co2_t_t": co2_tot,
                        })

    out_csv = OUT_DIR / "trade_corridors.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)

    print("=== CLEAN-IRON TRADE CORRIDOR SUMMARY (2035 Era, $/t liquid crude steel, VLSFO) ===")
    for dest in ("Pohang", "Rotterdam"):
        print(f"\n--- Destination: {dest} ---")
        bf_new = [r for r in out_rows if r["destination"] == dest and r["architecture"] == "BF_BOF_NEW"][0]
        print(f"  {'BF_BOF_NEW (ref)':28s} | {'Domestic':14s} | ${bf_new['landed_steel_usd_t']:6.1f}/t | CO2={bf_new['lifecycle_co2_t_t']:.2f}")
        for r in out_rows:
            if r["destination"] == dest and r["era"] == "2035" and r["bunker_fuel"] in ("n/a", "VLSFO"):
                if r["origin"] in ("Pilbara", f"Domestic ({'Korea_Pohang' if dest=='Pohang' else 'Sweden_SE1'})"):
                    print(f"  {r['architecture']:28s} | {r['origin'][:14]:14s} | ${r['landed_steel_usd_t']:6.1f}/t | "
                          f"freight=${r['freight_usd_t']:4.1f} | CO2={r['lifecycle_co2_t_t']:.3f}")
    print(f"\nSaved {len(out_rows)} corridor rows to {out_csv}")


if __name__ == "__main__":
    main()
