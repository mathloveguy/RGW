#!/usr/bin/env python3
"""Cheap land-management "switches" in the tropics and drylands, priced under E20 (CLASS C, decades only).

DESIGNS, stated before the first computation:
 liana     cut all climbers on logged lowland forest (Sabah type), once and again about 3 years later; no planting.
 release   cut climbers only from about 5 chosen crop trees a hectare, twice.
 tidal     breach the walls of abandoned shrimp ponds so the tide and mangroves return; owner paid for the pond.
 grazing   cut livestock and feral animals on Australian arid rangeland so native woody plants regrow.
CHECKER'S ADDITIONS (second AI session, 1 January 2027), fixed after the first results above were known but before their own run:
 sabah_once  the liana design with the second cutting dropped: gain 15 % lower, shorter life.
 liana_once  cut all climbers ONCE in liana-rich logged forest with cheap local labour (Bolivian time study). No site with both cost and gain.
 release10   cut climbers ONCE from 10 crop trees a hectare (top of the 5-10 range its authors advise), so monitoring is spread wider.
 Rotting of cut climbers is now charged to both crop-tree designs (it was left out; release10 came to 35.4 without it).
 Input changes to liana: cost per cutting 105/170/330 -> 70/120/250; gain median 0.7 (ratio 5, cap 1.5) -> 1.0 (ratio 4, cap 1.8).
Accounting as in ../classc_e20 (restated: that script writes files when imported): costs and tonnes discounted
at 7.5 %, 30 years, only carbon still standing at year 30 counts, levy 0.23 USD per discounted tonne. 2025 USD.
Standard library only, deterministic. Writes results.csv, inputs.csv, sensitivity.csv, ledger.csv.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
exp, log, INF = math.exp, math.log, math.inf
N, SEED, R, LEVY, LIFE, CO2 = 200_000, 20261231, 0.075, 0.23, 0.02, 44 / 12
V = 1 / (1 + R)
_s = [.5, .7, .9] + [1.15] * 17 + [.85] * 10
TREE = [s * 30 / sum(_s) for s in _s]

def sig(x, n=3):
    if x == INF: return "no removal"
    if isinstance(x, str): return x
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ("t", low, mode, high) triangular; ("l", median, 95th/5th ratio, cap) lognormal. good: +1 if high is favourable.
T = lambda a, b, c, g=-1, tag="A": ("t", a, b, c, g, tag)
L = lambda med, ratio, cap, g=1, tag="A": ("l", med, ratio, cap, g, tag)
COMMON = dict(ovh=T(.10, .20, .45), leak=T(0, .05, .2), h=L(.015, 9, .2, -1))
def route(**k): d = dict(COMMON); d.update(k); return d
ROUTES = {
 "liana": dict(name="blanket liana cutting in logged forest, Sabah (class C, decades only)", zero=.15, refuse=.10, collapse=.10, sunk=15,
    p=route(cost=T(70, 120, 250, tag="D on S: 140-330 for the treatment, which was two cuttings; top A, for the per-cutting reading and U RM350 in 2008"), mrv=T(1, 3, 8),
            rate=L(1.0, 4, 1.8, tag="A on S 1.31 at the site, S 2.43 for 3 y in Panama"),
            dur=T(7, 12, 20, 1, "A on S"), dead=T(.5, 2, 5), keep=T(.5, .85, 1.0, 1), s=T(0, .05, .3))),
 "release": dict(name="liana cutting on crop trees only, logged forest (class C, decades only)", zero=.15, refuse=.10, collapse=.10, sunk=1,
    p=route(cost=T(1.5, 5, 20, tag="U: 1.5 model"), mrv=T(.3, 1, 4), gain=L(2.5, 5, 6, tag="A on U 3.2 model"), rot=T(.1, .65, 1.5, tag="A: t CO2/ha in the cut climbers, about 0.13 a tree"), s=T(0, .05, .3))),
 "sabah_once": dict(name="one liana cutting in logged forest, Sabah (class C, decades only)", zero=.15, refuse=.10, collapse=.10, sunk=15, cuts=1,
    p=route(cost=T(70, 120, 250, tag="as liana"), mrv=T(1, 3, 8), rate=L(.85, 4, 1.6, tag="A: liana less 15 %; S meta-analysis, biomass effect 18 % larger per repeat"),
            dur=T(5, 10, 18, 1, "A"), dead=T(.5, 2, 5), keep=T(.5, .85, 1.0, 1), s=T(0, .05, .3))),
 "liana_once": dict(name="one liana cutting, liana-rich logged forest, low-wage labour (class C, decades only)", zero=.20, refuse=.10, collapse=.10, sunk=15, cuts=1,
    p=route(cost=T(30, 80, 165, tag="D on S: 23.6 person-hours/ha, 15 USD/ha about 2000; wages and supervision today A"), mrv=T(1, 3, 8),
            rate=L(.8, 5, 1.8, tag="A: no gain measured at the cost site"), dur=T(5, 10, 18, 1, "A: 22 % of stumps resprout (S)"),
            dead=T(1, 3, 7), keep=T(.5, .85, 1.0, 1), s=T(0, .05, .3), h=L(.02, 9, .2, -1))),
 "release10": dict(name="one liana cutting on 10 crop trees a hectare, logged forest (class C, decades only)", zero=.15, refuse=.10, collapse=.10, sunk=1, cuts=1,
    p=route(cost=T(2.5, 7, 20, tag="A on U 0.11-0.30 a tree direct"), mrv=T(.3, 1, 4), gain=L(5, 5, 12, tag="A on U 3.2 model for 5 trees"), rot=T(.2, 1.3, 3, tag="A: t CO2/ha in the cut climbers, about 0.13 a tree"), s=T(0, .05, .3))),
 "tidal": dict(name="tidal reopening of abandoned shrimp ponds (class C, decades only)", zero=0.0, refuse=.20, collapse=.10, sunk=100,
    p=route(cost=T(800, 1500, 3900, tag="U: 1000; 1640-3900"), rent=T(0, 50, 300), upkeep=T(5, 15, 40), mrv=T(3, 8, 20),
            rate=L(2.0, 4, 4.0, tag="D on U 30.6 t C at 15 y"), success=T(.3, .6, .85, 1), s=T(.1, .35, .7), ch4=T(0, .4, 1.5), leak=T(0, .1, .4))),
 "grazing": dict(name="less grazing and fewer feral animals, Australian arid rangeland (class C, decades only)", zero=.75, refuse=.05, collapse=.15, sunk=1,
    p=route(cost=T(5, 20, 60), rent=T(2, 6, 15), mrv=T(.3, 1, 3), rate=L(.25, 6, .6, tag="A on S 1-2 t CO2 guide (U)"),
            s=T(.1, .4, .8), leak=T(.1, .3, .6))),
}

def hectare(k, p):
    """(present cost, discounted net t CO2 standing at year 30, same undiscounted) per hectare."""
    o = 1 + p["ovh"]
    if p["refused"]: return ROUTES[k]["sunk"] * o, 0.0, 0.0
    add, h, col = 1 - p["s"], p["h"], p["col"]
    alive, ann = 1.0, 0.0
    for y in range(1, 31):
        ann += alive * V ** y
        alive *= 1 - (min(.5, h + .10) if col and y >= col else h)
    once = p["cost"] * o * V
    lk = {"liana_once": "liana", "sabah_once": "liana", "release10": "release"}.get(k, k)
    if lk in ("liana", "release") and ROUTES[k].get("cuts", 2) == 2: once += p["cost"] * o * V ** 4
    cost = once + (p["mrv"] + (p.get("rent", 0) + p.get("upkeep", 0)) * o) * ann
    q = [0.0] * 30                                   # t CO2 gained per ha in each year, before failure
    if lk == "liana":
        d = p["dur"]
        for y in range(2, 31):
            q[y - 1] = CO2 * 1.2 * p["rate"] * max(0.0, min(1.0, d + 2 - y))     # 1.2: roots
        if p["zero"]: q = [0.0] * 30
        q = [x * p["keep"] for x in q]
        q[1] -= CO2 * p["dead"]                      # cut lianas rot
    elif lk == "release":
        g = 0.0 if p["zero"] else p["gain"]
        q = [g * s / 30 for s in TREE]
        q[1] -= p["rot"]                             # cut climbers rot (added by the checker)
    elif lk == "tidal":
        ok = p["success"]
        q = [(CO2 * p["rate"] - p["ch4"]) * ok * s for s in TREE]
    else:
        r = 0.0 if p["zero"] else p["rate"]
        q = [CO2 * r * s for s in TREE]
    nf = add * (1 - p["leak"]) * (1 - LIFE) * alive
    pvt = sum(x * V ** y for y, x in enumerate(q, 1)) * nf
    cost += LEVY * max(pvt, 0.0)
    return cost, pvt, sum(q) * nf

def draw(spec, rng):
    if spec[0] == "t": return rng.triangular(spec[1], spec[3], spec[2])
    return min(spec[3], spec[1] * exp(rng.gauss(0, 1) * log(spec[2]) / 3.29))
def fixed(k, kind):
    out = dict(refused=False, col=0, zero=False)
    for n, s in ROUTES[k]["p"].items():
        if kind == "central": out[n] = s[2] if s[0] == "t" else s[1]
        else:
            fav = (s[4] > 0) == (kind == "floor")
            out[n] = (s[3] if fav else s[1]) if s[0] == "t" else min(s[3], s[1] * s[2] ** (.5 if fav else -.5))
    return out
def price(k, p):
    c, t, _ = hectare(k, p); return c / t if t > 1e-9 else INF

def simulate(k, hold=None, n=N, zero=None, refuse=None, collapse=None):
    r = ROUTES[k]; rng = random.Random(SEED); C = Tn = U = 0.0; cs = []
    z = r["zero"] if zero is None else zero
    rf = r["refuse"] if refuse is None else refuse
    cl = r["collapse"] if collapse is None else collapse
    for _ in range(n):
        p = {m: draw(s, rng) for m, s in r["p"].items()}
        p["zero"] = rng.random() < z; p["refused"] = rng.random() < rf
        y = rng.randint(3, 30); p["col"] = y if rng.random() < cl else 0
        if hold: p.update(hold)
        c, t, u = hectare(k, p); C += c; Tn += t; U += u
        cs.append(c / t if t > 1e-9 else INF)
    cs.sort(); le = lambda x: sum(v <= x for v in cs) / n
    return dict(e=C / Tn if Tn > 0 else INF, p10=cs[n // 10], med=cs[n // 2], p90=cs[9 * n // 10],
                none=sum(v == INF for v in cs) / n, le20=le(20), t=U / n, pvt=Tn / n, pvc=C / n)

RES = {k: simulate(k) for k in ROUTES}
write("results.csv", ["route", "floor", "central_if_it_works_and_is_allowed", "all_inputs_unfavourable", "expected_E20", "p10", "median", "p90",
                      "share_no_removal", "share_le_20", "net_t_co2_per_ha_over_30y", "present_cost_usd_per_ha", "cost_usd_per_ha_y_levelled", "net_t_co2_per_ha_y"],
      [[ROUTES[k]["name"], sig(price(k, fixed(k, "floor"))), sig(price(k, fixed(k, "central"))), sig(price(k, fixed(k, "worst"))), sig(x["e"]),
        sig(x["p10"]), sig(x["med"]), sig(x["p90"]), sig(x["none"], 2), sig(x["le20"], 2), sig(x["t"], 3), sig(x["pvc"]), sig(x["pvc"] / sum(V ** y for y in range(1, 31))), sig(x["t"] / 30, 2)] for k, x in RES.items()])

rows = []
for k, r in ROUTES.items():
    for n, s in r["p"].items():
        rows.append([k, n, "triangular low/mode/high" if s[0] == "t" else "lognormal median / 95th:5th / cap", s[1], s[2], s[3], s[5]])
    rows += [[k, "chance of no gain", "weight", r["zero"], "", "", "A"], [k, "chance refused before work", "weight", r["refuse"], "", "", "A"],
             [k, "chance of collapse (10 %/y extra loss from a random year)", "weight", r["collapse"], "", "", "A"]]
write("inputs.csv", ["route", "input", "form", "a", "b", "c", "tag"], rows)

SENS = []
def case(k, label, **kw):
    x = simulate(k, n=40_000, **kw); SENS.append([k, label, sig(x["e"]), sig(x["le20"], 2)])
for k in ROUTES: case(k, "as modeled (40,000 draws)")
case("liana", "gain 1.31 t C/ha/y as measured at Sabah, known, never zero", hold=dict(rate=1.31), zero=0.0)
case("liana", "gain 1.31, only 9 years (the span measured)", hold=dict(rate=1.31, dur=9), zero=0.0)
case("liana", "gain held at the first session's median, 0.7", hold=dict(rate=.7))
case("liana", "gain 0.35", hold=dict(rate=.35))
case("liana", "gain 0.35 for 9 years", hold=dict(rate=.35, dur=9))
case("liana", "chance of no gain 0.4", zero=.4)
case("liana", "one cutting at about 120 a hectare keeps the whole gain (favourable, untested)", hold=dict(cost=60))
case("liana", "cost per cutting 330 (top of the read range)", hold=dict(cost=330))
case("liana", "half would have been cut anyway", hold=dict(s=.5))
case("liana", "yearly loss 5 %", hold=dict(h=.05))
case("liana", "no cut-liana decay", hold=dict(dead=0))
case("liana", "gain 1.31, never zero, no refusal or collapse", hold=dict(rate=1.31), zero=0.0, refuse=0.0, collapse=0.0)
case("liana", "gain 1.31, never zero, contract range is for both cuttings (117.5 each)", hold=dict(rate=1.31, cost=117.5), zero=0.0)
case("liana", "extra growth lasts 20 years", hold=dict(dur=20))
case("liana", "contract range is per cutting (235 each)", hold=dict(cost=235))
case("sabah_once", "gain 1.31, never zero", hold=dict(rate=1.31), zero=0.0)
case("sabah_once", "same growth gain and life as two cuttings (1.0, 12 years)", hold=dict(rate=1.0, dur=12))
case("sabah_once", "extra growth lasts 6 years", hold=dict(dur=6))
case("liana_once", "gain 1.31, never zero", hold=dict(rate=1.31), zero=0.0)
case("liana_once", "cost 30 a hectare (2000 wages in 2025 dollars)", hold=dict(cost=30))
case("liana_once", "gain 0.43 (median effect outside the Neotropics, 29 % of 1.49)", hold=dict(rate=.43))
case("release10", "modeled gain in full (6.4 t CO2), never zero", hold=dict(gain=6.4), zero=0.0)
case("release10", "modeled gain and cost in full (6.4 t CO2, 3 USD), never zero", hold=dict(gain=6.4, cost=3), zero=0.0)
case("release10", "no rotting of cut climbers", hold=dict(rot=0))
case("release", "no rotting of cut climbers", hold=dict(rot=0))
case("release10", "monitoring 0.3 a hectare-year", hold=dict(mrv=.3))
case("release", "no monitoring charge (breaks the rule)", hold=dict(mrv=0))
case("release", "monitoring 0.3 a hectare-year", hold=dict(mrv=.3))
case("tidal", "owner paid nothing", hold=dict(rent=0))
case("tidal", "success 0.85", hold=dict(success=.85))
case("tidal", "cost 1,000 a hectare", hold=dict(cost=1000))
case("grazing", "chance of no gain 0.25", zero=.25)
case("grazing", "no lost grazing (breaks the rule)", hold=dict(rent=0))
def need(k, name, target=20):
    lo, hi = .01, 60.0
    base = fixed(k, "central")
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if price(k, dict(base, **{name: m})) <= target else (m, hi)
    return hi
SENS.append(["liana", "gain (t C/ha/y) needed for 20 USD, other inputs central, no failures", sig(need("liana", "rate")), ""])
SENS.append(["tidal", "gain (t C/ha/y) needed for 20 USD, other inputs central, no failures", sig(need("tidal", "rate")), ""])
write("sensitivity.csv", ["route", "case", "expected_usd_per_net_t_or_value", "share_le_20"], SENS)

HEAD = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
INC = "work and overhead; monitoring; registry levy; land owner or grazing loss where it applies; additionality; leakage; yearly loss; collapse; refusal; chance of no gain; rotting lianas or pond gases"
BIND = dict(sabah_once="whether one cutting keeps the gain (untested)", liana_once="gain never measured where the labour time was", release10="monitoring per tonne; gain only modeled; single cutting untested", liana="size and lasting of the extra growth (one site)", release="monitoring per tonne; gain only modeled", tidal="restoration cost; success; owner", grazing="whether any regrowth is caused")
KEYS = dict(sabah_once="jackson2026;finlayson2022", liana_once="bolivia2001;finlayson2022;meunier2021", release10="putz_mongabay;tnc_brief;mills_belize", liana="jackson2026;finlayson2022;putz2023;sabah_silv", release="putz_mongabay;tnc_brief;mills_belize", tidal="cifor_pond;worldbank_id;krabi2019", grazing="macintosh_physorg;qld_mulga")
LG = []
for k, r in ROUTES.items():
    x = RES[k]
    miss = ("PAPER CASE: no paid project; " if k != "grazing" else "real projects, gain disputed; cost per hectare assumed; ") + "gain at scale unmeasured; albedo; nothing after year 30"
    sc = sig(x["t"] * 5500 / 1e6, 2) if k == "liana" else sig(x["t"] / 30 * 3.4e6 / 1e6, 2) if k == "grazing" else ""
    LG.append([r["name"], "expected (E20)", "AI calculation on published inputs", 2025, "", "", sig(x["e"]), sig(x["p10"]), "C", sc, INC, miss, BIND[k], KEYS[k], "D on S, U and A"])
    for kind, lab in (("central", "central"), ("floor", "best-defensible")):
        v = price(k, fixed(k, kind))
        LG.append([r["name"], lab, "AI calculation on published inputs", 2025, "", "", sig(v), "", "C", "", INC,
                   ("PAPER CASE: " if v <= 100 else "") + ("every input favourable at once; " if kind == "floor" else "no failures; ") + miss, BIND[k], KEYS[k], "D on A"])
write("ledger.csv", HEAD, LG)
# from the published 2 USD to this note's central case, one step at a time
p = dict(fixed("liana", "central"), rate=1.31, dur=25, dead=0, keep=1, s=0, leak=0, h=0, ovh=0, mrv=0, cost=117.5)
BR = [["the paper's own sum, undiscounted: 235 USD / (1.31 t C x 44/12 x 25 y), above ground", sig(235 / (1.31 * CO2 * 25))]]
def step(label, **kw):
    p.update(kw); BR.append([label, sig(price("liana", p))])
step("study rules: 7.5 % discounting, 30 years, roots, levy, 2 % life-cycle charge")
step("cost per cutting 120 instead of 117.5", cost=120)
step("overhead and monitoring", ovh=.20, mrv=3)
step("cut lianas rot (2 t C)", dead=2)
step("extra growth lasts 12 years, not 25", dur=12)
step("gain 1.0 instead of 1.31 t C/ha/y", rate=1.0)
step("self-thinning keeps 85 %", keep=.85)
step("additionality, leakage, yearly loss (this is the central case)", s=.05, leak=.05, h=.015)
BR.append(["failures, no-gain chance and the spread of inputs (expected)", sig(RES["liana"]["e"])])
write("bridge.csv", ["step", "usd_per_net_t"], BR)

for f in ("results", "sensitivity", "bridge"):
    with open(os.path.join(HERE, f + ".csv")) as fh: print(fh.read())
