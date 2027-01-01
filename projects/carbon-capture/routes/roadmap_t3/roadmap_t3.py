#!/usr/bin/env python3
"""roadmap_t3: what to measure or build first in each situation, from the functions of the checked T3 notes.
AI desk model; nothing measured. Standard library, deterministic (seed 20261231), 200,000 draws. 2025 USD per net tonne.
The sibling scripts are run in memory with their file writing switched off, so their folders are not touched."""
import csv, io, itertools, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("RGW_ROUTES", os.path.join(HERE, ".."))
SEED, N = 20261231, 200_000
INF = math.inf

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
def s3(x):
    if x in ("", None) or isinstance(x, str): return x or ""
    if x == INF: return "no removal"
    if x == 0: return "0"
    v = round(x, 2 - int(math.floor(math.log10(abs(x))))); return str(int(v)) if v == int(v) else repr(v)
def p1(x): return "no removal" if x == INF else "%.1f" % (100 * x)

def load(note, small=True, upto=None):
    """Functions of a sibling script. Its own tables are not needed, so its loading run uses few draws; every run below uses N."""
    path = os.path.join(ROUTES, note, note + ".py")
    with open(path, encoding="utf-8") as f: src = f.read()
    if upto: src = src.split(upto)[0]
    if small: src = src.replace("200_000", "2000").replace("200000", "2000")
    def quiet_open(p, mode="r", *a, **k):
        return io.StringIO() if "w" in mode else open(p, mode, *a, **k)
    ns = {"__name__": "sibling", "__file__": path, "open": quiet_open, "print": lambda *a, **k: None}
    exec(compile(src, note, "exec"), ns)
    ns["N"] = N
    return ns

class Rec(random.Random):
    """Random numbers that can hold one triangular input fixed, switch failures off, and remember what was drawn."""
    fix, nofail, log = None, False, None
    def triangular(self, low=0.0, high=1.0, mode=None):
        v = super().triangular(low, high, mode)
        if self.fix and (low, mode, high) == self.fix[0]: v = self.fix[1]
        if self.log is not None: self.log.append(v)
        return v
    def random(self):
        v = super().random()
        return 0.999999 if self.nofail and not self.inside else v
    inside = False
def rec(fix=None, nofail=True):
    r = Rec(SEED); r.fix, r.nofail = fix, False
    if nofail:                       # chance tests only: triangular() must keep its own uniform numbers
        base = random.Random(SEED)
        r.triangular = lambda low=0.0, high=1.0, mode=None: (fix[1] if fix and (low, mode, high) == fix[0] else base.triangular(low, high, mode))
        r.random = lambda: 0.999999
    return r
def tri_q(p, lo, m, hi):
    f = (m - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (m - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - m))
def ratio(draw, target=None):
    c = x = 0.; hit = 0
    for _ in range(N):
        a, b = draw()[:2]; c += a; x += b
        if target and b > 0 and a / b <= target: hit += 1
    return (c / x if x > 0 else INF, hit / N)

C0 = {}
with open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv")) as f:
    for r in csv.DictReader(f): C0[r["situation"]] = (float(r["C0_middle"]), float(r["C0_low"]))
def note_rows(note, file="ratios.csv"):
    with open(os.path.join(ROUTES, note, file)) as f: return list(csv.DictReader(f))

S, U, K, D, M, R, O = (load(n) for n in ("spec_t3", "gulf_t3", "korea_t3", "desert_t3", "mineral_t3", "rock_sea_t3", "ocean_t3"))
W = load("cold_wind_t3", small=False, upto="# ---------------- current cost C0")
def cell(note, file, col, **want):
    return [float(r[col]) for r in note_rows(note, file) if all(r[k] == v for k, v in want.items())][0]
THIRD = (("good", 1 / 3), ("middle", 1 / 3), ("bad", 1 / 3))
CASES, CHECK, HITS = [], [], {}
def check(what, mine, note): CHECK.append([what, s3(mine), s3(note), "%.1f" % (100 * (mine / note - 1))])

def case(key, name, unit, c0, fallback, fb_name, pfail, ptag, outs):
    """outs: (label, share of the working outcomes, input value, mature $, first $)"""
    rows, a = [], 0.
    for lab, sh, val, mat, first in outs:
        p = (1 - pfail) * sh; best = min(mat, fallback); a += p * best
        rows.append((lab, p, val, mat, first, best))
    if pfail > 0: rows.append(("step fails or is refused", pfail, None, INF, INF, fallback)); a += pfail * fallback
    CASES.append(dict(key=key, name=name, unit=unit, c0=c0, fb=fallback, fbn=fb_name, pfail=pfail, ptag=ptag, rows=rows, after=a, fall=(fallback - a) / c0))

# ---- 1 Iceland, wet nets (spec_t3 design C): installed plant price
def nets(first):
    r = Rec(SEED); S["rng"] = r; d = []
    for _ in range(N):
        r.log = []; c, x, _b = S["drawC"](0, False, first); L = r.log
        d.append(((L[2] * L[3] + L[4] + L[5] * L[6] + L[7] + L[8] + 80) * L[0], c, x))
    d.sort(); t = N // 3; bins = [d[:t], d[t:2 * t], d[2 * t:]]
    return [(b[len(b) // 2][0], sum(z[1] for z in b) / sum(z[2] for z in b)) for b in bins], sum(z[1] for z in d) / sum(z[2] for z in d), sum(z[1] / z[2] <= .03 * 919 for z in d) / N
mb, mall, HITS["iceland"] = nets(False); fb_, fall_, _ = nets(True)
check("spec_t3 C, expected mature", mall, float([r for r in note_rows("spec_t3", "expected.csv") if r["case"] == "C mature"][0]["expected_usd_per_net_t"]))
case("iceland", "wet nets, 100 t a year, with release unit", "installed plant, $ per yearly t (mature)", C0["iceland"][0], cell("geo_basalt_t3", "spread.csv", "expected", place="Iceland", design="G", maturity="exp"), "amine racks on brine (geo_basalt_t3 G), mature",
     .40, "note", [(l, p, mb[i][0], mb[i][1], fb_[i][1]) for i, (l, p) in enumerate(THIRD)])

# ---- 2 Texas: output of the built plant in months 7-12 (gulf_t3 PH; the same underlying quality for the first and the mature plant)
def texas():
    a, a1 = U["DES"]["PH"], dict(U["DES"]["PH"], **U["ONE"]); rng = random.Random(SEED); A1 = math.sqrt(.5); tri = U["tri"]
    Phi = lambda z: .5 * (1 + math.erf(z / math.sqrt(2))); B = {k: [0, 0., 0., 0., 0., 0.] for k in ("good", "middle", "bad")}; tot = [0.] * 4
    for _ in range(N):
        z = rng.gauss(0, 1); out = []
        for base, aa in ((U["FIRST"], a1), (U["MATURE"], a)):
            c = lambda s=1: Phi(s * A1 * z + A1 * rng.gauss(0, 1))
            d = {k: tri(c(), base[k]) for k in ("mc", "em", "delay")}; d["u"] = tri(c(-1), base["u"])
            for k in ("om", "p", "c"): d[k] = tri(rng.random(), base[k])
            for k in U["TECH"]: d[k] = tri(rng.random(), aa[k])
            L, n = U["plant"](aa, d); out += [sum(L), n, d["u"]]
        b = B["good" if out[2] >= .75 else "bad" if out[2] <= .5 else "middle"]
        b[0] += 1
        for j, v in enumerate((out[0], out[1], out[3], out[4], out[2])): b[j + 1] += v
        for j, v in enumerate((out[3], out[4])): tot[j] += v
    return B, tot[0] / tot[1]
B, pm = texas(); check("gulf_t3 PH, expected mature (note adds 2 % failures)", pm, cell("gulf_t3", "results.csv", "expected_nth", design="PH"))
HITS["texas"] = cell("gulf_t3", "results.csv", "share_of_draws_at_target_nth", design="PH")
case("texas", "one year of stored tonnes and audited cost at the built plant", "share of design output", C0["permian"][0], cell("gulf_t3", "results.csv", "expected_nth", design="PM"), "dry-air moisture swing (gulf_t3 PM), mature", .15, "note",
     [(l, B[l][0] / N, B[l][5] / B[l][0], B[l][3] / B[l][4], B[l][1] / B[l][2]) for l in ("good", "middle", "bad")])

# ---- 3 Korea: an offshore store with a tariff (korea_t3 K1)
a = K["DES"]["K1"]; o = []
for (l, p), q in zip(THIRD, (1 / 6, .5, 5 / 6)):
    v, v1 = tri_q(q, *a["put"]), tri_q(q, *K["ONE"]["K1"]["put"])
    o.append((l, p, v, K["simulate"](dict(a, put=(v,) * 3), False)["e"], K["simulate"](dict(a, **dict(K["ONE"]["K1"], put=(v1,) * 3)), True)["e"]))
HITS["korea"] = cell("korea_t3", "results.csv", "share_of_draws_at_target", design="K1", maturity="mature")
case("korea", "appraise and price one offshore store", "transport and storage, $ per t stored (mature)", C0["korea"][0], C0["korea"][0], "today's cost (every Korean machine needs the store)", .50, "no figure in the note; 30-70 % judged here", o)

# ---- 4 Cold and windy, Quebec, wind-fed amine frames on waste heat (cold_wind_t3 WH): contactor price
a, v = W["DS"]["WH"], W["PL"]["quebec"]; kr = W["draws"]("Kr", a["Kr"])
def wh(kc, first, dead):
    k = ([kc + y + a["Kx"][0] for y in kr] if not isinstance(kc, list) else [x + y + a["Kx"][0] for x, y in zip(kc, kr)])
    sh = ((W["FU"], W["FCAP"], W["FOM"], W["FEM"], W["FDEL"], W["FMRV"]) if first else (W["MU"], W["MCAP"], W["MOM"], W["MEM"], (0, 0, 0), W["MMRV"]))
    return W["simulate"](k, a["el"], a["heat"], a["hp"], a["cons"], v["p"], v["st"], *sh, dead, W["F0"])
qb = {r["design"]: float(r["expected_nth"]) for r in note_rows("cold_wind_t3", "results.csv") if r["situation"] == "quebec"}
check("cold_wind_t3 Quebec WH, expected mature", wh(W["draws"]("Kc", a["Kc"]), False, .02), qb["WH"])
case("cold", "a wind-fed contactor with release unit through two winters", "installed contactor, $ per yearly t (mature)", C0["quebec"][0], qb["WK"], "wind-driven hydroxide (cold_wind_t3 WK), mature", 1 - a["works"], "note",
     [(l, p, x, wh(x, False, 0), wh(x, True, 0)) for (l, p), x in zip(THIRD, [tri_q(q, *a["Kc"]) for q in (1 / 6, .5, 5 / 6)])])
best_ends = [float(r["best_ends"]) for r in note_rows("cold_wind_t3", "results.csv") if r["situation"] == "quebec" and r["design"] == "WH"][0]
HITS["cold"] = 0. if best_ends > .03 * C0["quebec"][0] else None

# ---- 5 Desert, Gulf coast, sun-fired stone loop (desert_t3 D1): uptake of an outdoor magnesia bed
lo, mo, hi = math.log(3.9), math.log(15), math.log(160)
def d1(x, pf):
    fin = D["d1_inputs"] if x is None else (lambda s: dict(D["d1_inputs"](s), upt=(x, x, x)))
    D["DRAW_LOW"][fin] = 3.9 if x is None else 0.
    return D["evaluate"]("gulf", fin, D["d1"], pf, (1.0, 1.5, 2.5))
d0 = d1(None, .5); HITS["desert"] = d0["p_target"]
check("desert_t3 D1 Gulf, expected first plant", d0["expected"], [float(r["expected"]) for r in note_rows("desert_t3") if r["situation"] == "gulf" and r["design"].startswith("D1")][0])
d2g = D["evaluate"]("gulf", D["d2_inputs"], D["d2"], .65, (1.0, 1.6, 2.6))["mature"]; d2o = D["evaluate"]("oman", D["d2_inputs"], D["d2"], .65, (1.0, 1.6, 2.6))["mature"]; d2a = D["evaluate"]("australia", D["d2_inputs"], D["d2"], .65, (1.0, 1.6, 2.6))["mature"]
o = []
for (l, p), q in zip(THIRD, (5 / 6, .5, 1 / 6)):
    x = math.exp(tri_q(q, lo, mo, hi)); e = d1(x, 0); o.append((l, p, x, e["mature"], e["expected"]))
case("desert", "outdoor magnesia beds, wetted, four seasons", "CO2 taken up, kg per m2 of bed a year", C0["arabian_gulf"][0], min(d2g, C0["arabian_gulf"][0]), "moisture-swing sheets at the Gulf (desert_t3 D2)" if d2g < C0["arabian_gulf"][0] else "today's cost (the moisture-swing sheets average more)", .50, "note", o)

# ---- rock and land routes (mineral_t3, spec_t3 A)
def rockcase(fn, triple, qs, c0, prob=THIRD):
    o = []
    for (l, p), q in zip(prob, qs):
        x = tri_q(q, *triple); r = rec((triple, x)); v_ = ratio(lambda: fn(r))[0]; o.append((l, p, x, v_, v_))
    return o
for fn, salt, nm, nt in ((M["tail_draw"], 1, "tailings", "Ultramafic"), (M["p_draw"], 2, "peridotite", "Peridotite"), (M["b_draw"], 4, "basalt", "Crushed basalt")):
    r = random.Random(SEED + salt); t_ = {"tailings": .03 * 415, "peridotite": .03 * 573, "basalt": .03 * 420}[nm]
    e, HITS[{"tailings": "rock_land", "basalt": "tropics"}.get(nm, nm)] = ratio(lambda: fn(r), t_); check("mineral_t3 %s, expected" % nm, e, [float(x["expected"]) for x in note_rows("mineral_t3") if x["situation"].startswith(nt)][0])
bah = [float(x["expected_mature"]) for x in note_rows("target3", "situations.csv") if x["situation"] == "tropics_bahia"][0]
case("tropics", "basalt plots on tropical farmland, drainage water followed", "net t CO2 per t of rock", C0["brazil"][0], bah, "hydroxide plant in Bahia, mature (humid_tropics_t3)", 1 - .9 * .7, "note", rockcase(M["b_draw"], (.03, .12, .22), (5 / 6, .5, 1 / 6), C0["brazil"][0]))
case("rock_land", "turned strips and control strips on brucite tailings at a working mine", "extra CO2, t per hectare a year", C0["mount_keith_tailings"][0], min(C0["mount_keith_tailings"][0], d2a), "moisture-swing sheets in inland Australia, mature" if d2a < 415 else "today's cost of the route", 1 - .7 * .65, "note", rockcase(M["tail_draw"], (0, 15, 30), (5 / 6, .5, 1 / 6), 415))
case("peridotite", "crushed Hajar peridotite plots, and a search for idle fines", "t CO2 per t of rock", C0["oman"][0], min(d2o, C0["oman"][0]), "moisture-swing sheets in Oman, mature" if d2o < 573 else "today's cost (the moisture-swing sheets average more)", 1 - .7 * .6, "note", rockcase(M["p_draw"], (.01, .04, .19), (5 / 6, .5, 1 / 6), 573))
ln0 = S["ln"]; kmed = S["KC"]
def heap(first, x=None, target=None):
    S["rng"] = random.Random(SEED); S["ln"] = ln0 if x is None else (lambda med, r90: x)
    v_ = ratio(lambda: S["drawA"](S["QC"], False, first), target); S["ln"] = ln0; return v_
h, HITS["heap"] = heap(False, None, .03 * 1010); check("spec_t3 A, expected mature", h, float([r for r in note_rows("spec_t3", "expected.csv") if r["case"] == "A mature"][0]["expected_usd_per_net_t"]))
zq = 0.967421566
o = [(l, p, x, heap(False, x)[0], heap(True, x)[0]) for (l, p), x in zip(THIRD, [kmed * math.exp(z * math.log(10) / 1.645) for z in (zq, 0, -zq)])]
case("heap", "air test between two holes in a dry asbestos-mine heap, winter and summer", "air permeability, m2", C0["quebec"][0], qb["WH"], "wind-fed amine frames on waste heat (cold_wind_t3 WH), mature", 1 - .65 * .6, "note", o)

# ---- 7 Halifax: a quoted price for bulk magnesia (ocean_t3 M)
r = random.Random(SEED); pr = sorted(r.triangular(50, 320, 200) + r.triangular(30, 150, 60) for _ in range(N)); tri0 = O["tri"]
def hal(x):
    O["tri"] = (lambda r_, t: x if t == O["M"]["works"] else 0. if t == (30, 60, 150) else tri0(r_, t)) if x else tri0
    e = O["expected_m"](); O["tri"] = tri0; return e
check("ocean_t3 M Halifax, expected", hal(None), 433)
o = [(l, p, x, hal(x), hal(x)) for (l, p), x in zip(THIRD, [pr[int(q * N)] for q in (1 / 6, .5, 5 / 6)])]
HITS["coast"] = 0. if 1.05 * 80 > .03 * 484 else None      # the cheapest price drawn, alone, is over the target
case("coast", "tender for bulk by-product magnesia, delivered", "$ per t delivered", C0["halifax"][0], C0["halifax"][0], "today's cost (the electrical design costs more)", 0., "note (its failures stay inside the figures)", o)

# ---- 9 rock in the sea, Norway, fine rock on the shelf (rock_sea_t3 M): share of the published rate reached in the field
T1, T2 = (math.log(.03), math.log(.2), 0), (math.log(.2), math.log(.4), 0); tr0 = R["tri"]
cdf = lambda x: ((x - T1[0]) ** 2 / ((T1[2] - T1[0]) * (T1[1] - T1[0])) if x < T1[1] else 1 - (T1[2] - x) ** 2 / ((T1[2] - T1[0]) * (T1[2] - T1[1])))
def sea(x, mat, **k):
    R["tri"] = (lambda r_, a_, b_, c_: math.log(x) if (a_, b_, c_) in (T1, T2) else tr0(r_, a_, b_, c_)) if x else tr0
    e = R["expected"]("Norway", "M", mat, **k)[0]; R["tri"] = tr0; return e
check("rock_sea_t3 Norway fine rock, expected mature", sea(None, "mature"), cell("rock_sea_t3", "results.csv", "expected_mature", place="Norway", design="fine rock spread thin on an open shelf"))
pb, pg = cdf(math.log(.1)), 1 - cdf(math.log(.4)); o = []
for l, p, q in (("good", pg, 1 - pg / 2), ("middle", 1 - pb - pg, (pb + 1 - pg) / 2), ("bad", pb, pb / 2)):
    x = math.exp(tri_q(q, *T1)); o.append((l, p, x, sea(x, "mature", refuse=0.), sea(x, "first", refuse=0.)))
wkn = [float(r["expected_nth"]) for r in note_rows("cold_wind_t3", "results.csv") if r["situation"] == "norway" and r["design"] == "WK"][0]
case("rock_sea", "fine rock and control plots on an open shelf", "share of the published dissolution rate", C0["norway"][0], wkn, "wind-driven hydroxide in Norway, mature (cold_wind_t3)", 1 - .4 * .85, "note", o)
d_ = R["design"]("Norway", "M", R["best"]["Norway", "works"], "works", "mature"); mpv = R["m_pv"]("Norway", R["best"]["Norway", "works"], R["shrink"](9., 1.))
g_ = .85 * R["GROSS"] * R["SEA"]; sea_best = ((d_["rock"] - d_["lines"]["measuring"]) * .8 + d_["lines"]["measuring"] * .6) / (g_ * 1.1 * .95 * mpv - d_["em"])
HITS["rock_sea"] = 0. if sea_best > .03 * 799 else None

# ---- cost and time of each measurement (million $: low, middle, high; years low, middle, high)
COST = {  # basis
 "iceland": ((4, 6, 10), (2, 2.5, 3), "three UK awards of about GBP 3.0M each (about $3.9M) for air and seawater pilots, two of them rated 100 and 120 t a year [S]; the rest judged [A]"),
 "texas": ((.2, .5, 1), (1, 1.5, 2), "no published price; an independent audit and public reporting, judged [A]; months 7-12 after start-up (buydown_e20)"),
 "korea": ((30, 70, 110), (3, 5, 7), "high end: an offshore pilot store in Portugal, EUR 98M (90-120M), 2027-2033 [S]; low end one offshore well, judged [A]"),
 "cold": ((4, 6, 10), (2, 2.5, 3), "as for Iceland [S, A]"),
 "desert": ((.5, 1, 2), (1, 1.5, 2), "judged [A]; the note gives no cost"),
 "tropics": ((2, 3, 5), (3, 4, 5), "judged [A]; the US maize trial followed basalt for four years [U]"),
 "coast": ((.1, .2, .5), (.25, .5, 1), "judged [A]: a tender, samples and assays"),
 "rock_land": ((1.5, 2.5, 4), (1.5, 2, 3), "a Canadian tailings programme at two mines: CAD 3.2M (about $2.3M) [S]; the rest judged [A]"),
 "peridotite": ((1, 2, 3), (2, 3, 4), "judged [A]; the note asks for two or three years"),
 "heap": ((1, 2, 4), (1, 1.25, 2), "the $2M pilot inside spec_t3's own model [N, A]"),
 "rock_sea": ((5, 8, 12), (2, 3, 4), "unpriced in the note; $7M was the monitoring budget of the Duck trial [N]; the rest judged [A]"),
}
prog, outc = [], []
for c in CASES:
    (cl, cm, ch), (yl, ym, yh), basis = COST[c["key"]]; f = 100 * c["fall"]
    c.update(pm=f / cm, py=f / ym, both=f / cm / ym)
    for lab, p, val, mat, first, best in c["rows"]:
        outc.append([c["key"], c["name"], c["unit"], lab, "%.3f" % p, "" if val is None else s3(val), s3(mat), p1(mat / c["c0"]), s3(first), p1(first / c["c0"]), p1(best / c["c0"])])
order = sorted(CASES, key=lambda c: -c["both"])
for i, c in enumerate(order, 1):
    (cl, cm, ch), (yl, ym, yh), basis = COST[c["key"]]
    lo_, hi_ = 100 * c["fall"] / ch, 100 * c["fall"] / cl
    prog.append([i, c["key"], c["name"], s3(c["c0"]), c["fbn"], p1(c["fb"] / c["c0"]), p1(c["after"] / c["c0"]), "%.1f" % (100 * c["fall"]), "%.1f" % (100 * sum(x[1] * (x[3] - x[5]) for x in c["rows"] if x[3] != INF) / c["c0"]), "%.2f" % c["pfail"], c["ptag"], cl, cm, ch, yl, ym, yh,
                 "%.2f" % c["pm"], "%.2f" % c["py"], "%.2f" % c["both"], "%.2f-%.2f" % (lo_, hi_), "0" if HITS[c["key"]] == 0 else "%.5f" % HITS[c["key"]], basis])
write("outcomes.csv", ["key", "measurement", "input", "outcome", "chance", "input_value", "expected_mature_usd", "pct_of_C0_mature", "expected_first_usd_if_step_works", "pct_of_C0_first", "best_pct_available_after"], outc)
write("reproduce.csv", ["figure", "here", "in_the_note", "difference_pct"], CHECK)
write("programme.csv", ["rank_by_points_per_million_usd_and_year", "situation", "first_measurement", "C0_usd", "fallback_if_the_step_fails", "fallback_pct", "chance_weighted_best_pct_after", "expected_fall_points", "of_which_from_avoiding_a_dearer_build_points",
      "chance_step_fails_or_is_refused", "source_of_that_chance", "cost_musd_low", "cost_musd_mid", "cost_musd_high", "years_low", "years_mid", "years_high", "points_per_musd", "points_per_year", "points_per_musd_and_year",
      "points_per_musd_over_cost_range", "share_of_all_draws_at_or_below_3pct", "basis_of_cost_and_time"], prog)

# ---- which three move the best ratio of the whole study. Until they are done the best figure that needs none of them is the Iceland tower.
BY = {c["key"]: c for c in CASES}
TOWER = cell("geo_basalt_t3", "spread.csv", "expected", place="Iceland", design="L", maturity="exp") / C0["iceland"][0]
def joint(keys):
    dist = []
    for combo in itertools.product(*[[(p, mat / BY[k]["c0"]) for _, p, _, mat, _, _ in BY[k]["rows"]] for k in keys]):
        p = math.prod(x[0] for x in combo); dist.append((min([TOWER] + [x[1] for x in combo]), p))
    dist.sort(); e = sum(r * p for r, p in dist)
    return e, dist[0][0], sum(p for r, p in dist if r <= dist[0][0] + 1e-12), sum(p for r, p in dist if r < TOWER - 1e-12)
tri_rows = []
LAND = [k for k in BY if k != "rock_sea"]
for keys in itertools.combinations(BY, 3):
    e, g, pgood, pbetter = joint(keys); cm = sum(COST[k][0][1] for k in keys); cl = sum(COST[k][0][0] for k in keys); ch = sum(COST[k][0][2] for k in keys)
    tri_rows.append([" + ".join(keys), "research only: includes rock in the sea" if "rock_sea" in keys else "", cl, cm, ch, max(COST[k][1][1] for k in keys), p1(TOWER), p1(g), "%.3f" % pgood, p1(TOWER), "%.3f" % (1 - pbetter), p1(e), "%.2f" % (100 * (TOWER - e)), "%.3f" % (100 * (TOWER - e) / cm)])
tri_rows.sort(key=lambda r: (r[1] != "", -float(r[12]), r[3]))
write("three.csv", ["three_measurements", "note", "cost_musd_low", "cost_musd_mid", "cost_musd_high", "years_if_side_by_side", "best_pct_today_needing_none_of_them", "best_pct_good_case", "chance_of_good_case", "best_pct_bad_case", "chance_of_no_gain",
      "chance_weighted_best_pct", "expected_fall_points", "points_per_musd"], tri_rows)

# ---- inventions: what each block of the mature Texas design is worth, and what it may cost at 3 %
PH = U["DES"]["PH"]; cen = U["fixed"](PH, "central")
ph = lambda **k: U["point"](PH, dict(cen, **k))[0]
WH_TX = 43.1                                            # whole plant allowed in Ector County, $ per yearly t, at $12.9 power all year (limits_t3 spec.csv)
SPL = dict(release=.30, air=.25, compress=.20)          # spec_t3 budget split [A]
INV = [("none: the mature design as it stands", "", "", ph()),
 ("a release step without kiln or fuel, alone, free", cen["Kr"] * cen["sc"], SPL["release"] * WH_TX, ph(Kr=0, gas=0)),
 ("same, kiln kept on gas but its plant free", cen["Kr"] * cen["sc"], SPL["release"] * WH_TX, ph(Kr=0)),
 ("an air contactor that is not a building, alone, free", cen["Kc"], SPL["air"] * WH_TX, ph(Kc=0)),
 ("a store that takes CO2 without a compressor, pipe or wells, alone, free", cen["Kx"] * cen["sc"], SPL["compress"] * WH_TX, ph(Kx=0, put=0)),
 ("release and contactor at the allowed prices, no fuel", "", "", ph(Kc=SPL["air"] * WH_TX, Kr=SPL["release"] * WH_TX / cen["sc"], gas=0)),
 ("release and store at the allowed prices, no fuel, storage $4.3", "", "", ph(Kr=SPL["release"] * WH_TX / cen["sc"], Kx=SPL["compress"] * WH_TX / cen["sc"], gas=0, put=4.3)),
 ("contactor and store at the allowed prices, storage $4.3", "", "", ph(Kc=SPL["air"] * WH_TX, Kx=SPL["compress"] * WH_TX / cen["sc"], put=4.3)),
 ("all three at the allowed prices, no fuel, storage still bought", "", .75 * WH_TX, ph(Kc=SPL["air"] * WH_TX, Kr=SPL["release"] * WH_TX / cen["sc"], Kx=SPL["compress"] * WH_TX / cen["sc"], gas=0)),
 ("all three at the allowed prices, no fuel, storage $4.3", "", .75 * WH_TX, ph(Kc=SPL["air"] * WH_TX, Kr=SPL["release"] * WH_TX / cen["sc"], Kx=SPL["compress"] * WH_TX / cen["sc"], gas=0, put=4.3)),
 ("the same, with power at $12.9 and monitoring $1", "", .75 * WH_TX, ph(Kc=SPL["air"] * WH_TX, Kr=SPL["release"] * WH_TX / cen["sc"], Kx=SPL["compress"] * WH_TX / cen["sc"], gas=0, put=4.3, p=12.9, mrv=1.0))]
# check: the rows above give the release step no energy at all; add it back as electricity [A: 0.25 and 0.5 MWh per t]
ALL = dict(Kc=SPL["air"] * WH_TX, Kr=SPL["release"] * WH_TX / cen["sc"], Kx=SPL["compress"] * WH_TX / cen["sc"], gas=0, put=4.3)
for mwh in (.25, .5):
    INV.append(("all three, storage $4.3, release drawing %.2f MWh of power a tonne at $35" % mwh, "", .75 * WH_TX, ph(**ALL, el=cen["el"] + 1000 * mwh)))
INV.append(("all three, storage $4.3, release drawing 0.25 MWh, power $12.9, monitoring $1", "", .75 * WH_TX, ph(**ALL, el=cen["el"] + 250, p=12.9, mrv=1.0)))
write("inventions.csv", ["invention_on_the_mature_Texas_design", "block_costs_usd_per_yearly_t", "may_cost_usd_per_yearly_t", "times_cheaper", "cost_left_usd", "pct_of_C0"],
      [[a_, s3(b_), s3(c_), s3(b_ / c_) if b_ != "" else "", s3(d_), p1(d_ / C0["permian"][0])] for a_, b_, c_, d_ in INV])

# ---- what the deciding number must become
def tail_cost(g): l_, n_, _ = M["tail"](**dict(M["T_FLOOR"], gain_till=g)); return sum(l_.values()) / n_
g1, g2 = 15., 150.
for _ in range(60):
    gm = (g1 + g2) / 2; g1, g2 = (gm, g2) if tail_cost(gm) > .03 * 415 else (g1, gm)
def d1_at(u):
    f_ = {k: v_[1] for k, v_ in D["d1_inputs"]("gulf").items()}; f_.update(u=.9, upt=u); y_, nf_, _ = D["d1"]("gulf", f_); return sum(y_.values()) / nf_
sea_need = d_["rock"] / (.03 * 799)
SIT = note_rows("target3", "situations.csv")
def st(place, design):
    r = [x for x in SIT if place in x["place"] and x["best_design"].startswith(design)][0]
    return [r[k] for k in ("floor_pct", "works_first_pct", "works_mature_pct", "expected_first_pct", "expected_mature_pct")]
kr_ = {r["maturity"].split(",")[1].split()[0]: r for r in note_rows("korea_t3") if r["design"].startswith("K1:")}
seaR = [r for r in note_rows("rock_sea_t3", "results.csv") if r["place"] == "Norway" and r["design"].startswith("fine rock")][0]
pc = lambda x: "%.1f" % (100 * float(x))
korea5 = [pc(kr_["mature"]["ratio_floor"]), pc(kr_["first"]["ratio_works"]), pc(kr_["mature"]["ratio_works"]), pc(kr_["first"]["ratio_expected"]), pc(kr_["mature"]["ratio_expected"])]
sea5 = [seaR[k] for k in ("floor_pct", "works_first_pct", "works_mature_pct", "expected_first_pct", "expected_mature_pct")]
des5 = st("Gulf coast of Saudi", "D1"); des5[4] = p1(d0["mature"] / 549)
SHEET = [
 ("geothermal basalt", "Hellisheidi, Iceland", "iceland", "nets wetted with an amino-acid salt stand in the wind; rejected geothermal brine drives the CO2 off; it is pressed to 25 bar and dissolved in water already going back into basalt",
  st("Hellisheidi", "wet-net"), "installed plant, $ per yearly tonne", 778, 97.03, "spec_t3 deciding.csv", "yes, just: the materials floor is about $100-170; the other yearly lines must also fall from $112 to $18 a tonne", "geothermal operator with a CO2 reinjection line, plus a solvent laboratory"),
 ("Texas and the Gulf coast", "Ector County, Texas", "texas", "five million tonnes a year on one site: potassium hydroxide absorbs, one gas-fired kiln island releases, shared pipeline and wells bury",
  st("Ector County", "PH"), "installed plant, $ per yearly tonne", cen["Kc"] + (cen["Kr"] + cen["Kx"]) * cen["sc"], WH_TX, "gulf_t3; limits_t3 spec.csv", "yes, but only with power near $13 per MWh all year, which no named place offers", "the plant's owner, an independent auditor, the regulator that receives the storage reports"),
 ("Korea", "Ulsan and Pohang", "korea", "the same hydroxide complex, built in Korea on imported gas, with one shared offshore trunk line and wells",
  korea5, "transport and storage, $ per net tonne", 157, 9.6, "korea_t3 cost_tree.csv", "yes: a price and a missing store, not physics; plant capital must fall too", "the state oil company, the industry ministry, the geological survey"),
 ("cold and windy", "Becancour, Quebec", "cold", "amine-fibre frames stand in the wind without fans; waste heat from a smelter or refinery releases the CO2",
  st("Becancour", "WH"), "installed plant, $ per yearly tonne", W["DS"]["WH"]["Kc"][1] + W["DS"]["WH"]["Kr"][1] + W["DS"]["WH"]["Kx"][1], 151, "cold_wind_t3 inputs; spec_t3 budget.csv", "yes, just; $60 storage would also have to fall to about $4", "a works with waste heat, a contactor maker, an existing test site in Alberta"),
 ("hot desert", "Gulf coast of Saudi Arabia and the Emirates", "desert", "magnesia in thin stirred beds on open ground takes CO2 from the wind; a solar calciner releases it by day",
  des5, "CO2 taken up, kg per m2 of bed a year", 15, None, "desert_t3", "the rate needed has no answer: at %s the design still costs %s %% of today's with middle inputs elsewhere, and its floor is 7.6 %%" % ("160", p1(d1_at(160) / 549)), "a desert university with open land"),
 ("humid tropics", "Sao Paulo state, Brazil", "tropics", "waste fines from basalt quarries spread on farmland with the farmer's liming pass; rain and roots dissolve them and rivers carry the carbon to the sea",
  st("Sao Paulo", "B quarry"), "net t CO2 per tonne of rock", .12, .39, "mineral_t3", "doubtful: 0.39 is at or beyond what basalt holds", "a national farm research agency, a rock supplier, a river laboratory"),
 ("the coast", "Tufts Cove, Halifax", "coast", "bulk by-product magnesia instead of bags, fed into a power-station outfall, with monitoring shared over several outfalls",
  st("Tufts Cove", "M"), "magnesia, $ per tonne delivered", 250, 12.8, "ocean_t3", "physics yes, price no: freight alone exceeds it", "the operating project and its shippers"),
 ("rock on land", "Mount Keith type tailings, Western Australia", "rock_land", "a light self-driving machine turns drained nickel-mine tailings some 20 times a year and the mine lays them thinner",
  st("Mount Keith tailings", "T"), "extra CO2, t per hectare a year", 15, g2, "mineral_t3; solved here with all else at its floor", "not shown: the study's ceiling for daily churning is 57", "a working nickel mine with brucite in its tailings, and a university"),
 ("rock in the sea (research only)", "Aheim and the Norwegian shelf", "rock_sea", "nearly pure olivine ground to 5 micrometres and spread thin on an open shelf",
  sea5, "net t CO2 per tonne of rock, waiting charged", d_["net"], sea_need, "rock_sea_t3; solved here at its if-it-works rock cost", "no, not by uptake alone: pure olivine gives about 0.97 before any waiting; rock and measuring must get cheaper too", "a marine institute with a research permit under the sea-dumping treaty"),
]
def res_ratio(note, col, **want):
    return [float(r[col]) for r in note_rows(note) if all(r[k].startswith(want[k]) for k in want)][0]
sh = []
for name, place, key, design, r5, dec, now, need, src, phys, who in SHEET:
    c = BY[key]; (cl, cm, ch), (yl, ym, yh), basis = COST[key]; w_ = {x[0]: x for x in c["rows"]}
    sh.append([name, place, design, s3(c["c0"]), s3(.03 * c["c0"])] + r5 + [dec, s3(float(now)), s3(need) if need else "none", s3(now / need if "$" in dec else need / now) if need else "none", src, phys, c["name"], "%s (%s-%s)" % (cm, cl, ch), "%s (%s-%s)" % (ym, yl, yh), who,
               p1(w_["good"][3] / c["c0"]), p1(w_["middle"][3] / c["c0"]), p1(w_["bad"][3] / c["c0"]), "no design, if it works or expected"])
# check: designs without a sheet of their own, from their notes' ratios.csv (percent of the C0 named)
def extra(name, place, note, c0, who_, **want):
    rows_ = [r for r in note_rows(note) if all(want[k] in r[k] for k in want)]
    m = [r for r in rows_ if "first" not in r["maturity"]]; f = [r for r in rows_ if "first" in r["maturity"]]
    g = lambda rr, k: "%.1f" % (100 * float(rr[0][k]) / c0) if rr else ""
    sh.append([name, place, who_, s3(c0), s3(.03 * c0), g(rows_, "floor"), g(f, "if_it_works"), g(m, "if_it_works"), g(f, "expected"), g(m, "expected")] + [""] * 13 + ["no design, if it works or expected"])
extra("cheap construction (no sheet: checked after this note was begun)", "Ordos, Inner Mongolia", "china_t3", 661., "factory-made solid-sorbent modules (china_t3 CF)", design="CF:")
extra("peridotite on land (no sheet)", "Hajar mountains, Oman", "mineral_t3", 573., "quarry fines spread thin (mineral_t3 P); its one figure is a first programme", design="P existing")
extra("asbestos-residue heap (no sheet)", "Thetford Mines, Quebec", "spec_t3", 1010., "air blown into an existing heap (spec_t3 A)", design="breathing heap")
# check: today's lowest expected figures in the study (sea routes excluded), before any test
today = [("spec_t3 heap, mature", res_ratio("spec_t3", "ratio_expected", design="breathing heap", maturity="mature"), "core step assumed to work"),
         ("mineral_t3 tilled tailings, of the route's own cost", res_ratio("mineral_t3", "ratio_expected", situation="Ultramafic"), "failures counted"),
         ("geo_basalt_t3 tower, Iceland, mature", TOWER, "mature"), ("gulf_t3 PH, Texas, mature", cell("gulf_t3", "results.csv", "expected_nth", design="PH") / C0["permian"][0], "mature"),
         ("mineral_t3 peridotite, of a machine there", cell("mineral_t3", "ratios.csv", "expected", design="P existing quarry fines, spread") / 573, "failures counted")]
write("today.csv", ["design", "expected_pct_of_C0", "what_the_figure_assumes"], [[a_, p1(b_), c_] for a_, b_, c_ in sorted(today, key=lambda x: x[1])])
write("sheets.csv", ["situation", "place", "best_design", "todays_cost_usd", "target_3pct_usd", "floor_pct", "works_first_pct", "works_mature_pct", "expected_first_pct", "expected_mature_pct", "deciding_number", "value_now", "value_needed_for_3pct", "times_better_needed", "source_note",
      "does_physics_allow_it", "first_measurement", "cost_musd_mid_range", "years_mid_range", "who_could_do_it", "expected_mature_pct_if_good", "if_middle", "if_bad", "meets_3pct"], sh)

led = []
for c in CASES:
    for lab, p, val, mat, first, best in c["rows"]:
        if mat == INF: continue
        led.append(["roadmap (T3), " + c["key"], "expected (E20), mature, if the first measurement reads %s and the step is allowed" % lab, "AI calculation", 2025, "", "", s3(mat), "", "A" if c["key"] != "tropics" else "A (if the bicarbonate reaches the sea)", "",
                    "as the sibling note", ("PAPER CASE: " if mat <= 100 else "") + "nothing built or measured; cost of the measurement not included", c["unit"], "sources.csv", "N,D,A"])
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)

if __name__ == "__main__":
    for f in ("three.csv", "inventions.csv", "sheets.csv"):
        print("==", f)
        with open(os.path.join(HERE, f)) as h_: print("".join(h_.readlines()[:14]))
