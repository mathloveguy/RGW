#!/usr/bin/env python3
"""Liana cutting in logged tropical forest, priced under E20 (CLASS C: decades only).

Design, stated before the first computation: cut all lianas in already-logged lowland forest, once or twice (the
operator takes the better on expected cost), where a named owner holds the land; three land cases (already protected;
logged again; concession retired by paying for it). Accounting as ../switch_south_e20 (restated: that script and
../standing_e20 write files when imported): 7.5 %, 30 years, only carbon standing at year 30 counts, levy 0.23 USD
per discounted tonne, 2 % life-cycle charge. 2025 USD. Standard library only, deterministic.
Writes results.csv, inputs.csv, sensitivity.csv, bridge.csv, test.csv, ledger.csv.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
exp, log, INF = math.exp, math.log, math.inf
N, FEW, SEED, R, LEVY, LIFE, CO2 = 200_000, 40_000, 20261231, 0.075, 0.23, 0.02, 44 / 12
V = 1 / (1 + R)
ONCE = 2 / 3      # life of one cutting against two (A on U: department plots in this reserve slowed after 3 years as climbers returned); first version 5/6

def T(a, b, c, good=-1, tag="A"): return ("t", a, b, c, good, tag)
def L(med, ratio, cap, good=1, tag="A"): return ("l", med, ratio, cap, good, tag)

SABAH = dict(
    cost=T(70, 120, 250, tag="S 140-330 a hectare from contracts for the treatment (two cuttings); split and top A"),
    rate=L(1.0, 4, 1.8, tag="A on S 1.31 t C/ha/y above ground at the site"),
    dur=T(7, 12, 20, 1, "A on S: 9 years measured, 19 in the longest study"),
    dead=T(.5, 2, 5, tag="A: t C/ha lost as cut lianas rot"), keep=T(.5, .85, 1.0, 1, "A: self-thinning"),
    mrv=T(1, 3, 8, tag="A: USD/ha/y"), ovh=T(.10, .20, .45), leak=T(0, .05, .2), h=L(.015, 9, .2, -1))
BOLIVIA = dict(SABAH,
    cost=T(30, 80, 165, tag="A on S: 23.6 person-hours/ha, 15 USD about 2000; U 16 USD Amazon; today's wages and supervision A"),
    rate=L(.9, 5, 2.0, tag="A: S Neotropics growth effects large; S 2.5 t C/ha/y for 3 years in Panama secondary forest; none in a logged concession"),
    h=L(.02, 9, .2, -1, "A: fire"))
AGAIN = dict(year=T(15, 25, 40, 1, "A: next harvest, years from cutting"), back=T(.5, .8, 1.0, -1, "A: share of the extra carbon given back"))

def case(region, name, base, land, s, zero, refuse, collapse, sunk, rent=None):
    p = dict(base, s=s)
    if land == "again": p.update(AGAIN)
    if rent: p["rent"] = rent
    return dict(region=region, name=name, land=land, p=p, zero=zero, refuse=refuse, collapse=collapse, sunk=sunk)

CASES = {
 "sabah_protected": case("Sabah", "Ulu Segama-Malua, Sabah: protected reserve, no more logging", SABAH, "protected",
                         T(.05, .15, .50, tag="A on U: blocks outside the department's plan; 16,019 ha planned for 2018-2027 of about 188,000 not yet treated"), .15, .10, .10, 15),
 "sabah_again": case("Sabah", "Sabah timber reserve: logged again", SABAH, "again", T(.05, .15, .40, tag="A: climber cutting before felling is prescribed (U)"), .15, .10, .10, 15),
 "sabah_retired": case("Sabah", "Sabah timber reserve: harvest right bought out", SABAH, "bought", T(0, .05, .3), .15, .35, .10, 25,
                       rent=T(10, 30, 80, tag="A: USD/ha/y forgone timber rent; not sourced")),
 "bolivia_again": case("Bolivia", "Lowland Bolivia concession (La Chonta type): logged again", BOLIVIA, "again", T(0, .05, .3), .20, .15, .20, 15),
 "bolivia_retired": case("Bolivia", "Lowland Bolivia concession: harvest right bought out", BOLIVIA, "bought", T(0, .05, .3), .20, .35, .20, 25,
                         rent=T(3, 7, 20, tag="A on U: 16 USD/ha is 8 % of logging profit, so about 200 a cycle, about 7 a year")),
}

def hectare(k, p, cuts):
    """(present cost, discounted net t CO2 standing at year 30, same undiscounted) per hectare."""
    c = CASES[k]; o = 1 + p["ovh"]
    if p["refused"]: return c["sunk"] * o, 0.0, 0.0
    h, col = p["h"], p["col"]
    alive, ann = 1.0, 0.0
    for y in range(1, 31):
        ann += alive * V ** y
        alive *= 1 - (min(.5, h + .10) if col and y >= col else h)
    once = p["cost"] * o * V
    if cuts == 2: once += p["cost"] * o * V ** 4
    cost = once + (p["mrv"] + p.get("rent", 0) * o) * ann
    rate, d = p["rate"], p["dur"]
    if cuts == 1: rate, d = rate * .85, d * ONCE     # one cutting: gain 15 % lower (A; S meta-analysis: +18 % per repeat), life shorter
    if p["zero"]: rate = 0.0
    q = [0.0] * 30
    for y in range(2, 31):
        q[y - 1] = CO2 * 1.2 * rate * max(0.0, min(1.0, d + 2 - y)) * p["keep"]      # 1.2: roots
    q[1] -= CO2 * p["dead"]
    given = 0.0
    if "year" in p and p["year"] <= 30:               # a harvest ends the extra growth and gives back part of it
        t = int(p["year"]); given = p["back"]
        for y in range(t, 31): q[y - 1] = 0.0
    nf = (1 - p["s"]) * (1 - p["leak"]) * (1 - LIFE) * alive
    gains = sum(x * V ** y for y, x in enumerate(q, 1) if x > 0) * (1 - given)
    loss = sum(x * V ** y for y, x in enumerate(q, 1) if x < 0)
    pvt = (gains + loss) * nf
    u = (sum(x for x in q if x > 0) * (1 - given) + sum(x for x in q if x < 0)) * nf
    return cost + LEVY * max(pvt, 0.0), pvt, u

def draw(spec, rng):
    if spec[0] == "t": return rng.triangular(spec[1], spec[3], spec[2])
    return min(spec[3], spec[1] * exp(rng.gauss(0, 1) * log(spec[2]) / 3.29))

def fixed(k, kind):
    out = dict(refused=False, col=0, zero=False)
    for n, s in CASES[k]["p"].items():
        if kind == "central": out[n] = s[2] if s[0] == "t" else s[1]
        else:
            fav = s[4] > 0
            out[n] = (s[3] if fav else s[1]) if s[0] == "t" else min(s[3], s[1] * s[2] ** (.5 if fav else -.5))
    return out

def price(k, p, cuts):
    c, t, _ = hectare(k, p, cuts); return c / t if t > 1e-9 else INF

def simulate(k, cuts, n=N, hold=None, zero=None, refuse=None, collapse=None):
    r = CASES[k]; rng = random.Random(SEED); C = Tn = U = 0.0; cs = []
    z = r["zero"] if zero is None else zero
    rf = r["refuse"] if refuse is None else refuse
    cl = r["collapse"] if collapse is None else collapse
    for _ in range(n):
        p = {m: draw(s, rng) for m, s in r["p"].items()}
        p["zero"] = rng.random() < z; p["refused"] = rng.random() < rf
        y = rng.randint(3, 30); p["col"] = y if rng.random() < cl else 0
        if hold: p.update(hold)
        c, t, u = hectare(k, p, cuts); C += c; Tn += t; U += u
        cs.append(c / t if t > 1e-9 else INF)
    cs.sort(); le = lambda x: sum(v <= x for v in cs) / n
    return dict(e=C / Tn if Tn > 0 else INF, p10=cs[n // 10], med=cs[n // 2], p90=cs[9 * n // 10],
                none=sum(v == INF for v in cs) / n, le20=le(20), le50=le(50), t=U / n, pvt=Tn / n, pvc=C / n)

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# operator's decision: one or two cuttings, by expected cost
BOTH = {(k, n): simulate(k, n) for k in CASES for n in (1, 2)}
BEST = {k: min((1, 2), key=lambda n: BOTH[k, n]["e"]) for k in CASES}
rows = []
for (k, n), x in BOTH.items():
    rows.append([k, CASES[k]["name"], n, "chosen" if BEST[k] == n else "", sig(price(k, fixed(k, "floor"), n)), sig(price(k, fixed(k, "central"), n)),
                 sig(x["e"]), sig(x["p10"]), sig(x["med"]), sig(x["p90"]), sig(x["le20"], 2), sig(x["le50"], 2), sig(x["none"], 2),
                 sig(x["t"]), sig(x["pvt"]), sig(x["pvc"])])
write("results.csv", ["case", "name", "cuttings", "operator_choice", "floor", "central_works_and_allowed", "expected_E20", "p10", "median", "p90",
                      "share_le_20", "share_le_50", "share_no_removal", "net_t_co2_per_ha_undiscounted", "net_t_co2_per_ha_discounted", "present_cost_usd_per_ha"], rows)

inp = []
for k, r in CASES.items():
    for n, s in r["p"].items():
        inp.append([k, n, "triangular low/mode/high" if s[0] == "t" else "lognormal median / 95th:5th / cap", s[1], s[2], s[3], s[5]])
    inp += [[k, "chance of no gain", "weight", r["zero"], "", "", "A"], [k, "chance refused before work", "weight", r["refuse"], "", "", "A"],
            [k, "chance of collapse (10 %/y extra loss from a random year)", "weight", r["collapse"], "", "", "A"], [k, "spent if refused, USD/ha", "point", r["sunk"], "", "", "A"]]
write("inputs.csv", ["case", "input", "form", "a", "b", "c", "tag"], inp)

SENS = []
def sens(k, label, **kw):
    x = simulate(k, BEST[k], n=FEW, **kw); SENS.append([k, label, sig(x["e"]), sig(x["le20"], 2)])
for k in CASES: sens(k, "as modeled (40,000 draws)")
k = "sabah_protected"
for label, kw in [
    ("gain 1.31 known, never zero", dict(hold=dict(rate=1.31), zero=0.0)),
    ("gain 0.7", dict(hold=dict(rate=.7))),
    ("gain 0.35", dict(hold=dict(rate=.35))),
    ("chance of no gain 0.4", dict(zero=.4)),
    ("extra growth lasts 20 years", dict(hold=dict(dur=20))),
    ("extra growth lasts 6 years", dict(hold=dict(dur=6))),
    ("a quarter cut anyway (first version's middle value)", dict(hold=dict(s=.25))),
    ("gain stops after 3 years", dict(hold=dict(dur=3))),
    ("none would be cut anyway", dict(hold=dict(s=0))),
    ("three quarters would be cut anyway", dict(hold=dict(s=.75))),
    ("cost per cutting 70", dict(hold=dict(cost=70))),
    ("cost per cutting 235", dict(hold=dict(cost=235))),
    ("monitoring 0.5 USD/ha/y (shared laser programme)", dict(hold=dict(mrv=.5))),
    ("no rot of cut lianas", dict(hold=dict(dead=0))),
    ("rot 5 t C/ha", dict(hold=dict(dead=5))),
    ("yearly loss 5 %", dict(hold=dict(h=.05))),
    ("gain 1.31, 20 years, never zero", dict(hold=dict(rate=1.31, dur=20), zero=0.0)),
]: sens(k, label, **kw)
sens("sabah_again", "harvest at year 25 gives everything back", hold=dict(year=25, back=1.0))
sens("sabah_again", "next harvest after year 30 (not counted by the 30-year rule)", hold=dict(year=40))
sens("sabah_again", "harvest at year 15 gives everything back", hold=dict(year=15, back=1.0))
sens("sabah_retired", "forgone timber rent 10", hold=dict(rent=10))
sens("sabah_retired", "forgone timber rent 80", hold=dict(rent=80))
sens("bolivia_again", "gain 1.31 known, never zero", hold=dict(rate=1.31), zero=0.0)
sens("bolivia_again", "harvest at year 25 gives everything back", hold=dict(year=25, back=1.0))
sens("bolivia_again", "gain 0.43, median effect outside the Neotropics", hold=dict(rate=.43))
sens("bolivia_retired", "rent 3", hold=dict(rent=3))
# added after the first run: lianas grow back, so part of the carbon in the cut ones is restored by year 30
for c in ("sabah_protected", "bolivia_retired"):
    sens(c, "added after first run: net liana carbon still missing at year 30 is 1 t C/ha", hold=dict(dead=1.0))
write("sensitivity.csv", ["case", "change", "expected_usd_per_net_t", "share_le_20"], SENS)

# from switch_south_e20's 51.5 (two cuttings; 0.05 cut anyway) to this note
old = dict(CASES["sabah_protected"]["p"]); CASES["sabah_protected"]["p"] = dict(old, s=T(0, .05, .3))
BR = [["switch_south_e20 liana, two cuttings, cut-anyway 0/0.05/0.3 (rebuilt here)", sig(simulate("sabah_protected", 2)["e"])],
      ["same, operator takes one cutting", sig(simulate("sabah_protected", 1)["e"])]]
CASES["sabah_protected"]["p"] = old
BR.append(["this note: department's own programme counted, one cutting", sig(BOTH["sabah_protected", 1]["e"])])
BR.append(["this note: department's own programme counted, two cuttings", sig(BOTH["sabah_protected", 2]["e"])])
write("bridge.csv", ["step", "expected_usd_per_net_t"], BR)

# what a measurement could show: expected cost once the gain is known, and the chance it is 20 or less
k = "sabah_protected"; n = BEST[k]; TEST = []
for dur, lab in ((None, "duration still unknown"), (20, "duration shown to be 20 years")):
    hold = {} if dur is None else dict(dur=dur)
    for g in (0.7, 1.0, 1.31, 1.8):
        TEST.append([lab, f"expected cost if gain is {g}", sig(simulate(k, n, n=FEW, hold=dict(hold, rate=g), zero=0.0)["e"])])
    def e_at(g): return simulate(k, n, n=10_000, hold=dict(hold, rate=g), zero=0.0)["e"]
    if e_at(1.8) > 20:
        TEST.append([lab, "gain needed for expected 20 (t C/ha/y)", "above the 1.8 cap"])
        TEST.append([lab, "chance the test leaves expected 20 or less", "0"])
    else:
        lo, hi = 0.3, 1.8
        for _ in range(14):
            m = (lo + hi) / 2
            lo, hi = (lo, m) if 0 < e_at(m) <= 20 else (m, hi)
        rng = random.Random(SEED); s = CASES[k]["p"]["rate"]
        share = sum(draw(s, rng) >= hi for _ in range(N)) / N * (1 - CASES[k]["zero"])
        TEST.append([lab, "gain needed for expected 20 (t C/ha/y)", sig(hi)])
        TEST.append([lab, "chance the test leaves expected 20 or less", sig(share, 2)])
write("test.csv", ["condition", "quantity", "value"], TEST)

# supply: Sabah pace of past treatment, 54,976 ha in 10 years (U)
PACE = 54976 / 10
SUP = sig(BOTH["sabah_protected", BEST["sabah_protected"]]["t"] * PACE / 1e6, 2)
write("supply.csv", ["case", "hectares_cut_a_year", "net_Mt_co2_per_year_of_cutting", "tag"], [["sabah_protected", round(PACE), SUP, "D on U"]])

HEAD = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
INC = "cutting and overhead; monitoring; registry levy; forgone timber rent where bought out; additionality; leakage; yearly loss; collapse; refusal; chance of no gain; rot of cut lianas; later harvest where logged again"
LG = []
for k, r in CASES.items():
    n = BEST[k]; x = BOTH[k, n]; route = f"liana cutting, {r['name']}, {n} cutting{'s' if n > 1 else ''}"
    miss = "PAPER CASE: no paid project; gain at scale unmeasured; albedo; wildlife; nothing after year 30"
    bind = "size and lasting of the extra growth (one site); later harvest; who would have cut anyway"
    keys = "jackson2026;finlayson2022" if r["region"] == "Sabah" else "perez2001;finlayson2022;vdheijden2015"
    sc = SUP if k == "sabah_protected" else ""
    LG.append([route, "expected (E20)", "AI calculation on published inputs", 2025, "", "", sig(x["e"]), sig(x["p10"]), "C", sc, INC, miss, bind, keys, "D on S, U and A"])
    for kind, lab in (("central", "central"), ("floor", "best-defensible")):
        v = price(k, fixed(k, kind), n)
        LG.append([route, lab, "AI calculation on published inputs", 2025, "", "", sig(v), "", "C", "", INC,
                   miss + ("; every input favourable at once" if kind == "floor" else "; no failures"), bind, keys, "D on A"])
write("ledger.csv", HEAD, LG)
for f in ("results", "sensitivity", "bridge", "test", "supply"):
    with open(os.path.join(HERE, f + ".csv")) as fh: print(fh.read())
