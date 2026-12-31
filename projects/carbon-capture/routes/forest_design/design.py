#!/usr/bin/env python3
"""Cheapest programme design for forest regrowth (CLASS C, decades only; not durable removal).

Standard library, no network, deterministic, under a minute. Writes waterfall.csv, floor.csv, levers.csv,
sites.csv, programmes.csv, needs.csv, supply.csv, renewal.csv and ledger.csv. sources.csv is kept by hand.
Tags: [S] read in source, [D] derived, [A] assumed, [N] sibling note, [U] recalled or seen only in a search extract.
The hectare model and the Acre inputs restate ../replication/reconcile_forest/reconcile.py (called RF below);
the fund restates ../renewal/renewal.py as RF uses it. Nothing is imported from either.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
exp, log, INF = math.exp, math.log, math.inf
N, FEW, SEED, R = 200_000, 30_000, 20261231, 0.075
CO2_C, ROOT, LIFE, LEVY, DEV = 44 / 12, .25, .02, .23, 20.0          # RF
_s = [.5, .7, .9] + [1.15] * 17 + [.85] * 10
SHAPE = [s * 30 / sum(_s) for s in _s]                               # RF, growth over time [A]

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")
def write(name, head, rs):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rs)

# ================================================================ one enrolled hectare (RF model)
def run(p, r=R, years=30, even=False):
    """Present value of cost; discounted tonnes still standing at the end; undiscounted cost and tonnes."""
    pv = tot = DEV * (1 + p["ovh"]) * p.get("dev", 1)
    if p.get("refused"): return pv, 0.0, tot, 0.0
    g = CO2_C * (p["ag"] * (1 + ROOT) + p["soil"])
    nf = (1 - p["leak"]) * (1 - p["bau"]) * (1 - p["alb"]) * (1 - p.get("life", LIFE))
    yearly = p["rent"] * (1 + p["prem"]) + p["up"] + p["mrv"]
    alive, cum, prev, pvg, d, col = 1.0, 0.0, 0.0, 0.0, 1.0, p.get("collapse")
    levy, o, h0 = p.get("levy", LEVY), 1 + p["ovh"], p["h"]
    pv += p["est"] * o / (1 + r); tot += p["est"] * o; yearly *= o; v, keep = 1 / (1 + r), 1 - h0
    for y in range(1, years + 1):
        if y == col: keep = 1 - min(.5, h0 + .10)
        d *= v
        c = alive * yearly
        q = g if even else g * SHAPE[y - 1]
        cum += q; pvg += q * d; alive *= keep
        stock = cum * alive * nf; dt = stock - prev; prev = stock
        if dt > 0: c += levy * dt
        pv += c * d; tot += c
    return pv, pvg * alive * nf, tot, prev

SETTLED = dict(soil=(-.1, .415, .2), prem=(0, .6, .2), est=(190, 1024, 500), up=(10, 45, 20), mrv=(2, 15, 6),
               ovh=(.10, .45, .20), leak=(.05, .55, .25), bau=(.05, .35, .12), alb=(0, .15, .03),
               rent=(55, 91, 73), ag=(1.0, 3.0, 2.1))                 # RF's Acre case, (low, high, mode)
ORDER = ("soil", "prem", "est", "up", "mrv", "ovh", "leak", "bau", "alb")   # RF's order of draws
def drawer(case, fix=None, hmed=.015, fail=(.10, .10)):
    """fail = (chance of collapse, chance of refusal). fix = values held constant after drawing."""
    def f(rng):
        p = {k: rng.triangular(*case[k]) for k in ORDER}
        p["h"] = min(.3, hmed * exp(.84 * rng.gauss(0, 1)))
        p["collapse"] = rng.randint(3, 30) if rng.random() < fail[0] else 0
        p["refused"] = rng.random() < fail[1]
        p["rent"] = rng.triangular(*case["rent"]); p["ag"] = rng.triangular(*case["ag"])
        if "extra" in case: p["est"] += case["extra"](rng)
        if fix: p.update(fix)
        return p
    return f
def simulate(draw, n=N, r=R, years=30):
    rng = random.Random(SEED); C = T = Tot = End = 0.0; cs = []
    for _ in range(n):
        c, t, tot, end = run(draw(rng), r, years); C += c; T += t; Tot += tot; End += end
        cs.append(c / t if t > 1e-9 else INF)
    cs.sort(); le = lambda x: sum(c <= x for c in cs) / n
    return dict(e=C / T, cash=Tot / End, med=cs[n // 2], p10=cs[n // 10], p90=cs[9 * n // 10], none=sum(c == INF for c in cs) / n,
                le20=le(20), le30=le(30), le50=le(50), tha=End / n / years, pv=C / n)
E = lambda case, n=FEW, **k: simulate(drawer(case, **k), n)["e"]

# ================================================================ A. waterfall, Acre
CEN = dict(ag=2.1, soil=.2, rent=73, prem=.2, est=500, up=20, mrv=6, ovh=.20, leak=.25, bau=.12, alb=.03, h=.015)
bare = dict(CEN, prem=0, est=0, up=0, mrv=0, ovh=0, leak=0, bau=0, alb=0, h=0, levy=0, life=0, dev=0)
cost = lambda p, **k: (lambda o: o[0] / o[1])(run(p, **k))
W, last = [], 0.0
def step(name, value, kind, where):
    global last
    W.append([name, sig(value - last), sig(value), kind, where]); last = value
REAL, IGN, RUN = "real resource cost", "penalty for not knowing", "consequence of how the programme is run"
p = dict(bare); step("land rent / regrowth ($73 / 10.4 t CO2 a hectare a year)", cost(p, even=True), REAL, "RF settled.csv 'check: Acre rent weighted by cattle share'; Acre growth central 2.1 t C above ground, x1.25 roots, +0.2 soil, x44/12")
step("slow first years, with cost and tonnes both discounted at 7.5 %", cost(p), "time convention", "RF SHAPE; README 'Time convention'")
for name, ch, kind, where in (
    ("establishment, $500/ha", dict(est=500), REAL + "; partly a design choice", "RF differences.csv 'establishment' (BNDES-IDB range)"),
    ("upkeep and protection, $20/ha/y for 30 years", dict(up=20), REAL + "; dollar value assumed", "RF differences.csv 'protection and upkeep'"),
    ("monitoring $6/ha/y and registry levy $0.23/t", dict(mrv=6, levy=LEVY), REAL, "RF differences.csv 'monitoring and verification'"),
    ("owner premium, 20 % of rent", dict(prem=.2), RUN + ": a transfer above what the land is worth", "RF differences.csv 'overhead and landholder payments'"),
    ("overhead 20 % and preparation $20/ha", dict(ovh=.20, dev=1), REAL, "same row"),
    ("own emissions 2 % and darker land 3 %", dict(life=LIFE, alb=.03), REAL + " (smaller benefit)", "RF differences.csv 'albedo'; forest.py LIFE"),
    ("land that would regrow anyway, 12 %", dict(bau=.12), RUN + " (whom it enrolls)", "RF differences.csv 'additionality'"),
    ("leakage: displaced grazing, 25 %", dict(leak=.25), REAL + " (forest cleared elsewhere)", "RF differences.csv 'leakage'"),
    ("loss of area, 1.5 % a year (only carbon standing at year 30 counts)", dict(h=.015), REAL + "; the rate is a guess", "RF differences.csv 'yearly loss on paid land', 'how a loss is counted'")):
    p.update(ch); step(name, cost(p), kind, where)
central = last
A0 = SETTLED
step("spread of inputs: averages are worse than most-likely values, and cost rises faster than it falls", E(A0, N, fail=(0, 0)), IGN, "RF base_draw ranges")
step("refusal: 10 % of land never enrolled after preparation", E(A0, N, fail=(0, .10)), RUN, "RF base_draw")
S0 = simulate(drawer(A0)); step("collapse: 10 % of programmes lose 10 % a year more from a random year (delivery shortfall and outright failure)", S0["e"], RUN + "; probability assumed", "RF base_draw")
W.append(["CHECK against RF: central, expected", "", f"{sig(central)}, {sig(S0['e'])}", "", "RF: 40.9 and 63"])
W.append(["same expected case, nothing discounted", "", sig(S0["cash"]), "time convention", "RF: 48"])
for lab, fx, fl in (("leakage", dict(leak=0), None), ("loss of area (collapse kept)", dict(h=0), None), ("land that would regrow anyway", dict(bau=0), None), ("rent and premium", dict(rent=0), None),
                    ("establishment", dict(est=0), None), ("upkeep", dict(up=0), None), ("monitoring", dict(mrv=0, levy=0), None), ("overhead", dict(ovh=0), None),
                    ("owner premium", dict(prem=0), None), ("refusal and collapse", None, (0, 0))):
    v = E(A0, fix=fx, **({"fail": fl} if fl else {}))
    W.append([f"removed alone from the expected $63: {lab}", sig(v - S0["e"]), sig(v), "order-free size", f"{FEW} draws"])
write("waterfall.csv", ["step", "change_usd_per_t", "running_total_usd_per_t", "kind", "input_taken_from"], W)

# ================================================================ B. floor from additionality
F = []
G_ACRE = CO2_C * (2.1 * 1.25 + .2)
for s, l in ((0, 0), (.12, .25), (.17, .28), (.30, .30), (.50, .30), (.75, .30)):
    pay = 73 / (G_ACRE * (1 - s) * (1 - l)); res = (73 + 40 / (1 - s)) / (G_ACRE * (1 - l))
    F.append([f"Acre: rent r = $73, regrowth g = {sig(G_ACRE)} t/ha/y, s = {s}, l = {l}", "payment only: r / (g (1-s)(1-l))", sig(pay)])
    F.append([f"Acre: same, plus k = $40/ha/y of programme cost", "society's cost: (r + k/(1-s)) / (g (1-l))", sig(res)])
def free(r, rho, k, g=G_ACRE, l=.28):       # share that regrows anyway falls with what the owner gives up: s = exp(-r/rho)
    return (r + k) / (g * (1 - l) * (1 - exp(-r / rho)))
for rho in (5, 10, 20, 40):
    for k in (15, 40):
        best = min((free(i / 10, rho, k), i / 10) for i in range(5, 2000))
        F.append([f"free choice of land rent, s = exp(-r/{rho}), k = ${k}, g = {sig(G_ACRE)}, l = 0.28, no loss", f"cheapest rent ${sig(best[1])}/ha/y, where s = {sig(exp(-best[1]/rho),2)}", sig(best[0])])
# what 's' means when only carbon standing at year 30 counts: unpaid regrowth is mostly cleared again
UNPAID = -log(.65) / 5                       # 35 % recleared in 5 years [S via N, Nunes]
F.append(["unpaid loss rate, first 5 years (35 % recleared)", "-ln(0.65)/5", sig(UNPAID)])
for keep, lab in ((.20, "20 % still standing after 20 years (Nunes)"), (exp(-.08 * 30), "8 % a year for 30 years")):
    F.append([f"s for STANDING carbon if 75 % of enrolled land would start regrowing anyway; {lab}", "0.75 x surviving share", sig(.75 * keep)])
for lab, cut in (("Uganda trial, 9.1 -> 4.2 % over two years", 1 - 4.2 / 9.1), ("Mexico programme, about half", .50), ("Costa Rica programme, 87 %", .87), ("needed for the settled 1.5 %", 1 - .015 / .08)):
    h = .08 * (1 - cut)
    F.append([f"loss on paid land if payment cuts the unpaid 8 % a year by {cut:.0%} ({lab})", "yearly loss", sig(h)])
    F.append(["   settled Acre case at that loss", "expected $/t", sig(E(A0, fix=dict(h=h)))])
write("floor.csv", ["case", "formula_or_quantity", "value"], F)

# ================================================================ C. levers on Acre
IPCA, BRL = 2.9, 5.53                        # Brazil price rise 2005-2025 [U, recalled]; R$/US$ [S via N]
REFORM = (160.66 * IPCA / BRL, 493.97 * IPCA / BRL)                    # US$/ha, Embrapa 2005 budgets, manual to heavy [S -> D]
ADVICE = 5700 / (23 / 10.3) / 4.9            # US$ of advice per hectare actually restored in the ABC Cerrado trial; the source turned US$10.3 M into R$23 M [S -> D]
REPEAT = 1 + 1.075 ** -10 + 1.075 ** -20     # pasture renewed every 10 years [A]
def intensify(rng):                          # hectares improved per enrolled hectare to replace its beef: 0.3-1.2 [A on 0.91 -> 2.5 animal units]
    return rng.triangular(.3, 1.2, .6) * (rng.triangular(*REFORM) + rng.uniform(.25, 1) * ADVICE) * REPEAT
_r = random.Random(SEED); INT_COST = sum(intensify(_r) for _ in range(FEW)) / FEW
SW = {"undisturbed": (.569, 2.77), "burnt": (.212, 1.23), "recleared": (.164, 2.07), "both": (.054, .73)}   # Heinrich Fig. 3c: share [S], 30-year mean t C/ha/y read by eye [D]
mix = sum(a * b for a, b in SW.values()) / sum(a for a, _ in SW.values())
unburnt = (.569 * 2.77 + .164 * 2.07) / (.569 + .164)
L = []
base = E(A0)                                # same draws as the rows, so differences are clean
def lever(name, change, ev, **k):
    v = E(dict(A0, **change), **k); L.append([name, sig(v), sig(v - base), ev]); return v
L.append(["settled Acre case", sig(base), "0", f"{FEW} draws, like every row here; $63 with 200,000"])
D1 = dict(ag=(1.4, 3.0, 2.5)); D2 = dict(est=(170, 800, 350)); D3 = dict(prem=(0, .3, .1)); D4 = dict(mrv=(1, 8, 3))
lever("site choice: only land without a burn record", D1, f"unburnt stands average {sig(unburnt)} against {sig(mix)} t C/ha/y for all stands in the region [D on S]; part credit taken, mean 2.3 against 2.03")
lever("natural regeneration, little fencing, no planting", D2, "BNDES-IDB low end $191; Busch median $171 (2025$); published medians $513 passive and $804 assisted [S via N]; mean $440 against $571")
lever("planting instead (same growth)", dict(est=(1000, 4000, 2000)), "published cost of full planting is several times regeneration [S via N, A for the range]")
lever("auction or tender that also scores additionality: premium 13 % on average instead of 27 %", D3, "Malawi trial: 30 % lower cost per surviving tree; size here [A]")
lever("auction on price alone: share that would regrow anyway 0.20-0.80", dict(D3, bau=(.20, .80, .50)), "US conservation auction: three quarters of marginal winners not additional; cheap bids come from them [S]; range [A]")
lever("satellite maps with field samples, $1-8/ha/y", D4, "World Bank carbon fund: $0.40-3.70 per contracted tonne for project development [S]; range [A]")
lever("payment only on verified results, behaviour unchanged", {}, "moves risk to the landholder; no change in real cost")
lever("scale: overhead", {}, "no saving taken: 26 % (Khasi 2024) and 27 % (COOPEAGRI) are already the settled average of 25 %")
lever("improve remaining pasture: leakage 5-40 % (mode 15) instead of 5-55 % (mode 25)", dict(leak=(.05, .40, .15), extra=intensify), f"adds ${sig(INT_COST)} per enrolled hectare in present value [D on S and A]; effect on leakage [A]")
lever("same, if ranchers bear and recover the cost (not counted)", dict(leak=(.05, .40, .15)), "shown to size the lever; a cost is left out")
lever("fire and grazing protection: loss halved to 0.75 % a year, free", {}, "shown to size the lever; no source gives the effect of spending on loss", hmed=.0075)
lever("loss doubled to 3 % a year (median)", {}, "same", hmed=.03)
for up in (40, 60, 80):
    v = E(A0, hmed=.0075, fix=dict(up=up)); L.append([f"loss halved, but upkeep raised to ${up}/ha/y", sig(v), sig(v - base), "break-even search"])
for T in (10, 20, 30):
    v = simulate(drawer(A0), FEW, years=T)["e"]; L.append([f"contract of {T} years, tonnes counted as standing at its end", sig(v), sig(v - base), "shorter contracts store for less time; Uganda: clearing resumed at 5.9 % a year in villages after payment ended [S]"])
DESIGN = {**D1, **D2, **D3, **D4}
cum, run_c = {}, base
for name, d in (("no burn record", D1), ("natural regeneration", D2), ("scored tender", D3), ("lean monitoring", D4)):
    cum.update(d); v = E(dict(A0, **cum)); L.append([f"cumulative design: + {name}", sig(v), sig(v - base), ""])
write("levers.csv", ["lever", "expected_usd_per_t", "change_from_settled", "evidence"], L)

# ================================================================ D. sites with the design
YIELD = 770 / 17524                          # lease / price, Brazil [S via N]
rent = lambda brl: brl * YIELD / BRL
HERD, HEAD_HA = {"Jurua": 136936, "Tarauaca/Envira": 457143, "Acre": 4568389}, 1.92      # 2022 herd; head per ha [S]
PAST = {k: v / HEAD_HA for k, v in HERD.items()}
DEG = 380000 / PAST["Acre"]                  # degraded share of state pasture [D on S]
j, t = HERD["Jurua"], HERD["Tarauaca/Envira"]
wr = (j * rent(2996.05) + t * rent(4533.69)) / (j + t)
US05 = 321.9 / 195.3                         # US CPI 2005-2025 [U, recalled]
ETB = 8.68                                   # birr per US$ [S]
TIG_CROP, TIG_GUARD = 689 / ETB * US05, 48 / ETB * US05
AUD = .65                                    # US$ per A$, 2024-25 [U, recalled]
# rent ranges in the west are wider than INCRA's +-15 %: few samples, and the cheapest zone was picked because it looked cheap [A]
CHEAP = dict(bau=(.05, .50, .20), ovh=(.10, .50, .25))                 # cheaper, remoter land: more of it would regrow anyway [A, see floor]
def co2(lo, hi, mode): return tuple(x / CO2_C / (1 + ROOT) for x in (lo, hi, mode))       # t CO2/ha/y given as a total
LITTLE = dict(soil=(-.001, .001, 0))
Q = dict(prem=(0, .3, .1), est=(5, 60, 15), up=(1, 8, 3), mrv=(.3, 3, 1), ovh=(.10, .45, .20), leak=(.05, .55, .25), bau=(.10, .80, .35), alb=(0, .4, .15), **LITTLE)
RT = (2.17 * CO2_C * 2.2 * 1.25 * ((1 - .95 ** 30) / .05) - 140) / ((1 - .95 ** 30) / .05) * 1.22    # RF: rent implied by Busch's cheapest tier
SITES = [   # name, case, enrolled ha, (price/rent, area, regrowth), status, options
 ("Acre, all degraded pasture", dict(A0, **DESIGN), 100_000, ("S price, D rent", "S (380,000 ha degraded)", "S region, D from figure"), "documented land, no contracted site", {}),
 ("Acre west: Jurua and Tarauaca/Envira", {**A0, **DESIGN, **CHEAP, "rent": (20, 60, wr)}, (PAST["Jurua"] + PAST["Tarauaca/Envira"]) * DEG * .5, ("S price, D rent", "D from S herd (49,000 ha degraded)", "S region, D from figure"), "priced land, area derived from cattle counts, no site", {}),
 ("Acre far west: Jurua only", {**A0, **DESIGN, **CHEAP, "rent": (15, 45, rent(2996.05))}, PAST["Jurua"] * DEG * .5, ("S price (5 samples), D rent", "D from S herd (11,000 ha degraded)", "S region, D from figure"), "priced land, area derived from cattle counts, no site", {}),
 ("Western Amazonas, low-capacity pasture", {**A0, **DESIGN, **CHEAP, "ag": (1.6, 3.2, 2.4), "bau": (.10, .70, .30), "rent": (rent(928.19), 20, rent(1218.11))}, None, ("S price (9 samples), D rent", "NOT FOUND", "S region, D from figure"), "price documented, area not", {}),
 ("Tigray, Ethiopia: new guarded exclosures on grazing land", dict(A0, soil=(0, 1.2, .4), ag=(.25, 1.2, .55), rent=(0, TIG_CROP / 3, TIG_CROP / 4.5), prem=(0, .3, .1), est=(10, 120, 40), up=(7, 25, TIG_GUARD), mrv=(1, 8, 3), leak=(.05, .45, .20), bau=(.15, .85, .40), alb=(0, .3, .1)), None, ("S (thesis: zero to a third of crop value)", "NOT FOUND for new land (existing exclosures 11,924 ha in one district)", "S, two studies far apart"), "rent documented, new area not", dict(fail=(.15, .10))),
 ("Queensland, Australia: mulga (Murweh)", dict({**A0, **Q}, rent=(638 * AUD * .02, 638 * AUD * .06, 638 * AUD * .04), ag=co2(.5, 2, 1.2)), 100_000, ("S price, A yield 4 %", "NOT FOUND", "S (peak 1-2 t CO2)"), "price and regrowth documented, area not", {}),
 ("Queensland, Australia: brigalow (Balonne)", dict({**A0, **Q}, rent=(1834 * AUD * .02, 1834 * AUD * .06, 1834 * AUD * .04), ag=co2(2, 5.5, 3.9)), 100_000, ("S price, A yield 4 %", "NOT FOUND", "S (3.3-5.5 t CO2)"), "price and regrowth documented, area not", {}),
 ("PAPER: cheapest modeled land", dict({**A0, **DESIGN, "est": (50, 600, 200), "ag": (1.4, 3.2, 2.4)}, up=(3, 30, 10), ovh=(.05, .35, .15), rent=(RT, RT * 2.2, RT * 1.3)), None, ("modeled", "modeled", "modeled"), "PAPER CASE", {})]
RES, SR = {}, []
for name, case, ha, doc, status, opt in SITES:
    s = simulate(drawer(case, **opt)); RES[name] = (s, case, ha, status, opt, doc)
    SR.append([name, status, *doc, sig(sum(case["rent"]) / 3), sig(CO2_C * (sum(case["ag"]) / 3 * 1.25 + sum(case["soil"]) / 3)), sig(sum(case["bau"]) / 3, 2),
               sig(s["e"]), sig(s["med"]), sig(s["p10"]), sig(s["p90"]), sig(s["none"], 2), sig(s["le20"], 2), sig(s["le30"], 2), sig(s["le50"], 2), sig(s["cash"]), sig(s["tha"]),
               sig(ha, 2) if ha else "", sig(ha * s["tha"] / 1e6, 2) if ha else ""])
write("sites.csv", ["site", "status", "price_or_rent", "area", "regrowth", "mean_rent_usd_ha_y", "mean_regrowth_tco2_ha_y", "mean_share_regrowing_anyway", "expected_usd_per_t", "median", "p10", "p90",
                    "share_no_removal", "share_le_20", "share_le_30", "share_le_50", "expected_undiscounted", "net_t_per_ha_y", "enrolled_ha_assumed", "mt_per_y"], SR)
DOCD = [k for k, v in RES.items() if v[3].startswith("documented")]                 # price and area both read in a source (check, 1 Jan 2027)
PRICED = DOCD + [k for k, v in RES.items() if v[3].startswith("priced land, area")]   # area only derived
BEST = min(PRICED, key=lambda k: RES[k][0]["e"])

# ---------------------------------------------------------------- what would bring the best site to $20
nb, cb = RES[BEST][0]["e"], RES[BEST][1]
NEED = [["cheapest priced land with an area (derived, not documented)", BEST, sig(nb)]]
for lab, k in (("rent free", dict(fix=dict(rent=0))), ("no loss of area (collapse kept)", dict(fix=dict(h=0))), ("no refusal or collapse", dict(fail=(0, 0))), ("no leakage", dict(fix=dict(leak=0))),
               ("nothing would regrow anyway", dict(fix=dict(bau=0))), ("same share would regrow anyway as the rest of Acre (mean 0.17)", None),
               ("owner premium left out (a transfer, not a resource cost)", dict(fix=dict(prem=0))), ("establishment at Busch's $171/ha", dict(fix=dict(est=171))),
               ("establishment at $171/ha and loss median 0.75 % a year", dict(fix=dict(est=171), hmed=.0075)),
               ("no establishment cost", dict(fix=dict(est=0))), ("no upkeep", dict(fix=dict(up=0))), ("no overhead", dict(fix=dict(ovh=0))), ("no monitoring", dict(fix=dict(mrv=0))),
               ("rent free and no loss, refusal or collapse", dict(fix=dict(rent=0, h=0), fail=(0, 0))), ("no leakage and no loss, refusal or collapse", dict(fix=dict(leak=0, h=0), fail=(0, 0))),
               ("no loss, refusal or collapse", dict(fix=dict(h=0), fail=(0, 0))), ("loss 3 % a year", dict(fix=dict(h=.03))), ("loss 3.7 % a year (Uganda effect on 8 %)", dict(fix=dict(h=.08 * 4.2 / 9.1)))):
    v = E(dict(cb, bau=A0["bau"])) if k is None else E(cb, **k); NEED.append(["one change", lab, sig(v)])
lo, hi = 1.0, 6.0                            # regrowth multiple that gives 20
for _ in range(9):
    m = (lo + hi) / 2; v = simulate(drawer(dict(cb, ag=tuple(m * x for x in cb["ag"]), soil=tuple(m * x for x in cb["soil"]))), 15_000)["e"]
    lo, hi = (m, hi) if v > 20 else (lo, m)
NEED.append(["regrowth multiple that alone gives $20", "times the designed regrowth", sig(hi, 2)])
# check, 1 Jan 2027: the design with the levers of assumed size taken out
for k in PRICED + [k for k, v in RES.items() if v[3].startswith("price documented")] + ["PAPER: cheapest modeled land"]:
    if k not in RES or not ("Acre" in k or "Amaz" in k or "PAPER" in k): continue
    case = RES[k][1]; two = dict(case, prem=A0["prem"], mrv=A0["mrv"])
    four = dict(two, est=A0["est"], ag=case["ag"] if "Amaz" in k else A0["ag"])
    NEED.append(["without the scored tender and lean monitoring", k, sig(simulate(drawer(two))["e"])])
    NEED.append(["without any of the four design levers", k, sig(simulate(drawer(four))["e"])])
write("needs.csv", ["kind", "change", "expected_usd_per_t_or_value"], NEED)

# ================================================================ E. real programmes rebuilt
def rebuild(cash, land, labor, ha_t, later, n=N, admin=None):
    """(cash + (land + labor) x hectare-years per tonne) / ((1-leak)(1-would regrow anyway)(share kept to year 30))."""
    rng = random.Random(SEED); C = T = 0.0; cs = []
    for _ in range(n):
        leak, bau = rng.triangular(.05, .55, .25), rng.triangular(.05, .35, .12)
        h = min(.3, .015 * exp(.84 * rng.gauss(0, 1)))
        c = rng.triangular(*cash) + ((rng.triangular(*land) if land else 0) + (rng.triangular(*labor) if labor else 0)) * ha_t + (rng.triangular(*admin) if admin else 0)
        k = (1 - leak) * (1 - bau) * exp(-h * later); C += c; T += k; cs.append(c / k)
    cs.sort(); return C / T, cs[n // 10], cs[9 * n // 10], sum(x <= 20 for x in cs) / n
HH = 2728 * 11 / 181650                      # Humbo hectare-years per verified tonne, Dec 2006 - Dec 2017
LANDE, LABE, DEVL = (0, TIG_CROP / 3, TIG_CROP / 4.5), (5, 30, 12), (.4, 3.7, 1.0)
CO = (371060 + 100000) / 23084 * 321.9 / 215.3; COF = (371060 + 100000 + 70 * 892 * .43) / 23084 * 321.9 / 215.3
CO_HA = 892 * 6 / 23084
K_AREA = 503394 * 1746 / (1746 + 15442)      # Khasi: 2024 spending shared out by area
KH = lambda t: K_AREA / t
PR = []
def prog(name, tonnes, what, r, mt, note): PR.append([name, tonnes, what, *(sig(x) for x in r[:3]), sig(r[3], 2), mt, note])
Hc = (10.7, 11.8, 11.2)
prog("Humbo, Ethiopia: land and labor free, no later loss", "181,650 (Dec 2006 - Dec 2017)", "issued temporary credits; cumulative measured stock [registry seen in search extract, U]", rebuild(Hc, None, None, HH, 0), "0.017", "favorable reading; still pays leakage and land that would regrow anyway")
prog("Humbo: land at rent, labor at local wages, World Bank preparation cost, no later loss", "same", "same", rebuild(Hc, LANDE, LABE, HH, 0, admin=DEVL), "0.017", "land $0-44, labor $5-30/ha/y [A on S]")
HUM = rebuild(Hc, LANDE, LABE, HH, 19, admin=DEVL)
prog("Humbo: same, and only carbon still standing 30 years after the start", "same", "same", HUM, "0.017", "19 more years of loss at 1.5 % a year; no cost or growth after 2017 counted")
A30 = (1 - 1.075 ** -30) / .075
def humbo30(rng):                            # whole 30 years at the 2006-2017 pace, same convention as the sites
    leak, bau, h = rng.triangular(.05, .55, .25), rng.triangular(.05, .35, .12), min(.3, .015 * exp(.84 * rng.gauss(0, 1)))
    c = 8.37 * 181650 / 11 / 2728 + rng.triangular(*LANDE) + rng.triangular(*LABE) + rng.triangular(*DEVL) * 181650 / 11 / 2728
    return c, 181650 / 11 / 2728 * (1 - leak) * (1 - bau) * exp(-30 * h)
_r = random.Random(SEED); xs = [humbo30(_r) for _ in range(N)]; q = sorted(c / t for c, t in xs)
H30 = (sum(c for c, _ in xs) / sum(t for _, t in xs), q[N // 10], q[9 * N // 10], sum(x <= 20 for x in q) / N)
prog("Humbo: forecast for all 30 years at the same pace, costs and tonnes both discounted", "495,000 forecast", "forecast from measured pace", H30, "0.017", "cash $8.37/t from the bio note [N]; whole area, no failure")
prog("COOPEAGRI, Costa Rica: payments, staff and the farmers' own loss", "23,084 (2006-2012)", "verified stock change; 43 % of land natural regeneration", rebuild((COF * .999, COF * 1.001, COF), None, None, CO_HA, 0), "0.0036", "farmers' loss $70/ha on regenerated land only; payments stand for land; no later loss")
prog("COOPEAGRI: same, and only carbon still standing 30 years after the start", "same", "same", rebuild((COF * .999, COF * 1.001, COF), None, None, CO_HA, 24), "0.0036", "most contracts ended after five years; no growth after 2012 counted")
KC = (KH(5047), KH(4038), KH(4500))
prog("Khasi Hills, India: regeneration part, 2024 budget shared by area, land free", "5,047 (2024), 4,038 after buffer", "credited from plot measurements; community open forest that already had trees", rebuild(KC, None, None, 1746 / 5047, 0), "0.005", "budget split is mine; about 93 % of the project's credits are avoided emissions, not removal, and are left out")
prog("Khasi Hills: same, land and unpaid labor $5-40/ha/y", "same", "same", rebuild(KC, (5, 40, 15), None, 1746 / 5047, 0), "0.005", "land value assumed; no rent was found; no later loss")
KHA = rebuild(KC, (5, 40, 15), None, 1746 / 5047, 20)
prog("Khasi Hills: same, and 20 more years of loss", "same", "same", KHA, "0.005", "no growth after 2024 counted")
PR.append(["Albania assisted regeneration (about 6,000 ha)", "187,883 to Feb 2019", "issued temporary credits [U, search extract]", "", "", "", "", "0.013", "no readable budget found: cost cannot be rebuilt"])
write("programmes.csv", ["programme_and_reading", "tonnes_co2", "what_the_tonnes_are", "expected_usd_per_net_t", "p10", "p90", "share_le_20", "mt_per_y", "note"], PR)

# ================================================================ F. 1,000 years, with the renewal note's own arithmetic
CURVE = [(0, 0), (5, 3.3), (10, 5.9), (15, 8.8), (20, 12.0), (25, 14.8), (30, 17.0), (35, 18.7), (40, 20.0), (50, 21.8), (60, 23.0), (80, 24.4), (100, 25.1)]
DEF, LANDSH, PVF = 1.22, 4770 / 4910, (1 - .95 ** 30) / .05; PHYS = 30 / PVF
def supply(p):
    for (a, x), (b, y) in zip(CURVE, CURVE[1:]):
        if p <= b: return x + (y - x) * (p - a) / (b - a)
def avg_base(p):
    s = 0
    for (a, x), (b, y) in zip(CURVE, CURVE[1:]):
        hi = min(p, b)
        if hi <= a: break
        s += (y - x) * (hi - a) / (b - a) * (a + hi) / 2
    return s / supply(p)
occ = lambda h: (1 - exp(-30 * h)) / (30 * h)
F_AAA, F_BBB = -log(.8) / 100, -log(.4) / 100
def rdraw(rng):
    tr, ln = rng.triangular, lambda med, ratio: exp(rng.gauss(log(med), log(ratio) / 3.29))
    return dict(L=tr(1.0, 1.6, 1.15), O=tr(.10, .30, .15), mrv=ln(1.5, 20), leak=tr(.05, .40, .20), non=tr(0, .30, .10), h=min(.08, ln(.012, 8.75)), g=ln(.9, 2.8),
                alb=tr(0, .5, .2), guard=tr(.02, .10, .04), f=exp(rng.uniform(log(F_AAA), log(F_BBB))), P=tr(45, 75, 60), redo=tr(1, 6, 3))
rng = random.Random(SEED); DD = [rdraw(rng) for _ in range(N)]
for d in DD:
    d["net"] = d["g"] * (1 - d["leak"]) * (1 - d["non"]) * exp(-30 * d["h"])
    d["k"] = DEF * d["L"] * (1 + d["O"]) * occ(d["h"]); d["m"] = d["mrv"] * d["g"]
K, M, G = (sum(d[x] for d in DD) / N for x in ("k", "m", "net"))
ann = lambda r, T=1000: T if r < 1e-12 else (1 - exp(-r * T)) / r
VAR = ["A rent land; losses replaced on new land", "B buy land; losses replaced on new land", "C buy land; lost forest regrows in place",
       "E buy land; losses replaced by stored fermentation CO2", "F buy land; everything moved to stored fermentation CO2 in year 50"]
def fund(v, d, r, b, add0):
    c0 = (b * d["k"] + d["m"]) / d["net"] + add0
    rn = b * LANDSH * DEF * d["L"] * (1 + d["O"]) / PVF / PHYS / d["g"] / ((1 - d["leak"]) * (1 - d["non"]))
    h, P_, B = d["h"], d["P"], 1 + d["h"] * 20
    if v[0] == "A": return B * (c0 + (rn + d["guard"]) * ann(r) + h * c0 * ann(r))
    buy = c0 + rn / .04
    if v[0] == "B": return B * (buy + d["guard"] * ann(r) + h * buy * ann(r))
    if v[0] == "C": return B * (buy + (d["guard"] + h * d["redo"]) * ann(r))
    if v[0] == "E": return buy + (d["guard"] + h * P_) * ann(r + h)
    return buy + (d["guard"] + h * P_) * ann(r + h, 50) + P_ * exp(-(r + h) * 50)
BUSCH = avg_base((20 * G - M) / K); first = lambda b: (b * K + M) / G
r2 = random.Random(777); K2 = M2 = G2 = 0.0    # RF's second set of loads, unchanged
for d in DD:
    h = min(.08, exp(r2.gauss(log(.020), log(8) / 3.29))); g = exp(r2.gauss(log(.8), log(2.9) / 3.29)); w = r2.triangular(1.0, 2.2, 1.3); fail = r2.random() < .15
    K2 += DEF * d["L"] * (1 + d["O"]) * occ(h) * w / N; M2 += (d["mrv"] + 20 * d["guard"]) * g / N
    G2 += 0 if fail else g * (1 - d["leak"]) * (1 - d["non"]) * exp(-30 * h) / N
SUP = []
for x in (20, 30, 50):
    mt = supply(max(0, (x * G2 - M2) / K2)) * 1000 / 30 * G2
    docd = [f"{k} ({sig(RES[k][2] * RES[k][0]['tha'] / 1e6, 2)} Mt/y)" for k in DOCD if RES[k][0]["e"] <= x]
    SUP.append([x, "; ".join(docd) or "none", f"{sig(1.48 * mt, 2)}-{sig(2.1 * mt, 2)}"])
write("supply.csv", ["expected_cost_at_or_below", "documented_land_with_assumed_enrolment_rows_overlap", "paper_potential_mt_y_physical_on_an_earlier_notes_inputs_not_this_designs"], SUP)
SUB = DD[:40_000]; WS = sum(d["net"] for d in SUB); RN, BEST1000 = [], INF
for lab, c in ((f"designed, {BEST}", nb), ("designed, Acre all", RES["Acre, all degraded pasture"][0]["e"]), ("PAPER designed", RES["PAPER: cheapest modeled land"][0]["e"]), ("check: RF Acre", S0["e"])):
    for v in VAR:
        for r in (0, .02, .03):
            hi = sum(d["net"] * fund(v, d, r, (c * G - M) / K, 0) for d in SUB) / WS
            lo = sum(d["net"] * fund(v, d, r, BUSCH, c - first(BUSCH)) for d in SUB) / WS
            RN.append([lab, sig(c), v, r, sig(min(lo, hi)), sig(max(lo, hi)), "yes" if min(lo, hi) <= 20 else "no"])
            if lab.startswith("designed, " + BEST): BEST1000 = min(BEST1000, min(lo, hi))
write("renewal.csv", ["first_cost_case", "first_cost_usd_per_t", "variant", "real_interest", "fund_usd_per_t_land_cost_as_in_note", "fund_usd_per_t_land_cost_scaled", "at_or_below_20"], RN)

# ================================================================ ledger
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
        "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
INC = "land rent and owner premium; establishment; 30 years of upkeep; monitoring and levy; overhead; leakage; additionality; yearly loss; refusal and collapse; albedo; own emissions"
ASM = "assumed: loss on paid land, leakage, share regrowing anyway, premium, upkeep; nothing paid after year 30"
LG = []
def row(route, v, ev, net, low, scale, inc, miss, bind, src): LG.append([route, v, ev, 2025, "", "", net, low, "C", scale, inc, miss, bind, src, "D on S and A"])
RTN = "forest regrowth (class C, decades only)"
for name, (s, case, ha, status, opt, doc) in RES.items():
    row(RTN, f"expected (E20), designed programme, {name}", "AI calculation on published inputs", sig(s["e"]), sig(s["p10"]), sig(ha * s["tha"] / 1e6, 2) if ha and status.startswith(("documented", "priced land, area")) else "",
        INC, ("PAPER CASE: modeled land, no documented site; " if "PAPER" in name else f"{status}: price {doc[0]}, area {doc[1]}, regrowth {doc[2]}; enrolled share assumed; ") + ASM, "leakage; loss; land rent", "rf_note;incra_ac25;emb27922;heinrich;aspelund;jack;biocf" if "Acre" in name or "Amaz" in name else "rf_note;babulo;hishe;mekuria2010" if "Tigray" in name else "farmland25;qld_mulga;qld_brigalow;rf_note" if "Queens" in name else "rf_note")
for r in PR:
    if r[3]: row(RTN + ", real programme", "expected (E20), rebuilt all-in: " + r[0], "AI rebuild of reported spending and tonnes", r[3], r[4], r[7], "reported spending; leakage; land that would regrow anyway; other items as named", ("NOT ALL-IN: assumes land and unpaid labor cost nothing and no later loss; " if float(r[3]) <= 20 else "") + "documented site; " + r[8] + "; leakage and additionality shares assumed", "land and labor; leakage", "bio_note;humbo_case;babulo" if "Humbo" in r[0] else "rf_note" if "COOP" in r[0] else "khasi24")
for r in RN:
    if not r[0].startswith("check") and r[3] == .03: row(RTN + ", renewed for 1,000 years by a fund", f"{r[2]}; 3% real; first cost {r[0]}", "AI calculation, renewal note's arithmetic", f"{r[4]}-{r[5]}", "", "", "first cost; land; guarding; replacement; spare stock", ("PAPER CASE land; " if "PAPER" in r[0] else "") + "not class A: assumes a fund and a steward that never fail for 1,000 years; " + ASM, "real interest; steward", "renewal_note;rf_note")
write("ledger.csv", HEAD, LG)

if __name__ == "__main__":
    for t_, rs in (("WATERFALL", W), ("FLOOR", F), ("LEVERS", L), ("SITES", SR), ("NEEDS", NEED), ("PROGRAMMES", PR), ("SUPPLY", SUP), ("RENEWAL", RN[:15])):
        print("\n== " + t_)
        for r in rs: print(" | ".join(map(str, r)))
    print("\nBEST", BEST, sig(nb), "1000y", sig(BEST1000), "wr", sig(wr), "PAST", {k: sig(v) for k, v in PAST.items()}, "DEG", sig(DEG), "REFORM", [sig(x) for x in REFORM], "ADV", sig(ADVICE), "Tig", sig(TIG_CROP), sig(TIG_GUARD), "mix", sig(mix), sig(unburnt), "Khasi", sig(K_AREA), sig(KH(5047)), sig(KH(4038)), "CO", sig(CO), sig(COF))
