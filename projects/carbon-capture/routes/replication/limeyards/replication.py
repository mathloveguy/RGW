#!/usr/bin/env python3
"""Blind rebuild: working old carbide-lime yards in place. Standard library only.
Tags: [S] opened source, [D] derived, [A] assumed, [U] unverified (see sources.csv)."""
import csv, math

C_AIR = 0.420e-3 / 0.02445          # [D] mol CO2 per m3 air at 420 ppm, 25 C
YEAR = 365.25 * 86400
M_CO2, M_CAOH2 = 0.04401, 0.07409   # kg/mol
CRF = 0.075
CASES = ("documented_worst", "central", "best_defensible")

P = {  # name: (worst, central, best, unit, tag)
 "caoh2_frac":   (0.60, 0.75, 0.82, "mass fraction of dry solids", "A (fresh slag 0.82 of Ca as hydroxide: S)"),
 "dry_density":  (0.70, 0.80, 0.90, "t dry/m3 in place", "A"),
 "x_max":        (0.50, 0.60, 0.85, "conversion reached", "A (0.57 plateau, 0.90 pure: S)"),
 "d_eff":        (1e-7, 6e-7, 3e-6, "m2/s effective CO2 diffusivity", "D/A (lab trays give 0.6-4e-6: D from S)"),
 "active":       (0.35, 0.65, 0.85, "share of year damp, unfrozen, not saturated", "A"),
 "depth":        (0.15, 0.30, 0.50, "m reachable by ripping and turning", "A"),
 "cap":          (10., 25., 50., "kg CO2/m2/yr air-supply ceiling", "A (32 plot, 73 lab thin layer: S)"),
 "pass_cost":    (310., 185., 93., "USD/ha/pass", "D: 25 USD/acre custom rate (S) x 5, 3, 1.5 (A)"),
 "water_mm":     (15., 5., 0., "mm per pass", "A"),
 "water_price":  (1.5, 0.8, 0.5, "USD/m3 applied", "A"),
 "dust_runoff":  (3000., 1000., 300., "USD/ha/yr", "A"),
 "land":         (1000., 300., 0., "USD/ha/yr access", "A"),
 "closure":      (10000., 4000., 1000., "USD/ha once", "A"),
 "overhead":     (0.30, 0.20, 0.10, "share of site costs", "A"),
 "sampling":     (1500., 600., 250., "USD/ha/yr carbonate coring and assay", "A"),
 "fixed_mrv":    (150000., 100000., 50000., "USD/project/yr", "A"),
 "fee":          (15., 8., 2., "USD/t registry incl. verifier", "A / S (8 calculator example) / U (2)"),
 "project_ha":   (20., 100., 500., "ha in one project", "A"),
 "diesel":       (20., 12., 8., "L/ha/pass", "A"),
 "additional":   (0.70, 0.90, 0.97, "share beyond undisturbed heap and other use", "A (crust growth computed)"),
 "deduction":    (0.20, 0.10, 0.00, "uncertainty deduction", "A"),
 "stock_mt":     (20., 100., 300., "Mt dry old unsold slag", "A (about 19 Mt/yr unused in China: D from S)"),
 "heap_m":       (15., 10., 5., "m mean heap height", "A"),
}

def case(i): return {k: v[i] for k, v in P.items()}

def n_mol(p): return p["dry_density"] * 1000 * p["caoh2_frac"] / M_CAOH2   # mol CO2 capacity/m3 at 100 %

def evaluate(p, passes):
    n = n_mol(p)
    xbar = p["x_max"] / 2                      # [A] layer used evenly from 0 to x_max
    remaining = n * (p["x_max"] - xbar)         # [D] reactive sites left in a half-used mixed layer
    # shrinking-front diffusion restarted each pass: m = sqrt(2 D C n' t/N); N of them
    uptake = math.sqrt(2 * p["d_eff"] * C_AIR * remaining * p["active"] * YEAR * passes)  # mol/m2/yr
    cap_m2 = p["depth"] * n * p["x_max"] * M_CO2                 # kg/m2 total
    one = uptake / math.sqrt(passes)                             # one restart a year
    uptake = one + p.get("eff", 1.0) * (uptake - one)            # share of ideal mixing gain kept
    gross_m2 = min(uptake * M_CO2, p["cap"])
    life = max(1.0, cap_m2 / gross_m2)
    gross = gross_m2 * 10                                        # t/ha/yr
    water_m3 = p["water_mm"] * 10 * passes
    emis = passes * p["diesel"] * 3.2e-3 + water_m3 * 0.3e-3     # t CO2e/ha/yr [A factors]
    net = (gross - emis) * p["additional"] * (1 - p["deduction"])
    crf = CRF / (1 - (1 + CRF) ** -life)
    site = (passes * p["pass_cost"] + water_m3 * p["water_price"] + p["dust_runoff"] + p["land"])
    closure_pv = p["closure"] / (1 + CRF) ** life
    site = (site + closure_pv * crf) * (1 + p["overhead"])
    mrv = p["sampling"] + p["fixed_mrv"] / p["project_ha"]
    total = site + mrv + p["fee"] * max(net, 0)
    return dict(passes=passes, gross_t_ha_yr=gross, net_t_ha_yr=net, net_factor=net / gross,
                life_yr=life, site_usd_ha_yr=site, mrv_usd_ha_yr=mrv,
                cost=total / net if net > 0 else float("inf"),
                capacity_t_ha=cap_m2 * 10)

def best(p): return min((evaluate(p, k) for k in range(1, 105)), key=lambda r: r["cost"])

def front_mm(p, years):  # undisturbed crust, shrinking front
    return 1000 * math.sqrt(2 * p["d_eff"] * p["active"] * C_AIR * years * YEAR / (n_mol(p) * p["x_max"]))

def needed_uptake(p, r, target):
    """gross t/ha/yr needed at the same yearly site and MRV cost"""
    if target <= p["fee"]: return float("inf")
    net = (r["site_usd_ha_yr"] + r["mrv_usd_ha_yr"]) / (target - p["fee"])
    return net / r["net_factor"]

def fmt(x): return "not reachable" if x == float("inf") else f"{x:.3g}"

rows = []
def add(key, unit, vals, tag): rows.append([key] + [fmt(v) for v in vals] + [unit, tag])
ps = [case(i) for i in range(3)]
rs = [best(p) for p in ps]
for k, v in P.items():
    add("input_" + k, v[3], v[:3], v[4])
for y in (1, 10, 30):
    add(f"crust_depth_{y}yr", "mm", [front_mm(p, y) for p in ps], "D (diffusion law; no field profile found)")
add("co2_available_per_t_dry", "t CO2", [p["caoh2_frac"] * M_CO2 / M_CAOH2 * p["x_max"] for p in ps], "D")
add("co2_capacity_per_ha_to_depth", "t CO2", [r["capacity_t_ha"] for r in rs], "D")
add("passes_per_year_cost_optimum", "1/yr", [r["passes"] for r in rs], "D")
add("gross_uptake", "t CO2/ha/yr", [r["gross_t_ha_yr"] for r in rs], "D from A/S")
add("net_uptake", "t CO2/ha/yr", [r["net_t_ha_yr"] for r in rs], "D")
add("baseline_crust_uptake_age10", "t CO2/ha/yr",
    [(front_mm(p, 11) - front_mm(p, 10)) / 1000 * n_mol(p) * p["x_max"] * M_CO2 * 1e4 / 1000 for p in ps], "D")
add("net_factor", "net t per gross t", [r["net_factor"] for r in rs], "D")
add("layer_life", "yr", [r["life_yr"] for r in rs], "D")
add("site_cost", "USD/ha/yr", [r["site_usd_ha_yr"] for r in rs], "D")
add("mrv_cost_ex_fee", "USD/ha/yr", [r["mrv_usd_ha_yr"] for r in rs], "D")
add("net_cost", "USD/net t", [r["cost"] for r in rs], "D")
add("uptake_needed_for_5", "gross t CO2/ha/yr", [needed_uptake(p, r, 5) for p, r in zip(ps, rs)], "D")
add("uptake_needed_for_10", "gross t CO2/ha/yr", [needed_uptake(p, r, 10) for p, r in zip(ps, rs)], "D")
add("uptake_needed_for_5_if_fee_2", "gross t CO2/ha/yr", [needed_uptake(dict(p, fee=2.), r, 5) for p, r in zip(ps, rs)], "D")
hect = [p["stock_mt"] * 1e6 / (p["heap_m"] * p["dry_density"]) / 1e4 for p in ps]
add("yard_area", "ha", hect, "D from A")
add("annual_net_supply", "Mt CO2/yr", [h * r["net_t_ha_yr"] / 1e6 for h, r in zip(hect, rs)], "D from A")
add("total_reachable_gross", "Mt CO2", [h * r["capacity_t_ha"] / 1e6 for h, r in zip(hect, rs)], "D from A")
add("total_in_whole_stock", "Mt CO2", [p["stock_mt"] * p["caoh2_frac"] * M_CO2 / M_CAOH2 * p["x_max"] for p in ps], "D from A")

# one input at a time, central case moved to the worst / best value
sens = []
for k in P:
    if k in ("stock_mt", "heap_m"): continue
    c = []
    for i in (0, 2):
        p = case(1); p[k] = P[k][i]; c.append(best(p)["cost"])
    sens.append((abs(c[0] - c[1]), k, c))
for _, k, c in sorted(sens, reverse=True):
    rows.append([f"sensitivity_{k}", fmt(c[0]), fmt(rs[1]["cost"]), fmt(c[1]), "USD/net t", "D"])

def write(name, header, body):
    with open(name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(body)

write("results.csv", ["quantity"] + list(CASES) + ["unit", "tag"], rows)

# ---- after the freeze: study inputs adopted where better supported (does not change results.csv)
REC = {"central": dict(active=0.35, water_mm=0.0, pass_cost=93.0, eff=0.5, depth=0.25, dust_runoff=450.0),
       "best_defensible": dict(active=0.60, pass_cost=54.0, eff=1.0, depth=0.30, dust_runoff=100.0)}
rec = {}
for i, name in ((1, "central"), (2, "best_defensible")):
    p = dict(case(i), **REC[name]); r = best(p); h = p["stock_mt"] * 1e6 / (p["heap_m"] * p["dry_density"]) / 1e4
    rec[name] = dict(r, supply=h * r["net_t_ha_yr"] / 1e6, reach=h * r["capacity_t_ha"] / 1e6, p=p,
                     need5=needed_uptake(p, r, 5), need10=needed_uptake(p, r, 10))
C, B = rec["central"], rec["best_defensible"]
g = lambda i, k: rs[i][k]
# study figures read after the freeze: routes/challenge (ledger, lines, challenge.py) and routes/inplace (classes.csv, ledger.csv)
cmp_rows = [
 ["cost central, USD/net t", 43.4, 76.8, g(1,"cost"), C["cost"], "site, dust, sampling, fee and small-project lines here exceed the study's; uptake per ha similar; water and small project unsupported on either side"],
 ["cost favorable, USD/net t", "5.7 (9.8 spent layer hauled)", "15.2 (11.6 fee at cost)", g(2,"cost"), B["cost"], "study 5.7 rests on unopened uptake excerpts and a 0.05 USD fee; 15.2 needs full mixing and about 0.13 Mt a year in one programme"],
 ["cost worst, USD/net t", "not given", 2188, g(0,"cost"), "not rerun", "both say no useful case"],
 ["net uptake central, t CO2/ha/yr", 52, 33.9, g(1,"net_t_ha_yr"), C["net_t_ha_yr"], "blind moist share 0.65 too high for dry north China (site note)"],
 ["net uptake favorable, t CO2/ha/yr", 179, 132.5, g(2,"net_t_ha_yr"), B["net_t_ha_yr"], "no field rate for either"],
 ["passes per year central", 4, 8, g(1,"passes"), C["passes"], "optimum is flat and set by assumed pass cost and mixing"],
 ["pass cost central, USD/ha", 47, 93, 185, 93, "study nearer: farm disking 38-66; soft-ground multiplier unsupported"],
 ["baseline: share additional", "0.85 x 0.70 (cement use)", "100-year passive uptake subtracted", 0.90, 0.90, "study rightly prices cement use; blind case assumes unsold yards only"],
 ["till depth central, m", 0.2, 0.25, 0.3, 0.25, "farm tools reach less than assumed here"],
 ["registry fee central, USD/t", "from ../mrv", "Isometric 3-30 or Puro", 8, 8, "8 is the calculator example on the Isometric page; agrees in kind"],
 ["yard area used, ha", 1400, "1000 programme; 2000 class", 1250, 1250, "none documented (carbide_sites); all three are assumptions"],
 ["annual net supply central, Mt CO2", 0.073, 0.034, g(1,"net_t_ha_yr") * hect[1] / 1e6, C["supply"], "all below 0.1 Mt/yr; study counts only sites it assumes to work"],
 ["uptake needed for 5 USD, t CO2/ha/yr", "none at central", "none at central", "none at central (fee 8 > 5)", "none at central", "checked figures let the fee follow tonnes; passes and hectares fixed"],
]

# ---- independent check (second AI session): own reconciled cases; frozen.csv and results.csv untouched
EURUSD = 1.131           # 2025 mean, from ../ancillary
D0 = 1.6e-5              # [S] CO2 in free air, m2/s, 20 C (PMC9562275)
# Puro service fee, EUR/t by reported tonnes in the last 364 days [S puro.earth/fees]
PURO = ((1e3, None), (2e3, 10.), (5e3, 8.), (1e4, 7.75), (2e4, 7.5), (3e4, 7.), (4e4, 6.66), (5e4, 6.33), (6e4, 6.),
        (7e4, 5.5), (8e4, 5.), (9e4, 4.5), (1e5, 4.), (1.25e5, 3.5), (1.5e5, 3.25), (1.75e5, 3.), (2e5, 2.75),
        (2.5e5, 2.5), (3e5, 2.25), (3.5e5, 2.2), (4e5, 2.1), (4.5e5, 2.), (5e5, 1.75), (6e5, 1.5), (7e5, 1.35))

def puro(t):
    """USD/t incl. 6 % carbonated-material premium and EUR 0.25 retirement"""
    for top, eur in PURO:
        if t <= top:
            eur = 12000. / max(t, 1.) if eur is None else eur
            break
    return (eur * 1.06 + 0.25) * EURUSD

def mq_moisture(d, dens):
    """wet-basis water share at which Millington-Quirk gives diffusivity d in lime of dry density dens (t/m3)"""
    por = 1 - dens / 2.24
    air = (d / D0 * por ** 2) ** 0.3
    w = (por - air) / dens
    return w / (1 + w)

def evaluate2(p, passes, fee=None):
    """same physics; passive uptake of a 10-year-old surface subtracted; fee follows project tonnes"""
    r = evaluate(dict(p, additional=1.0, fee=0.0), passes)
    passive = (front_mm(p, 11) - front_mm(p, 10)) / 100 * n_mol(p) * p["x_max"] * M_CO2   # t/ha/yr, as in results.csv
    net = r["net_t_ha_yr"] - passive * (1 - p["deduction"])
    net *= p.get("no_other_use", 1.0)
    if net <= 0: return dict(r, net_t_ha_yr=net, net_factor=0., cost=float("inf"), fee=0., passive=passive)
    f = puro(net * p["project_ha"]) if fee is None else fee
    return dict(r, net_t_ha_yr=net, net_factor=net / r["gross_t_ha_yr"], fee=f, passive=passive,
                cost=(r["site_usd_ha_yr"] + r["mrv_usd_ha_yr"]) / net + f)

def best2(p, fee=None): return min((evaluate2(p, k, fee) for k in range(1, 366)), key=lambda r: r["cost"])

CC = dict(case(1), active=0.35, water_mm=0., pass_cost=93., eff=0.3, depth=0.25, dust_runoff=450., project_ha=316.)
CB = dict(case(2), active=0.60, pass_cost=54., eff=0.6, depth=0.25, dust_runoff=100.)
CW = dict(case(0), active=0.35, water_mm=0., pass_cost=230., eff=0.3)
CHK = {"check worst": CW, "check central": CC, "check best humid": CB, "check best dry (moist 0.35)": dict(CB, active=0.35)}
chk = {k: best2(p) for k, p in CHK.items()}
def dneed(p, target, fee):
    """diffusivity at which cost falls to target, passes re-optimised (bisection); None if above 1e-2"""
    lo, hi = 1e-7, 1e-2
    if best2(dict(p, d_eff=hi, cap=1e9), fee)["cost"] > target: return None
    for _ in range(40):
        m = math.sqrt(lo * hi)
        if best2(dict(p, d_eff=m, cap=1e9), fee)["cost"] > target: lo = m
        else: hi = m
    return hi, best2(dict(p, d_eff=hi, cap=1e9), fee)
def need_scaled(p, r, target):
    """gross t/ha/yr for target at r's yearly site and MRV cost, with the fee following tonnes (passes and hectares fixed)"""
    lo, hi = 1., 1200.
    f = lambda n: (r["site_usd_ha_yr"] + r["mrv_usd_ha_yr"]) / n + puro(n * p["project_ha"])
    if f(hi) > target: return float("inf")
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > target else (lo, m)
    return hi / r["net_factor"]
def water_need(share, rain=161., pan=3025., wet=0.7):
    """mm/yr to keep a surface wet for a share of the year [climate S via site note; 0.7 A]"""
    return share * pan * wet - rain


_c, _b, _w = (chk["check central"], chk["check best humid"], chk["check worst"])
CHK_COL = [_c["cost"], f"{_b['cost']:.3g} humid; {chk['check best dry (moist 0.35)']['cost']:.3g} dry", _w["cost"], _c["net_t_ha_yr"], _b["net_t_ha_yr"],
           _c["passes"], 93, "passive curve subtracted; x0.7 if 30 % would go to cement", 0.25, f"{_c['fee']:.3g} (Puro at project size)", 1250,
           1250 * _c["net_t_ha_yr"] / 1e6, f"none at central below 1000; best {need_scaled(CB, _b, 5.):.3g} (10 USD: {need_scaled(CB, _b, 10.):.3g})"]
write("comparison.csv", ["quantity", "study_challenge", "study_inplace", "blind_frozen", "reconciled_before_check", "checked", "note"],
      [[r[0]] + [fmt(v) if isinstance(v, float) else v for v in r[1:5]] + [fmt(c) if isinstance(c, float) else c, r[5]] for r, c in zip(cmp_rows, CHK_COL)])

H = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
     "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
     "binding_constraint", "source_keys", "tag"]
INC = "passes; water; dust and runoff allowance; access; closure; overhead; sampling; fixed MRV; registry fee; fuel; capital 7.5%; baseline; deduction"
MISS = "field rate; lost cement use; liner or dam safety; soft-ground mobilisation; permitting; metals in runoff"
led = []
for name, r in (("blind documented_worst", rs[0]), ("blind central", rs[1]), ("blind best_defensible", rs[2]),
                ("reconciled central (before check)", C), ("reconciled best_defensible (before check)", B)):
    hh = hect[CASES.index(name.split()[1])]
    miss = ("PAPER CASE; missing: " if r["cost"] <= 5 else "") + MISS
    led.append(["replication/limeyards", name, "AI calculation", 2025, fmt(r["cost"] * r["net_factor"]), fmt(r["net_factor"]),
                fmt(r["cost"]), fmt(chk["check best humid"]["cost"]), "A", fmt(hh * r["net_t_ha_yr"] / 1e6), INC, miss,
                "effective diffusivity and moisture of real yard material; no field measurement", "see sources.csv", "D on A"])
for name, r in chk.items():
    hh = 1250.
    led.append(["replication/limeyards", name, "AI calculation", 2025, fmt(r["cost"] * r["net_factor"]) if r["net_t_ha_yr"] > 0 else "",
                fmt(r["net_factor"]), fmt(r["cost"]) if r["net_t_ha_yr"] > 0 else "no net removal", fmt(chk["check best humid"]["cost"]), "A",
                fmt(max(0, hh * r["net_t_ha_yr"]) / 1e6), INC, ("PAPER CASE; missing: " if r["cost"] <= 5 else "") + MISS,
                "effective diffusivity and moisture of real yard material; registry fee at small scale", "see sources.csv", "D on A"])
write("ledger.csv", H, led)

if __name__ == "__main__":
    for n_, r in rec.items(): print(n_, {k: round(v, 3) for k, v in r.items() if k != "p"})
    for r in rows:
        if not r[0].startswith("input_"): print(r[:4])
    # calibration of d_eff from lab trays (S, via a review): thickness m, conversion, days; loose 0.5 t/m3 (A)
    for h, x, d in ((0.005, .53, 27), (0.01, .56, 55), (0.025, .57, 114)):
        n = 500 / M_CAOH2
        print("D_eff from tray", h, (x * n * h) ** 2 / (2 * C_AIR * n * d * 86400))
    print("--- independent check")
    for k, r in chk.items(): print(k, {a: round(b, 2) for a, b in r.items()})
    print("central, no_other_use 0.7", best2(dict(CC, no_other_use=0.7))["cost"], "active .12", best2(dict(CC, active=.12))["cost"],
          "eff .5", best2(dict(CC, eff=.5))["cost"], "dozer 207", best2(dict(CC, pass_cost=207.))["cost"], "100 ha", best2(dict(CC, project_ha=100.))["cost"],
          "1000 ha", best2(dict(CC, project_ha=1000.))["cost"], "D 1.2e-6", best2(dict(CC, d_eff=1.2e-6))["cost"], "D 3e-7", best2(dict(CC, d_eff=3e-7))["cost"])
    pb = rec["best_defensible"]["p"]
    print("builder reconciled best, scale fee only", best2(dict(pb, additional=1.))["cost"], best2(pb, 2.)["cost"])
    for fee in (0., 2., None):
        dn = dneed(pb, 5., fee); print("builder best, D needed for 5, fee", fee, dn and (dn[0], dn[1]["passes"], dn[1]["gross_t_ha_yr"]))
    pt = CHK["check best humid"]; dd = evaluate2(pt, 365); print("best, daily tilling: gross, cost", dd["gross_t_ha_yr"], dd["cost"])
    print("fees", [(t, round(puro(t), 2)) for t in (2e3, 5e3, 2.4e4, 5.1e4, 1e5, 4.4e5)])
    for k in ("check central", "check best humid"):
        p, r = CHK[k], chk[k]
        for tgt in (5., 10.):
            for fee in (0., 2., None):
                y = need_scaled(p, r, tgt) if fee is None else (r["site_usd_ha_yr"] + r["mrv_usd_ha_yr"]) / (tgt - fee) / r["net_factor"]
                dn = dneed(p, tgt, fee)
                print(k, tgt, "fee", "scaled" if fee is None else fee, "gross need, passes fixed", y, "D need", dn and (dn[0], dn[1]["passes"], dn[1]["gross_t_ha_yr"]))
    print("moisture for D", [round(mq_moisture(d, r), 3) for d, r in ((6e-7, .8), (3e-6, .9))])
    print("water mm/yr for moist .35 .6 .65", [round(water_need(f)) for f in (.35, .6, .65)])
    for k in ("check central", "check best humid"):
        print(k, "gross at 1, 4, 12, 52, 365 passes", [round(evaluate2(CHK[k], n)["gross_t_ha_yr"]) for n in (1, 4, 12, 52, 365)])
