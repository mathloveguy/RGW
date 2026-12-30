#!/usr/bin/env python3
"""Blind rebuild of ocean nutrient fertilization costs (2025 USD per net t CO2).
Tags: [S] source opened, [D] derived, [A] assumed, [U] search snippet only.
Writes results.csv, comparison.csv, ledger.csv. Never writes frozen.csv."""
import csv, os
CASES = ("documented", "central", "best")
MOL_CO2_PER_T = 1e6 / 44.01                      # [D]

# ---- iron: (documented, central, best)
IRON = dict(
    c_fe=(3257, 5000, 17200),       # mol C exported past 100 m per mol Fe added. [S] deBaar05 SOFeX-S; [A] central; [S] Crozet seasonal, in Sarmiento10
    export_m2=(0.5, 1.0, 3.7),      # mol C/m2 extra export per season. [A],[A] near [S] Crozet 0.67; [S] Kerguelen 5.4-1.7
    uptake100=(0.21, 0.30, 0.55),   # net air CO2 still out at 100 y per C exported past 100 m. [D] Siegel 0.25 x air-sea 0.85; [A] between it and [S] Oschlies 59/154=0.38; [A] deep export
    uptake1000=(0.02, 0.05, 0.25),  # same at 1000 y. [A]
    n2o=(0.075, 0.05, 0.02),        # offset per C exported. [S] Frontiers TEA range and base
    feso4_price=(650, 350, 200),    # $/t heptahydrate. [S] TEA base 350, max 650; [A] 200
    ship_day=(50000, 35000, 25000), # $/day with fuel and capital. [S] TEA research vessel 50k; [A]
    lane_km=(1.0, 2.0, 5.0),        # lane spacing. [A],[A],[S] TEA 5 km
    doses=(3, 3, 1),                # applications per season. [S] TEA 3; [A] 1
    transit=(2.0, 1.5, 1.2),        # days at sea per day spreading. [A]
    area_km2=(10000, 100000, 500000),  # fertilized per programme-year. [S] ExOIS 1,000-10,000; [S] TEA 200,000-2,000,000; [A]
    mrv_year=(20e6, 15e6, 10e6),    # ship, gliders, floats, models per programme-year. [A]; [S] ExOIS 160M$/5 y = 32M$/y research
    permit_year=(3e6, 2e6, 1e6),    # permit, liability, ecology monitoring. [A]
    verify_t=(2.0, 1.0, 0.5),       # registry and verification $/t. [A]
)
OVERHEAD = 0.15                     # [S] TEA other owner's costs 15%
SPEED_KM_DAY = 444                  # [A] 10 knots
FUEL_T_DAY, EF_FUEL = 15.0, 3.206   # [A]; [S] TEA
FESO4_EF = 0.1                      # t CO2/t. [A]
MW_FESO4 = 278.0

def iron(i, ret_key="uptake100", **ov):
    p = {k: v[i] for k, v in IRON.items()}
    p.update(ov)
    eff = p[ret_key] - p["n2o"]                   # net C per C exported, before ship/chemicals
    if eff <= 0:
        return None
    per_km2 = p["export_m2"] * 1e6 * eff * 44.01e-6   # t CO2 per km2
    ship_days_km2 = p["doses"] * p["transit"] / (SPEED_KM_DAY * p["lane_km"])
    fe_t_km2 = p["export_m2"] * 1e6 / p["c_fe"] * MW_FESO4 / 1e6
    emis = ship_days_km2 * FUEL_T_DAY * EF_FUEL + fe_t_km2 * FESO4_EF
    net = per_km2 - emis
    if net <= 0:
        return None
    lines = dict(
        iron=fe_t_km2 * p["feso4_price"] / net,
        ship=ship_days_km2 * p["ship_day"] / net,
        mrv=p["mrv_year"] / (p["area_km2"] * net),
        permit_eco=p["permit_year"] / (p["area_km2"] * net),
        verify=p["verify_t"],
    )
    lines["overhead"] = OVERHEAD * (lines["iron"] + lines["ship"] + lines["mrv"])
    return dict(lines=lines, cost=sum(lines.values()), net_factor=net / per_km2,
                nutrient_t_per_t=fe_t_km2 / net, gross=sum(lines.values()) * net / per_km2)

# ---- macronutrients
TCO2_PER_T_N = 106 / 16 * 44.01 / 14.007   # Redfield [D]
TCO2_PER_T_P = 106 * 44.01 / 30.974        # Redfield [D]
MACRO = dict(
    urea=dict(element=0.466, per_el=TCO2_PER_T_N,
              price=(600, 450, 350),           # $/t. [A]; [U] ~390 early 2025
              emis=(2.9, 2.1, 1.6),            # t CO2e/t: manufacture [U] 0.7-1.4 + urea carbon 0.73 [D] + marine N2O [A]
              utilised=(0.6, 0.8, 0.9)),       # fraction of nutrient used for export. [A]
    phosphate=dict(element=0.20, per_el=TCO2_PER_T_P,
              price=(700, 550, 450),           # $/t triple superphosphate. [A]; [U] DAP 685 in 2025
              emis=(0.5, 0.3, 0.22),           # t CO2e/t. [S] Harrison17 216 kg
              utilised=(0.25, 0.5, 0.9)),      # needs nitrogen fixers to respond. [A]
)
AIRSEA = (0.70, 0.85, 0.90)      # [S] Jin08 0.72-0.81; Sarmiento10 0.37-0.69; [A]
RET100 = (0.25, 0.70, 0.90)      # [S] Siegel 0.25 one pass; [A] added macronutrient is re-used when it upwells
RET1000 = (0.05, 0.40, 0.70)     # [A]
DELIVERY = (150, 100, 60)        # $/t product, ship out and spread. [A]
MRV_T = (60, 20, 5)              # $/t net. [A]
PERMIT_T = (5, 2, 1)             # $/t net. [A]

def macro(name, i, rets=RET100, **ov):
    m = MACRO[name]
    p = dict(price=m["price"][i], emis=m["emis"][i], utilised=m["utilised"][i],
             airsea=AIRSEA[i], ret=rets[i], delivery=DELIVERY[i], mrv=MRV_T[i])
    p.update(ov)
    gross = m["element"] * m["per_el"] * p["utilised"] * p["airsea"] * p["ret"]
    net = gross - p["emis"] - 0.05                  # 0.05 t/t for the ship [A]
    if net <= 0:
        return None
    lines = dict(nutrient=p["price"] / net, ship=p["delivery"] / net,
                 mrv=p["mrv"], permit_eco=PERMIT_T[i], verify=(2.0, 1.0, 0.5)[i])
    lines["overhead"] = OVERHEAD * (lines["nutrient"] + lines["ship"] + lines["mrv"])
    return dict(lines=lines, cost=sum(lines.values()), net_factor=net / gross,
                nutrient_t_per_t=1 / net, gross=sum(lines.values()) * net / gross)

def fmt(x):
    return "no net removal" if x is None else f"{x:.3g}"

def build():
    rows = []
    def add(v, q, vals, unit):
        rows.append([v, q] + [fmt(x) for x in vals] + [unit])
    for v, f, r1000 in (("iron", lambda i, **k: iron(i, **k), lambda i: iron(i, "uptake1000")),
                        ("urea", lambda i, **k: macro("urea", i, **k), lambda i: macro("urea", i, rets=RET1000)),
                        ("phosphate", lambda i, **k: macro("phosphate", i, **k), lambda i: macro("phosphate", i, rets=RET1000))):
        res = [f(i) for i in range(3)]
        add(v, "cost_100y", [r["cost"] if r else None for r in res], "USD/net t CO2")
        add(v, "cost_1000y", [(r["cost"] if r else None) for r in (r1000(i) for i in range(3))], "USD/net t CO2")
        add(v, "net_factor", [r["net_factor"] if r else None for r in res], "net/gross")
        add(v, "nutrient_per_t", [r["nutrient_t_per_t"] if r else None for r in res], "t product/net t")
        for k in res[1]["lines"]:
            add(v, "line_" + k, [r["lines"][k] if r else None for r in res], "USD/net t CO2")
    add("iron", "cost_1000y_without_n2o_offset", [(r["cost"] if r else None) for r in (iron(i, "uptake1000", n2o=0.0) for i in range(3))], "USD/net t CO2")
    # P element needed per Mt CO2
    add("phosphate", "kt_P_per_MtCO2", [macro("phosphate", i)["nutrient_t_per_t"] * 0.20 * 1000 for i in range(3)], "kt P")
    # one input at a time: central case, input swung documented to best
    swings = []
    for k in ("c_fe", "export_m2", "uptake100", "n2o", "feso4_price", "ship_day", "lane_km", "doses", "transit", "area_km2", "mrv_year"):
        c = [iron(1, **{k: IRON[k][j]}) for j in (0, 2)]
        swings.append(("iron", k, c[0]["cost"], c[1]["cost"]))
    for name in ("urea", "phosphate"):
        m = MACRO[name]
        for k, t in (("price", m["price"]), ("utilised", m["utilised"]), ("ret", RET100), ("airsea", AIRSEA), ("delivery", DELIVERY), ("mrv", MRV_T)):
            c = [macro(name, 1, **{k: t[j]}) for j in (0, 2)]
            swings.append((name, k, c[0]["cost"] if c[0] else None, c[1]["cost"] if c[1] else None))
    for v, k, a, b in swings:
        rows.append([v, "swing_" + k, fmt(a), fmt(iron(1)["cost"] if v == "iron" else macro(v, 1)["cost"]), fmt(b), "USD/net t CO2"])
    # what a "few dollars" figure is: iron salt only, C:Fe 100,000, no losses
    rows.append(["iron", "paper_iron_salt_only", "", fmt(MOL_CO2_PER_T / 1e5 * MW_FESO4 / 1e6 * 350), "", "USD/t CO2"])
    # published ceilings converted to Gt CO2/yr
    rows.append(["iron", "ceiling_Martin1990_3PgC", "", fmt(3 * 44.01 / 12.01), "", "Gt CO2/yr"])
    rows.append(["iron", "ceiling_AumontBopp06_33ppm_per_100y", "", fmt(33 * 7.8 / 100), "", "Gt CO2/yr"])
    rows.append(["iron", "ceiling_Oschlies10_59GtC_per_100y", "", fmt(58.6 * 44.01 / 12.01 / 100), "", "Gt CO2/yr"])
    rows.append(["nitrogen", "ceiling_Harrison17_0.7PgC", "", fmt(0.7 * 44.01 / 12.01), "", "Gt CO2/yr"])
    return rows

def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

LEDGER = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
          "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
          "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
          "source_keys", "tag"]

def ledger():
    out = []
    meta = dict(
        iron=("B for the minority still out at 100 y; C for most exported carbon", "1-100 (assumed, unproven)",
              "export per Fe, fraction still out at 100 y, verification", "deBaar05;Sarmiento10;Siegel21;Oschlies10;TEA25"),
        urea=("B (assumes added nutrient is re-used); C if only one pass counts", "not established",
              "retention of added nutrient, N price and manufacture", "Siegel21;Harrison17;Jin08"),
        phosphate=("B (assumes added P is re-used); C if only one pass counts", "not established",
                   "nitrogen fixers must respond; never shown at scale", "Siegel21;Harrison17"))
    for v in ("iron", "urea", "phosphate"):
        for i, case in enumerate(CASES):
            r = iron(i) if v == "iron" else macro(v, i)
            low = dict(iron=iron(2, **CHK)["cost"], urea=macro("urea", 2, price=422.65)["cost"],
                       phosphate=phos_cp(2, 177, 0.61))[v]          # checked best, not the frozen best
            cls, scale, bind, src = meta[v]
            miss = "damage to fisheries and ecosystems; downstream effects beyond model estimates; research-only law"
            if r is None:
                out.append(["replication/ocean", f"{v}-{case}-frozen", "AI calculation", 2025, "", "0", "",
                            f"{low:.3g}", cls, "0", "nutrient emissions exceed removal", miss, bind, src, "[D] no net removal"])
                continue
            if r["cost"] <= 5:
                miss = ("PAPER CASE; stacks natural-bloom export per km2 and per Fe, 55% still out at 100 y, lowest N2O, one dose, "
                        "cheapest ship and iron, one $10M programme per 500,000 km2; leaves out registry and liability; " + miss)
            nf = r["net_factor"]
            if v == "iron":                                # N2O is a deduction from gross removal, so it belongs here
                nf *= 1 - IRON["n2o"][i] / IRON["uptake100"][i]
            out.append(["replication/ocean", f"{v}-{case}-frozen", "AI calculation", 2025, f"{r['cost'] * nf:.3g}",
                        f"{nf:.3g}", f"{r['cost']:.3g}", f"{low:.3g}", cls, scale,
                        "nutrient; ship and fuel; monitoring; permit and ecology; verification; overhead; emissions",
                        miss, bind, src, "[D] from [S][A][U] inputs"])
    miss = "liability; fisheries and ecosystem damage; methane; legal route (research only)"
    items = "nutrient; ship and fuel; monitoring; permit; verification; overhead; emissions"
    f = lambda x: f"{x:.3g}"
    for name, val, cls, note in check():
        v = name.split()[0]
        low = dict(iron=iron(2, **CHK)["cost"], urea=macro("urea", 2, price=422.65)["cost"], phosphate=phos_cp(2, 177, 0.61))[v]
        none = val == "no net removal"
        out.append(["replication/ocean", "checked: " + name, "AI calculation", 2025, "", "0" if none else "", "" if none else val,
                    f(low), "none stored" if cls == "none" else cls, "not established", items, miss, note or ("emissions exceed removal" if none else "retention and price of the nutrient"), meta[v][3], "[D] no net removal" if none else "[D] from [S][A]"])
    for name, val, cls, why in (
        ("iron best, study bloom sizes", iron(2, export_m2=0.65)["cost"], "B for the counted share; most sunk carbon is C",
         "stacks largest bloom, the one deep export, 55% still out at 100 y, natural-bloom C:Fe, lowest N2O, one dose, cheapest ship, $20/km2 monitoring"),
        ("iron best below 1,000 m (study figure, not recomputed)", 2.35, "B; not A",
         "stacks largest bloom, the one deep export, full air refill, lowest N2O, delivery $55/km2, monitoring $2/km2; no registry fee")):
        out.append(["replication/ocean", "PAPER " + name, "AI calculation", 2025, "", "", f(val), "", cls, "not established", items,
                    "PAPER CASE; " + why + "; " + miss, "deep export repeated at every bloom", meta["iron"][3], "[D] stacked, not a result"])
    return out

# ---- independent check (second AI session). Frozen inputs above are unchanged.
CHK = dict(export_m2=0.40,        # [D] median measured bloom 0.81 mol C/m2 (deBaar05) x 0.5 sunk (Smetacek12); 17.6 t CO2/km2, inside ExOIS model 10-20
           c_fe=5600,             # [S] deBaar05 mean, DIC removed per Fe
           uptake100=0.38, n2o=0.02,  # [S] Oschlies10 59/154; [D] its 5% of net uptake
           feso4_price=350, ship_day=35000, lane_km=5.0, doses=1, transit=1.5,   # [S] TEA price, lane; [A] rest
           area_km2=200000, mrv_year=9.9e6,   # [S] TEA area; [D] 198 charter days x $50,000
           permit_year=1e6, verify_t=1.0)     # [A]
LEFT1000 = 0.5 ** (1000 / 508)    # [D] share out after 1,000 y if decay followed Siegel21's 508-y median at 2,100 m; rough

def phos_cp(i, cp, airsea=None):
    k = {} if airsea is None else dict(airsea=airsea, ret=1.0)   # cumulative model uptake already includes return
    old = MACRO["phosphate"]["per_el"]
    MACRO["phosphate"]["per_el"] = old * cp / 106
    c = macro("phosphate", i, price=577.6, **k)["cost"]
    MACRO["phosphate"]["per_el"] = old
    return c

def check():
    """[name, cost, storage class, note]"""
    c = lambda **k: iron(2, **{**CHK, **k})
    r = []
    def add(n, x, cls, note):
        r.append([n, fmt(x["cost"] if isinstance(x, dict) else x), cls, note])
    B, N = "B for the counted share; most sunk carbon is C", "none"
    add("iron 100-year worst", None, N, "no deep export seen in 12 of 13 experiments; N2O and ship exceed storage")
    add("iron 100-year central", iron(1, export_m2=0.25), B, "median bloom x about 0.3 sunk; published TEA at 7.5% capital charge gives 162")
    add("iron 100-year best", c(), B, "every bloom sinks as the one good experiment did; monitoring is one chartered ship per 200,000 km2")
    add("iron best, monitored area 500,000 km2", c(area_km2=500000), B, "sensitivity")
    add("iron best, monitored area 100,000 km2", c(area_km2=100000), B, "sensitivity")
    add("iron best, research-grade monitoring ($32M a year, 10,000 km2)", c(mrv_year=32e6, area_km2=10000), B, "sensitivity")
    add("iron best, one bloom in four sinks (others store nothing)", c()["cost"] * 4, B, "sensitivity")
    add("iron best, air refills 51% (highest value in the study note)", c(uptake100=0.51), B, "sensitivity")
    add("iron best, largest bloom (0.65 mol C/m2 sunk)", c(export_m2=0.65), B, "sensitivity")
    add("iron best, monitoring free", c(mrv_year=0), B, "sensitivity")
    add("iron 1,000-year worst", None, N, "")
    add("iron 1,000-year central", iron(1, export_m2=0.25, uptake1000=0.11 * LEFT1000, ret_key="uptake1000"), N, "11% passes 1,000 m, about a quarter of that lasts; N2O is larger")
    add("iron 1,000-year best", c(uptake1000=LEFT1000, ret_key="uptake1000"), "not shown to be A", "all sunk carbon at depth, fully refilled from the air, exponential return")
    add("phosphate worst", None, N, "no removal shown in trials")
    add("phosphate central", phos_cp(1, 137, 0.51), "B in one model", "C:P 137, cumulative model uptake")
    add("phosphate best", phos_cp(2, 177, 0.61), "B in one model", "C:P 177, cumulative model uptake; 90% nitrogen-fixer response never shown")
    add("phosphate best at the peak-year uptake", phos_cp(2, 177), "B in one model", "the replication's 27")
    add("phosphate 1,000-year central", phos_cp(1, 137, 0.51 * RET1000[1] / RET100[1]), "not shown to be A", "assumed retention")
    add("phosphate 1,000-year best", phos_cp(2, 177, 0.61 * RET1000[2] / RET100[2]), "not shown to be A", "assumed retention")
    add("urea worst", None, N, "")
    add("urea central", macro("urea", 1, price=422.65), "B only if re-used", "")
    add("urea best", macro("urea", 2, price=422.65), "B only if re-used", "")
    add("urea best, nitrogen works once (25% kept)", macro("urea", 2, price=422.65, ret=0.25), "C", "sensitivity; central gives no net removal")
    add("urea 1,000-year central", macro("urea", 1, price=422.65, rets=RET1000), "not shown to be A", "assumed retention")
    add("urea 1,000-year best", macro("urea", 2, price=422.65, rets=RET1000), "not shown to be A", "assumed retention")
    return r

# Comparison with the study, made after frozen.csv was written. Study figures are typed from
# iron/README.md, iron/macronutrient/README.md and macro.py.
def comparison():
    rc = dict(ic=iron(1, export_m2=0.25)["cost"], ib=iron(2, export_m2=0.65)["cost"])   # study bloom sizes
    def urea(i, p):
        return macro("urea", i, price=p)["cost"]
    def phos(i, cp):                                      # C:P and 2025 TSP price from the study
        old = MACRO["phosphate"]["per_el"]
        MACRO["phosphate"]["per_el"] = old * cp / 106
        c = macro("phosphate", i, price=577.6)["cost"]
        MACRO["phosphate"]["per_el"] = old
        return c
    f = lambda i: iron(i)["cost"]
    rows = [
      ["iron, documented", "no net removal", fmt(f(0)), "no verified net removal", "Agree in substance: my figure is a 10,000 km2 trial carrying full monitoring"],
      ["iron, central, 100-year count (all carbon still out)", "51", fmt(f(1)), fmt(rc["ic"]), "Frozen close by offsetting differences: my export per m2 is 4x its measured bloom; my ship (3 doses) and MRV per km2 are about 2-9x its values. With its bloom size my costs give 161"],
      ["iron, central, class B (only carbon delivered below 1,000 m)", "314", "not modeled; 1000-year: no net removal (216 without N2O)", "314", "Study better supported: uses measured transfer; my 1000-year retention was assumed"],
      ["iron, best, 100-year count", "4.80", fmt(f(2)), fmt(rc["ib"]), "Differs: I took export per m2 from natural Kerguelen fertilization, about 6x the best patch bloom. Study better"],
      ["iron, best, class B", "2.35 (stacked)", fmt(iron(2, "uptake1000")["cost"]), "2.35 (stacked, not a result)", "Both are paper cases. 2.35 counts all carbon below 1,000 m; it is not a 1,000-year figure"],
      ["urea, documented or worst", "about 2,200", "no net removal", "no demonstrated removal", "Same conclusion"],
      ["urea, central", "226", fmt(macro("urea", 1)["cost"]), fmt(urea(1, 422.65)), "Within about a quarter; study price is World Bank 2025"],
      ["urea, best", "37", fmt(macro("urea", 2)["cost"]), fmt(urea(2, 422.65)), "Differs: study uses cheapest urea since 2014, 75% all-in, no retention or delivery loss. More generous than a defensible best"],
      ["phosphate, documented", "no removal shown", fmt(macro("phosphate", 0)["cost"]), "no removal shown", "Same conclusion"],
      ["phosphate, central", "100", fmt(macro("phosphate", 1)["cost"]), fmt(phos(1, 137)), "Agree; study C:P 137 is better supported than Redfield"],
      ["phosphate, best defensible", "25", fmt(macro("phosphate", 2)["cost"]), fmt(phos(2, 177)), "Differs: I used Redfield C:P 106; study uses a measured regional 177"],
      ["phosphate, stacked best", "8.42 (4.71 with C:P 355)", "not stacked", "not re-derived", "Rests on C:P seen only in excerpts; not checked"],
      ["O2 pass (C:P 333), my best case", "4.71 at C:P 355, stacked", "not computed", fmt(phos(2, 333)), "A pass of the study test would not reach 5 in my model"],
      ["storage class", "B at best; much C; no A", "iron: B minority, C majority; macro: B only if re-used", "same as study", "Agree"],
    ]
    rows += [["CHECKED: " + n, "", "", v, "; ".join(x for x in (cls, note) if x)] for n, v, cls, note in check()]
    return rows

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    write("results.csv", ["variant", "quantity", "documented", "central", "best", "unit"], build())
    write("ledger.csv", LEDGER, ledger())
    write("comparison.csv", ["item", "study", "replication_frozen", "reconciled", "note"], comparison())
