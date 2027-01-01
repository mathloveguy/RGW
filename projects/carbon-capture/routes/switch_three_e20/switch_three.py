#!/usr/bin/env python3
"""Three removal switches from the blind list, priced under E20 (class C, decades; paper cases).
AI calculation on published inputs. Standard library, no network, deterministic.
Run from projects/carbon-capture/routes/switch_three_e20/ (reads ../standing_e20/standing.py).
Writes results.csv, inputs.csv, ledger.csv. sources.csv is kept by hand.
Tags: [S] source opened, [D] derived, [A] assumed or judged, [U] search extract, not opened."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES") or os.path.dirname(HERE)
SRC = os.path.join(ROUTES, "standing_e20", "standing.py")
ST = {"__name__": "sibling", "__file__": SRC}
with open(SRC, encoding="utf-8") as f:   # definitions only: stops before standing.py computes or writes
    exec(compile(f.read().split("# ================================================================ survival table")[0], SRC, "exec"), ST)
N, SEED, R, INF, exp, run, stats, CO2_C = ST["N"], ST["SEED"], ST["R"], math.inf, math.exp, ST["run"], ST["stats"], ST["CO2_C"]
sig = ST["sig"]
AUD = 0.65  # US$ per A$ [A]

INP = []  # switch, input, low, mode, high, tag, basis
def I(sw, name, lo, mode, hi, tag, basis):
    INP.append([sw, name, lo, mode, hi, tag, basis]); return (lo, hi, mode)   # returned in random.triangular order
def good(t, up): return t[1] if up else t[0]

# ------------------------------------------------ (a1) Queensland: keep existing young regrowth on grazing land
A = "regrowth kept, Queensland"
Q = dict(
 grow=I(A, "net growth of kept regrowth, t CO2/ha/y", 1.0, 2.5, 5.5, "S/U", "brigalow guide 3.3-5.5 [S]; 50-year modelled retention about 1.4 [U]"),
 rent=I(A, "grazing income given up, US$/ha/y", 4, 11, 25, "D on U", "checker: cleared brigalow carries an animal on 3.6-5.9 ha at A$151-218 [U], so A$26-61/ha; 24-40% lost [S]; x1.45 to 2025 x0.65. Was 3/8/18 at 8 ha, poorer land than the growth figure comes from"),
 prem=I(A, "premium to sign, share of rent", 0, .2, .6, "A", "forest_design"),
 up=I(A, "firebreaks and upkeep, US$/ha/y", 1, 3, 8, "A", ""),
 mrv=I(A, "monitoring, US$/ha/y", 1, 3, 8, "A", "forest_design design value"),
 ovh=I(A, "overhead share", .10, .20, .45, "A", "forest_design"),
 leak=I(A, "clearing moved elsewhere", .05, .25, .55, "A", "forest_design"),
 bau=I(A, "share that would have kept growing unpaid", .32, .70, .92, "D/A", "checker: at 2.5% cleared a year, 47% is never cleared in 30 y, but cleared patches regrow: mean age since last clearing (1-exp(-30h))/h is 21 y, 70% of the paid growth [D]; low end = clearing every 10 years (h 10%); high end: owners sign land they would not clear [A]. Was .10/.50/.80"),
 alb=I(A, "albedo debit", 0, .10, .30, "A", ""),
 h=I(A, "yearly loss on paid land", .003, .010, .030, "A", "fire, drought, clearing"),
)
def qld(p):
    return dict(ag=p["grow"] / (CO2_C * 1.25), soil=0.0, est=0.0, rent=p["rent"], prem=p["prem"], up=p["up"], mrv=p["mrv"], ovh=p["ovh"],
                leak=p["leak"], bau=p["bau"], alb=p["alb"], h=p["h"], ha=p["h"], collapse=p.get("collapse", 0), refused=p.get("refused", False))
Q_UP = {"grow"}   # inputs whose good end is the high one
def qdraws():
    a = random.Random(SEED)
    for _ in range(N):
        p = {k: a.triangular(*v) for k, v in Q.items()}
        p["collapse"] = a.randint(3, 30) if a.random() < .10 else 0
        p["refused"] = a.random() < .10
        yield qld(p)

# ------------------------------------------------ (a2) Acre: keep existing secondary forest (standing_e20's model)
B = "regrowth kept, Acre"
S = dict(ST["CASES"]["Acre, all degraded pasture"])
S["ag"] = ST["SETTLED"]["ag"]; S["est"] = I(B, "fence and firebreak at start, US$/ha (no planting)", 0, 50, 150, "A", "the stand already exists")
S["bau"] = I(B, "share that would have kept growing unpaid", .20, .38, .55, "D/A", "checker: same sum as Queensland at the 8% a year of standing_e20 gives 0.38 (0.35-0.42 at 9-7%); ends judged. Was .10/.25/.50")
for k in ("ag", "rent", "prem", "up", "mrv", "ovh", "leak", "alb", "soil"):
    lo, hi, mode = S[k]; INP.append([B, k, lo, round(mode, 3), hi, "N", "standing_e20 / forest_design"])
INP.append([B, "yearly loss on paid land", "", "", "", "N", "standing_e20: unpaid 7-9% x paid/unpaid ratio 0.10-0.50, 10% no effect"])
def bdraws(): return ST["draws"](S, N)
def bfix(which):
    p = {k: (v[2] if which == "central" else v[0]) for k, v in S.items()}   # (low, high, mode)
    if which == "floor":
        p.update(ag=S["ag"][1], soil=S["soil"][1], rent=S["rent"][0], bau=S["bau"][0], leak=S["leak"][0], alb=0.0)
    h = 0.0 if which == "floor" else .25 * .08
    p.update(h=h, ha=h, collapse=0, refused=False); return p

# ------------------------------------------------ (b) and (c): landscape models
def landscape(p):
    """Present cost and discounted tonnes per hectare of landscape, 30 years."""
    dev = p["dev"]
    if p["refused"]: return dev, 0.0
    v = 1 / (1 + R)
    cost = dev + sum((p["pay"] + p["mrv"]) * (1 + p["ovh"]) * v ** y for y in range(1, 31))
    q = p["grow"] * p["add"] * (1 - p["alb"]) * p["real"]
    tons = q * sum(v ** y for y in range(1, int(p["years"]) + 1)) * exp(-p["h"] * 30)
    return cost, tons

G = "wild grazers kept numerous, Serengeti"
GZ = dict(
 grow=I(G, "ecosystem sink if the mechanism holds, t CO2/ha/y", 1.47, 2.0, 2.57, "S", "model: 40-70 t C/km2/y (Holdo 2009)"),
 pay=I(G, "extra guarding, US$/ha/y", .8, 2.5, 8, "A/U", "list used 1.57 from a source that would not open"),
 mrv=I(G, "measuring trees and soil, US$/ha/y", .1, .3, 1.0, "A", "landscape sampling"),
 ovh=I(G, "overhead share", .10, .20, .45, "A", ""),
 dev=I(G, "set-up, US$/ha", .2, .5, 2, "A", ""),
 add=I(G, "share of the sink that depends on the extra money", .02, .10, .50, "A", "herd food-limited since 1977, poaching a minor loss [U]; already a funded park"),
 years=I(G, "years the sink continues", 10, 20, 30, "A", "tree recovery saturates; the herd recovered by 1977"),
 alb=I(G, "albedo debit", 0, .15, .35, "A", "savanna trees darken grass"),
 h=I(G, "yearly loss of stored carbon", .002, .01, .03, "A", "fire returns"),
)
W = "wolves restored, boreal forest"
WF = dict(
 grow=I(W, "forest uptake if the mechanism holds, t CO2/ha/y", .88, 1.4, 1.91, "S", "Wilmers and Schmitz: 24.0-52.0 g C/m2/y, Isle Royale only, a partial budget from exclosure studies (checker: PDF read)"),
 pay=I(W, "programme, livestock losses and lost moose hunt, US$/ha/y", .05, .6, 3.0, "A on U", "Colorado about US$3.6M a year; Minnesota US$220,000 requested; hunt value judged"),
 mrv=I(W, "measuring forest carbon, US$/ha/y", .1, .3, 1.0, "A", ""),
 ovh=I(W, "overhead share", .10, .20, .45, "A", ""),
 dev=I(W, "release and consultation, US$/ha", .2, 1.0, 4, "A", "spent even if refused"),
 add=I(W, "share that would not happen anyway (hunters, wolves returning unaided)", .2, .5, .9, "A", "moose already hunted; wolves recolonise"),
 years=I(W, "years of added uptake within 30", 10, 20, 27, "A", "packs and forest take years to respond"),
 alb=I(W, "albedo debit", 0, .40, .66, "S", "Norway: albedo offsets about two thirds of browsing's warming"),
 h=I(W, "yearly loss of stored carbon", .003, .01, .025, "A", "fire, harvest, insects"),
)
UP = {"grow", "add", "years"}
PROB = {G: dict(real=.6, consent=.9), W: dict(real=.4, consent=.25)}   # chance the effect exists; chance of permission [A]
for sw, d in PROB.items():
    INP.append([sw, "chance the effect is real (else no removal)", "", d["real"], "", "A", "never measured in the field"])
    INP.append([sw, "chance of permission", "", d["consent"], "", "A", ""])
INP.append([A, "chance of refusal; chance of collapse", "", ".10; .10", "", "A", "standing_e20"])

def ldraws(sw, spec):
    a = random.Random(SEED)
    for _ in range(N):
        p = {k: a.triangular(*v) for k, v in spec.items()}
        p["real"] = 1.0 if a.random() < PROB[sw]["real"] else 0.0
        p["refused"] = a.random() >= PROB[sw]["consent"]
        yield p
def lfix(spec, which):
    p = {k: (v[2] if which == "central" else (v[1] if (k in UP) else v[0])) for k, v in spec.items()}
    p.update(real=1.0, refused=False); return p
def qfix(which):
    p = {k: (v[2] if which == "central" else (v[1] if k in Q_UP else v[0])) for k, v in Q.items()}
    if which == "floor": p.update(bau=Q["bau"][0], h=.003)
    return qld(p)

# ------------------------------------------------ run
def one(model, p):
    c, t = model(p); return c / t if t > 1e-9 else INF
def sim(model, draws):
    cost, tons = [], []
    for p in draws:
        c, t = model(p); cost.append(c); tons.append(t)
    return stats(cost, tons, N)

CASES = [  # key, model, fixed(which), draws, enrolled hectares, net-tonne note
 (A, run, qfix, qdraws, 85000),
 (B, run, bfix, bdraws, 100000),
 (G, landscape, lambda w: lfix(GZ, w), lambda: ldraws(G, GZ), 2500000),
 (W, landscape, lambda w: lfix(WF, w), lambda: ldraws(W, WF), 1000000),
]
bare = {A: Q["rent"][0] / Q["grow"][1], B: S["rent"][0] / (CO2_C * (S["ag"][1] * 1.25 + S["soil"][1])),
        G: GZ["pay"][0] / GZ["grow"][1], W: WF["pay"][0] / WF["grow"][1]}
RES, OUT = [], {}
for key, model, fixed, draws, ha in CASES:
    floor, central = one(model, fixed("floor")), one(model, fixed("central"))
    s = sim(model, draws()); mt = ha * s["t"] / 30 / 1e6
    OUT[key] = (floor, central, s, mt)
    RES.append([key, "headline", sig(bare[key]), sig(floor), sig(central), sig(s["e"]), sig(s["med"]), sig(s["p10"]), sig(s["p90"]),
                sig(s["none"], 2), sig(s["le20"], 2), sig(s["le50"], 2), sig(s["le100"], 2), sig(mt, 2), ha])

def sens(key, label, model, draws):
    s = sim(model, draws)
    RES.append([key, label, "", "", "", sig(s["e"]), sig(s["med"]), sig(s["p10"]), sig(s["p90"]), sig(s["none"], 2), sig(s["le20"], 2), sig(s["le50"], 2), sig(s["le100"], 2), "", ""])
def change(gen, **kw):
    for p in gen:
        for k, f in kw.items(): p[k] = f(p[k])
        yield p
sens(A, "everyone enrolled would have cleared (share unpaid 0)", run, change(qdraws(), bau=lambda x: 0.0))
sens(A, "share kept unpaid 0.75 (forest_design cheap-land stress)", run, change(qdraws(), bau=lambda x: .75))
sens(A, "growth 3.3-5.5 for all (state guide), draws scaled", run, change(qdraws(), ag=lambda x: x * 4.4 / 3.0))
sens(A, "share kept unpaid as in the first version (0.10-0.50-0.80), draws rescaled", run, change(qdraws(), bau=lambda x: .10 + (x - .32) * .70 / .60))
sens(A, "only land cleared about every 10 years (share unpaid 0.32)", run, change(qdraws(), bau=lambda x: .32))
sens(A, "share kept unpaid 0.90", run, change(qdraws(), bau=lambda x: .90))
sens(A, "grazing income given up halved", run, change(qdraws(), rent=lambda x: x / 2))
QH = -math.log(1 - 97090 / 3.9e6)   # yearly clearing of young regrowth, 2021-22 over the 2018 stock [D]
INP.append([A, "yearly clearing rate of young regrowth, unpaid (cross-check)", "", round(QH, 4), "", "D", "never cleared in 30 y = %.2f; growth standing at y30 with regrowth after clearing = %.2f of the paid case" % (exp(-30 * QH), (1 - exp(-30 * QH)) / QH / 30)])
sens(B, "share kept unpaid as standing_e20's pasture (0.05-0.35)", run, ST["draws"](dict(S, bau=ST["SETTLED"]["bau"]), N))
sens(B, "share kept unpaid 0.5", run, change(bdraws(), bau=lambda x: .5))
sens(B, "planting-design growth (1.4-3.0) instead of 1.0-3.0", run, ST["draws"](dict(S, ag=ST["DESIGN"]["ag"]), N))
sens(G, "effect certain and permitted", landscape, change(ldraws(G, GZ), real=lambda x: 1.0, refused=lambda x: False))
sens(G, "all of the sink depends on the money (add = 1)", landscape, change(ldraws(G, GZ), add=lambda x: 1.0))
sens(W, "effect certain and permitted", landscape, change(ldraws(W, WF), real=lambda x: 1.0, refused=lambda x: False))
PROB[W]["real"] = .1
sens(W, "chance of a real effect 0.1 instead of 0.4 (Swedish field data show none)", landscape, ldraws(W, WF))
PROB[W]["real"] = .4
sens(W, "no albedo debit", landscape, change(ldraws(W, WF), alb=lambda x: 0.0))

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
sens(W, "lost moose hunt priced high (pay 1, 3, 6 US$/ha/y), draws replaced", landscape, ldraws(W, dict(WF, pay=(1.0, 6.0, 3.0))))
sens(G, "guarding cost doubled", landscape, change(ldraws(G, GZ), pay=lambda x: 2 * x))

write("results.csv", "switch,case,bare_cost_over_gain,floor,central_if_it_works,expected_e20,median,p10,p90,share_no_removal,share_le_20,share_le_50,share_le_100,net_mt_co2_per_yr,enrolled_ha".split(","), RES)
write("inputs.csv", "switch,input,low,mode,high,tag,basis".split(","), INP)
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
        "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
META = {A: ("re-clearing rate of young patches and share spared unpaid not measured; grazing income from a search extract", "additionality; growth of kept regrowth", "qld_carbon;qld_slats;whish2016;gm_extract"),
        B: ("no contracted site; paid-land clearing transferred, not measured", "land rent; re-clearing of paid land", "standing_e20"),
        G: ("nothing to buy; effect modelled only; guarding cost from no opened source; herd already recovered", "no way to add animals; additionality", "holdo2009;mduma1999"),
        W: ("nothing to buy; effect estimated for one island park where wolves were already restored; no effect seen in Swedish field data; no site with permission; cost judged", "consent; whether wolves lower moose numbers", "wilmers2016;eos_moose;colorado;minnesota")}
NO = {G, W}   # nothing can be bought: no figure is carried
LG = [["management switch, removal (class C)", ("no figure carried, " if k in NO else "expected (E20), ") + k, "AI calculation on published inputs", 2025, "", "", "" if k in NO else sig(OUT[k][2]["e"]), "" if k in NO else sig(OUT[k][2]["p10"]), "C", "" if k in NO else sig(OUT[k][3], 2),
       "payment; premium; upkeep; monitoring; overhead; leakage where it applies; additionality; losses; refusal; albedo",
       "PAPER CASE: " + META[k][0], META[k][1], META[k][2], "D on S, U and A"] for k, *_ in CASES]
write("ledger.csv", HEAD, LG)
for r in RES: print(" | ".join(map(str, r)))
