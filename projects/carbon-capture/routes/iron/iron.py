#!/usr/bin/env python3
"""All-in cost per net tonne of CO2 for ocean iron fertilization (OIF).

Stdlib only, no network, deterministic. Writes factors.csv, results.csv,
sensitivity.csv, ledger.csv beside this file and prints every README number.
Basis: one fertilized km2 per application. Carbon in t C, results in t CO2.
Tags as in the README: [S] source opened, [D] derived, [A] assumed, [U] unverified.
"""
import csv, math, os, random, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
CO2 = 44.0 / 12.0
FE = 55.845

def out(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def show(title):
    print("\n== " + title)

# ---------------------------------------------------------------- 1. bloom size
# de Baar 2005 Table 3 [S]: DIC removal (mol/m3) x mixed layer (m), or mol/m2 directly.
blooms = {
    "IronEx-1": 6e-3 * 35, "IronEx-2": 27e-3 * 40, "SEEDS": 1.3,
    "SOFeX-North": 14e-3 * 45, "SOFeX-South": 23e-3 * 35, "SERIES": 1.1,
    # 1,389 t C [S]; 200 km2 is the patch size in the table's note B [S]
    "SOIREE": 1389 / 200 / 12.0,
}
tc = {k: v * 12.0 for k, v in blooms.items()}          # mol/m2 x 12 = t C/km2
show("Measured DIC removal, t C per km2 [D from S]")
for k, v in sorted(tc.items(), key=lambda x: x[1]): print(f"{k:12s} {v:5.1f}")
G_MED = st.median(tc.values()); G_MAX = max(tc.values()); G_LOW = tc["SOIREE"]
print(f"median {G_MED:.1f}  max {G_MAX:.1f}")

# ---------------------------------------------------------------- 2. iron and delivery
show("Iron per tonne of carbon fixed")
for name, r in (("all experiments", 5620), ("Antarctic", 4347), ("SEEDS best", 16595)):
    kg = FE / 12 / r * 1000
    lo, hi = 350 / 0.2, 600 / 0.2                       # $/t Fe from FeSO4.7H2O, 20% Fe [S]
    print(f"C:Fe {r:6d}: {kg:.2f} kg Fe/t C, iron ${kg*lo/1000:.2f}-{kg*hi/1000:.2f}/t C fixed")

# Rebuild of Bach 2023 Eqs. 6-10 from the printed inputs [S inputs, D result]
area_d = 272.0; fe_d = area_d * 1e6 * 32.8 * 1.5e-6 * FE / 1e6 / 0.5   # t Fe/d
salt_d = fe_d / 0.2; days = 100 / salt_d; cycle = days + 3 + 16
bach_eq = (cycle * 5000 + 100 * 600) / (days * area_d)
bach_27 = (46 * 5000 + 100 * 600) / (27 * area_d)
show("Bach 2023 delivery cost check")
print(f"salt {salt_d:.2f} t/d; Eq. 8 gives {days:.1f} d (paper prints 27); "
      f"cost ${bach_eq:.0f}/km2 by the equations, ${bach_27:.0f} with 27 d; paper prints $51")
fe_km2 = fe_d / area_d * 1000
print(f"iron dose {fe_km2:.1f} kg/km2, salt ${fe_km2/0.2*0.6:.0f}/km2")

# Ward 2025 rebuilt per km2-application [S inputs]
W_NET, W_AREA = 985_571, 200_000 * 3
ward_10 = 205 * W_NET / W_AREA
ward_opex_t = 87.34e6 / W_NET
ward_crf = (964.88e6 * 0.075 + 87.34e6)
show("Ward 2025 normalised")
print(f"${ward_10:.0f}/km2-application at $205/t; opex alone ${ward_opex_t:.0f}/t; "
      f"with capital recovery 7.5%: ${ward_crf/W_NET:.0f}/t, ${ward_crf/W_AREA:.0f}/km2")
ward_frac = W_NET / CO2 / 12_000_000
print(f"net fraction of new production {ward_frac:.3f}")

# ---------------------------------------------------------------- 3. MRV per km2
FLOAT = 53e6 / 500                                      # GO-BGC grant per float [D from S]
mrv_low = FLOAT / 5 / 10_000                            # 5-year life, 1 per 10,000 km2 [A]
mrv_dense = FLOAT / 5 / 1_000
mrv_mid = 50_000 * 198 / W_AREA                         # chartered ship, 198 d/yr [S, D]
mrv_high = mrv_mid + (205 - 146) * W_NET / W_AREA       # bought ship premium [S, D]
show("MRV, $/km2-application")
print(f"float ${FLOAT:,.0f}; sparse floats {mrv_low:.1f}; 1 per 1,000 km2 {mrv_dense:.1f}; "
      f"charter ship {mrv_mid:.1f}; bought ship {mrv_high:.0f}")

# ---------------------------------------------------------------- 4. deep-storage chain
CPI = 1.40                                              # 2012 to 2025 dollars [A]
def deep(G, e, T, air, rob, n2o, ops, mrv, ovh, fuel=0.01):
    """Class B: carbon delivered below 1,000 m. Returns gross, net (t CO2/km2), $/km2, $/t."""
    gross = G * e * T
    net = gross * air * (1 - rob) - n2o * G * e - fuel
    cost = (ops + mrv) * (1 + ovh)
    return gross * CO2, net * CO2, cost, (cost / (net * CO2) if net > 0 else math.inf)

T = lambda b: 10 ** (-b)                                # Martin curve, 100 to 1,000 m
FACT = [ # name, key, best, central, worst, sources, tag
 ("Bloom carbon, t C/km2", "G", G_MAX, G_MED, G_LOW, "debaar2005 Table 3; best is one experiment (SEEDS), central is median of seven", "D from S"),
 ("Fraction of bloom C leaving 100 m", "e", 0.5, 0.28, 0.10, "smetacek2012; bach2023; ward2025", "S"),
 ("Fraction of that passing 1,000 m", "T", 1.0, T(0.96), T(1.97), "smetacek2012 (half of bloom biomass below 1,000 m in total); bach2023 b=0.96, 1.97", "S/D"),
 ("Deep carbon replaced by atmospheric CO2", "air", 1.0, 1.0, 0.5, "bach2023 fSeq; model", "S"),
 ("Nutrient robbing, share of carbon", "rob", 0.05, 0.07, 0.25, "ward2025 from harrison2013, aumont2006", "S"),
 ("N2O, share of carbon leaving 100 m", "n2o", 0.02, 0.05, 0.075, "ward2025; oschlies2010", "S"),
 ("Iron and delivery, 2025$/km2", "ops", 39 * CPI, 74 * CPI, 145 * CPI, "bach2023 39/74/145 (Harrison 2013 price inputs) x CPI 1.40; model estimate", "S/A"),
 ("MRV, $/km2", "mrv", mrv_low, mrv_mid, mrv_high, "gobgc; ward2025", "D/A"),
 ("Overhead, insurance, permits", "ovh", 0.10, 0.25, 0.40, "assumed", "A"),
]
cases = {c: {k: v[i] for v in [(b, m, w) for _, _, b, m, w, _, _ in [f]] }
         for i, c in enumerate(("best", "central", "worst")) for f in FACT for k in [f[1]]}
cases = {c: {f[1]: f[2 + i] for f in FACT} for i, c in enumerate(("best", "central", "worst"))}
out("factors.csv", ["factor", "best", "central", "worst", "sources", "tag"],
    [[f[0], round(f[2], 3), round(f[3], 3), round(f[4], 3), f[5], f[6]] for f in FACT])

res = []
def rec(name, gross, net, cost, usd, note):
    nf = net / gross if gross else 0
    res.append([name, round(gross, 2), round(net, 2), round(nf, 2), round(cost, 1),
                "no net removal" if usd == math.inf else round(usd, 2), note])
    print(f"{name:52s} gross {gross:6.2f} net {net:6.2f} t/km2  ${cost:6.1f}/km2  "
          + ("NO NET REMOVAL" if usd == math.inf else f"${usd:,.2f}/t"))
    return usd

show("Deep storage (>1,000 m, class B)")
r = {}
for c, p in cases.items():
    r[c] = rec("deep " + c, *deep(**p), "")
B, C = cases["best"], cases["central"]
r["eifex_ship"] = rec("best physics, chartered-ship MRV", *deep(**{**B, "mrv": mrv_mid}), "")
r["eifex_cent"] = rec("best physics, central costs",
    *deep(**{**B, "ops": C["ops"], "mrv": C["mrv"], "ovh": C["ovh"]}), "")
eif = {**B, "G": G_MED}
r["eifex_med"] = rec("EIFEX export on median bloom, best costs", *deep(**eif), "")
r["eifex_med_c"] = rec("EIFEX export on median bloom, central costs",
    *deep(**{**eif, "ops": C["ops"], "mrv": C["mrv"], "ovh": C["ovh"]}), "")
# only physics measured more than once (median bloom, median e and b); the rest was never measured
rep_phys = {k: C[k] for k in ("G", "e", "T")}
r["rep_best"] = rec("repeatedly measured physics, unmeasured factors best", *deep(**{**B, **rep_phys}), "")
r["rep_cent"] = rec("repeatedly measured physics, unmeasured factors central", *deep(**{**C, **rep_phys}), "")
r["cent_bestcost"] = rec("central physics, best costs",
    *deep(**{**C, "ops": B["ops"], "mrv": B["mrv"], "ovh": B["ovh"]}), "")
rec("central, half air replacement", *deep(**{**C, "air": 0.5}), "")
rec("central, N2O 13% of carbon respired above 1,000 m",
    *deep(**{**C, "n2o": 0.13 * (1 - C["T"])}), "")

# cost if only a share of applications behaves like EIFEX and the rest stores nothing
show("If only some blooms export like EIFEX (others store nothing)")
for lab, pp in (("best costs", eif), ("central costs", {**eif, "ops": C["ops"], "mrv": C["mrv"], "ovh": C["ovh"]})):
    _, net, cost, usd = deep(**pp)
    line = []
    for n in (1, 4, 13):
        line.append(f"1 in {n}: ${cost / (net / n):.1f}")
        res.append([f"EIFEX-like in 1 of {n} blooms, {lab}", "", round(net / n, 2), "", round(cost, 1), round(cost / (net / n), 1), "misses store zero"])
    print(lab, "; ".join(line), f"; break-even hit rate {cost/net/5:.0%}")

show("Net delivery needed for $5/t")
for lab, p in (("best costs", B), ("best costs, ship MRV", {**B, "mrv": mrv_mid}), ("central costs", C)):
    cost = (p["ops"] + p["mrv"]) * (1 + p["ovh"])
    print(f"{lab}: ${cost:.1f}/km2 -> {cost/5:.1f} t CO2/km2 = {cost/5/CO2:.2f} t C/km2 = {cost/5/CO2/G_MED:.0%} of the median bloom")
print(f"typical (median e, b) share passing 1,000 m: {0.28*T(0.96):.1%}")

# ---------------------------------------------------------------- 5. 100-year inventory
show("100-year air-sea inventory (mostly shallow storage, class C to B)")
def inv(G, e, phys, n2o, ops, mrv, ovh, fuel=0.01):
    gross = G * e; net = gross * phys * (1 - n2o) - fuel
    cost = (ops + mrv) * (1 + ovh)
    return gross * CO2, net * CO2, cost, (cost / net / CO2 if net > 0 else math.inf)
r["inv_best"] = rec("inventory best (uptake 0.48)", *inv(G_MAX, .5, .48, .05, B["ops"], B["mrv"], B["ovh"]), "")
r["inv_cent"] = rec("inventory central (uptake 0.33)", *inv(G_MED, .28, .33, .09, C["ops"], C["mrv"], C["ovh"]), "")
rec("inventory, iron lost after one use (uptake 0.02)", *inv(G_MED, .28, .02, .09, C["ops"], C["mrv"], C["ovh"]), "")

# Sarmiento 2010, one month a year for 100 years, uptake at year 100 [S], N2O 9% [S]
for site, tg, a in (("Ross Sea", 33.5, 103.9e3), ("Southern Ocean", 19.2, 116.3e3)):
    g = tg * 1e6 / 100 / a * CO2; net = g * 0.91 - 0.01 * CO2
    for lab, p in (("best costs", B), ("central costs", C)):
        cost = (p["ops"] + p["mrv"]) * (1 + p["ovh"])
        r[site + lab] = rec(f"patch model {site}, {lab}", g, net, cost, cost / net, "")
    print(f"   scale {net*a/1e6:.2f} Mt CO2/yr on {a:,.0f} km2")

# ---------------------------------------------------------------- 6. Monte Carlo after Bach 2023
def mc(depth, fseq, mrv, ovh, n=200_000, cpi=1.0, measured=False):
    rnd = random.Random(2023); neg = le5 = le100 = 0; tn = tcst = 0.0
    for _ in range(n):
        e = min(rnd.weibullvariate(0.4, 1.7), 1.0)
        b = max(rnd.gauss(1.006, 0.385), 0.0)
        poc = rnd.choice(sorted(tc.values())) if measured else rnd.uniform(15e3, 50e3) * 1.5e-6 * 32.8 * 12
        deepc = poc * e * (depth / 100) ** (-b)
        net = (deepc * fseq - rnd.uniform(.07, .21) * (poc * e - deepc)) * CO2 - rnd.uniform(.022, .066)
        cost = (rnd.uniform(39, 145) * cpi + mrv) * (1 + ovh)
        tn += net; tcst += cost
        if net <= 0: neg += 1
        elif cost / net <= 5: le5 += 1; le100 += 1
        elif cost / net <= 100: le100 += 1
    return neg / n, le100 / n, le5 / n, (tcst / tn if tn > 0 else math.inf)
show("Monte Carlo with Bach 2023's published distributions")
mcrows = {}
for d in (200, 1000):
    for f in (1.0, 0.5):
        for lab, m, o, k, ms in (("delivery only", 0, 0, 1, False), ("+ ship MRV, 25% overhead", mrv_mid, .25, 1, False),
                                 ("+ 2025$ and measured blooms", mrv_mid, .25, CPI, True)):
            x = mc(d, f, m, o, cpi=k, measured=ms); mcrows[(d, f, lab)] = x
            print(f"{d:5d} m fSeq {f}: {lab:30s} no net {x[0]:.0%}  0-100 {x[1]:.0%}  <=5 {x[2]:.1%}  "
                  f"total cost/total net " + ("none" if x[3] == math.inf else f"${x[3]:.0f}"))
            res.append([f"Monte Carlo {d} m fSeq {f} {lab}", "", "", "", "", "none" if x[3] == math.inf else round(x[3], 1),
                        f"no net {x[0]:.2f}; $0-100 {x[1]:.2f}; <=$5 {x[2]:.3f}"])

# ---------------------------------------------------------------- 7. sensitivity
show("One factor at a time from the central deep case")
sens = []
for f in FACT:
    # 1.0 is only valid with EIFEX's 0.5; alone, use the slowest measured attenuation, b=0.25 [S]
    lo = deep(**{**C, f[1]: T(0.25) if f[1] == "T" else f[2]})[3]; hi = deep(**{**C, f[1]: f[4]})[3]
    sens.append([f[0], lo, r["central"], hi, r["central"] / lo])
sens.sort(key=lambda s: -s[4])
for s in sens: print(f"{s[0]:42s} best ${s[1]:7.1f}  worst " + ("no net removal" if s[3] == math.inf else f"${s[3]:.0f}") + f"  gain x{s[4]:.1f}")
out("sensitivity.csv", ["factor", "usd_per_t_at_best", "usd_per_t_central", "usd_per_t_at_worst", "gain_central_over_best"],
    [[s[0], round(s[1], 1), round(s[2], 1), "no net removal" if s[3] == math.inf else round(s[3], 1), round(s[4], 1)] for s in sens])

# ---------------------------------------------------------------- 7b. published partial claim
# Taqieddin et al. 2024, npj Ocean Sustain. 3, 28: desk estimate, solar electrochemical iron [S inputs]
TQ_USD, TQ_FE, TQ_T, TQ_AREA = 60_000, 16.75, 16_760, 100 * 100   # $, t Fe, t CO2 claimed, km2
show("Published partial claim: electrochemical iron (Taqieddin 2024)")
crf5 = 0.075 / (1 - 1.075 ** -5)                        # capital spent at start, CO2 over 5 years [A]
tq_hw, tq_co2 = TQ_USD / TQ_AREA, TQ_T / TQ_AREA        # $/km2, t CO2/km2 if removed as claimed
tq_float = FLOAT / TQ_AREA                              # one float for the 5 years [A]
tq_gfix = TQ_FE * 1000 / FE * 5620 * 12 / 1000 / TQ_AREA  # t C/km2 fixed at realized C:Fe [S, D]
tq = {}
r_net_frac = deep(**C)[1] / CO2 / C["G"]
best_net_frac = deep(**B)[1] / CO2 / B["G"]
def tqrec(key, label, cost, net):                       # net in t CO2/km2
    tq[key] = cost / net if net > 0 else math.inf
    print(f"{label:62s} ${cost:5.1f}/km2 net {net:7.4f} t/km2  ${tq[key]:,.2f}/t")
    res.append(["published claim: " + label, "", round(net, 4), "", round(cost, 1), round(tq[key], 2),
                "Taqieddin 2024 partial claim, not a result"])
tqrec("paper", "as claimed: hardware only", tq_hw, tq_co2)
tqrec("crf", "as claimed, 7.5% capital recovery", tq_hw * crf5 * 5, tq_co2)
tqrec("float", "claimed removal + one float, 10% overhead", (tq_hw + tq_float) * (1 + B["ovh"]), tq_co2)
tqrec("ship", "claimed removal + chartered-ship MRV, 10% overhead", (tq_hw + mrv_mid) * (1 + B["ovh"]), tq_co2)
tqrec("cost_c", "claimed removal, note central MRV and overhead", (tq_hw + mrv_mid) * (1 + C["ovh"]), tq_co2)
def tqnet(gfix):                                        # note's central physics; no ship fuel (solar)
    return deep(**{**C, "G": gfix, "fuel": 0.0})[1]
tqrec("real", "iron at realized C:Fe 5,620, note central physics and costs", (tq_hw + mrv_mid) * (1 + C["ovh"]), tqnet(tq_gfix))
tqrec("fixed", "claimed CO2 taken as carbon fixed, central physics and costs", (tq_hw + mrv_mid) * (1 + C["ovh"]), tqnet(tq_co2 / CO2))
print(f"claim = {TQ_T / TQ_FE:.0f} t CO2 per t Fe = molar C:Fe {TQ_T / TQ_FE * FE / 44:.0f}; "
      f"{tq_co2 / CO2 / tq_gfix:.0%} of carbon fixed at 5,620 counted as removed; "
      f"note central removes {r_net_frac:.1%}, stacked best {best_net_frac:.0%}")

# ---------------------------------------------------------------- 8. durability (methods of routes/bio)
def renewal(Ty, rr, g, horizon=1000):
    return sum(((1 + g) / (1 + rr)) ** (k * Ty) for k in range(math.ceil(horizon / Ty)))
show("Durability multipliers (same methods as routes/bio)")
mult = [("renewal T=100, 2.5% flat price", renewal(100, .025, 0)),
        ("damage value T=100, no risk (bio)", 1.43), ("damage value T=100, 1%/yr risk (bio)", 2.13),
        ("linear tonne-year T=400", 1000 / 400),
        ("renewal T=100, price rises at discount rate", renewal(100, .05, .05))]
for m, x in mult:
    print(f"{m:46s} x{x:5.2f}  best ${r['best']*x:.2f}  best+ship ${r['eifex_ship']*x:.2f}  "
          f"inventory best ${r['inv_best']*x:.2f}  central ${r['central']*x:,.0f}")
    res.append(["durability: " + m, "", "", "", "", round(r["best"] * x, 2), f"multiplier {x:.3f} on deep best case"])
out("results.csv", ["case", "gross_tCO2_per_km2", "net_tCO2_per_km2", "net_factor", "cost_usd_per_km2", "usd_per_net_t", "note"], res)

# ---------------------------------------------------------------- 9. ledger
H = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
     "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
     "binding_constraint", "source_keys", "tag"]
inc = "iron; ship delivery; MRV; overhead; N2O; nutrient robbing; fuel"
mis = "vessel purchase or full charter; permits litigation; fisheries loss; long-term liability"
def lrow(v, ev, p, usd, low, cls, scale, bind, key, tag, i=inc, m=mis):
    g, n, c, _ = p
    return ["ocean iron fertilization", v, ev, 2025, round(c / g, 2), round(n / g, 2),
            "no net removal" if usd == math.inf else round(usd, 2), low, cls, scale, i, m, bind, key, tag]
SRC = "debaar2005;smetacek2012;bach2023;ward2025;gobgc"
shelf = mcrows[(200, 1.0, "+ 2025$ and measured blooms")][3], mcrows[(200, 0.5, "+ 2025$ and measured blooms")][3]
rows = [
 ["ocean iron fertilization", "Antarctic shelf, bottom water at 200 m, programme average", "AI Monte Carlo on published distributions", 2025, "", "",
  f"{shelf[0]:.0f}-{shelf[1]:.0f}", f"{shelf[0]:.0f}", "B-C", "", "iron; ship of opportunity; ship MRV; overhead; N2O; fuel", "nutrient robbing; vessel purchase or full charter; permits; liability",
  "bottom-water access; Antarctic law", "bach2023;debaar2005;ward2025", "D"],
 lrow("deep storage, central", "AI calculation on field data", deep(**C), r["central"], "", "B", "", "deep export fraction", SRC, "D"),
 lrow("deep storage, stacked best case (every factor at best)", "AI calculation; stacked assumptions, not an expected cost", deep(**B), r["best"], "", "B", "", "stacked best case, not a result: EIFEX export must recur everywhere", SRC, "D"),
 lrow("deep storage, best physics, central costs", "AI calculation; one experiment", deep(**{**B, "ops": C["ops"], "mrv": C["mrv"], "ovh": C["ovh"]}), r["eifex_cent"], "", "B", "", "EIFEX export must recur everywhere", SRC, "D"),
 lrow("deep storage, worst", "AI calculation on field data", deep(**cases["worst"]), r["worst"], "", "B", "", "offsets exceed storage", SRC, "D"),
 lrow("100-year inventory, best", "AI calculation on models", inv(G_MAX, .5, .48, .05, B["ops"], B["mrv"], B["ovh"]), r["inv_best"], "", "C", "", "air-sea uptake; leakage", SRC + ";oschlies2010;sarmiento2010", "D"),
 lrow("100-year inventory, central", "AI calculation on models", inv(G_MED, .28, .33, .09, C["ops"], C["mrv"], C["ovh"]), r["inv_cent"], "", "C", "", "air-sea uptake; leakage", SRC + ";sarmiento2010", "D"),
 ["ocean iron fertilization", "Ward 2025 base case, first plant / 10 Mt", "published model", 2023, "", "", "180-205", "", "B", "1-10", "vessels; iron; labor; ship MRV; N2O; robbing; ventilation", "long-term liability", "export; ventilation", "ward2025", "S"],
 ["ocean iron fertilization", "Ward 2025 best / worst", "published model", 2023, "", "", "18-53000", "", "B", "1-10", "as above; best case has no research vessel", "", "export", "ward2025", "S"],
 ["ocean iron fertilization", "Bach 2023 Antarctic shelf / open ocean", "published model", "", "", "", "<100 / >>1000", "", "B", "", "iron; ship of opportunity", "MRV; permits; ship charter or purchase", "bottom-water access; law", "bach2023", "S"],
 ["ocean iron fertilization", "Emerson 2024 with MRV, as quoted by ExOIS", "published model, second-hand", "", "", "", "<25 to >400", "", "", "", "delivery; MRV", "", "export", "buesseler2024", "S"],
]
rows.append(["ocean iron fertilization", "PUBLISHED PARTIAL CLAIM, NOT A RESULT: Taqieddin 2024 solar electrochemical iron; claimed 3.58 omits logistics, MRV, ship, offsets and measured carbon uptake",
    "published desk estimate with bench tests of iron release; recomputed by AI", "", round(TQ_USD / TQ_T, 2), "",
    f"{tq['float']:.0f}-{tq['fixed']:.0f}", "", "", "", "as claimed: solar panels; iron electrodes; platform hardware. Recomputed net column adds MRV and overhead",
    "logistics; deployment; maintenance; offsets; export and air-sea uptake; liability; legal permission", "claimed CO2 per t Fe never measured", "taqieddin2024", "S/D"])
out("ledger.csv", H, rows)
