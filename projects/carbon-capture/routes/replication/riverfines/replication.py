#!/usr/bin/env python3
"""Blind rebuild: quarry carbonate fines dosed into rivers. Standard library only.
Run from this folder: python3 -B replication.py  (writes every CSV except frozen.csv and sources.csv).
frozen.csv is read, never written (create once with --freeze TIMESTAMP)."""
import csv, math, os, sys

CASES = ("worst", "central", "best")
# name: (worst, central, best, tag, source/why)
P = {
 "purity":      (0.85, 0.92, 0.97, "A", "CaCO3 mass fraction of fines"),
 "dissolved":   (0.30, 0.55, 0.90, "A", "share dissolved; anchored on dfo liming data 32-62 pct in lakes; best needs fine grind"),
 "carbonic":    (0.30, 0.70, 0.95, "A", "share of dissolution driven by carbonic acid, not sulfuric/nitric acid"),
 "river_keep":  (0.70, 0.90, 0.98, "A", "share not lost to degassing or re-precipitation in river"),
 "eta_sea":     (0.80, 0.84, 0.86, "S", "isometric_losses: about 0.84 mol DIC per mol alkalinity at 15 C"),
 "fines_price": (18.5, 5.0, 0.0, "A", "USD/t at gate; worst = mcs2026 crushed stone average 18.5 [S]"),
 "handling":    (3.0, 2.0, 1.0, "A", "loading, reclaim, drying USD/t"),
 "grind_GJ":    (1.0, 0.5, 0.07, "A", "GJ/t; strefler: 0.07 at 50 um, 3 at 2 um [S]"),
 "mill_fixed":  (15.0, 5.0, 2.0, "A", "mill capital and O&M USD/t; strefler 5 USD/t class [S]"),
 "usd_kWh":     (0.12, 0.09, 0.07, "A", "electricity; strefler 23.8 USD/GJ = 0.086 [S]"),
 "grid_kg_kWh": (0.60, 0.37, 0.05, "A", "grid emission factor"),
 "haul_km":     (150, 50, 10, "A", "quarry to doser, one way"),
 "usd_tkm":     (0.30, 0.17, 0.06, "A", "truck rate; search snippets 0.12-0.33 [U]; strefler 0.05 [S]"),
 "kg_tkm":      (0.12, 0.09, 0.06, "A", "truck emissions incl empty return"),
 "doser_capex": (300e3, 200e3, 100e3, "A", "USD per doser"),
 "doser_labor": (60e3, 40e3, 20e3, "A", "USD/y labour, power, repair"),
 "doser_tpy":   (2000, 5000, 20000, "A", "t fines per doser per year"),
 "mrv_usd_y":   (500e3, 300e3, 150e3, "A", "sensors, sampling, lab, river model, verification USD/y"),
 "project_net": (1000, 5000, 50000, "A", "net t CO2/y sharing one MRV programme"),
 "registry":    (9.0, 8.0, 1.0, "U", "USD per net t; puro about 7.5 EUR seen in search only"),
 "eco_permit":  (80.0, 15.0, 1.0, "A", "ecology monitoring and permits USD per net t"),
 "overhead":    (0.25, 0.15, 0.10, "A", "overhead and insurance on all lines"),
}
CRF = {"5": 0.05, "7.5": 0.075, "12.5": 0.125}
M = 44.01 / 100.09  # t CO2 per t CaCO3 dissolved by carbonic acid

def params(case):
    i = CASES.index(case)
    return {k: v[i] for k, v in P.items()}

LINES = ("fines", "handling", "grinding_power", "mill_capital_om", "haul", "doser", "mrv",
         "registry", "ecology_permits", "overhead_insurance")

def rnd(x, nd):
    return "net<=0" if x is None else round(x, nd)

def model(p, crf=0.075):
    ocean = 2 * p["eta_sea"] - 1          # carbonate feedstock: isometric_losses eq. 10
    gross = M * p["purity"] * p["dissolved"] * p["carbonic"] * p["river_keep"] * ocean
    kwh = p["grind_GJ"] * 277.78
    emis = (kwh * p["grid_kg_kWh"] + p["haul_km"] * p["kg_tkm"] + 3.0) / 1000
    net = gross - emis                     # t CO2 per t fines
    lines = {
      "fines": p["fines_price"], "handling": p["handling"],
      "grinding_power": kwh * p["usd_kWh"], "mill_capital_om": p["mill_fixed"],
      "haul": p["haul_km"] * p["usd_tkm"],
      "doser": (p["doser_capex"] * (crf + 0.04) + p["doser_labor"]) / p["doser_tpy"],
    }
    if net <= 0:   # net source: no cost per net tonne exists
        return {"gross": gross, "emis": emis, "net": net, "per": {k: None for k in LINES},
                "cost": None, "gate": sum(lines.values())}
    per = {k: v / net for k, v in lines.items()}
    per["mrv"] = p["mrv_usd_y"] / p["project_net"]
    per["registry"] = p["registry"]
    per["ecology_permits"] = p["eco_permit"]
    per["overhead_insurance"] = p["overhead"] * sum(per.values())
    return {"gross": gross, "emis": emis, "net": net, "per": per, "cost": sum(per.values()),
            "gate": sum(lines.values())}

def solve(fn, lo, hi):
    """bisection; fn decreasing or increasing with one sign change, else None"""
    a, b = fn(lo), fn(hi)
    if a * b > 0: return None
    for _ in range(80):
        m = (lo + hi) / 2
        if fn(m) * a > 0: lo = m
        else: hi = m
    return (lo + hi) / 2

def cost_with(case, **kw):
    p = params(case); p.update(kw); r = model(p)
    return 1e9 if r["cost"] is None else r["cost"]

def settle_table():
    """Dissolved share for single-size grains in a 1 m deep river (no resuspension).
    Rate constant and shrink law are textbook values [U]; illustration only."""
    rate, vm, depth = 3e-6, 3.69e-5, 1.0   # mol/m2/s, m3/mol, m
    out = []
    for d_um in (2, 10, 30, 100, 500):
        r = d_um * 5e-7
        w = 1700 * 9.81 * (2 * r) ** 2 / (18 * 1.3e-3)   # Stokes, 10 C
        t = depth / w
        left = max(0.0, 1 - rate * vm * t / r)
        out.append((d_um, t / 3600, 1 - left ** 3))
    return out

def results():
    rows = []
    def add(k, w, c, b, unit, tag): rows.append([k, w, c, b, unit, tag])
    R = {c: model(params(c)) for c in CASES}
    f = lambda key, nd: [rnd(R[c][key], nd) for c in CASES]
    add("air_co2_per_t_fines_before_supply_chain", *f("gross", 4), "t/t", "D")
    add("supply_chain_emissions", *f("emis", 4), "t/t", "D")
    add("net_removal_per_t_fines", *f("net", 4), "t/t", "D")
    add("net_factor", *[round(R[c]["net"] / R[c]["gross"], 3) for c in CASES], "net/gross", "D")
    add("fines_and_processing_cost", *f("gate", 2), "USD/t fines", "D")
    add("cost_per_net_t", *f("cost", 1), "USD/t", "D")
    for k in ("5", "12.5"):
        add("cost_per_net_t_crf_" + k, *[rnd(model(params(c), CRF[k])["cost"], 1) for c in CASES], "USD/t", "D")
    for k in R["central"]["per"]:
        add("line_" + k, *[rnd(R[c]["per"][k], 2) for c in CASES], "USD/net t", "D")
    for c_key, label in ((0, "mass_and_haul_only"),):
        add("free_fines_cost", *[rnd(model({**params(c), "fines_price": 0.0})["cost"], 1) for c in CASES], "USD/net t", "D")
    def bare(c):
        return model({**params(c), "fines_price": 0.0, "mrv_usd_y": 0.0, "registry": 0.0, "eco_permit": 0.0})["cost"]
    add("free_fines_no_mrv_registry_ecology", *[rnd(bare(c), 1) for c in CASES], "USD/net t", "D")
    need = []
    for c in CASES:
        x = solve(lambda s: cost_with(c, dissolved=s) - 5, 0.01, 1.0); need.append("none" if x is None else round(x, 2))
    add("dissolved_share_needed_for_5", *need, "fraction", "D")
    need = []
    for c in CASES:
        x = solve(lambda s: cost_with(c, haul_km=s) - 5, 0.0, 1000); need.append("none" if x is None else round(x, 1))
    add("haul_km_needed_for_5", *need, "km", "D")
    add("allowable_spend_per_t_fines_at_5", *[round(5 * max(R[c]["net"], 0), 2) for c in CASES], "USD/t fines", "D")
    for d, h, s in settle_table():
        add("settling_only_dissolved_share_%dum" % d, "", round(s, 3), "", "fraction (1 m depth, %.2f h aloft)" % h, "U")
    supply = 159e6 * 0.70   # fhwa by-products x limestone+dolomite share of stone (mcs2026)
    add("us_carbonate_fines_supply", "", round(supply / 1e6), "", "Mt/y (upper: all by-products)", "D")
    add("us_removal_if_all_used", *[round(supply * max(R[c]["net"], 0) / 1e6, 1) for c in CASES], "Mt CO2/y", "D")
    q_t = 10 * 3.156e7 * 0.25 * 100.09 / 1e6   # 10 m3/s, +0.25 mol/m3 CaCO3 (fixed after freeze)
    add("one_10m3s_river_caco3_dissolved", "", round(q_t), "", "t/y at +0.25 mmol/L", "A")
    w = 37000e9 * 0.05 * 0.2 * 44.01 * 0.6 / 1e12   # fixed after freeze
    add("world_undersaturated_river_capacity", "", round(w, 1), "", "Mt CO2/y (5 pct of discharge, +0.2 mmol/L, 0.6 kept)", "A")
    add("world_published_model_upper_limit_limestone_ponds", "", "200-400", "", "Mt CO2/y (vienne preprint)", "S")
    return rows, R

def write(name, head, rows):
    with open(name, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---- added after the freeze, once the study was opened --------------------------
REC = {  # reconciled: (favorable, central); only inputs that change are listed
 "favorable": {"haul_km": 0, "grind_GJ": 0.11, "registry": 5.0},   # co-located; vienne grind; published fee
 "central": {"grind_GJ": 0.15},                                   # grind to under 70 um, not about 10 um
}

def study_waters(case):
    """waters.py section 12, re-typed: (handling, km, dissolved, capex, om, labour, mrv)."""
    hand, km, diss, capex, om, lab, mrv = {"low": (1.0, 0, 0.9, 1e6, 0.04, 50e3, 100e3),
                                          "high": (2.0, 20, 0.7, 5e6, 0.04, 150e3, 300e3)}[case]
    t_rock = 1 / ((2 * 0.847 - 1) * 44.01 / 100.09)
    var = (hand + km * 0.336) * t_rock / diss
    fx = (capex * (0.075 + om) + lab + mrv) * 1.1 / 50e3
    return (var + fx) / 0.95

# ---- independent check, second AI session, 31 Dec 2026 --------------------------
def k_calcite(ph=6.5, pco2=2e-3, t_c=10.0):
    """mol/m2/s far from saturation; palandri04 Table 33 parameters (Plummer et al. 1978)."""
    T = t_c + 273.15
    f = lambda logk, e_kj, x: 10 ** logk * math.exp(-e_kj * 1e3 / 8.314 * (1 / T - 1 / 298.15)) * x
    return f(-0.30, 14.4, 10 ** -ph) + f(-5.81, 23.5, 1.0) + f(-3.48, 35.4, pco2)

def share_in_time(d_um, days, k):
    """smooth sphere of one size, kept in contact with flowing water"""
    return 1 - max(0.0, 1 - k * 3.69e-5 * days * 86400 / (d_um * 5e-7)) ** 3

def bond(p_um, f_um=2000.0):
    """kWh/t, work index 12 (vienne26 Eq. 9, with the minus sign Bond's law has)"""
    return 12 * (10 / math.sqrt(p_um) - 10 / math.sqrt(f_um))

FAV = {**params("best"), **REC["favorable"], "mrv_usd_y": 315e3}  # ancillary low case scaled to 50 kt/y
NOMILL = {**FAV, "grind_GJ": 0.0, "mill_fixed": 0.0}
CHK = {
 "favorable": FAV,
 "favorable, fines already fine enough (no mill)": NOMILL,
 "favorable, fines at 5 USD/t": {**FAV, "fines_price": 5.0},
 "every share 1, no mill": {**FAV, "grind_GJ": 0.0, "mill_fixed": 0.0, "purity": 1.0, "dissolved": 1.0,
                            "carbonic": 1.0, "river_keep": 1.0},
 "every share 1, no mill, 1 Mt/y fees of 2 USD/t": {**NOMILL, "purity": 1.0, "dissolved": 1.0, "carbonic": 1.0,
                            "river_keep": 1.0, "mrv_usd_y": 0.0, "registry": 2.0},
 "central, low end (strong acid not deducted)": {**params("central"), **REC["central"], "carbonic": 1.0},
 "central, high end (truck 0.336)": {**params("central"), **REC["central"], "usd_tkm": 0.336},
 "worst, strong acid not deducted": {**params("worst"), "carbonic": 1.0},
}

def write_check():
    rows = []
    add = lambda *r: rows.append(list(r))
    k0 = k_calcite()
    k = 0.75 * k0        # mean undersaturation while omega rises from 0 to 0.5 [A]
    add("calcite rate, pH 6.5, 2000 uatm, 10 C", "%.2g" % k0, "mol/m2/s", "D from S")
    for d in (10, 20, 30, 50, 100, 1000):
        for days in (1, 7):
            lo, hi = share_in_time(d, days, k), share_in_time(d, days, 3 * k)
            add("share dissolved, %d um, %d d in the water" % (d, days), "%.2f-%.2f" % (lo, hi),
                "fraction (smooth; 3x surface roughness)", "D on A")
    for d in (10, 20, 50, 60):
        add("mill energy, 2 mm to %d um" % d, round(bond(d), 1), "kWh/t", "D on A")
    add("vienne26 extra energy, 100 to 60 um", round(bond(60, 100), 2), "kWh/t (preprint prints 0.349)", "D")
    for eta_f in (1.0, 0.8):
        add("strong-acid case, acid would have reached the sea, f=%.1f" % eta_f,
            round(2 * 0.84 * eta_f - 1, 2), "mol CO2 per mol CaCO3, all of it avoided sea release", "D")
    for v in (33771, 43975):   # vienne26 Table S1, m3 per t gross CO2
        add("river flow for 50 kt/y at %d m3/t" % v, round(v * 50e3 / 3.156e7), "m3/s, all water to saturation", "D from S")
    for name, p in CHK.items():
        m = model(p)
        add("cost: " + name, "net source" if m["cost"] is None else round(m["cost"], 1), "USD/net t", "D on A")
    m = model(FAV)
    add("favorable: all spending allowed per t fines at 5 USD", round(5 * m["net"], 2), "USD/t fines", "D")
    add("same after 2 USD/t verification and fees (1 Mt/y) and 10 pct overhead",
        round((5 / 1.1 - 2) * m["net"], 2), "USD/t fines", "D")
    add("favorable: handling, mill and doser per t fines", round(m["gate"], 2), "USD/t fines", "D on A")
    write("check.csv", ["quantity", "value", "unit", "tag"], rows)

def write_after(R):
    fav = model({**params("best"), **REC["favorable"]})
    cen = model({**params("central"), **REC["central"]})
    lo, hi = study_waters("low"), study_waters("high")
    def n(x, d=1): return "" if x is None else round(x, d)
    comp = [
     ["cost favorable, USD/net t", round(lo, 1), n(R["best"]["cost"]), n(fav["cost"]), "differs: study omits lines and factors"],
     ["cost high or central, USD/net t", round(hi, 1), n(R["central"]["cost"]), n(cen["cost"]), "differs: study has no central; 67 is its high case"],
     ["cost worst", "", "net source", "net source", "study has no documented-worst case"],
     ["dissolved share, favorable", 0.9, P["dissolved"][2], P["dissolved"][2], "agrees; both unsourced"],
     ["air CO2 per CaCO3 dissolved, mol/mol", 0.695, round(2 * P["eta_sea"][1] - 1, 3), 0.68, "agrees within 3 pct"],
     ["purity x carbonic-acid share x river retention (favorable)", 1.0, 0.903, 0.903, "study omits"],
     ["t fines per gross t CO2 (favorable)", round(1 / (0.305 * 0.9), 2), n(1 / R["best"]["gross"], 2), n(1 / fav["gross"], 2), "within 25 pct"],
     ["net factor (favorable)", 0.95, n(R["best"]["net"] / R["best"]["gross"], 3), n(fav["net"] / fav["gross"], 3), "agrees; central falls to 0.4-0.8"],
     ["grinding energy, GJ/t", 0.0, P["grind_GJ"][2], REC["favorable"]["grind_GJ"], "study omits; screenings are mm-sized"],
     ["haul, km (favorable)", 0, P["haul_km"][2], 0, "co-location possible, site not shown"],
     ["truck rate, USD/t-km", 0.336, P["usd_tkm"][1], P["usd_tkm"][1], "differs 2x; neither measured for this haul"],
     ["registry fee, USD/net t", 0.0, P["registry"][2], 5.0, "study evidence folder better supported than mine"],
     ["ecology and permits, USD/net t", 0.0, P["eco_permit"][2], P["eco_permit"][2], "study omits"],
     ["fines price favorable, USD/t", 0.0, 0.0, 0.0, "agrees; free is an assumption, not shown"],
     ["river flow for 50 kt/y, m3/s", 70, "about 200", "70-200", "depends on the dose a river takes"],
     ["meets 5 USD", "no", "no", "no", "agrees"],
    ]
    write("comparison.csv", ["item", "study", "frozen_blind", "reconciled", "note"], comp)
    head = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
            "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,"
            "items_missing,binding_constraint,source_keys,tag").split(",")
    inc = "fines; handling; grinding; haul; doser capital; MRV; registry; ecology and permits; overhead; supply-chain CO2"
    miss = "measured dissolution of real fines; site; permit; decommissioning; calcite re-precipitation data"
    rows = []
    for name, m in (("frozen worst", R["worst"]), ("frozen central", R["central"]), ("frozen best", R["best"]),
                    ("reconciled central", cen), ("reconciled favorable", fav),
                    ("check central, low end", model(CHK["central, low end (strong acid not deducted)"])),
                    ("check central, high end", model(CHK["central, high end (truck 0.336)"])),
                    ("check favorable with mill", model(FAV)),
                    ("check favorable, no mill", model(NOMILL))):
        c = m["cost"]
        rows.append(["replication/riverfines", name, "AI calculation", 2025,
                     "" if c is None else round(c * m["net"] / m["gross"], 1), round(m["net"] / m["gross"], 3),
                     n(c), n(model(NOMILL)["cost"]), "A", "", inc, miss + ("; net source, no cost exists" if c is None else ""),
                     "dissolved share, then grain size and fixed cost per tonne",
                     "isometric_losses;strefler18;vienne26;fhwa;mcs2026;palandri04", "D on A"])
    write("ledger.csv", head, rows)
    sens = []
    for k, v in P.items():
        lo_c = model({**params("central"), k: v[0]})["cost"]
        hi_c = model({**params("central"), k: v[2]})["cost"]
        sens.append([k, "net source" if lo_c is None else round(lo_c), round(hi_c)])
    sens.sort(key=lambda r: r[2])
    write("sensitivity.csv", ["input", "central_cost_with_worst_value", "central_cost_with_best_value"], sens)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    rows, R = results()
    head = ["quantity", "worst", "central", "best", "unit", "tag"]
    write("results.csv", head, rows)
    write("inputs.csv", ["input", "worst", "central", "best", "tag", "why"], [[k, *v] for k, v in P.items()])
    if len(sys.argv) == 3 and sys.argv[1] == "--freeze":
        if os.path.exists("frozen.csv"): sys.exit("frozen.csv exists")
        write("frozen.csv", head + ["frozen_at"], [r + [sys.argv[2]] for r in rows])
    write_after(R)
    write_check()

if __name__ == "__main__":
    main()
