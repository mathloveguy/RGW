#!/usr/bin/env python3
"""Cheapest deployment of one-off deep inversion (soil burial). AI desk calculation; nothing measured.
Tonne accounting is that of coverage_e20 (restated here, and checked against its figures): a gain spread
over 20 years, discounted at 7.5 %, only carbon still held at year 30, class C.
Standard library, no network, deterministic. Tags: [S] source read, [D] derived, [A] assumed, [U] search summary only.
Writes inputs.csv, results.csv, gap.csv, levers.csv, monitoring.csv, buried.csv, ledger.csv. sources.csv is by hand."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N, INF = 20261231, 200_000, math.inf
OH_, CO2C, FEE = 1.12, 44.01 / 12.011, 1.08
V = 1 / 1.075
PV20 = sum(V ** y for y in range(1, 21)) / 20

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    if x == 0: return "0"
    d = n - 1 - int(math.floor(math.log10(abs(x)))); v = round(x, d)
    return str(int(v)) if d <= 0 else f"{v:.{d}f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---------------------------------------------------------------- monitoring: sampled paired sites
SD_SITE, HALF, Z90 = 12.0, 2.5, 1.645           # A: spread of the gain between sites, target half-width, t C/ha
PAIRS = math.ceil((Z90 * SD_SITE / HALF) ** 2)  # D
CORES, FIELD, LAB, DEPTHS, TRAVEL = 10, 60, 30, 3, 300   # S 40 field and 30 a test (Australian workbook); 60 for 1 m cores A
ROUND = PAIRS * (CORES * (FIELD + DEPTHS * LAB) + TRAVEL)
PVROUNDS = sum(V ** y for y in (0, 5, 15, 30))
SURVEY_PV = ROUND * PVROUNDS
def survey_per_ha(ha_total): return SURVEY_PV / ha_total

# ---------------------------------------------------------------- inputs: (low, mode, high, favorable end, tag)
NZD15 = .60 * 1.35          # A: exchange and US inflation 2015 to 2025
CASES = {}
CASES["nz"] = dict(name="New Zealand: plough to 30 cm instead of direct drilling at pasture renewal, 15,000 ha a year", cl="C", ha=15000, fail=.45, refuse=.05, study=.2e6, doc=False,
  site="suitable land mapped (2.0-2.6 Mha) and renewal is routine; one 4-year trial gains, one 18-year German experiment does not; no programme",
  p=dict(cost=(round(145 * NZD15), round((395 - 135) * NZD15), 350, -1, "D on S: NZ 2015 plough 145, plough+drill 395, direct drill 135 a ha"),
    yloss=(0, 50, 450, -1, "A on S: first cut about half on deep-ploughed lysimeters (Ireland); recovered within a year"),
    inc=(0, 50, 150, -1, "A, payment for a 30-year promise not to invert again"),
    prog=(20, 50, 120, -1, "A, as coverage_e20"), oh=(1.08, 1.12, 1.2, -1, "A"),
    mrv=(10, 30, 80, -1, "D on S and A: sampled survey (monitoring.csv) plus yearly record checks"),
    fert=(0, 40, 130, -1, "A on S: nutrients per t C stored; NZ report worst case NZD 160, mode assumes most from clover, effluent and soil"),
    gain=(4, 9, 14, 1, "S: model 7.3-12.7 t C/ha in 20 y; one trial 13.9 after 4 y"),
    n2o=(0, .08, .3, -1, "A, as coverage_e20"), base=(0, .1, .3, -1, "A, share that would have ploughed anyway"),
    loss=(.002, .01, .03, -1, "A, yearly"), reinv=(.02, .1, .3, -1, "A, share of land inverted again within 30 y; 0.8 of gain lost")))
CASES["de"] = dict(name="Germany: one contractor pass to 55-90 cm on sandy arable land, 2,000 ha a year", cl="C", ha=2000, fail=.30, refuse=.10, study=.2e6, doc=False,
  site="gain measured on old experiment fields in northern Germany; no programme, no land signed",
  p=dict(cost=(250, 565, 900, -1, "U: Dutch press, about EUR 500 by contractor, 250 self-done (page refused); S: UK over 30 cm GBP 103.72"),
    yloss=(0, 30, 300, -1, "A on S: mean +6 % but about 40 % of trials lost yield"),
    inc=(0, 30, 100, -1, "A"), prog=(20, 50, 120, -1, "A, as coverage_e20"), oh=(1.08, 1.12, 1.2, -1, "A"),
    mrv=(15, 45, 150, -1, "D on S and A: sampled survey over 20,000 ha plus record checks"),
    fert=(0, 80, 250, -1, "A, lime and nutrients a ha, as coverage_e20"),
    gain=(4, 13, 39, 1, "S: 105 against 92 t C/ha, 8 fields, 3 of them sandy (2017); high D on S: 42 % more over 10 fields, 5 sandy (2016), times 92; Thuenen 20-60 in 20 y on sand; low A"),
    n2o=(0, .08, .3, -1, "A"), base=(0, .05, .2, -1, "A, as coverage_e20"), loss=(.002, .01, .03, -1, "A"), reinv=(.01, .05, .2, -1, "A")))
CASES["flip"] = dict(name="New Zealand West Coast: flip podzol pasture 1-3 m, 1,000 ha a year", cl="C", ha=1000, fail=.10, refuse=.50, study=.2e6, doc=True,
  site="about 2,000 ha already flipped; no programme on the remaining land",
  p=dict(cost=(1900, 3500, 7800, -1, "D on S and U, as coverage_e20"), prog=(20, 50, 120, -1, "A"), oh=(1.08, 1.12, 1.2, -1, "A"),
    mrv=(15, 40, 120, -1, "D and A: sampled survey"), gain=(30, 60, 90, 1, "D on S: new topsoil carbon after 20 y is 97 t/ha in all, 72 above the start; burial adds none"),
    stock=(5, 25, 60, -1, "A on S, more cattle, as coverage_e20"), base=(.05, .3, .7, -1, "A, farmers flip unaided"), loss=(.002, .008, .02, -1, "A")))

def year(k, q, failed, refused):
    K = CASES[k]; A = K["ha"]
    if refused: return K["study"], 0.0
    kept = (1 - q["loss"]) ** 30
    if k == "flip":
        g = -q["stock"] if failed else q["gain"] * kept - q["stock"]
        c = (q["cost"] + q["prog"]) * q["oh"] + q["mrv"]
    else:
        g = 0.0 if failed else q["gain"] * (1 - q["n2o"]) * kept * (1 - .8 * q["reinv"])
        per_ha_fert = q["fert"] * q["gain"] * PV20 if k == "nz" else q["fert"]
        c = (q["cost"] + q["yloss"] + q["inc"] + q["prog"]) * q["oh"] + per_ha_fert + q["mrv"]
    t = g * CO2C * PV20 * (1 - q["base"])
    return A * (c + FEE * max(t, 0)), A * t

def point(k, how, override=None):
    q = {n: v[1] if how == "c" else (v[2] if (v[3] > 0) == (how == "b") else v[0]) for n, v in CASES[k]["p"].items()}
    q.update(override or {})
    c, t = year(k, q, False, False); return c / t if t > 0 else INF

def sim(k, fail=None, refuse=None, fix=None, n=N, dist=None):
    rng = random.Random(SEED); K = CASES[k]; P = {**K['p'], **(dist or {})}; C = T = Cb = Tb = 0.0; cs = []
    fail = K["fail"] if fail is None else fail; refuse = K["refuse"] if refuse is None else refuse
    for _ in range(n):
        q = {m: rng.triangular(v[0], v[2], v[1]) for m, v in P.items()}
        q.update(fix or {})
        f, r = rng.random() < fail, rng.random() < refuse
        c, t = year(k, q, f, r); C += c; T += t
        if not r and not f: Cb += c; Tb += t
        cs.append(c / t if t > 0 else INF)
    cs.sort(); le = lambda x: sum(v <= x for v in cs) / n
    return dict(e=C / T if T > 0 else INF, ok=Cb / Tb if Tb > 0 else INF, p10=cs[n // 10], med=cs[n // 2], p90=cs[9 * n // 10],
                none=sum(v == INF for v in cs) / n, l20=le(20), l50=le(50), l100=le(100), t=T / n)
pct = lambda x: f"{100 * x:.1f}%"

# ---------------------------------------------------------------- the coverage_e20 "fit" and "flip" cases restated, for the gap
OLD = {"fit": dict(A=1e4, fail=.30, refuse=.05, study=.2e6, p=dict(plough=(60,130,400,-1), fert=(0,80,250,-1), prog=(20,50,120,-1), mrv=(40,80,200,-1), oh=(1.08,1.12,1.2,-1), gain=(2,10,16,1), n2o=(0,.08,.3,-1), base=(0,.05,.2,-1), loss=(.002,.01,.03,-1))),
       "flip": dict(A=1e3, fail=.10, refuse=.50, study=.2e6, p=dict(flip=(1900,3500,7800,-1), prog=(20,50,120,-1), mrv=(60,120,250,-1), oh=(1.08,1.12,1.2,-1), gain=(40,80,179,1), stock=(5,25,60,-1), base=(.05,.3,.7,-1), loss=(.002,.008,.02,-1)))}
def oyear(k, q, failed, refused):
    K = OLD[k]
    if refused: return K["study"], 0.0
    c = ((q["plough"] + q["fert"] if k == "fit" else q["flip"]) + q["prog"]) * q["oh"] + q["mrv"]
    kept = (1 - q["loss"]) ** 30
    g = 0 if failed and k == "fit" else -q["stock"] if failed else (q["gain"] * (1 - q["n2o"]) * kept if k == "fit" else q["gain"] * kept - q["stock"])
    t = g * CO2C * PV20 * (1 - q["base"]); return K["A"] * (c + FEE * max(t, 0)), K["A"] * t
def osim(k, fail, refuse):
    rng = random.Random(SEED); C = T = 0.0; K = OLD[k]
    for _ in range(N):
        q = {m: rng.triangular(v[0], v[2], v[1]) for m, v in K["p"].items()}
        f, r = rng.random() < fail, rng.random() < refuse
        c, t = oyear(k, q, f, r); C += c; T += t
    return C / T
LABEL = dict(plough="ploughing price", flip="flipping price", fert="lime and nutrients", prog="programme cost", mrv="soil sampling", oh="overhead",
             gain="size of the carbon gain", n2o="extra nitrous oxide", stock="extra cattle gases", base="would have happened anyway", loss="yearly loss")
def gap(k):
    K = OLD[k]; q = {n: (v[2] if v[3] > 0 else v[0]) for n, v in K["p"].items()}
    def f(): c, t = oyear(k, q, False, False); return c / t
    rows = [[k, "floor: every input at its best end", "", sig(f())]]; prev = f()
    for n in sorted(K["p"], key=lambda n: (n != "gain", list(K["p"]).index(n))):
        q[n] = K["p"][n][1]; v = f(); rows.append([k, LABEL[n] + " at its middle value", sig(v - prev), sig(v)]); prev = v
    v = osim(k, 0, 0); rows.append([k, "spread of inputs (all draws, works and allowed)", sig(v - prev), sig(v)]); prev = v
    v = osim(k, K["fail"], 0); rows.append([k, "chance of no gain", sig(v - prev), sig(v)]); prev = v
    v = osim(k, K["fail"], K["refuse"]); rows.append([k, "chance of refusal: expected", sig(v - prev), sig(v)])
    return rows

GAP = gap("fit") + gap("flip")
write("gap.csv", ["coverage_e20_case", "step", "adds_usd_per_net_t", "cost_usd_per_net_t"], GAP)

R, res = {}, []
for k, K in CASES.items():
    r = R[k] = sim(k); w, c, b = (point(k, h) for h in "wcb")
    res.append([k, K["name"], K["cl"], K["site"], sig(w), sig(c), sig(b), sig(r["e"]), sig(r["ok"]), sig(r["p10"]), sig(r["med"]), sig(r["p90"]), pct(r["none"]), pct(r["l20"]), pct(r["l50"]), pct(r["l100"]), sig(r["t"])])
write("results.csv", ["case", "deployment", "class", "site_status", "worst", "central", "best", "expected", "expected_if_allowed_and_working", "p10", "median", "p90", "no_removal", "le20", "le50", "le100", "expected_net_t_per_y"], res)

# ---------------------------------------------------------------- levers and needs
lev = []
def L(k, label, **kw):
    r = sim(k, **kw); lev.append([k, label, sig(r["e"])])
for k in CASES:
    m = {n: v[1] for n, v in CASES[k]["p"].items()}
    L(k, "as designed")
    L(k, "gain known to exist (no failed draws)", fail=0)
    L(k, "no refusal", refuse=0)
    L(k, "no failure and no refusal", fail=0, refuse=0)
    if k != "flip":
        L(k, "no yield loss, payment, or nutrient cost", fix=dict(yloss=0, inc=0, fert=0))
        L(k, "gain fixed at 1.5 times its middle value", fix=dict(gain=1.5 * m["gain"]))
        L(k, "gain fixed at twice its middle value", fix=dict(gain=2 * m["gain"]))
    L(k, "chance of no gain +0.15", fail=CASES[k]["fail"] + .15)
    L(k, "chance of no gain -0.15", fail=max(0, CASES[k]["fail"] - .15))
    L(k, "per-field sampling instead of survey (coverage_e20 mrv mode)", fix=dict(mrv=120 if k == "flip" else 80))
for label, fix in (("flip gain as coverage_e20 (mode 80)", dict(gain=80)), ("flip gain as reported difference (179)", dict(gain=179))):
    L("flip", label, fix=fix)
UK = (60, 130, 400, -1, "coverage_e20")
L("de", "ploughing price as coverage_e20 (60, 130, 400), not the Dutch figure", dist=dict(cost=UK))
L("de", "that price and gain known to exist", dist=dict(cost=UK), fail=0)
L("de", "that price, gain known, no yield loss, payment or nutrients", dist=dict(cost=UK), fail=0, fix=dict(yloss=0, inc=0, fert=0))
L("de", "gain as first published (4, 10, 18)", dist=dict(gain=(4, 10, 18, 1, "")))
L("de", "gain as the institute's fact sheet for sand (20, 40, 60)", dist=dict(gain=(20, 40, 60, 1, "")))
L("de", "that gain and the low price", dist=dict(gain=(20, 40, 60, 1, ""), cost=UK))
L("de", "that gain, low price, certain to work and allowed", dist=dict(gain=(20, 40, 60, 1, ""), cost=UK), fail=0, refuse=0)
L("flip", "gain range as coverage_e20 (40, 80, 179), this design otherwise", dist=dict(gain=(40, 80, 179, 1, "")))

def gain_for(k, target, fail0):
    lo, hi = .1, 2000.
    for _ in range(40):
        mid = (lo + hi) / 2
        q = {n: v[1] for n, v in CASES[k]["p"].items()}; q["gain"] = mid
        c, t = year(k, q, False, False)
        if t > 0 and c / t <= target: hi = mid
        else: lo = mid
    return hi
for k in CASES:
    g20 = gain_for(k, 20, True)
    lev.append([k, "gain needed for $20 in the central case, t C/ha", sig(g20) if g20 < 500 else "not reached at 500"])
write("levers.csv", ["case", "one_change", "expected_usd_per_net_t"], lev)

write("monitoring.csv", ["item", "value", "basis"], [
  ["paired sites needed", PAIRS, "D: (1.645 x 12 / 2.5)^2; between-site spread 12 t C/ha assumed"],
  ["cores per paired site (5 each side, to 1 m, 3 depths)", CORES, "A"],
  ["cost of one sampling round, USD", ROUND, "S 40 a sample and 30 a test (2021 workbook), field raised to 60 A, travel 300 A"],
  ["four rounds (years 0, 5, 15, 30), present value USD", round(SURVEY_PV), "D"],
  ["per ha, New Zealand 150,000 ha", sig(survey_per_ha(150000)), "D"],
  ["per ha, Germany 20,000 ha", sig(survey_per_ha(20000)), "D"],
  ["per ha, flip 10,000 ha", sig(survey_per_ha(10000)), "D"],
  ["one round on existing deep-ploughed fields (a test of the gain), USD", ROUND, "D"]])

# ---------------------------------------------------------------- buried carbon after year 30 (not counted)
TOP = 64.0   # S: reference cropland topsoil, t C/ha (Alcantara 2017)
bur = []
for label, k in (("loamy soils: 56 % left at 45 y (S, 2016)", -math.log(.56) / 45), ("half gone in 250-300 y (cited in 2017)", math.log(2) / 275)):
    for y in (45, 100): bur.append([label, y, sig(TOP * math.exp(-k * y)), "buried t C/ha left; equals the net gain only if the new topsoil has fully refilled"])
write("buried.csv", ["decay_assumption", "year", "buried_carbon_t_c_per_ha", "meaning"], bur)

write("inputs.csv", ["case", "input", "low", "mode", "high", "favorable_end", "tag_and_reason"],
      [[k, n, sig(v[0]), sig(v[1]), sig(v[2]), "high" if v[3] > 0 else "low", v[4]] for k, K in CASES.items() for n, v in K["p"].items()]
      + [[k, z, "", K[z], "", "low", "A"] for k, K in CASES.items() for z in ("fail", "refuse", "study")])

INC = "ploughing, yield loss, landholder payment, nutrients, programme, overhead, sampled monitoring, registry fee, extra nitrous oxide, losses, failed and refused draws"
SRC = dict(nz="nzagrc2015;calvelo2018;loges2024;lawrencesmith2021;teagasc", de="alcantara2016;alcantara2017;schneider2017;naac2026;boerderij", flip="schiedung2019;nzffa2016")
BIND = dict(nz="small gain that one long experiment did not find", de="contractor price and a gain on which two papers disagree", flip="price, refusals, cattle gases, land already flipped unaided")
led = []
for k, K in CASES.items():
    r = R[k]
    miss = ("" if K["doc"] else "PAPER CASE: ") + K["site"] + "; yield loss, payments, chances of failure and refusal are assumed; monitoring design not accepted by any registry"
    led.append(["plough_e20", "expected (E20): " + K["name"], "AI calculation on published inputs", 2025, "", "", sig(r["e"]), sig(r["p10"]), "C", sig(r["t"] / 1e6, 2), INC, miss, BIND[k], SRC[k], "D on S, U and A"])
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"], led)

if __name__ == "__main__":
    for x in res: print(x[0], x[4:])
    for x in GAP: print(x)
    for x in lev: print(x)
    print(PAIRS, ROUND, SURVEY_PV, [survey_per_ha(a) for a in (150000, 20000, 10000)], bur)
