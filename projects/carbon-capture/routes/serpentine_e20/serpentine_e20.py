#!/usr/bin/env python3
"""Heat-activated serpentine left in ordinary air: floor, expected cost (E20 rule), thresholds.
Standard library only, deterministic (seed 20261231). Writes inputs, floor, results, thresholds,
ledger and sources CSVs next to itself. 2025 US dollars per net tonne of CO2."""
import csv, math, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent
SEED, N, RATE, LIFE = 20261231, 200_000, 0.075, 20
crf = lambda n: RATE / (1 - (1 + RATE) ** -n)
CRF = crf(LIFE)
SINK = RATE / ((1 + RATE) ** LIFE - 1)              # yearly charge for a cost paid at closure
TRIAL = CRF / crf(3)                                # three years of running cost spread over 20
def sig(x, n=3):
    if x is None or x == math.inf: return "no removal"
    if x == 0: return "0"
    r = float(f"{x:.{n}g}")
    return str(int(r)) if abs(r) >= 100 or r == int(r) else str(r)
def write(name, head, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---- constants ---------------------------------------------------------------------------
FX = 84 / 121                                       # US$ per C$ in the offtake report [D from S]
RATE_L = 5.446 * FX * 10                            # US$/MWh, Rate L, 120 kV, 100 % load factor [S, D]
CI = 1.31                                           # plant cost index 2019 to 2025 [A]
C11 = 3 * 44.01 / 277.11                            # t CO2 / t pure serpentine, one CO2 per Mg [D]
CDY = C11 * 4 / 5                                   # dypingite or hydromagnesite: 4 CO2 per 5 Mg [D]
PURE = 0.85                                         # serpentine share of the tailings [A]
CAP = CDY * PURE                                    # t CO2 / t tailings if everything reacted
LOAD = 130.0                                        # kg/m2 in a 10 cm layer at 1.3 t/m3 [A]
FEE = 6.0                                           # registry fee, study's figure for small projects [N]
GRID = 2.0                                          # kg CO2/MWh, Quebec hydro power [U]
TARGET = 24_000.0                                   # design tonnes a year [S]

# ---- unknowns: name, low, mode, high, unit, tag, why ---------------------------------------
U = [
("take", .03, .10, .25, "t CO2 / t rock", "A", "high: buyer's planning figure, 4 t rock per t CO2 (Frontier) [S]; low: near 1 in 50 for unheated tailings (e360) [S]; middle: 25 % of magnesium at 85 % serpentine, 0.324 x 0.25 = 0.08, to 32 % as leached under 18 % CO2 (INRS), 0.10 [D]. No measurement for heated serpentine in air was found"),
("flux", 1.5, 4.0, 9.0, "kg CO2/m2/y", "A", "MgO tilled daily in a laboratory 2.2 dry, 3.9 wet, 12.5 at best moisture (Trent) [S]; lowered for frost, snow and rain; patent claims at least 2; study's Baptiste cells gained 2.1-2.8 [N]"),
("base", 0, .15, 1.0, "kg CO2/m2/y", "A", "uptake the same ground would have had; King City 1.0-1.3 [N] as high end"),
("kwh", 200, 350, 600, "kWh/t rock", "A", "159 minimum with 80 % heat recovery (Balucan) [S]; 239 (Blais) [U]; 300-450 applied by microwave (patent) [S]; clay kilns 2.0-2.8 MJ/kg = 556-778 [S]"),
("eprice", 36, 43, 55, "US$/MWh", "A", "Rate L 5.446 Canadian cents = US$37.8 at full load [S]; 90 % load and planned increases"),
("kcap", 60, 150, 350, "US$ per t/y of rock", "A", "clay calciners $22-34 bare at 300,000 t/y and $217 with grinding at 125,000 t/y, 2019 $ [S, D]; electric kiln plus microwave reactor is a first of its kind"),
("hand", 4, 8, 16, "US$/t rock", "A", "reclaim, grind, spread, lift; study uses 1.31 a move [N]; wet and enclosed handling because of asbestos"),
("staff", 2.0, 3.5, 6.0, "US$ million/y", "A", "about 25-60 people"),
("asb", .5, 1.5, 3.0, "US$ million/y", "A", "fibre monitoring, enclosure, protective gear, medical follow-up; no published figure found"),
("mrv", .3, .6, 1.2, "US$ million/y", "A", "study: 0.3-1.0 at 100,000 t/y [N]"),
("sample", 62, 106, 150, "US$/ha/y", "A", "study: one sample a hectare a year [N]"),
("passes", 50, 150, 215, "passes/y", "A", "the uptake anchor was tilled daily [S]; about 215 unfrozen days [A]; raised by the second session from 25/50/150"),
("cpass", 30, 60, 120, "US$/ha/pass", "A", "farm rate 46.5, hired dozer 185-230 [N]"),
("prep", 1, 3, 8, "US$/m2", "A", "study: 1 low, 7.7 at Crawford [N]"),
("close", 1, 3, 6, "US$/m2 at closure", "A", "cover and planting; one metre of clean cover is required if 0.1 % asbestos or more remains [S]"),
("dev", 5, 10, 20, "US$ million", "A", "pilot, studies, permits; also spent when refused"),
("avail", .5, .75, .9, "share of design throughput", "A", "first plant of its kind"),
]
NAMES = [u[0] for u in U]
# chance of outcomes: refused or abandoned, granted, granted with costly conditions, no useful extra uptake
W = {"central": (.30, .35, .35, .20), "favourable": (.15, .55, .30, .10), "unfavourable": (.50, .20, .30, .35)}

MODE = {u[0]: u[2] for u in U}
MEAN = {u[0]: sum(u[1:4]) / 3 for u in U}
REVEAL = .75                                        # chance that the pilot shows "no useful extra uptake" [A]

def draw(rng):
    d = {n: rng.triangular(lo, hi, mo) for n, lo, mo, hi, *_ in U}
    d["u_perm"], d["u_eff"], d["u_rev"] = rng.random(), rng.random(), rng.random()
    return d

def design(d, target):
    """Operator sizes ground and kiln to what the pilot measured (uptake per t and per m2, baseline)."""
    spare = d["flux"] - d["base"]
    if spare <= .2: return None
    g = 1.08 * target * d["flux"] / spare            # gross t; 8 % for own emissions
    return g / (MEAN["avail"] * d["take"]), g * 1000 / d["flux"]

def run(d, R, A, hard, scale, load, noeff):
    """(yearly cost US$, net t/y) of a plant that is built."""
    cx = d["take"]
    gross = min(R * d["avail"] * cx, A * d["flux"] / 1000)
    rock = gross / cx
    kiln = d["kcap"] * R * (1.25 if hard else 1.0) * scale ** -0.3
    capital = (kiln + d["prep"] * A) * (1 + RATE) + d["dev"] * 1e6     # one year of interest while building
    wait = load * cx / d["flux"]                                       # years a layer needs
    var = rock * (d["kwh"] / 1000 * d["eprice"] + d["hand"]) * (1 + RATE) ** (wait / 2)
    fixed = (d["staff"] + d["asb"] * (2 if hard else 1) + d["mrv"]) * 1e6 * scale ** 0.5 + .03 * kiln
    field = A / 1e4 * (d["passes"] * d["cpass"] + d["sample"])
    opex = 1.12 * (var + fixed + field)                                # 12 % overhead and insurance [A]
    closure = d["close"] * A * SINK * (1.5 if hard else 1)
    emit = (rock * (d["kwh"] * GRID / 1000 + 3.0) + A / 1e4 * d["passes"] * 15) / 1000   # power, diesel
    embodied = .3 * capital / LIFE / 1000                              # 0.3 kg CO2 per $ [A]
    if noeff:                                                          # built, run three years, closed
        return capital * CRF + opex * TRIAL + closure, -emit * 3 / LIFE - embodied
    net = gross - A * d["base"] / 1000 - emit - embodied
    return capital * CRF + opex + closure + FEE * max(net, 0), net

def prepare(d, scale=1.0, load=LOAD):
    """Design for this world and the cost per tonne the operator would project from the pilot."""
    k = design(d, TARGET * scale)
    if k is None: return None, math.inf
    m = {**MEAN, "take": d["take"], "flux": d["flux"], "base": d["base"]}
    c, t = run(m, *k, False, scale, load, False)
    return k, (c / t if t > 0 else math.inf)

def year(d, w, cut=math.inf, scale=1.0, load=LOAD, pre=None):
    refused, ok, costly, noeff = w
    lost = d["dev"] * 1e6 * CRF, 0.0
    if d["u_perm"] < refused: return lost
    none = d["u_eff"] < noeff
    if none and d["u_rev"] < REVEAL: return lost
    k, proj = pre or prepare(d, scale, load)
    if k is None or proj > cut: return lost
    return run(d, *k, d["u_perm"] >= refused + ok, scale, load, none)

def draws(n, seed=SEED):
    rng = random.Random(seed); return [draw(rng) for _ in range(n)]
SURE = (0, 1, 0, 0)
def ratio(D, w, **k):
    c = t = 0.0
    for d in D:
        a, b = year(d, w, **k); c += a; t += b
    return (c / t if t > 0 else math.inf), t / len(D)
CUTS = (500, 600, 700, 800, 900, 1000, 1200, 1500, 2000, 3000, math.inf)
def best_cut(D, w, **k):
    pre = [prepare(d, **k) for d in D]
    def f(cut):
        c = t = 0.0
        for d, p in zip(D, pre):
            a, b = year(d, w, cut=cut, pre=p, **k); c += a; t += b
        return c / t if t > 0 else math.inf
    v = [(f(c), c) for c in CUTS]
    return min(v)

def summary(D, w, **k):
    pairs = [year(d, w, **k) for d in D]
    C = sum(p[0] for p in pairs); T = sum(p[1] for p in pairs)
    per = sorted(c / t if t > 0 else math.inf for c, t in pairs)
    q = lambda p: per[min(len(per) - 1, int(p * len(per)))]
    sh = lambda x: sum(1 for v in per if v <= x) / len(per)
    return dict(exp=C / T if T > 0 else math.inf, net=T / len(D), p10=q(.1), p50=q(.5), p90=q(.9),
                none=sum(1 for v in per if v == math.inf) / len(per), s20=sh(20), s50=sh(50), s100=sh(100))

# ---- floor -------------------------------------------------------------------------------
def floor(X=.25 / C11, flux=12.5, kwh=574 / 3.6, eprice=RATE_L, kcap=22 * CI, passes=20, cpass=25,
          prep=1.0, hand=2.62, kiln_op=3.5 * CI, mrv=.3e6 / TARGET + FEE, staff=0.0, cap=C11):
    """Every input favourable; permission certain. Lines in US$ per gross t, then the net factor."""
    rock = 1 / (cap * X); m2 = 1000 / flux
    L = {"rock_t": rock, "area_m2_per_t_y": m2, "heat": rock * kwh / 1000 * eprice, "kiln capital": rock * kcap * CRF,
         "kiln operation": rock * kiln_op, "two moves of rock": rock * hand, "turning": m2 / 1e4 * passes * cpass,
         "ground": m2 * prep * CRF, "monitoring and registry": mrv, "staff and asbestos control": staff}
    nf = 1 - (rock * (kwh * GRID / 1000 + 1.5) + m2 / 1e4 * passes * 15) / 1000
    tot = sum(v for k, v in L.items() if k not in ("rock_t", "area_m2_per_t_y"))
    return tot / nf, nf, L
def blind(conv):
    rock = 1 / (C11 * conv); gj = rock * .541
    return (gj * 3 + rock * 2 * 1.31 + 2.11) / (1 - gj * 56 / 1000)

# ======================================= run ==============================================
D = draws(N); S = D[:20_000]
write("inputs.csv", ["input", "low", "mode", "high", "unit", "tag", "basis"],
      [list(u) for u in U] +
      [["permission refused or project abandoned", W["favourable"][0], W["central"][0], W["unfavourable"][0], "chance", "A", "favourable / central / unfavourable weights; reasons in README"],
       ["granted with costly conditions", W["favourable"][2], W["central"][2], W["unfavourable"][2], "chance", "A", "kiln capital +25 %, asbestos control doubled, closure +50 %"],
       ["no useful extra uptake in the field", W["favourable"][3], W["central"][3], W["unfavourable"][3], "chance", "A", "never measured in the field; E20 rule 4"],
       ["CO2 capacity, 1 per Mg", "", round(C11, 4), "", "t/t serpentine", "D", "3 x 44.01 / 277.11"],
       ["chance that a pilot shows a missing effect before building", "", REVEAL, "", "chance", "A", "the pilot is also taken to measure uptake per tonne and per square metre exactly, which is generous"],
       ["CO2 capacity, 4 per 5 Mg at 85 % serpentine", "", round(CAP, 4), "", "t/t tailings", "D on A", "dypingite is what formed from MgO in air (Trent)"],
       ["US$ per C$", "", round(FX, 4), "", "", "D", "84/121, BetaKit"],
       ["Rate L in US$", "", round(RATE_L, 1), "", "US$/MWh", "D", "5.446 Canadian cents"],
       ["capital recovery factor", "", round(CRF, 4), "", "1/y", "D", "7.5 %, 20 years"],
       ["layer load", "", LOAD, "", "kg/m2", "A", "10 cm, as in the only comparable laboratory test"]])

f_site, nf_site, L = floor()
staff_low = 1e6 / TARGET
f_staff = floor(staff=staff_low)[0]
f_mt = floor(mrv=2.11)[0]
f_32 = floor(X=.32)[0]
f_100 = floor(X=1.0)[0]
rows = [[k, sig(v), "per gross t"] for k, v in L.items()]
rows += [["net factor", sig(nf_site), "net t per gross t"], ["FLOOR at 24,000 t/y", sig(f_site), "US$ per net t"],
         ["the same with US$1 million a year of staff and asbestos control", sig(f_staff), "US$ per net t"],
         ["the same at 1 Mt/y monitoring cost (2.11), no staff", sig(f_mt), "US$ per net t"],
         ["the same with 32 % conversion (measured leaching share, concentrated CO2)", sig(f_32), "US$ per net t"],
         ["the same with 100 % conversion", sig(f_100), "US$ per net t"],
         ["blind list rebuilt, 50 %", sig(blind(.5)), "US$ per net t"], ["blind list rebuilt, 100 %", sig(blind(1)), "US$ per net t"]]
rows += [["the same with 100 kWh/t of heat (lowest applied example in the patent; a claim)", sig(floor(kwh=100)[0]), "US$ per net t"],
         ["the same with daily tilling, 215 passes, as in the test behind the 12.5 rate", sig(floor(passes=215)[0]), "US$ per net t"]]
write("floor.csv", ["line", "value", "unit"], rows)

_, CUT = best_cut(S, W["central"])
MID = {**MODE}
Rm, Am = design(MID, TARGET)
res = []
def add(name, s, cut=CUT):
    res.append([name, sig(s["exp"]), sig(s["net"]), sig(s["p10"]), sig(s["p50"]), sig(s["p90"]), sig(s["none"]),
                sig(s["s20"]), sig(s["s50"]), sig(s["s100"]), "none" if cut == math.inf else cut]); return s
base = add("central", summary(D, W["central"], cut=CUT))
fav = add("favourable chances", summary(D, W["favourable"], cut=CUT))
unf = add("unfavourable chances", summary(D, W["unfavourable"], cut=CUT))
always = add("central, plant always built after permission", summary(D, W["central"]), math.inf)
sure = add("permission and effect certain", summary(D, SURE, cut=CUT))
thin = add("central, 5 cm layer", summary(D, W["central"], cut=CUT, load=LOAD / 2))
_, CB = best_cut(S, SURE, scale=10.0)
big = add("PAPER CASE: ten times larger, permission and effect certain", summary(D, SURE, cut=CB, scale=10.0), CB)
add("buyer's rock figure (0.25 t/t) and best laboratory rate (12.5), permission and effect certain",
    summary([{**d, "take": .25, "flux": 12.5} for d in S], SURE), math.inf)
def cost_mid():
    c, t = run(MID, Rm, Am, False, 1.0, LOAD, False); return c / t, t
mid, midt = cost_mid()
def given(name, works):
    """Ratio of expectations over only the draws in which a plant is built (and, if works, has a real effect)."""
    idle = lambda d: (d["dev"] * 1e6 * CRF, 0.0)
    pairs = [p for d in D for p in [year(d, W["central"], cut=CUT)]
             if p != idle(d) and not (works and d["u_eff"] < W["central"][3])]
    C = sum(c for c, _ in pairs); T_ = sum(t for _, t in pairs)
    per = sorted(c / t if t > 0 else math.inf for c, t in pairs)
    q = lambda p: per[int(p * len(per))]
    res.append([name, sig(C / T_), sig(T_ / len(pairs)), sig(q(.1)), sig(q(.5)), sig(q(.9)),
                sig(sum(v == math.inf for v in per) / len(per)), 0 if per[0] > 20 else "", 0 if per[0] > 50 else "",
                0 if per[0] > 100 else "", CUT])
    res.append([name + ": share of all draws", sig(len(pairs) / len(D))] + [""] * 9)
given("central, given that the plant is built", False)
given("central, given that it is built and the effect is real", True)
for lab, ch in (("first author's tilling, 25-50-150 passes", ("passes", (25, 50, 150))),
                ("lower pilot and permit spend, US$1.5-4-10 million", ("dev", (1.5, 4, 10)))):
    r_ = random.Random(1); lo, mo, hi = ch[1]
    e = ratio([{**d, ch[0]: r_.triangular(lo, hi, mo)} for d in S], W["central"], cut=CUT)
    res.append([f"check (20,000 draws): {lab}", sig(e[0]), sig(e[1])] + [""] * 8)
res.append(["every input at its mode, plant works", sig(mid), sig(midt)] + [""] * 8)
res.append(["design at modes: rock t/y", sig(Rm * MEAN["avail"])] + [""] * 9)
res.append(["design at modes: ground, ha", sig(Am / 1e4)] + [""] * 9)
swing = []
for n, lo, mo, hi, *_ in U:                         # one input fixed at its 10th or 90th percentile
    v = sorted(d[n] for d in S); es = []
    for tag, p in (("10th", .1), ("90th", .9)):
        x = v[int(p * len(v))]
        e = ratio([{**d, n: x} for d in S], W["central"])
        es.append(e[0]); res.append([f"driver (plant always built): {n} at {tag} percentile ({sig(x)})", sig(e[0]), sig(e[1])] + [""] * 8)
    swing.append((abs(es[0] - es[1]), n, es))
for lab, w in (("refusal 0 %", (0, .5, .5, .2)), ("no-uptake chance 0 %", (.3, .35, .35, 0))):
    e = ratio(S, w); res.append([f"driver (plant always built): {lab}", sig(e[0]), sig(e[1])] + [""] * 8)
# Variant: four inputs as the author judged them on the first run, before seeing a result (README). Same seed, same
# pilot stop rule (cut-off re-optimized) and the corrected turning frequency.
FIRST = {"take": (.016, .081, .194), "base": (.05, .30, 1.1), "staff": (2.5, 4.0, 7.0), "asb": (1.0, 2.0, 4.0)}
def first_judged():
    kept = U[:], dict(MEAN)
    U[:] = [(u[0], *FIRST[u[0]], *u[4:]) if u[0] in FIRST else u for u in U]
    MEAN.update({u[0]: sum(u[1:4]) / 3 for u in U})
    D1 = draws(N)
    _, cut = best_cut(D1[:20_000], W["central"])
    out = {k: summary(D1, W[k], cut=cut) for k in ("central", "favourable", "unfavourable")}
    U[:] = kept[0]; MEAN.update(kept[1])
    return out, cut
first, CUT1 = first_judged()
for k, lab in (("central", "central"), ("favourable", "favourable chances"), ("unfavourable", "unfavourable chances")):
    add(f"inputs as first judged, {lab}", first[k], CUT1)
write("results.csv", ["case", "expected_usd_per_net_t", "expected_net_t_per_y", "p10", "median", "p90", "share_no_removal",
      "share_le_20", "share_le_50", "share_le_100", "build_only_if_projected_below"], res)

# ---- thresholds ----------------------------------------------------------------------------
T = []; Q = D[:4_000]
def sim_cost(x, w, flux, ep, kc):
    return ratio([{**d, "take": x, "flux": flux, "eprice": ep, "kcap": kc} for d in Q], w)[0]
def solve(fn, target):
    top = fn(C11)
    if top > target: return "never", top
    lo, hi = .005, C11
    for _ in range(14):
        m = (lo + hi) / 2
        if fn(m) > target: lo = m
        else: hi = m
    return sig(hi), top
for lab, w in (("as things stand", W["central"]), ("permission and effect certain", SURE)):
    for flux, ep, kc in ((4.0, 43, 150), (12.5, 43, 150), (12.5, 25, 30)):
        fn = lambda x: sim_cost(x, w, flux, ep, kc)
        for tgt in (20, 50, 100):
            x, top = solve(fn, tgt); T.append([lab, flux, ep, kc, tgt, x, sig(top)])
for lab, kw in (("every other line at its floor, 24,000 t/y", {}), ("every other line at its floor, 1 Mt/y monitoring", {"mrv": 2.11})):
    for flux, ep, kc in ((4.0, 43, 150), (12.5, RATE_L, 22 * CI), (12.5, 25, 22 * CI), (19.0, 25, 22 * CI)):
        fn = lambda x: floor(X=x / C11, flux=flux, eprice=ep, kcap=kc, **kw)[0]
        for tgt in (20, 50, 100):
            x, top = solve(fn, tgt); T.append([lab, flux, sig(ep), sig(kc), tgt, x, sig(top)])
free = floor(X=1.0, eprice=0, kcap=0, mrv=2.11)[0]
T.append(["floor at 1 Mt/y with free power and a free kiln", 12.5, 0, 0, 20, "never" if free > 20 else "yes", sig(free)])
write("thresholds.csv", ["other_conditions", "uptake_kg_m2_y", "power_usd_per_mwh", "kiln_capital_usd_per_t_y", "target_usd_per_net_t",
      "co2_uptake_needed_t_per_t_rock", "cost_if_all_magnesium_reacts"], T)

# ---- ledger and sources --------------------------------------------------------------------
INC = "pilot and permits (also when refused); kiln and microwave; ground; power; reclaiming, grinding, spreading; turning; staff; asbestos control; monitoring; registry; overhead; closure; waiting time; failed plants"
MIS = "liability for asbestos exposure; land purchase; winter storage; grid connection beyond the tariff; no measurement of heated serpentine in ordinary air was found"
def lrow(v, s, items=MIS):
    return ["heat-activated serpentine in air (class A)", v, "AI model on desk inputs; judged chances", 2025, "", "", sig(s["exp"]), sig(s["p10"]), "A",
            sig(s["net"] / 1e6), INC, items, "air supply per square metre; conversion; permission", "frontier_arca;gnw;trent_mgo;frontier_hub;hq_rate;lc3;balucan;bape351;qc2026", "D on A"]
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
      "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
      "binding_constraint", "source_keys", "tag"],
     [lrow("expected (E20) Bell Mine, central chances", base), lrow("expected (E20) Bell Mine, favourable chances", fav),
      lrow("expected (E20) Bell Mine, unfavourable chances", unf), lrow("expected (E20) Bell Mine, permission and effect certain", sure, "assumes permission and a real field effect; " + MIS),
      lrow("expected (E20) Bell Mine, central chances, plant always built after permission", always),
      lrow("expected (E20), inputs as first judged, Bell Mine, central chances", first["central"]),
      lrow("expected (E20) ten times larger, permission and effect certain; no site", big, "PAPER CASE: no site, permission and field effect assumed; " + MIS),
      ["heat-activated serpentine in air (class A)", "floor, every input at its best published or study value, 24,000 t/y", "AI model on desk inputs", 2025, sig(f_site * nf_site), sig(nf_site), sig(f_site), sig(f_site), "A", "",
       "power; kiln capital and operation; two moves of rock; turning; ground; monitoring; registry", "PAPER CASE: permission, staff, asbestos control, closure, failure and waiting left out; uptake is a laboratory best for another material", "rock moved per tonne of CO2", "balucan;hq_rate;lc3;trent_mgo;frontier_hub", "D on S,N,A"]])

O, X_ = "opened", "could_not_open"
SRC = [
("frontier_arca", "https://frontierclimate.com/portfolio/arca", "heating step, spread and churned, fibre tests, 170,771 t, $84M, 2031-39", O),
("frontier_hub", "https://frontierclimate.com/writing/surficial-mineralization", "25 % of rock reacts (planning), 4 t rock per t CO2, under $80 hoped for, 10,000 t tailings for pilots, permits said to be in place at the hub", O),
("gnw", "https://www.financialcontent.com/article/gnwcq-2026-12-17-arca-announces-landmark-carbon-removal-project-to-build-canadas-next-clean-technology-industry", "company announcement: 24,000 t/y design, 5 Mt rights, C$2M pilot, $80-120 estimate", O),
("miningau", "https://mining.com.au/google-backs-arca-as-anthropic-joins-130-million-carbon-deal/", "fine grinding, electric kiln and microwave reactor, thin layers; press", O),
("carboncredits", "https://carboncredits.com/frontier-signs-84m-carbon-removal-deal-with-canadian-climate-tech-company-arca/", "same process, periodic turning, new layers over old; press", O),
("betakit", "https://betakit.com/arca-secures-84-million-usd-carbon-removal-deal-for-its-first-quebec-project/", "US$84M = C$121M; microwave and thermal heating; no start date", O),
("e360", "https://e360.yale.edu/features/asbestos-mine-tailings-carbon-removal-baie-verte", "over 1,000 F by microwave; dust objections", O),
("patent", "https://ipiq.io/patents/6819397", "US 2025/0214061: 100-448 kWh/t applied, 54-109 absorbed; 2-20 kg CO2/m2/y claimed; tested in ambient air, results only in a figure not shown", O),
("patent_ep", "https://data.epo.org/publication-server/rest/v1.2/patents/EP4526030NWA1/document.html", "first page only", O),
("trent_mgo", "https://goldschmidtabstracts.info/2022/11408.pdf", "MgO powder, 10 cm, 76 kg/m2, tilled daily, 5 months: 3.9 / 12.5 / 2.2 kg CO2/m2/y; 3-18 % a year; supply-limited", O),
("ornl_mgo", "https://www.osti.gov/pages/servlets/purl/2281110", "surface layers slow MgO uptake in air; quotes 5-27 years for 90 %", O),
("stanford", "https://www.eurekalert.org/news-releases/1073822", "calcium-exchanged silicate (not plain heating) carbonates in air in weeks to months; press release", O),
("inrs", "https://espace.inrs.ca/id/eprint/10344/", "abstract: 32 % of Mg leached from heated serpentine under 18.2 % CO2 (not air)", O),
("alberta", "https://goldschmidtabstracts.info/2025/27692.pdf", "unheated tailings in humid laboratory air; no figures given", O),
("arca_gsa", "https://gsa.confex.com/gsa/2025CD/webprogram/Paper410154.html", "Mount Keith churning, unheated; no rates given", O),
("balucan", "https://researchportal.murdoch.edu.au/esploro/outputs/journalArticle/Energy-cost-of-heat-activating-serpentinites/991005542537307891", "abstract: at least 574 MJ/t with 80 % heat recovery, gas", O),
("blais", "https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4642fd0dce8898a8f2b26ac0ec141c7d", "0.86 GJ/t read in a search summary only; page loaded without usable text [U]", X_),
("lc3", "https://ebe.uct.ac.za/media/169457", "clay calciner deck, Nov 2019: $10.3M flash, $6.6M rotary at 300,000 t/y; $27M / $26M with grinding at about 125,000 t/y; 2.0-2.8 MJ/kg", O),
("zkg", "https://zkg.de/en/pdf/4719", "clay kilns: 2.0 against 2.8 MJ/kg, rotary 35-40 % cheaper", O),
("hq_rate", "https://www.regie-energie.qc.ca/fr/participants/dossiers/R-4307-2025/doc/R-4307-2025-B-0225-Dem-Piece-2026_04_07.pdf", "Rate L from 1 April 2026: C$15.027/kW, 3.821 cents/kWh; 5.446 cents at 120 kV and full load", O),
("hq_web", "https://hydroquebec.com/business/customer-space/rates/rate-l-industrial-rate-large-power-customers-billing.html", "redirected to a restricted-access page; not followed", X_),
("bape351", "https://consultation.quebec.ca/rails/active_storage/blobs/eyJfcmFpbHMiOnsibWVzc2FnZSI6IkJBaHBVUT09IiwiZXhwIjpudWxsLCJwdXIiOiJibG9iX2lkIn19--f297bf6cab84a6a110f5b85f36aebc9c6c9a4392/Rapport_351_-_Enqu%C3%AAte_et_audience_publique.pdf", "inquiry report 351: fibre destruction (9.2.4), strict conditions (9.2.9), heaps 2,308 ha, Olimag kiln since 1986; searched, not read whole", O),
("qc2026", "https://www.quebec.ca/nouvelles/actualites/details/gestion-des-sols-et-autres-materiaux-granulaires-amiantes-un-encadrement-plus-flexible-pour-une-valorisation-durable-et-securitaire-72022", "17 July 2026: 0.1 % asbestos threshold, one-metre cover, ministerial authorization", O),
("qc_bilan", "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/environnement/publications-adm/plans-action/amiante/amiante-plan-action-2022-2025-bilan-2024-2025.pdf", "15 promoters helped 2022-25, 10 authorized, the rest pending; often over a year", O),
("isometric", "https://registry.isometric.com/protocol/open-system-ex-situ-mineralization/1.1", "protocol lists thermal activation, notably of serpentine, as a pretreatment", O),
("rmi", "https://rmi.org/app/uploads/dlm_uploads/2026/08/rmi-august-2026-mining-and-carbon-dioxide-removal-3.pdf", "thermal activation 'cost intensive', low readiness; surface mineralization price about $330 now, about $100 next; survey-based", O),
("frontier_github", "https://github.com/frontierclimate/carbon-removal-source-materials", "folder list only; 2022 application not located", O),
("qc_impact", "https://www.environnement.gouv.qc.ca/air/amiante/analyse-impact-reglementaire-plan-amiante-residus.pdf", "no connection", X_),
("legisquebec", "https://www.legisquebec.gouv.qc.ca/fr/document/rc/Q-2,%20r.%2023.1", "403; impact-assessment thresholds not read", X_),
("arca_site", "https://arcaclimate.com/", "403", X_), ("axios", "https://www.axios.com/2026/12/17/frontier-carbon-removal-deal-arca", "403", X_),
("esgtoday", "https://www.esgtoday.com/google-anthropic-join-84-million-deal-to-remove-and-store-carbon-using-mining-waste/", "403", X_),
("chemrxiv", "https://chemrxiv.org/engage/chemrxiv/article-details/65f21ef566c1381729f051a6", "403", X_),
("milano", "https://boa.unimib.it/retrieve/2d0443a5-96bd-40d0-a728-b86f2bed3895/Corti%20et%20al-2026-Applied%20Geochemistry-VoR.pdf", "403; so was a second paper there (Campione 2024)", X_),
("agu_mgo", "https://ui.adsabs.harvard.edu/abs/2022AGUFM.B25F1622R", "page needs scripts; no text", X_), ("pubmed_mgo", "https://pubmed.ncbi.nlm.nih.gov/37737106/", "script check; no text", X_),
("nrcan", "https://natural-resources.canada.ca/maps-tools-publications/publications/mineralogical-characterization-near-surface-tailings-materials-produced-chrysotile-mining-thetford-mines-area-quebec", "page came back blank", X_),
("second_session", "frontier_arca, gnw, betakit, frontier_hub, trent_mgo, qc2026 re-opened; patent, bape351, qc_bilan, lc3 re-read from the first session's copies; two web searches found no published ordinary-air uptake for heated serpentine, no plant cost, build date or permit", "independent check", O),
("study_notes", "projects/carbon-capture/routes/: replication/tailings, minerals/deposition, evidence/tailings, replication/ancillary, coverage_e20/second, consent_e20, target20", "rates, costs per move and per pass, monitoring, comparison figures [N]", O)]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[a, b, c, "2027-01-01", s] for a, b, c, s in SRC])

if __name__ == "__main__":
    print("floor", sig(f_site), "with staff", sig(f_staff), "1Mt", sig(f_mt), "32%", sig(f_32), "100%", sig(f_100), "blind", sig(blind(.5)), {k: sig(v) for k, v in L.items()})
    print("largest swings", [(n, [sig(e) for e in es]) for _, n, es in sorted(swing, reverse=True)[:6]])
    for r in res: print(r)
    for t in T: print(t)
