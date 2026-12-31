#!/usr/bin/env python3
"""Learning buy-down of a capture machine with underground storage (class A), E20 rules.
Standard library, deterministic (seed 20261231), no network. Writes every CSV in this folder.
2025 USD per net tonne, capital at 7.5 % a year, no credits or revenue.
Tags: S source opened 1 Jan 2027, D derived (here or in a sibling note), A assumed, U unverified.
AI desk model; nothing measured by us; no expert review."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N_PLANT, N_WORLD = 20261231, 200_000, 20_000
CRF = 0.075
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
LIFE = 25                    # years of operation per plant, as in machines_e20
OP19 = 128.893 / 103.979

def sibling():
    for p in ("..", os.path.join("..", "..", "..", "..", "projects", "carbon-capture", "routes")):
        q = os.path.join(HERE, p, "machines_e20", "inputs.csv")
        if os.path.exists(q):
            return q
    raise SystemExit("machines_e20/inputs.csv not found")

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def sig(x, n=3):
    if x is None or x == math.inf:
        return "not reached"
    if x == 0:
        return "0"
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return str(int(v)) if v == int(v) else str(v)

# ---------------------------------------------------------------- first-plant draws, identical to machines_e20
SPEC = {"hyd": {}, "sor": {}}
with open(sibling(), newline="") as f:
    for r in csv.DictReader(f):
        if r["case"].startswith("first plant today") and not r["input"].startswith("chance"):
            SPEC["hyd" if "hydroxide" in r["case"] else "sor"][r["input"]] = tuple(float(r[c]) for c in ("low", "mode", "high"))
P0, PINF = 0.15, 0.02        # chance of never running, first and mature plant [A, from machines_e20]
LOAD = {"K": 1, "delay": 1, "u": -1, "emult": 1}

def inv_tri(p, lo, mode, hi):
    f = (mode - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (mode - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - mode))

def draws(spec):
    rng, out, a = random.Random(SEED), [], math.sqrt(0.5)
    for _ in range(N_PLANT):
        z, d = rng.gauss(0, 1), {}
        for k, v in spec.items():
            p = 0.5 * (1 + math.erf((a * LOAD[k] * z + a * rng.gauss(0, 1)) / math.sqrt(2))) if k in LOAD else rng.random()
            d[k] = inv_tri(p, *v)
        d["dead"], d["spent"] = rng.random() < P0, inv_tri(rng.random(), 0.5, 1.0, 1.0001)
        out.append(d)
    return out

CAPF = (1 + IDC) * (CRF + 0.10 * SFF)

def moments(ds):
    """Means that make expected cost and tonnes exact for any learning state (the plant model is a polynomial)."""
    t = dict.fromkeys("K Kd omK u e me ue ume x ux ch chu mr mru c cm cu cum m um spent".split(), 0.0)
    for d in ds:
        K, u, m, c = d["K"], d["u"], d["emult"], d["carbon"]
        e = 5.25 * d["gas"] + 0.194 * d["power"]          # $ per gross t at design energy use
        o = m - 1
        for k, v in (("K", K), ("Kd", K * d["delay"]), ("omK", d["om"] * K), ("u", u), ("e", e), ("me", o * e), ("ue", u * e),
                     ("ume", u * o * e), ("x", d["extra"]), ("ux", u * d["extra"]), ("ch", d["chain"]), ("chu", d["chain"] * u),
                     ("mr", d["mrv"]), ("c", c), ("cm", c * o), ("cu", c * u), ("cum", c * u * o), ("m", o), ("um", u * o),
                     ("spent", d["spent"])):
            t[k] += v
    return {k: v / len(ds) for k, v in t.items()}

PARTS = ["capital", "failed plants' capital", "upkeep, labor, tax", "energy", "make-up chemicals", "transport and storage", "monitoring and registry"]
KEEP_MIN_E, CH_MIN = 0.6, 0.5

def plant(M, k, w, pw=1.0):
    """Expected yearly cost by part and net t, per t/yr of nameplate, after k doublings in learning world w."""
    fK = max(w["Kfl"] / M["K"], (1 - w["LK"]) ** k)
    fe = max(KEEP_MIN_E, (1 - w["LO"]) ** k)              # energy use: 20 % second-law limit [S, Young] is about 0.6 of today
    fo = (1 - w["LO"]) ** k
    fs = max(CH_MIN, (1 - w["LS"]) ** k)
    g = (1 - w["r"]) ** k                                 # share of the reliability gap still open
    U = w["uinf"]
    dead = PINF + (P0 - PINF) * g
    cap = CAPF * fK * (M["K"] + 0.0556 * g * M["Kd"])
    U1 = (1 - g) * U
    en = fe * ((g * M["ue"] + U1 * M["e"]) + g * (g * M["ume"] + U1 * M["me"]))
    ex = fo * (g * M["ux"] + U1 * M["x"])
    u = g * M["u"] + U1
    ch = fs * (0.6 * M["ch"] + 0.4 * (g * M["chu"] + U1 * M["ch"]))
    # net factor = 1 - 0.06 m - (0.194 m + 0.10) carbon, with m = fe (1 + g o)
    um = fe * (u + g * (g * M["um"] + U1 * M["m"]))
    ucm = fe * ((g * M["cu"] + U1 * M["c"]) + g * (g * M["cum"] + U1 * M["cm"]))
    net = u - 0.06 * um - 0.194 * ucm - 0.10 * (g * M["cu"] + U1 * M["c"])
    a = 1 - dead
    parts = [a * cap, dead * cap * M["spent"], a * fK * M["omK"], a * en * pw, a * ex, a * ch, a * fs * M["mr"] * net]
    return parts, a * net

# ---------------------------------------------------------------- learning worlds
RATES = {
 "LK": (0.02, 0.08, 0.15), "LO": (0.0, 0.025, 0.05), "LS": (0.0, 0.0, 0.025), "r": (0.05, 0.20, 0.50),
 "uinf": (0.60, 0.85, 0.92), "Kfl": (200, 400, 850)}
rng = random.Random(SEED + 7)
def tri(v):
    return inv_tri(rng.random(), *v) if v[1] > v[0] else v[2] - math.sqrt((1 - rng.random())) * (v[2] - v[0])
WORLDS = [{k: tri(v) for k, v in RATES.items()} for _ in range(N_WORLD)]
MEAN = {k: sum(w[k] for w in WORLDS) / N_WORLD for k in RATES}

Q0, PLANT_MT = 0.55, 0.5     # Mt/y nameplate today [A: counts STRATOS, which has stored nothing; sum from machines_e20]; plant size
QPIPE, T35 = 4.5, 9.0        # BNEF pipeline by end 2035 [S]
G = math.log(QPIPE / Q0) / T35
STEP, KMAX = 0.5, 14.0       # half doublings; 14 doublings = 9 Gt/y nameplate, taken as the practical limit [A]
KS = [i * STEP for i in range(int(KMAX / STEP) + 1)]
T0 = 2027.0
yr = lambda y: "not reached" if y == math.inf else "after 2200" if y > 2200 else str(int(round(y)))
def year(k, mode):
    q = Q0 * 2 ** k
    if k == 0:
        return T0
    t = (math.log(q / Q0) / G if mode == "pipeline" else math.log(1 + (q / Q0 - 1) / 10) / G if mode == "tenfold" else (q - Q0) / ((QPIPE - Q0) / T35))
    return T0 + t + 1        # one year of running before anyone learns from it [A]

def cross(cs, target):
    """first k at which cs <= target, linear between grid points."""
    if cs[0] <= target:
        return 0.0
    for i in range(1, len(cs)):
        if cs[i] <= target:
            return KS[i - 1] + STEP * (cs[i - 1] - target) / (cs[i - 1] - cs[i])
    return math.inf

def bill(C, T, k, ref):
    """Mt lifetime net, $bn total, $bn above ref, for plants built between today and k doublings; mid-step vintage costs."""
    tot = net = above = 0.0
    for i in range(1, len(KS)):
        lo, hi = KS[i - 1], min(KS[i], k)
        if hi <= lo:
            break
        dq = Q0 * (2 ** hi - 2 ** lo)
        c, n = (C[i - 1] + C[i]) / 2, (T[i - 1] + T[i]) / 2
        tot += LIFE * dq * c / 1000
        net += LIFE * dq * n
        above += max(0.0, LIFE * dq * (c - ref * n)) / 1000
    return net, tot, above

def path(M, worlds, pw=1.0):
    CT = []
    for w in worlds:
        C, T = [], []
        for k in KS:
            p, n = plant(M, k, w, pw)
            C.append(sum(p)); T.append(n)
        CT.append((C, T))
    n = len(worlds)
    return CT, [sum(c[0][i] for c in CT) / n for i in range(len(KS))], [sum(c[1][i] for c in CT) / n for i in range(len(KS))]

def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(p * len(v)))]

DS = draws(SPEC["hyd"])
M = moments(DS)
CT, EC, ET = path(M, WORLDS)
EXP = [c / t for c, t in zip(EC, ET)]
assert abs(EXP[0] - 916) < 4, EXP[0]
RATIOS = [[c / t for c, t in zip(C, T)] for C, T in CT]

rows = []
for i, k in enumerate(KS):
    if k == int(k):
        col = [r[i] for r in RATIOS]
        q = Q0 * 2 ** k
        n, tot, a100 = bill(EC, ET, k, 100)
        a20 = bill(EC, ET, k, 20)[2]
        rows.append([int(k), sig(q), sig((q - Q0) / PLANT_MT) if k else 0, sig(EXP[i]), sig(pct(col, .1)), sig(pct(col, .9))] +
                    [yr(year(k, m)) for m in ("pipeline", "tenfold", "constant")] +
                    [sig(n) if k else 0, sig(tot) if k else 0, sig(a100) if k else 0, sig(a20) if k else 0, sig(1000 * tot / n) if k else ""])
write("path.csv", ["doublings", "cumulative_nameplate_mt_per_yr", "new_plants_of_500kt", "expected_cost", "p10_over_learning", "p90_over_learning",
                   "year_ordered_pipeline_growth", "year_ordered_tenfold", "year_ordered_constant_build", "lifetime_net_mt_of_plants_built",
                   "total_spend_usd_bn", "spend_above_100_usd_bn", "spend_above_20_usd_bn", "average_usd_per_net_t_on_the_way"], rows)

TARGETS = [500, 289, 200, 100, 50, 20]
res, HIT = [], {}
for t in TARGETS:
    k = cross(EXP, t)
    ks = [cross(r, t) for r in RATIOS]
    miss = sum(1 for x in ks if x == math.inf) / N_WORLD
    row = [t, sig(k), sig(pct(ks, .5)), sig(pct(ks, .1)), sig(pct(ks, .9)), "%.2f" % miss]
    if k < math.inf:
        q = Q0 * 2 ** k
        net, tot, a100 = bill(EC, ET, k, 100)
        a20 = bill(EC, ET, k, 20)[2]
        HIT[t] = k
    else:
        q = None
    kk = [(CT[j], x) for j, x in enumerate(ks)]
    b100 = [bill(c[0], c[1], x, 100)[2] if x < math.inf else math.inf for c, x in kk]
    b20 = [bill(c[0], c[1], x, 20)[2] if x < math.inf else math.inf for c, x in kk]
    if q:
        row += [sig(q), sig((q - Q0) / PLANT_MT)] + [yr(year(k, m)) for m in ("pipeline", "tenfold", "constant")]
        row += [sig(net), sig(tot), sig(a100), sig(pct(b100, .1)), sig(pct(b100, .9)), sig(a20), sig(pct(b20, .1)), sig(pct(b20, .9)), sig(1000 * tot / net)]
    else:
        row += ["not reached"] * 5 + ["", "", "", sig(pct(b100, .1)), sig(pct(b100, .9)), "", sig(pct(b20, .1)), sig(pct(b20, .9)), ""]
    res.append(["buy-down"] + row)
RH = ["block", "target_or_case", "doublings_expected_path", "doublings_median_draw", "doublings_p10", "doublings_p90", "share_of_learning_draws_not_reaching_by_14_doublings", "cumulative_nameplate_mt_per_yr",
      "new_plants_of_500kt", "year_pipeline_growth", "year_tenfold", "year_constant_build", "lifetime_net_mt", "total_spend_usd_bn",
      "above_100_usd_bn", "above_100_p10", "above_100_p90", "above_20_usd_bn", "above_20_p10", "above_20_p90", "average_usd_per_net_t"]

# ---------------------------------------------------------------- levers and branches
def quick(label, M2, change, pw=1.0, block="lever"):
    ws = [dict(w, **change) for w in WORLDS[:4000]]
    _, C, T = path(M2, ws, pw)
    e = [c / t for c, t in zip(C, T)]
    out = [block, label, "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""]
    r = {"label": label, "today": e[0], "k5": e[10]}
    for t in (500, 289, 200, 100):
        k = cross(e, t)
        r[t] = (k, year(k, "pipeline") if k < math.inf else math.inf, year(k, "tenfold") if k < math.inf else math.inf,
                bill(C, T, k, 100)[2] if k < math.inf else math.inf)
    return r
def respec(**ch):
    return moments(draws(dict(SPEC["hyd"], **ch)))
LEV = [quick("base", M, {}),
       quick("reliability: half of the remaining gap closed per doubling (0.50, not about 0.25)", M, {"r": 0.50}),
       quick("modular units: capital learns 15 % per doubling, same starting capital", M, {"LK": 0.15}),
       quick("energy at half price from today", M, {}, 0.5),
       quick("make-up chemicals halved (hydroxide's equivalent of sorbent life)", dict(M, x=M["x"] / 2, ux=M["ux"] / 2), {}),
       quick("reliability gap closed almost at once (0.95 per doubling, upper bound)", M, {"r": 0.95}),
       quick("next plants cost 25 % less to build ($2,350 per yearly tonne, not 3,130)", dict(M, **{k: M[k] * 0.75 for k in ("K", "Kd", "omK")}), {}),
       quick("all at once: reliability 0.50, capital 15 %, half-price energy, half the chemicals, storage 2.5 %, energy use 5 %",
             dict(M, x=M["x"] / 2, ux=M["ux"] / 2), {"r": 0.50, "LK": 0.15, "LS": 0.025, "LO": 0.05}, 0.5),
       quick("reliability never improves", M, {"r": 0.0}),
       quick("capital learns 5 % only", M, {"LK": 0.05})]
hi = moments([d for d in DS if d["u"] >= 0.75]); lo = moments([d for d in DS if d["u"] <= 0.50])
LEV += [quick("fast branch: next plants hold 75 % of nameplate or more; gap closes 0.35 per doubling", hi, {"r": 0.35}, block="branch"),
        quick("slow branch: next plants hold 50 % or less; gap closes 0.10 per doubling", lo, {"r": 0.10}, block="branch")]
for label, sel in (("fast branch, output information only (capital not re-drawn)", [d["u"] for d in DS if d["u"] >= 0.75]),
                   ("slow branch, output information only (capital not re-drawn)", [d["u"] for d in DS if d["u"] <= 0.50])):
    LEV.append(quick(label, moments([dict(d, u=sel[i % len(sel)]) for i, d in enumerate(DS)]), {"r": 0.35 if label.startswith("fast") else 0.10}, block="branch"))
shares = (sum(d["u"] >= 0.75 for d in DS) / N_PLANT, sum(d["u"] <= 0.50 for d in DS) / N_PLANT)

write("levers.csv", ["change", "expected_today", "expected_after_5_doublings"] + [c % t for t in (500, 289, 200, 100) for c in
      ("doublings_to_%d", "year_pipeline_to_%d", "year_tenfold_to_%d", "above_100_usd_bn_to_%d")],
      [[r["label"], sig(r["today"]), sig(r["k5"])] + [x for t in (500, 289, 200, 100) for x in (sig(r[t][0]), yr(r[t][1]), yr(r[t][2]), sig(r[t][3]))] for r in LEV])

# solid-sorbent plant: value of longer sorbent life today
def sor(ds, kgf=1.0):
    C = T = 0.0
    for d in ds:
        cap = d["K"] * CAPF * (1 + 0.0556 * d["delay"])
        if d["dead"]:
            C += cap * d["spent"]; continue
        u, mwh, pr = d["u"], 0.878 * d["emult"], d["price"] * OP19
        net = u * (0.95 - mwh * d["carbon"])
        C += cap + d["om"] * d["K"] + u * (mwh * d["power"] + kgf * d["kg"] * pr) + 1000 / (1.2 * 0.0440095 * 8000) * pr * CRF + d["chain"] * (0.6 + 0.4 * u) + d["mrv"] * net
        T += net
    return C / T
SD = draws(SPEC["sor"])
s1, s2 = sor(SD), sor(SD, 0.5)
assert abs(s1 - 2420) < 10, s1

# ---------------------------------------------------------------- parts
def table_parts(k):
    s = [0.0] * len(PARTS); T = 0.0
    for w in WORLDS[:4000]:
        p, n = plant(M, k, w)
        s = [a + b for a, b in zip(s, p)]; T += n
    return [x / T for x in s]
P = [table_parts(k) for k in (0, 5, 10, 14)]
INFO = {
 "capital": ("falls 2 / 8 / 15 % per doubling", "S,A", "choice is judgment; read: 5-15 % for this design (Young 2023, Table 3), 2-8 % for 89 % of first-plant cost (Sievert 2024); never observed for air capture", "K, delay"),
 "failed plants' capital": ("chance 15 % to 2 %; gap closes 5 / 20 / 50 % per doubling", "A", "start and end values from machines_e20; pace assumed", "chance never reaches steady operation"),
 "upkeep, labor, tax": ("share of capital constant, so falls with capital", "S,A", "4 % of capital a year; process-industry maintenance alone 1.5-6.3 %, average 4.5 % (idcon)", "om"),
 "energy": ("design use 0 / 2.5 / 5 % per doubling, floor 0.6; overrun closes with reliability; price does not learn", "S,A", "read: variable operating cost 0-5 % (Young, Sievert), 20 % second-law limit (Young)", "emult, gas, power, carbon"),
 "make-up chemicals": ("0 / 2.5 / 5 % per doubling", "S,A", "same sources", "extra"),
 "transport and storage": ("0 / 0 / 2.5 % per doubling", "A", "hub_e20 and ancillary: falls with site size, no learning rate read", "chain"),
 "monitoring and registry": ("0 / 0 / 2.5 % per doubling", "A", "published fees fall with volume, not experience", "mrv")}
prow = [[p, sig(P[0][i]), "%.0f%%" % (100 * P[0][i] / sum(P[0])), sig(P[1][i]), sig(P[2][i]), sig(P[3][i])] + list(INFO[p]) for i, p in enumerate(PARTS)]
prow.append(["total", sig(sum(P[0])), "100%", sig(sum(P[1])), sig(sum(P[2])), sig(sum(P[3])), "", "", "", ""])
prow.append(["share of nameplate delivered (not a cost)", "%.2f" % M["u"], "", "", "", "", "gap to 0.60 / 0.85 / 0.92 closes 5 / 20 / 50 % per doubling", "S,A", "end range from RAND 1981: solids plants 49 %, gas and liquid plants 84 %, no-new-step plants 94 %; pace assumed", "u"])
prow.append(["net factor (not a cost)", "%.2f" % (plant(M, 0, MEAN)[1] / (0.85 * M["u"])), "", "", "", "", "follows energy use; grid carbon held", "D,A", "machines_e20 formula", "emult, carbon"])
write("parts.csv", ["part", "today_usd_per_net_t", "share_today", "after_5_doublings", "after_10_doublings", "after_14_doublings", "learning_assumed_low_mode_high", "tag", "evidence", "machines_e20_inputs_csv_cell"], prow)

# read ramp-up record
RAMP = [
 ("44 pioneer process plants (RAND 1981)", "months 1-3", "about 0.40", "S", "rand1981"), ("same", "months 7-9", "about 0.63", "S", "rand1981"),
 ("same, 15 plants handling solids", "months 7-12", "0.49", "S", "rand1981"), ("same, 28 gas and liquid plants", "months 7-12", "0.84", "S", "rand1981"),
 ("same, 9 plants with no new step", "months 7-12", "0.94", "S", "rand1981"), ("same, plants with one or more new steps", "months 7-12", "0.66", "S", "rand1981"),
 ("Petra Nova, flue gas", "years 1-3 average", "%.2f" % (3.54e6 / (4700 * 365 * 3)), "D on S", "petranova"),
 ] + [("Boundary Dam 3, flue gas, 1 Mt/y design", "year %d (%d)" % (y - 2014, y), "%.2f" % (v / 1e6), "S (compiled by a commenter from operator reports)", "bd3_table")
      for y, v in ((2016, 792500), (2017, 506848), (2019, 616119), (2020, 729092), (2021, 442126), (2022, 749035))] + [
 ("same", "year 10 (2024)", "0.85", "S operator", "bd3_2024"),
 ("Mammoth, air", "year 1-2 (first half 2025, times 2)", "%.3f of 36,000 gross" % (238 / 36000), "D", "machines_e20"),
 ("same", "year 3 (first half 2026, times 2)", "%.3f of 36,000 gross; %.2f of the installed units' net design" % (1350 / 36000, 1350 / (21000 * 12 / 72)), "D", "machines_e20")]

# ---------------------------------------------------------------- floor
FL = {"eff": (0.13, 0.20, 0.40), "price": (20, 35, 60), "store": (5.2, 9.8, 12.7), "mrv": (1.9, 2.7, 4.4), "K": (200, 400, 850), "up": (0.02, 0.025, 0.045)}
WMIN = 122 + 78              # kWh/t, capture to 1 bar plus compression to 15 MPa, reversible [D, levers/learning]
def floor(d, u=0.90, nf=0.95):
    c = [WMIN / d["eff"] / 1000 * d["price"], d["store"], d["mrv"], d["K"] * CAPF / u, d["K"] * d["up"] / u]
    return [x / nf for x in c]
best = {k: (v[2] if k == "eff" else v[0]) for k, v in FL.items()}
worst = {k: (v[0] if k == "eff" else v[2]) for k, v in FL.items()}
mode = {k: v[1] for k, v in FL.items()}
rng = random.Random(SEED + 9)
fd = [floor({k: tri(v) for k, v in FL.items()}) for _ in range(N_PLANT)]
tot = sorted(sum(x) for x in fd); nocap = sorted(sum(x[:3]) for x in fd)
F = [("energy: 200 kWh/t reversible, 13 / 20 / 40 % efficient, $20 / 35 / 60 per clean MWh", "D,A"), ("pipeline and storage", "D"), ("monitoring and registry", "D"),
     ("residual plant capital, $200 / 400 / 850 per yearly tonne", "A"), ("upkeep at 2 / 2.5 / 4.5 % of it a year", "S,A")]
a, b, c = floor(best), floor(mode), floor(worst)
frow = [[n, sig(a[i]), sig(b[i]), sig(c[i]), sig(sum(x[i] for x in fd) / N_PLANT), "", "", t] for i, (n, t) in enumerate(F)]
frow.append(["floor with no plant at all (first three lines)", sig(sum(a[:3])), sig(sum(b[:3])), sig(sum(c[:3])), sig(sum(nocap) / N_PLANT), sig(pct(nocap, .1)), sig(pct(nocap, .9)), "D"])
frow.append(["floor with a residual plant", sig(sum(a)), sig(sum(b)), sig(sum(c)), sig(sum(tot) / N_PLANT), sig(pct(tot, .1)), sig(pct(tot, .9)), "D"])
for t in (20, 50, 100):
    frow.append(["share of floor draws at or below $%d: no plant / residual plant" % t, "", "", "", "%.3f / %.3f" % (sum(x <= t for x in nocap) / N_PLANT, sum(x <= t for x in tot) / N_PLANT), "", "", "D"])
write("floor.csv", ["line", "every_input_best", "middle", "every_input_worst", "mean", "p10", "p90", "tag"], frow)

# ---------------------------------------------------------------- results
ext = []
def add(block, case, val, note=""):
    ext.append([block, case, val, note])
for r in LEV:
    add("lever or branch", r["label"], "today %s; after 5 doublings %s; to $289: %s doublings, %s / %s, $bn above $100 %s; to $200: %s doublings, %s / %s, $bn above $100 %s" % (
        sig(r["today"]), sig(r["k5"]), sig(r[289][0]), yr(r[289][1]), yr(r[289][2]), sig(r[289][3]), sig(r[200][0]), yr(r[200][1]), yr(r[200][2]), sig(r[200][3])), "years: pipeline / tenfold")
add("lever or branch", "solid-sorbent first plant, sorbent use halved", "%s to %s" % (sig(s1), sig(s2)), "today only")
add("lever or branch", "share of first-plant draws on the fast / slow branch", "%.2f / %.2f" % shares, "machines_e20 distribution [A]")
for t in (289, 100, 50):
    k = HIT.get(t)
    if k is not None:
        for q in (0.05,):
            add("starting-capacity test", "to $%d if experience starts at %.2f Mt/y (running plants only)" % (t, q), "%s Mt/y, above $100: $%s bn" % (sig(q * 2 ** k), sig(bill(EC, ET, k, 100)[2] * q / Q0)), "same doublings; tonnes and dollars scale")
G005 = math.log(QPIPE / 0.05) / T35
for t in (500, 289):
    d2 = HIT[t]
    add("starting-capacity test", "years for $%d if experience starts at 0.05 Mt/y and still reaches 4.5 Mt/y in 2035 (%.0f%% growth a year)" % (t, 100 * (math.exp(G005) - 1)),
        "%s / %s" % (yr(T0 + 1 + d2 * math.log(2) / G005), yr(T0 + 1 + math.log(1 + (2 ** d2 - 1) / 10) / G005)), "pipeline / tenfold; if the growth rate is held at 26 % the years do not change")
add("build rate", "pipeline growth a year", "%.0f%%" % (100 * (math.exp(G) - 1)), "0.55 to 4.5 Mt/y by end 2035")
add("asymptote", "path after 60 doublings, mean / p10 / p90", "", "")
asy = []
AC = AT = 0.0
for w in WORLDS[:4000]:
    p, n = plant(M, 60, w); asy.append(sum(p) / n); AC += sum(p); AT += n
ext[-1][3] = "share of draws ever at or below $100 / $50: %.2f / %.2f" % (sum(x <= 100 for x in asy) / len(asy), sum(x <= 50 for x in asy) / len(asy))
ext[-1][2] = "%s / %s / %s" % (sig(AC / AT), sig(pct(asy, .1)), sig(pct(asy, .9)))
for r in RAMP:
    add("ramp-up record", r[0] + ", " + r[1], r[2], r[3] + "; " + r[4])
write("results.csv", RH + ["note"], [r + [""] for r in res] + [[x[0], x[1], x[2]] + [""] * 18 + [x[3]] for x in ext])

# ---------------------------------------------------------------- ledger
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
        "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
ROUTE = "capture machine with underground storage (class A)"
INC = "capital at 7.5 %, construction interest, delay, failed plants, upkeep, tax, energy, chemicals, compression, pipeline, storage, monitoring and registry, decommissioning"
led = []
def L(v, cls, net, low, scale, miss, bind, inc=INC):
    x = float(net)
    led.append([ROUTE, "expected (E20): " + v, cls, 2025, "", "", net, low, "A", scale, inc, ("PAPER CASE: " if x <= 100 or v.startswith("floor") else "") + miss, bind, "machines_e20;levers_learning;young2023;sievert2024;rand1981", "S,D,A"])
for k in (0, 2, 4, 6, 8, 10, 12, 14):
    i = int(k / STEP)
    L("first plant" if k == 0 else "nth plant after %d doublings" % k, "AI simulation" if k == 0 else "AI projection", sig(EXP[i]), sig(pct([r[i] for r in RATIOS], .1)) if k else "578",
      sig(Q0 * 2 ** k * ET[i]) if k else sig(PLANT_MT * ET[0]), ("" if k == 0 else "projection on paper; ") + "no such plant has stored a tonne; learning rates are analogies; pace of reliability gain is assumed; no site",
      "capital and share of nameplate delivered")
L("floor (paper), residual plant", "AI calculation", sig(sum(tot) / N_PLANT), sig(sum(a)), "", "no design, no site; residual capital assumed", "energy and residual capital", "energy, pipeline, storage, monitoring and registry, residual capital, upkeep")
L("floor (paper), no plant capital or upkeep", "AI calculation", sig(sum(nocap) / N_PLANT), sig(sum(a[:3])), "", "capital, upkeep, labor and tax left out on purpose; no design, no site", "energy and storage", "energy, pipeline, storage, monitoring and registry")
write("ledger.csv", HEAD, led)

# ---------------------------------------------------------------- sources
O, X, Z = "opened", "could_not_open", "search summary only"
SRC = [
 ("machines_e20", "../machines_e20/README.md, inputs.csv, machines_e20.py", "first-plant distributions, 0.55 Mt/y start, pipeline reading, Mammoth tonnes", O),
 ("young2023", "https://www.osti.gov/pages/servlets/purl/2424630", "Table 3: capital learning 5/10/15 % KOH-Ca, 10/14/19 and 10/14/18 % others; variable cost 0/2.5/5 %, 20 % second-law limit (re-read by the checker, pdftotext)", O),
 ("sievert2024", "https://www.research-collection.ethz.ch/bitstreams/30b806a3-a7d2-4265-b2ed-d7edeab9911f/download", "novel and non-novel component experience rates, 2.5 % (0-5 %) for common parts and variable cost (re-read by the checker)", O),
 ("levers_learning", "../levers/learning/README.md", "learning rates (Young 2023, Sievert 2024), reversible work 122 and 78 kWh/t", O),
 ("ancillary", "../replication/ancillary/README.md", "storage, pipeline, registry ranges; NETL bare CO2 compression plant", O),
 ("hub_e20", "../hub_e20/README.md and floor.csv", "floor by site size; storage lines", O),
 ("outlook_e20", "../outlook_e20/README.md", "two models' chances, family 1 and row 10", O),
 ("roadmap_frontier", "../roadmap/README.md and ../frontier/README.md", "best-defensible 165 and 184", O),
 ("agenda_e20", "../agenda_e20/README.md", "machine levers", O),
 ("rand1981", "https://www.osti.gov/servlets/purl/6207657", "Merrow, Phillips, Myers 1981, R-2569-DOE, ch. 5, Fig. 5.2, Tables 5.1 and 5.9: share of design capacity after start-up", O),
 ("bd3_table", "https://ww2.arb.ca.gov/system/files/webform/public_comments/4796/BD3%20Annual%20Carbon%20Capture%20to%2003%2031%2023.pdf", "Boundary Dam 3 yearly tonnes; compiled by a public commenter from operator reports; 2018 listed twice, so left out", O),
 ("bd3_2024", "https://saskpower.com/about-us/our-company/blog/2025/bd3-status-update-q4-2024", "848,388 t in 2024, best calendar year (page-reading tool)", O),
 ("petranova", "https://publications.ieaghg.org/insightpapers/2020-IP11%20DOE%20report%20on%20Petra%20Nova.pdf", "3.54 Mt in three years against 4,700 t a day; 85 % capacity factor not met", O),
 ("abdulla2021", "https://climatechangepolicies.legislature.ca.gov/sites/climatechangepolicies.legislature.ca.gov/files/Abdulla_2021_Environ._Res._Lett._16_014036.pdf", "more than 100 of 149 storage projects planned for 2020 ended or put on hold (mostly before building)", O),
 ("socdr3", "https://www.stateofcdr.org/asset/SoCDR-Ed3_Chapter-3_Final.pdf", "59 % of demonstration projects due by 2025 running or under construction; no total air-capture capacity", O),
 ("bnef_pipeline", "https://www.energyconnects.com/news/renewables/2026/september/carbon-removal-pioneer-climeworks-increases-co2-capture-sixfold/", "4.5 Mt/y by 2035, many unlikely to materialize; Mammoth 675 t", O),
 ("idcon", "https://www.idcon.com/?p=504", "maintenance 1.5-6.3 % of replacement value a year, average about 4.5 %", O),
 ("rand3357_page", "https://www.rand.org/pubs/reports/R3357.html", "abstract only: improvement depends on process complexity and on solid, liquid or gas; no rates", O),
 ("cdrfyi", "https://www.cdr.fyi/blog/direct-air-capture-market-snapshot-2025", "1,186 t delivered by mid-2025; no capacity figure", O),
 ("hatch", "https://www.hatch.com/About-Us/Publications/Blogs/2026/04/Part-3-The-Ramp-up-Series-Beyond-the-Curves", "McNulty ramp-up curves described, no numbers", O),
 ("rand3357_pdf", "https://www.rand.org/content/dam/rand/pubs/reports/2006/R3357.pdf", "HTTP 403", X),
 ("iea_dac", "https://www.iea.org/energy-system/carbon-capture-utilisation-and-storage/direct-air-capture", "HTTP 403", X),
 ("quest_cost", "https://open.alberta.ca/dataset/113f470b-7230-408b-a4f6-8e1917f4e608/resource/7083de43-b850-4767-9253-f3fb3ff21ee3/download/quest-annual-status-report-2021-cost-per-tonne.pdf", "HTTP 403; Quest's roughly full output from year one is [U]", X),
 ("doe_dac", "https://www.energy.gov/sites/default/files/2025-01/Direct%20Air%20Capture%20Definition%20and%20Company%20Analysis%20Report.pdf", "HTTP 404", X),
 ("uvic", "https://dspace.library.uvic.ca/items/82636fa6-6f8a-4e60-98b6-5a7c0b2da4b0", "HTTP 403; its 7.8 % second-law efficiency is [U]", X),
 ("house2011", "https://pmc.ncbi.nlm.nih.gov/articles/pmid/22143760", "bot check", X),
 ("irena2024", "https://www.irena.org/News/pressreleases/2025/Jul/91-Percent-of-New-Renewable-Projects-Now-Cheaper-Than-Fossil-Fuels-Alternatives", "HTTP 403; onshore wind $34 and solar $43 per MWh in 2024 are [U]", X),
 ("running_total", "web searches, 1 Jan 2027", "running air-capture capacity: 15,000 and 50,000 t/y claimed by secondary pages, not opened [U]", Z)]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[k, u, w, "2027-01-01", s] for k, u, w, s in SRC])

if __name__ == "__main__":
    for f in ("parts.csv", "path.csv", "results.csv", "levers.csv", "floor.csv"):
        print("==", f)
        with open(os.path.join(HERE, f), newline="") as fh:
            for r in csv.reader(fh):
                print(" | ".join(r))
