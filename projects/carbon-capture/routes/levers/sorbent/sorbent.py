#!/usr/bin/env python3
"""Sorbent line ($ per gross t CO2) for direct-air-capture sorbent classes.
Stdlib only, no network. Run: python3 -B sorbent.py  (prints tables, writes CSVs)."""
import csv, math, pathlib

HERE = pathlib.Path(__file__).parent
R = 0.0556          # real rate that gives a 7.5 %/y capital recovery over 25 y [A]
UP = 0.90           # uptime [A]
MCO2 = 0.04401      # kg/mol

def annuity(life):
    """capital recovery factor per year for an asset replaced every `life` years"""
    return R / (1 - (1 + R) ** -life)

def inventory(q, cpd):
    """kg sorbent per (t CO2/yr)"""
    return 1000 / (q * MCO2 * cpd * 365 * UP)

def cost(price, q, cpd, life):
    return price * inventory(q, cpd) * annuity(life)

def price_for(target, q, cpd, life):
    return target / (inventory(q, cpd) * annuity(life))

def cycles_for(target, price, q, cpd):
    """cycles to failure needed for `target`; None if interest alone exceeds it"""
    a = target / (price * inventory(q, cpd))
    if a <= R:
        return None
    life = -math.log(1 - R / a) / math.log(1 + R)
    return life * cpd * 365 * UP

def life_of(cycles, cpd):
    return cycles / (cpd * 365 * UP)

# Solid cyclic sorbents. price $/kg, q mol/kg, cpd cycles/day, demo = cycles actually tested,
# life = life in years used by a study (None if none). See README for each source.
SOLIDS = [
 # cls, material, price, price_kind, q, cpd, demo, demo_note, life, evidence, src, tag
 ("supported amine", "generic amine, NETL/NAS low price", 15, "literature estimate", 1.2, 7.3, None,
  "none; 0.5 y assumed", 0.5, "model", "netl2022", "S"),
 ("supported amine", "PEI on silica, material-price floor (50/50)", (8.66 + 0.874) / 2, "derived from trade prices",
  1.2, 7.3, 275, "lab TSA, Lewatit (not this material) 4.8 % loss; field unit ran ~12,000 cycles per contactor, fade unpublished", None, "AI calculation", "emr_pei;emr_sg;liege2026", "D"),
 ("supported amine", "amine resin Lewatit, price borrowed from NETL low", 15, "assumed", 1.2, 7.3, 180,
  "air-flow cycling, 31 % capacity loss", None, "lab", "liege2026;netl2022", "A"),
 ("amine MOF", "mmen-Mg2(dobpdc), aqueous-route MOF price low", 13, "TEA estimate", 2.0, 7.3, 10,
  "lab TSA, stable; sister 2-ampd MOF 750 humid cycles at 4 % CO2, 6 % diamine loss", None, "lab + TEA", "liege2026;chen2024", "D"),
 ("COF", "COF-999, hypothetical $15/kg", 15, "assumed", 1.2, 5, 100,
  "outdoor air, Berkeley, no loss", None, "lab, outdoor air", "cof2024", "A"),
 ("zeolite, cold dry air", "13X at -20 C", 2.43, "market-research price", 2.83, 7.3, 5,
  "lab TSA; water removal excluded", None, "lab", "liege2026;gir13x", "S"),
 ("zeolite, ambient", "13X at 25 C", 2.43, "market-research price", 0.33, 7.3, 5,
  "humid cycles degrade uptake", None, "lab", "liege2026;gir13x", "S"),
 ("carbonate on carbon", "K2CO3 on activated carbon (30 % salt)", 0.7 * 3.15 + 0.3 * 1.098, "derived from trade prices",
  0.75, 4, 50, "moisture swing, 40 % loss by leaching", None, "lab", "liege2026;netl2022;intratec_ac;emr_k2co3", "D"),
]

def solids_rows():
    out = []
    for cls, mat, p, pk, q, cpd, demo, note, life, ev, src, tag in SOLIDS:
        L = life if life else life_of(demo, cpd)
        row = dict(cls=cls, material=mat, price_usd_per_kg=round(p, 2), price_kind=pk, capacity_mol_per_kg=q,
                   cycles_per_day=cpd, cycles_demonstrated=demo if demo else "", demonstration=note,
                   life_used_years=round(L, 3), inventory_kg_per_tyr=round(inventory(q, cpd), 1),
                   cost_usd_per_t=round(cost(p, q, cpd, L), 1),  # if life ends at life_used_years
                   cost_if_5yr_life=round(cost(p, q, cpd, 5), 2))
        for t in (5, 2, 1):
            c = cycles_for(t, p, q, cpd)
            row[f"cycles_for_{t}usd"] = round(c) if c else "unreachable"
            row[f"price_for_{t}usd_at_5yr"] = round(price_for(t, q, cpd, 5), 2)
        row.update(evidence_class=ev, source_key=src, tag=tag, cost_elsewhere=elsewhere(cls))
        out.append(row)
    return out

# ---- consumption-based lines (no financing): $/t = kg consumed per t x $/kg ----
def koh_drift():
    g_captured_per_m3 = 420e-6 * 44.01 / 0.02445 * 0.745   # g CO2 per m3 air, 74.5 % capture (Keith) [A/S]
    air_m3_per_t = 1e6 / g_captured_per_m3
    return 0.6e-6 * air_m3_per_t                          # kg KOH/t at 0.6 mg/m3 upper bound

def mcqueen_mgco3(loss):
    return loss * 84.31 / (44.01 * 0.9)                   # t MgCO3 makeup per t CO2

# $/t of mineral ground to size: Table 2 lower bound $8,760M for 3,504 plots x 50,000 t
MG_GROUND = 8760e6 / (3504 * 50000)

def regeneration():
    """What the cheap sorbents cost elsewhere: regeneration only, no contactor. (text, value) pairs."""
    gas, el = 3.5, 30.0                                   # $/GJ (Keith, McQueen), $/MWh (Keith low case)
    tpc = 779.5 / 510.1                                   # Keith Table 3, Nth plant: total project / direct field cost
    cap = lambda musd: musd * tpc / 0.98 * 0.075 / 0.9    # $M direct -> $/t at 7.5 %/y, 90 % use, 0.98 Mt/y
    zeo = (0.92 * 220 / 2.83 + 45) / 44.01                # GJ/t: heat 13X -20 to 200 C (cp 0.92 [A]) + 45 kJ/mol
    co2 = 420e-6 * 101325 / (8.314 * 253.15) * 44.01 * 0.745    # g CO2 captured per m3 at -20 C
    return dict(ca_gas=5.25 * gas, ca_kiln=cap(63.6), ca_kiln_asu=cap(63.6 + 46.7),
                ca_train=cap(94.8 + 63.6 + 46.7 + 24.8),  # pellet reactor, calciner-slaker, oxygen plant, fines filter
                caco3_floor_gj=178 / 44.01, mgco3_floor_gj=118 / 44.01,
                caco3_floor=178 / 44.01 * gas, mgco3_floor=118 / 44.01 * gas,
                mgo_lo=5.89 * gas, mgo_hi=7.97 * gas,
                eca_lo=4.9 / 3.6 * el, eca_hi=6.2 / 3.6 * el,
                bpm_lo=3.65 / 3.6 * el, bpm_hi=6.60 / 3.6 * el,
                bpm_kwh_lo=3650 / 3.6, bpm_kwh_hi=6600 / 3.6,
                zeolite_gj=zeo, zeolite_heat=zeo * gas, zeolite_water=0.88 / co2)

def elsewhere(cls):
    g = regeneration()
    ca = f"kiln gas ${g['ca_gas']:.0f}/t + regeneration capital ${g['ca_train']:.0f}/t (Keith, Nth plant); or bipolar-membrane power ${g['bpm_lo']:.0f}-{g['bpm_hi']:.0f}/t at $30/MWh + membranes"
    return {"aqueous KOH + Ca loop": ca,
            "CaO looping": f"kiln heat ${g['caco3_floor']:.0f}/t at the thermodynamic minimum; electric kiln ${g['eca_lo']:.0f}-{g['eca_hi']:.0f}/t",
            "MgO ambient looping": f"kiln gas ${g['mgo_lo']:.0f}-{g['mgo_hi']:.0f}/t; whole process $46-159 per net t (McQueen)",
            "zeolite, cold dry air": f"heat about {g['zeolite_gj']:.1f} GJ/t (${g['zeolite_heat']:.0f}/t) plus removing up to {g['zeolite_water']:.1f} t water per t CO2",
            }.get(cls, "")

def cao_loop(loss, price_per_t, per_t):
    return loss * per_t * price_per_t

def consumption_rows():
    koh = koh_drift()
    ca_makeup = 3.4 / (0.98e6 / 8760)      # t CaCO3 per t CO2: Keith Fig. 2 makeup, 0.98 Mt/y plant
    return [
     ("aqueous KOH + Ca loop", "drift upper bound KOH + Ca purge (Keith)", koh * 0.87 + 0.22, "D", "keith2018;emr_koh"),
     ("aqueous KOH + Ca loop", "same, Ca makeup repriced at USGS $18.50/t stone", koh * 0.87 + ca_makeup * 18.5, "D", "keith2018;emr_koh;usgs_stone"),
     ("aqueous KOH + Ca loop", "KOH use at literature low, 0.4 kg/t", 0.4 * 0.87 + 0.22, "D", "chanal2024;emr_koh"),
     ("aqueous KOH + Ca loop", "KOH use at literature high, 38 kg/t", 38 * 0.87 + 0.22, "D", "chanal2024;emr_koh"),
     ("MgO ambient looping", "5 % loss/cycle, mineral at $10/t (McQueen)", mcqueen_mgco3(0.05) * 10, "D", "mcqueen2020"),
     ("MgO ambient looping", "10 % loss/cycle, mineral at $10/t", mcqueen_mgco3(0.10) * 10, "D", "mcqueen2020"),
     ("MgO ambient looping", "5 % loss/cycle, ground mineral at $50/t (McQueen Table 2)", mcqueen_mgco3(0.05) * MG_GROUND, "D", "mcqueen2020"),
     ("MgO ambient looping", "10 % loss/cycle, ground mineral at $50/t", mcqueen_mgco3(0.10) * MG_GROUND, "D", "mcqueen2020"),
     ("CaO looping", "5 % loss/cycle replaced as crushed limestone $18.50/t", cao_loop(.05, 18.5, 100.09/(44.01*.85)), "A", "usgs_stone"),
     ("CaO looping", "5 % loss/cycle replaced as quicklime $260/t", cao_loop(.05, 260, 56.08/(44.01*.85)), "A", "usgs_lime"),
     ("supported amine", "3 kg/t (Climeworks-data low end) at $4.8/kg floor", 3 * (8.66 + .874) / 2, "D", "chanal2024;emr_pei;emr_sg"),
     ("supported amine", "3 kg/t at $15/kg", 3 * 15, "D", "chanal2024;netl2022"),
     ("supported amine", "7.5 kg/t (Deutz & Bardow) at $4.8/kg floor", 7.5 * (8.66 + .874) / 2, "D", "iop2021;emr_pei;emr_sg"),
     ("supported amine", "7.5 kg/t at $15/kg", 7.5 * 15, "D", "iop2021;netl2022"),
     ("supported amine", "7.5 kg/t at $50/kg", 7.5 * 50, "D", "iop2021;burger2024"),
     ("carbonate on carbon", "K2CO3 leach re-impregnated, carbon reused", 0.3*0.4/(50*0.75*0.04401) * 1000 * 1.098, "D", "liege2026;emr_k2co3"),
    ]

COMMODITY = [  # material, $/t, note, source, tag
 ("crushed stone (mostly limestone)", 18.5, "US 2025 average", "usgs_stone", "S"),
 ("natural zeolite", 50, "low end of $50-300", "usgs_zeolite", "S"),
 ("soda ash", 150, "US 2025 fob", "usgs_soda", "S"),
 ("quicklime", 260, "US 2025 at plant", "usgs_lime", "S"),
 ("caustic soda", 463, "US May 2026", "intratec_naoh", "S"),
 ("caustic potash", 870, "global 2025 Q4", "emr_koh", "S"),
 ("silica gel", 874, "global 2026 Q2", "emr_sg", "S"),
 ("potassium carbonate", 1098, "global 2026 Q2", "emr_k2co3", "S"),
 ("zeolite 13X (air separation)", 2430, "2025 average", "gir13x", "S"),
 ("ion-exchange resin, as shipped wet", 2300, "China export unit value 2024, sibling note", "enrich_note", "S"),
 ("activated carbon", 3150, "US May 2026 (China 1890)", "intratec_ac", "S"),
 ("polyethylenimine", 8660, "global 2026 Q2", "emr_pei", "S"),
]

def write(name, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)

def main():
    s = sorted(solids_rows(), key=lambda r: r["cost_usd_per_t"])
    extra = []
    def add(cls, mat, price, q, cyc, demo, life, c, ev, src, tag):
        r = {k: "" for k in s[0]}
        r.update(cls=cls, material=mat, price_usd_per_kg=price, capacity_mol_per_kg=q, cycles_per_day=cyc,
                 cycles_demonstrated=demo, life_used_years=life, cost_usd_per_t=c, evidence_class=ev,
                 source_key=src, tag=tag, cost_elsewhere=elsewhere(cls))
        extra.append(r)
    for cls, mat, c, tag, src in consumption_rows():
        add(cls, mat, "", "", "", "", "", round(c, 2), "AI calculation", src, tag)
    add("moisture-swing resin", "central case (sibling note, after its own check)", "", "", "", "outdoor fade to 10 % of capacity after 302 days (algae pond)", "", 39, "AI calculation", "enrich_note", "D")
    add("moisture-swing resin", "optimistic (sibling note, 5 y)", 4.6, 0.70, 12, "", 5, 8.9, "AI calculation", "enrich_note", "A")
    add("electrochemical: quinone electro-swing", "polyanthraquinone electrode, 0.6-10 % CO2 feed", "", "", "", 7000, "", "", "lab", "voskian2019", "S")
    add("electrochemical: MnO2 surface mineralization", "membrane-electrode assembly, 400 ppm", "", 0.42, round(24/1.4,1), round(1000/1.4), "", 142, "lab; authors' estimate, $90 capital + $52 operating", "liu2026", "S")
    # bipolar membrane line, rough
    j, fe, life = 1000.0, 0.8, 3.0
    t_per_m2_yr = j * 3.156e7 * UP / 96485 * fe * MCO2 / 1000
    bpm = (750 + 75) * annuity(life) / t_per_m2_yr
    add("electrochemical: bipolar membrane", "BPM+IEM $825/m2, 1000 A/m2, 3 y", "", "", "", "", 3, round(bpm, 1), "AI calculation", "burger2024", "A")
    write("sorbents.csv", s + extra)

    print("SOLIDS (sorted by cost at demonstrated/assumed life)")
    for r in s:
        print(f"{r['material'][:50]:50s} ${r['price_usd_per_kg']:6} q={r['capacity_mol_per_kg']} L={r['life_used_years']}y "
              f"inv={r['inventory_kg_per_tyr']} $/t={r['cost_usd_per_t']} 5y={r['cost_if_5yr_life']} "
              f"N5={r['cycles_for_5usd']} N2={r['cycles_for_2usd']} N1={r['cycles_for_1usd']} "
              f"P5={r['price_for_5usd_at_5yr']} P1={r['price_for_1usd_at_5yr']}")
    print("\nCONSUMPTION LINES"); [print(f"{a:22s} {b:58s} {c:8.2f} [{d}]") for a, b, c, d, _ in consumption_rows()]
    print("KOH drift kg/t", round(koh_drift(), 2), " bpm $/t", round(bpm, 1), "t/m2/yr", round(t_per_m2_yr, 1))
    print("\nkg of material that may be consumed per t CO2 for $5 / $2 / $1")
    com = []
    for m, p, note, src, tag in COMMODITY:
        d = dict(material=m, usd_per_t=p, note=note, kg_per_tco2_at_5usd=round(5000 / p, 2),
                 kg_per_tco2_at_2usd=round(2000 / p, 2), kg_per_tco2_at_1usd=round(1000 / p, 2), source_key=src, tag=tag)
        com.append(d); print(f"{m:38s} {p:7} {d['kg_per_tco2_at_5usd']:8} {d['kg_per_tco2_at_2usd']:8} {d['kg_per_tco2_at_1usd']:8}")
    write("commodities.csv", com)
    for f in (0.0075, 0.00033):
        print(f"cycles equivalent of {f*1000:g} kg/t at 1.2 mol/kg:", round(1 / f / (1.2 * MCO2)))
    for t in (5, 2, 1):
        print(f"max loss per loop for ${t}: MgO {t / (mcqueen_mgco3(1) * 10):.3f}, limestone {t / cao_loop(1, 18.5, 100.09/(44.01*.85)):.3f}")
    print("max CaO loss/cycle for $5, limestone feed", round(5 / cao_loop(1, 18.5, 100.09/(44.01*.85)), 3),
          "quicklime", round(5 / cao_loop(1, 260, 56.08/(44.01*.85)), 3))
    print("MgO makeup t/t at 5%:", round(mcqueen_mgco3(.05), 3), "breakeven $/t for $5:", round(5 / mcqueen_mgco3(.05)))

    for t in (5, 2, 1):
        print(f"max MgO loss per loop for ${t} at ${MG_GROUND:.0f}/t ground mineral: {t / (mcqueen_mgco3(1) * MG_GROUND):.3f}")
    print("field unit cycles per contactor, 3300 h at 990 s:", round(3300 * 3600 / 990))
    for f in (3, 2.3, 14):
        print(f"{f} kg/t = {round(1000 / f / (1.2 * MCO2))} cycles at 1.2 mol/kg")
    print("\nREGENERATION ($/t unless the name says otherwise)")
    for k, v in regeneration().items():
        print(f"  {k:16s} {v:8.2f}")

    led = []
    def L(variant, ev, gross, missing, constraint, src, tag):
        led.append(dict(route="sorbent line only", variant=variant, evidence_class=ev, basis_year="mixed 2018-2026",
            gross_cost_usd_per_t=gross, net_factor="", net_cost_usd_per_net_t="", lowest_credible_usd_per_net_t="",
            durability_class="", scale_mt_per_yr_at_that_cost="", items_included="sorbent purchase, replacement, interest on inventory",
            items_missing=missing, binding_constraint=constraint, source_keys=src, tag=tag))
    rest = "contactor, energy, O&M, water, storage, MRV, net factor"
    c = {(a, b): round(x, 2) for a, b, x, *_ in consumption_rows()}
    L("aqueous KOH + Ca loop", "pilot drift + design", f"{c[('aqueous KOH + Ca loop', 'drift upper bound KOH + Ca purge (Keith)')]}-{c[('aqueous KOH + Ca loop', 'same, Ca makeup repriced at USGS $18.50/t stone')]}",
      rest + "; KOH losses other than drift (literature range for total KOH use is 0.4-38 kg/t)", "calciner and energy, not sorbent", "keith2018;emr_koh", "D")
    L("supported amine, 3-7.5 kg/t", "study inventory, second-hand", f"{c[('supported amine','3 kg/t (Climeworks-data low end) at $4.8/kg floor')]:.0f}-{c[('supported amine','7.5 kg/t at $50/kg')]:.0f}",
      rest, "amine loss per tonne captured", "iop2021;chanal2024;netl2022", "D")
    L("supported amine, NETL generic", "model", next(r for r in s if r["material"].startswith("generic"))["cost_usd_per_t"], rest, "0.5 y assumed life", "netl2022", "D")
    L("MgO ambient looping", "model, losses assumed", f"{mcqueen_mgco3(.05)*10:.1f}-{mcqueen_mgco3(.1)*MG_GROUND:.1f}", rest, "losses and reactivity unmeasured in field", "mcqueen2020", "D")
    L("moisture-swing resin", "sibling note", "8.9-443", rest, "outdoor life", "enrich_note", "D")
    write("ledger.csv", led)

if __name__ == "__main__":
    main()
