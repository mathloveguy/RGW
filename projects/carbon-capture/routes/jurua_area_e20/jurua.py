#!/usr/bin/env python3
"""Regrowth payment design in far-western Acre with documented pasture area.

Forest regrowth is CLASS C storage (decades only), not durable removal. AI desk calculation; nothing measured.
Standard library, no network, deterministic. Writes evidence.csv, results.csv, ledger.csv.
The hectare model and draws are ../standing_e20/standing.py's. Only the part of that file before its
survival table is executed, so nothing in that folder is rewritten.
Tags: [S] source read, [D] derived, [A] assumed.

Design, stated before the first run: the payment design of standing_e20, unchanged.
 zones   Jurua (5 municipalities); Tarauaca/Envira as a second zone.
 area    satellite pasture by regional, 2023 [S]; enrolled = area x degraded share of Acre pasture [S, state figure] x 0.5 [A].
 rent    INCRA 2025 low-capacity pasture price [S] x lease yield [D]; range scaled from standing's Jurua case [A].
 losses, care costs, growth, leakage, refusal, collapse: unchanged (none measured in the zone).
 Area changes tonnes only, not cost per tonne.
"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "standing_e20", "standing.py")
S = {"__file__": SRC, "__name__": "standing"}
exec(compile(open(SRC).read().split("# ================================================================ survival table")[0], SRC, "exec"), S)
sig, simulate, run, N, FEW = S["sig"], S["simulate"], S["run"], S["N"], S["FEW"]

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

FX = 5.53                                   # R$ per $, as forest_design [N]
YIELD = 770 / 17524                         # lease yield, forest_design's ratio [N]
DEGRADED = 0.223                            # share of Acre pasture showing degradation, MapBiomas 2023 [S]
ENROL = 0.5                                 # share of that enrolled [A]
J = S["CASES"]["Acre far west: Jurua only"]
rent_of = lambda brl: brl * YIELD / FX
def zone(price):
    k = price / 2996.05
    return {**J, "rent": (15 * k, 45 * k, rent_of(price))}
ZONES = {"Jurua": dict(price=2996.05, samples=5, past=221492, herd=152534),
         "Tarauaca-Envira": dict(price=4533.69, samples=4, past=342841, herd=520824)}
OLD_HA = S["AREA_HA"]["Acre far west: Jurua only"]

# ---------------------------------------------------------------- documented figures
E = []
def ev(zone_, item, value, unit, tag, src): E.append([zone_, item, value, unit, tag, src])
ev("Jurua", "pasture area 2023 (MapBiomas)", 221492, "ha", "S", "scielo_resr2025")
ev("Jurua", "cattle 2023 (state animal agency)", 152534, "head", "S", "scielo_resr2025")
ev("Jurua", "stocking 2023", 0.69, "head/ha", "S", "scielo_resr2025")
ev("Tarauaca-Envira", "pasture area 2023 (MapBiomas)", 342841, "ha", "S", "scielo_resr2025")
ev("Tarauaca-Envira", "cattle 2023", 520824, "head", "S", "scielo_resr2025")
ev("Tarauaca-Envira", "stocking 2023", 1.52, "head/ha", "S", "scielo_resr2025")
ev("Acre", "pasture area 2023 (MapBiomas)", 2441718, "ha", "S", "scielo_resr2025")
ev("Acre", "stocking 2023", 2.04, "head/ha", "S", "scielo_resr2025")
ev("Acre", "share of pasture degraded (severe 1.7 + intermediate 20.6 %)", 22.3, "%", "S", "scielo_resr2025")
for m, a in (("Cruzeiro do Sul", 65854), ("Mancio Lima", 31209), ("Marechal Thaumaturgo", 18763), ("Porto Walter", 23256), ("Rodrigues Alves", 32751)):
    ev("Jurua", f"cattle 2024, {m}", a, "head", "S", "sudam_pids")
for m, area, pct in (("Cruzeiro do Sul", 878349, 12.8), ("Mancio Lima", 545167, 8.0), ("Marechal Thaumaturgo", 819094, 4.0), ("Porto Walter", 644638, 3.7), ("Rodrigues Alves", 307634, 17.4)):
    ev("Jurua", f"land cleared by 2021 (PRODES), {m}", round(area * pct / 100), "ha", "D", "rem2022")
ev("Jurua", "land cleared by 2024 (PRODES), five municipalities", 215772, "ha", "S", "sudam_pids")
ev("Jurua", "land cleared (PRODES), regional as tabulated by the state", 281455, "ha", "S", "sema_prodes")
ev("Jurua", "secondary vegetation aged 6 years or more, 2023 (Jurua Valley mesoregion, wider than the five municipalities)", 33331 + 9052, "ha", "D", "amazonia2030")
ev("Jurua", "agrarian reform settlements: 41", 851800, "ha of settlement, not pasture", "S", "sudam_pids")
ev("Jurua", "land in pasture or agroforestry recovery by one institute's programme", 200, "ha", "S", "ipam2026")
for z, v in ZONES.items():
    ev(z, f"low-capacity pasture price, total value ({v['samples']} samples)", v["price"], "R$/ha", "S", "incra_ac25")
    ev(z, "rent derived from price", sig(rent_of(v["price"])), "$/ha/y", "D", "incra_ac25")
ev("Jurua", "formed pasture price, all capacities (15 samples)", 7309.58, "R$/ha", "S", "incra_ac25")
ev("Jurua", "pasture area as previously derived from cattle", round(136936 / 1.92), "ha", "D", "forest_design")
ev("Jurua", "pasture-equivalent of 2023 herd at the state stocking rate", round(152534 / 2.04), "ha", "D", "scielo_resr2025")
ev("Jurua", "pasture x state degraded share", round(221492 * DEGRADED), "ha", "D", "scielo_resr2025")
ev("Jurua", "low-capacity share of the sampled pasture area (2,974 of 5,084 ha)", sig(100 * 2974 / 5084.35), "%", "D", "incra_ac25")
ev("Jurua", "pasture as a share of land cleared to 2023 (state table)", sig(100 * 221492 / 281455), "%", "D", "sema_prodes")
ev("Acre", "pasture as a share of land cleared to 2023 (state table)", sig(100 * 2441718 / 2622041.27), "%", "D", "sema_prodes")
write("evidence.csv", ["zone", "item", "value", "unit", "tag", "source_key"], E)

# ---------------------------------------------------------------- runs
R = []
def rec(z, variant, s, ha=None, note=""):
    R.append([z, variant, sig(s["e"]), sig(s["med"]), sig(s["p10"]), sig(s["p80"]), sig(s["p90"]), sig(s["none"], 2),
              sig(s["le20"], 2), sig(s["le50"], 2), sig(s["le100"], 2), "" if ha is None else sig(ha), "" if ha is None else sig(ha * s["t"] / 30), note])

def floor_of(case):
    p = dict(soil=.415, prem=0, est=170, up=10, mrv=1, ovh=.10, leak=.05, bau=.05, alb=0, rent=case["rent"][0], ag=case["ag"][1],
             refused=False, collapse=0, h=.10 * .07, ha=.25 * .07)
    c, t = run(p); return c / t, t / 30

HEAD = {}
for z, v in ZONES.items():
    case = zone(v["price"])
    ha = v["past"] * DEGRADED * ENROL
    s = HEAD[z] = simulate(case)[30]; HEAD[z]["ha"] = ha; HEAD[z]["case"] = case
    rec(z, "expected (E20)", s, ha, "200000 draws")
    w = simulate(case, fail=(0, 0), pnone=0.0)[30]; HEAD[z]["works"] = w
    rec(z, "if it works and is allowed (no refusal, collapse or no-effect)", w, ha, "200000 draws")
    fc, ft = floor_of(case); HEAD[z]["floor"] = fc
    R.append([z, "floor (every input at its favorable end)", sig(fc), *[""] * 8, sig(ha), sig(ha * ft), "not an estimate"])
    one = lambda label, c=case, note="40000 draws", **k: rec(z, label, simulate(c, FEW, **k)[30], ha, note)
    one("headline at this draw count")
    one("ratio .13, no chance of no effect", mfix=.13, pnone=0.0)
    one("ratio .47, no chance of no effect", mfix=.47, pnone=0.0)
    one("payment never slows re-clearing", mfix=1.0)
    one("unpaid re-clearing 6.3 % a year (older regrowth, Amazon, 2019-2023)", hu=.063)
    one("unpaid re-clearing 9 % a year", hu=.09)
    one("rent halved", {**case, "rent": tuple(x * .5 for x in case["rent"])})
    one("rent doubled", {**case, "rent": tuple(x * 2 for x in case["rent"])})
    if z == "Jurua":
        k = 7309.58 / v["price"]
        one("rent from the average formed-pasture price", {**case, "rent": tuple(x * k for x in case["rent"])})
        # care costs: Amazon-wide natural regeneration R$2,385/ha + R$1.50/m firebreak + R$10.22/m fence, 2017 prices
        for side in (500, 200):
            m_per_ha = 4 * side / (side * side / 1e4)
            usd = (2385 + (1.50 + 10.22) * m_per_ha) / FX
            one(f"establishment at a published Amazon estimate with fence, square parcel of {side*side//10000} ha, 2017 reais",
                {**case, "est": (usd, usd, usd)}, note=f"{sig(usd)} $/ha; 40000 draws")
        one("establishment at the lowest cost of a small Acre plot study (R$1,791.8)", {**case, "est": (1791.8 / FX,) * 3})
        one("establishment at the highest of that range (R$8,224.84)", {**case, "est": (8224.84 / FX,) * 3})
        one("yearly upkeep doubled", {**case, "up": tuple(x * 2 for x in case["up"])})
        one("share regrowing anyway as Acre case (mode .12)", {**case, "bau": S["SETTLED"]["bau"]})
        # rent at which the expected cost reaches Acre's 58
        lo, hi = 1.0, 8.0
        for _ in range(12):
            mid = (lo + hi) / 2
            e = simulate({**case, "rent": tuple(x * mid for x in case["rent"])}, FEW)[30]["e"]
            lo, hi = (mid, hi) if e < 58 else (lo, mid)
        HEAD[z]["rent58"] = case["rent"][2] * lo
        R.append([z, "mean-mode rent at which expected reaches 58", sig(HEAD[z]["rent58"]), *[""] * 10, f"{sig(lo)} times the derived rent; $/ha/y; 40000 draws"])
        rec(z, "expected (E20), area as previously derived", s, OLD_HA, "tonnage only")
        rec(z, "expected (E20), half of all pasture enrolled", s, v["past"] * .5, "tonnage only; assumed")
# ---------------------------------------------------------------- independent check (second AI session): same changes in both places
IPCA = 1.0375 * 1.0431 * 1.0452 * 1.1006 * 1.0579 * 1.0462 * 1.0483      # Dec 2017 to Dec 2024, yearly rates [S]; product [D]
ACRE = S["CASES"]["Acre, all degraded pasture"]
AVG = (.887 * 16384.01 + .075 * 7302.23 + .038 * 7309.58) / (.887 * 9829.28 + .075 * 4533.69 + .038 * 2996.05)   # Acre, all formed pasture / low capacity
times = lambda c, k, keys: {**c, **{x: tuple(v * k for v in c[x]) for x in keys}}
for z, c, avg in (("Jurua", HEAD["Jurua"]["case"], 7309.58 / 2996.05), ("Acre (comparison)", ACRE, AVG)):
    chk = lambda label, case, note="": rec(z, "check: " + label, simulate(case, FEW)[30], None, note or "40000 draws")
    chk("as published", c)
    for k in (1.25, 1.5, 2):
        chk(f"establishment, upkeep and monitoring x {k:g}", times(c, k, ("est", "up", "mrv")), "assumed")
    chk("rent from the average formed-pasture price", times(c, avg, ("rent",)))
    for side in (None, 500, 200):
        usd = (2385 + (0 if side is None else 11.72 * 4 * side / (side * side / 1e4))) * IPCA / FX
        chk("establishment at the published Amazon estimate in Dec 2024 reais, " + ("no fence" if side is None else f"fenced {side * side // 10000} ha parcel"), {**c, "est": (usd,) * 3}, f"{sig(usd)} $/ha")
LOW = [(2000, 2250), (80, 2812.5), (400, 4500), (300, 3566.67), (94, 3351.06), (100, 3000)]      # the six low-capacity samples, ha and R$/ha [S]
for label, price in (("rent from all six low-capacity samples", sum(p for _, p in LOW) / 6), ("rent from the six, weighted by area", sum(a * p for a, p in LOW) / sum(a for a, _ in LOW)), ("rent from the medium-capacity price", 6854.93)):
    rec("Jurua", "check: " + label, simulate(times(HEAD["Jurua"]["case"], price / 2996.05, ("rent",)), FEW)[30], None, f"R${price:.0f}")
write("results.csv", ["zone", "variant", "expected_usd_per_net_t", "median", "p10", "p80", "p90", "share_no_removal", "share_le_20",
                      "share_le_50", "share_le_100", "enrolled_ha", "net_t_per_y", "note"], R)

L = []
for z, h in HEAD.items():
    L.append(["forest regrowth under a payment contract (class C)", f"expected (E20), {z}, degraded pasture, standing at year 30",
              "AI calculation on published inputs", 2025, "", "", sig(h["e"]), sig(h["p10"]), "C", sig(h["ha"] * h["t"] / 30 / 1e6, 2),
              "rent and premium; establishment; upkeep; monitoring; overhead; leakage; additionality; re-clearing; refusal and collapse; albedo",
              "PAPER CASE: no parcel or owner; rent derived from price; re-clearing transferred, not local; care costs not local; degraded share is the state's; enrolment assumed",
              "re-clearing of paid regrowth; rent; leakage", "scielo_resr2025;incra_ac25;standing_e20", "D on S and A"])
write("ledger.csv", ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
                     "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(","), L)
for r in R: print(" | ".join(map(str, r[:13])))
print("old area", OLD_HA)
