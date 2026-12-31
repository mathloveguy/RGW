#!/usr/bin/env python3
"""Settles three estimates of the cost of forest regrowth (CLASS C, decades; not durable removal).

Standard library, no network, deterministic, under a minute. Writes settled.csv, differences.csv,
renewal_at_settled_cost.csv and ledger.csv; sources.csv is kept by hand.
Tags: [S] read in source, [D] derived, [A] assumed, [N] sibling note, [U] unverified.
The per-hectare model follows ../forest/forest.py; the renewal fund follows ../../renewal/renewal.py.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
exp, log, INF = math.exp, math.log, math.inf
N, SEED, YEARS, R = 200_000, 20261231, 30, 0.075
CO2_C, ROOT, LIFE, LEVY, DEV = 44 / 12, 0.25, 0.02, 0.23, 20.0      # as ../forest/forest.py
_s = [0.5, 0.7, 0.9] + [1.15] * 17 + [0.85] * 10
SHAPE = [s * YEARS / sum(_s) for s in _s]                            # growth over time [A], same note

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")

# ---------------------------------------------------------------- land rent from opened prices
BRL, LEASE, PRICE = 5.53, 770.0, 17524.0        # R$/US$; pasture lease and price, R$/ha, BTG via press [S]
YIELD = LEASE / PRICE                           # rent as a share of price, national [D]
INCRA = {                                       # INCRA land atlas 2025, formed pasture, R$/ha [S]
    "Acre zone 01 (Cruzeiro do Sul), low capacity": 2996.05,
    "Acre zone 02 (Feijo, Tarauaca), low capacity": 4533.69,
    "Acre zone 03 (Rio Branco), low capacity": 9829.28,
    "Western Amazonas (Tabatinga, Eirunepe), low capacity": 1218.11,
    "Para, south-west highways (Altamira, Novo Progresso)": 6511.57,
    "Para, zone 1 (Maraba, Sao Felix do Xingu)": 18205.60}
RENT = {k: v * YIELD / BRL for k, v in INCRA.items()}                # US$/ha/y [D]

# ---------------------------------------------------------------- one hectare
def run(p, r=R):
    """Present values and totals per enrolled hectare. Tonnes: 'surv' counts only carbon still standing
    at year 30; 'net' is ../forest/'s rule, which books a loss in the year it happens."""
    pv_c = tot = DEV * (1 + p["ovh"])
    if p.get("refused"): return dict(c=pv_c, tot=tot, surv=0.0, net=0.0, end=0.0)
    g = CO2_C * (p["ag"] * (1 + ROOT) + p["soil"])
    nf = (1 - p["leak"]) * (1 - p["bau"]) * (1 - p["alb"]) * (1 - LIFE)
    yearly = p["rent"] * (1 + p["prem"]) + p["up"] + p["mrv"]
    alive, cum, prev, pvg, net, d = 1.0, 0.0, 0.0, 0.0, 0.0, 1.0
    col = p.get("collapse")
    for y in range(1, YEARS + 1):
        h = min(0.5, p["h"] + 0.10) if col and y >= col else p["h"]
        d /= 1 + r
        c = (alive * yearly + (p["est"] if y == 1 else 0)) * (1 + p["ovh"])
        q = g * SHAPE[y - 1]; cum += q; pvg += q * d
        alive *= 1 - h
        stock = cum * alive * nf; dt = stock - prev; prev = stock
        c += LEVY * max(dt, 0.0)
        pv_c += c * d; tot += c; net += dt * d
    return dict(c=pv_c, tot=tot, surv=pvg * alive * nf, net=net, end=prev)

def base_draw(rng):
    t = rng.triangular
    p = dict(soil=t(-0.1, 0.415, 0.2), prem=t(0, 0.6, 0.2), est=t(190, 1024, 500), up=t(10, 45, 20),
             mrv=t(2, 15, 6), ovh=t(.10, .45, .20), leak=t(.05, .55, .25), bau=t(.05, .35, .12),
             alb=t(0, .15, .03), h=min(.3, .015 * exp(.84 * rng.gauss(0, 1))))
    p["collapse"] = rng.randint(3, 30) if rng.random() < .10 else 0
    p["refused"] = rng.random() < .10
    return p

def acre(rng):       # degraded pasture across Acre. Rent: INCRA low-capacity prices weighted by cattle share (check, 1 Jan 2027):
    # Baixo, Alto Acre and Purus 88.7 % of the 2007 herd [S] (nearly all in zone 03, $78), Tarauaca 7.5 % ($36), Jurua 3.8 % ($24) = about $73.
    # Growth: most of Acre's secondary forest is in Heinrich's SOUTH-WEST region, not north-west; 2.0 over 30 years sits between its
    # undisturbed (about 2.7) and burnt (about 1.2) curves, read from Fig. 3c [D, A].
    p = base_draw(rng); p["rent"] = rng.triangular(55, 91, 73); p["ag"] = rng.triangular(1.0, 3.0, 2.1)
    return p
def acre_west(rng):  # zones 01 and 02 only; their area was not found
    p = base_draw(rng); p["rent"] = rng.triangular(24, 54, 36); p["ag"] = rng.triangular(1.0, 3.0, 2.1)
    return p
def amaz(rng):       # western Amazonas, cheapest pasture price in the two states' tables; area not found
    p = base_draw(rng); p["rent"] = rng.triangular(8, 20, 9.7); p["ag"] = rng.triangular(1.0, 3.0, 2.1)
    return p
def para(rng):       # Para pasture: INCRA prices; eastern regrowth 1.3-1.8, 0.6-0.8 where disturbed [S]
    p = base_draw(rng); p["rent"] = rng.triangular(50, 145, 90); p["ag"] = rng.triangular(0.8, 2.1, 1.6)
    return p
def blind(rng):      # ../forest/ deployment A, its own inputs, to reproduce its $64
    p = base_draw(rng); p["rent"] = rng.triangular(50, 140, 90); p["ag"] = rng.triangular(0.9, 3.0, 1.7)
    return p
# Busch's cheapest tier: average $2.17 per discounted tonne (2020$), $140/ha median implementation [S via N]
PVF = (1 - .95 ** 30) / .05
RENT_TIER = (2.17 * CO2_C * 2.2 * (1 + ROOT) * PVF - 140) / PVF * 1.22       # implied rent, 2025$/ha/y [D]
def paper(rng):      # PAPER CASE: that tier's implied rent, times 1.0-2.2 for picking the cheapest cells [A]
    p = base_draw(rng); t = rng.triangular
    p.update(rent=RENT_TIER * t(1.0, 2.2, 1.3), ag=t(1.2, 3.2, 2.2), est=t(50, 600, 200), up=t(3, 30, 10),
             mrv=t(1, 10, 4), ovh=t(.05, .35, .15))
    return p

def simulate(draw, n=N, r=R, key="surv"):
    rng = random.Random(SEED); C = T = Tot = End = 0.0; cs = []
    for _ in range(n):
        o = run(draw(rng), r); C += o["c"]; T += o[key]; Tot += o["tot"]; End += o["end"]
        cs.append(o["c"] / o[key] if o[key] > 1e-9 else INF)
    cs.sort(); share = lambda x: sum(c <= x for c in cs) / n
    return dict(expected=C / T, cash=Tot / End, mixed=C / End, median=cs[n // 2], p10=cs[n // 10], p90=cs[9 * n // 10],
                none=share(INF) - sum(c < INF for c in cs) / n, le20=share(20), le50=share(50), le100=share(100), t_ha=End / n / YEARS)

def P(**k): return k
CASES = {
 "Acre": dict(worst=P(ag=1.0, soil=0, rent=91, prem=.6, est=1024, up=45, mrv=15, ovh=.45, leak=.55, bau=.40, alb=.15, h=.08),
              central=P(ag=2.1, soil=.2, rent=73, prem=.2, est=500, up=20, mrv=6, ovh=.20, leak=.25, bau=.12, alb=.03, h=.015),
              best=P(ag=3.0, soil=.415, rent=24, prem=0, est=190, up=10, mrv=2, ovh=.10, leak=.05, bau=.057, alb=0, h=.004)),
 "Para": dict(worst=P(ag=0.8, soil=0, rent=145, prem=.6, est=1024, up=45, mrv=15, ovh=.45, leak=.55, bau=.40, alb=.15, h=.08),
              central=P(ag=1.6, soil=.2, rent=90, prem=.2, est=500, up=20, mrv=6, ovh=.20, leak=.25, bau=.12, alb=.03, h=.015),
              best=P(ag=2.1, soil=.415, rent=50, prem=0, est=190, up=10, mrv=2, ovh=.10, leak=.05, bau=.057, alb=0, h=.004)),
 "paper": dict(worst=P(ag=1.2, soil=0, rent=RENT_TIER * 2.2, prem=.6, est=600, up=30, mrv=10, ovh=.35, leak=.55, bau=.40, alb=.15, h=.08),
              central=P(ag=2.2, soil=.2, rent=RENT_TIER * 1.3, prem=.2, est=200, up=10, mrv=4, ovh=.15, leak=.25, bau=.12, alb=.03, h=.015),
              best=P(ag=3.2, soil=.415, rent=RENT_TIER, prem=0, est=50, up=3, mrv=1, ovh=.05, leak=.05, bau=.057, alb=0, h=.004))}
AREA = {"Acre": .10e6, "Para": 1.0e6}     # enrolled hectares [A]; Acre has about 380,000 ha of degraded pasture [S]
SIM = {"Acre": simulate(acre), "Para": simulate(para), "paper": simulate(paper), "blind": simulate(blind, key="net")}
rows = []
def add(m, v, u="USD2025/net t", tag="D on S and A", why=""): rows.append([m, v if isinstance(v, str) else sig(v), u, tag, why])
NAME = {"Acre": "Acre degraded pasture (documented price and area; no site)", "Para": "Para pasture (documented price; area not sourced)", "paper": "cheapest modeled land (PAPER CASE)"}
WHY = {"worst": "every input at its poor end; loss stays near the measured unpaid rate", "central": "middle inputs, no refusal or collapse",
       "best": "every input at its favorable end: a floor, not an estimate"}
LEV = {}
for k in ("Acre", "Para", "paper"):
    for c in ("worst", "central", "best"):
        o = run(CASES[k][c]); LEV[k, c] = o["c"] / o["surv"]
        add(f"{NAME[k]}: {c}", LEV[k, c], why=WHY[c])
        if c == "central":
            add(f"{NAME[k]}: central, cash / standing tonnes, nothing discounted", o["tot"] / o["end"], why="other convention, shown beside")
            add(f"{NAME[k]}: central, discounted cost / undiscounted tonnes", o["c"] / o["end"], why="inconsistent; shown only to size the error")
    s = SIM[k]
    add(f"{NAME[k]}: expected (E20)", s["expected"], why="ratio of expectations; costs and tonnes both at 7.5 %")
    add(f"{NAME[k]}: expected, cash / standing tonnes, nothing discounted", s["cash"], why="other convention, shown beside")
    add(f"{NAME[k]}: expected, discounted cost / undiscounted tonnes", s["mixed"], why="inconsistent; shown only to size the error")
    for m in ("median", "p10", "p90"): add(f"{NAME[k]}: {m}", s[m], why="across draws")
    for m, l in (("none", "no net removal"), ("le20", "at or below 20"), ("le50", "at or below 50"), ("le100", "at or below 100")):
        add(f"{NAME[k]}: share of draws, {l}", s[m], "fraction")
    add(f"{NAME[k]}: net tonnes per enrolled hectare", s["t_ha"], "tCO2/ha/y", why="physical, 30-year average")
    if k in AREA: add(f"{NAME[k]}: net removal, {sig(AREA[k]/1e6)} Mha enrolled", AREA[k] * s["t_ha"] / 1e6, "Mt/y physical", why="enrolled area is assumed")
add("blind rebuild reproduced (its inputs and loss rule)", SIM["blind"]["expected"], why="should be 63.7")
for k, d in (("Acre", acre), ("Para", para), ("paper", paper)):
    add(f"{NAME[k]}: expected, loss booked when it happens (../forest/ rule)", simulate(d, 60_000, key="net")["expected"], why="60,000 draws")
    add(f"{NAME[k]}: expected at 5 %", simulate(d, 60_000, .05)["expected"], why="60,000 draws")
w_ = simulate(acre_west, 60_000)
add("Acre zones 01 and 02 only (area not found): expected (E20)", w_["expected"], why="60,000 draws; the cheapest documented prices")
add("Acre zones 01 and 02 only: net tonnes per enrolled hectare", w_["t_ha"], "tCO2/ha/y")
z_ = simulate(amaz, 60_000)
add("Western Amazonas low-capacity pasture (area not found): expected (E20)", z_["expected"], why="60,000 draws; rent 8-20, mode 9.7; same upkeep as Acre although far from roads")
add("Western Amazonas low-capacity pasture: share of draws, at or below 20", z_["le20"], "fraction")
for k, v in RENT.items(): add("rent: " + k, v, "USD/ha/y", "D on S", "INCRA price x 770/17524 / 5.53")
for k, v in INCRA.items(): add("land price: " + k, str(v), "BRL/ha", "S", "INCRA land atlas 2025, total property value, December 2024")
add("Acre degraded or degrading pasture", "380000", "ha", "S", "Embrapa as reported by the trade press, 2022")
add("draws per expected case", str(N), "count", "D")
add("rent implied by Busch's cheapest tier", RENT_TIER, "USD/ha/y", "D on S and N", "before the 1.0-2.2 selection factor")
lo, hi = -100, 300
for _ in range(50):
    m = (lo + hi) / 2; o = run(dict(CASES["Acre"]["central"], rent=m)); lo, hi = (m, hi) if o["c"] / o["surv"] < 20 else (lo, m)
add("Acre central case: rent that would give 20", lo, "USD/ha/y")

# ---------------------------------------------------------------- time convention: worked example
def ex(up, yearly, t, r=R):
    a = (1 - (1 + r) ** -30) / r
    return [("steady plant: (capital x charge + yearly cost) / yearly tonnes", (up / a + yearly) / t),
            ("both discounted at 7.5 %", (up + yearly * a) / (t * a)), ("nothing discounted", (up + 30 * yearly) / (30 * t)),
            ("cost discounted, tonnes not", (up + yearly * a) / (30 * t))]
for n, v in ex(500, 100, 10): add("worked example, $500 then $100/y for 10 t/y, 30 years: " + n, v, tag="D")

# ---------------------------------------------------------------- real programmes, 2025$
CPI = {2008: 215.3, 2025: 321.9}                                      # US CPI-U, ../../bio/ [S via N]
coop = (371060 + 100000) / 23084
PROG = [("Humbo, Ethiopia: cash / delivered or verified tonnes", "10.7-11.8", "N on S; one tonnage U", "no community labor, no lost grazing; 0.017 Mt/y"),
        ("COOPEAGRI, Costa Rica: public payments and staff / verified tonnes, nominal", coop, "D on S", "$371,060 + $100,000 for 23,084 t, 2006-2012; 43 % of land natural regeneration"),
        ("COOPEAGRI, 2025$", coop * CPI[2025] / CPI[2008], "D on S", "2008 taken as mid-year of spending; no farmer cost"),
        ("China, six national programmes (Lu 2018)", "21.2", "S by first session; page showed a bot check to the second", "dollar year not seen; planting and protection, not only regrowth"),
        ("China, national forest programmes (Zhang 2024), 118.9 per t C", 118.9 / CO2_C, "U: abstract in search result only", "dollar year not seen; planting and regrowth"),
        ("Atlantic Forest second growth, measured plots, 15.1 kg C per US$", 1000 / 15.1 / CO2_C, "D on S (abstract)", "a study, not a programme; includes land; no loss, leakage or monitoring")]
for a, b, t, w in PROG: add("real: " + a, b, tag=t, why=w)
# What Humbo would cost with land and upkeep paid: cost $1.94 M and 16.5 kt/y for 30 years [N]
hum = {}
for lab, land in (("$20/ha/y", 20), ("$60/ha/y", 60)):
    a = (1 - (1 + R) ** -30) / R; hum[lab] = 8.37 + land * 2728 / (181650 / 11)
    add(f"real: Humbo over 30 years at the same pace, plus {lab} for land, labor and upkeep", hum[lab], tag="D on N and A", why="before leakage, loss and failure; forecast after 2017")

# ---------------------------------------------------------------- independent check (1 Jan 2027, second AI session)
def fixed(base, **fix):
    def d(rng):
        p = base(rng); p.update(fix); return p
    return d
def rent_times(base, f):
    def d(rng):
        p = base(rng); p["rent"] *= f; return p
    return d
def site(rent, ag):
    def d(rng):
        p = base_draw(rng); p["rent"] = rng.triangular(*rent); p["ag"] = rng.triangular(*ag); return p
    return d
def r30(crf):                                  # discount rate whose 30-year capital recovery factor equals crf
    lo, hi = 1e-6, .2
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if m / (1 - (1 + m) ** -30) < crf else (lo, m)
    return lo
add("check: discount rate equal to a 7.5 % capital recovery factor over 30 years", r30(.075), "fraction", "D")
for k, d, up in (("Acre", acre, 20), ("Para", para, 20), ("paper", paper, 10)):
    add(f"check: {k}: expected at that rate", simulate(d, 60_000, r30(.075))["expected"], why="60,000 draws")
    for lab, fx in (("loss rate", dict(h=.015)), ("leakage", dict(leak=.25)), ("upkeep", dict(up=up)),
                    ("loss, leakage and upkeep", dict(h=.015, leak=.25, up=up)),
                    ("loss, leakage and upkeep, and no refusal or collapse", dict(h=.015, leak=.25, up=up, refused=False, collapse=0))):
        add(f"check: {k}: expected with {lab} fixed at central", simulate(fixed(d, **fx), 60_000)["expected"], why="other inputs still drawn")
    for h in (.03, .05, .08):
        add(f"check: {k}: expected if the yearly loss is {h:.0%}", simulate(fixed(d, h=h), 60_000)["expected"], why="unpaid secondary forest loses about 8 % a year (Nunes: 35 % in 5 years)")
    add(f"check: {k}: expected if land costs 7.5 % of its price a year instead of its lease", simulate(rent_times(d, .075 / YIELD), 60_000)["expected"])
for lab, rent, ag in (("Para south-west highways only (rent 52, growth 2.1)", (44, 62, 52), (1.0, 3.0, 2.1)),
                      ("Para zone 1 only (rent 145, growth 1.25)", (123, 167, 145), (0.8, 1.7, 1.25)),
                      ("Acre with disturbed-pasture growth (1.6)", (55, 91, 73), (0.8, 2.7, 1.6)),
                      ("western Amazonas with north-west growth (2.5)", (8, 20, 9.7), (1.8, 3.2, 2.5))):
    add(f"check: {lab}: expected", simulate(site(rent, ag), 60_000)["expected"])
add("check: Acre zones 01 and 02 (about 11 % of the herd, so about 43,000 ha): net removal", 43_000 * w_["t_ha"] / 1e6, "Mt/y physical", "D on S and A")
add("check: Acre rent weighted by cattle share: zone 03 (88.7 %), Tarauaca (7.5 %), Jurua (3.8 %)",
    .887 * RENT["Acre zone 03 (Rio Branco), low capacity"] + .075 * RENT["Acre zone 02 (Feijo, Tarauaca), low capacity"] + .038 * RENT["Acre zone 01 (Cruzeiro do Sul), low capacity"], "USD/ha/y", "D on S")
add("check: paper case mean rent", RENT_TIER * 1.5, "USD/ha/y", "D on A")
add("check: paper: expected if rent is fixed at 80 % of the tier rent before selection", simulate(fixed(paper, rent=RENT_TIER * .8), 60_000)["expected"])
add("check: paper: that rent", RENT_TIER * .8, "USD/ha/y", "D on S and A")
# observed programmes turned roughly into all-in costs: leakage and would-regrow-anyway from the settled draws; no later loss, no discounting
def allin(cost, n=200_000):
    rng = random.Random(SEED); C = T = 0.0
    for _ in range(n):
        p = base_draw(rng); C += cost(rng); T += (1 - p["leak"]) * (1 - p["bau"])
    return C / T
HA_T = 2728 * 12 / 181650                                              # Humbo hectare-years per tonne, 2006-2017 [N]
add("check: Humbo all-in, land and community labor free", allin(lambda g: g.triangular(10.7, 11.8, 11.2)), why="rough E20; later loss and discounting left out")
add("check: Humbo all-in, land and labor counted, to the reporting date", "33", tag="N", why="settled 1 Jan 2027 with ../../forest_design/programmes.csv; 46.7 if only carbon standing at year 30 counts")
add("check: COOPEAGRI all-in, to the reporting date", "54.5", tag="N", why="settled 1 Jan 2027 with ../../forest_design/programmes.csv; 83.4 if only carbon standing at year 30 counts")
add("check: Atlantic Forest plots all-in, rough (20 % overhead and monitoring added)", allin(lambda g: 1.2 * 1000 / 15.1 / CO2_C), why="study, not a programme")
add("check: China national programmes all-in, rough", allin(lambda g: 21.2), why="what the figure includes is unknown")

# ---------------------------------------------------------------- supply on the modeled curve
CURVE = [(0, 0), (5, 3.3), (10, 5.9), (15, 8.8), (20, 12.0), (25, 14.8), (30, 17.0), (35, 18.7), (40, 20.0), (50, 21.8), (60, 23.0), (80, 24.4), (100, 25.1)]
DEF, MEDIAN, LAND, PHYS = 1.22, 23.8, 4770 / 4910, 30 / PVF           # as ../../renewal/renewal.py
def supply(p):
    for (a, x), (b, y) in zip(CURVE, CURVE[1:]):
        if p <= b: return x + (y - x) * (p - a) / (b - a)
    return CURVE[-1][1]
def avg_base(p):
    s = 0
    for (a, x), (b, y) in zip(CURVE, CURVE[1:]):
        hi = min(p, b)
        if hi <= a: break
        s += (y - x) * (hi - a) / (b - a) * (a + hi) / 2
    return s / supply(p)
occ = lambda h: (1 - exp(-30 * h)) / (30 * h)
alive30 = lambda h: exp(-30 * h)
F_AAA, F_BBB, H_ATL = -log(.8) / 100, -log(.4) / 100, 1.37 / (3.1 * 15.6 + 1.37 * 7.9)
def rdraw(rng):                                                       # the renewal note's draw, unchanged
    t, ln = rng.triangular, lambda med, ratio: exp(rng.gauss(log(med), log(ratio) / 3.29))
    return dict(L=t(1.0, 1.6, 1.15), O=t(.10, .30, .15), mrv=ln(1.5, 20), leak=t(.05, .40, .20), non=t(0, .30, .10),
                h=min(.08, ln(.012, 8.75)), g=ln(.9, 2.8), alb=t(0, .5, .2), guard=t(.02, .10, .04),
                f=exp(rng.uniform(log(F_AAA), log(F_BBB))), P=t(45, 75, 60), redo=t(1, 6, 3))
rng = random.Random(SEED); D = [rdraw(rng) for _ in range(N)]
for d in D:
    d["net"] = d["g"] * (1 - d["leak"]) * (1 - d["non"]) * alive30(d["h"])
    d["k"] = DEF * d["L"] * (1 + d["O"]) * occ(d["h"]); d["m"] = d["mrv"] * d["g"]
K, M, G = (sum(d[x] for d in D) / N for x in ("k", "m", "net"))
r2 = random.Random(777); K2 = M2 = G2 = 0.0                           # its second model's loads, unchanged
for d in D:
    h = min(.08, exp(r2.gauss(log(.020), log(8) / 3.29))); g = exp(r2.gauss(log(.8), log(2.9) / 3.29))
    w = r2.triangular(1.0, 2.2, 1.3); fail = r2.random() < .15
    K2 += DEF * d["L"] * (1 + d["O"]) * occ(h) * w / N; M2 += (d["mrv"] + 20 * d["guard"]) * g / N
    G2 += 0 if fail else g * (1 - d["leak"]) * (1 - d["non"]) * alive30(h) / N
SUPP = {}
for x in (20, 50):
    for lab, k, m, g in (("first model's loads", K, M, G), ("second model's loads", K2, M2, G2)):
        top = max(0, (x * g - m) / k); mt = supply(top) * 1000 / 30 * g; SUPP[x, lab] = (1.48 * mt, 2.1 * mt)
        add(f"paper supply, each site expected at or below {x}: {lab}", f"{sig(1.48*mt,2)}-{sig(2.1*mt,2)}", "Mt/y physical", "D on S and A",
            f"sites up to 2020${sig(top)}; {sig(mt)} Mt/y in discounted tonnes; potential, not uptake")

# ---------------------------------------------------------------- renewal for 1,000 years
T, LAG, CAP = 1000, 20, .04
ann = lambda r, t=T: t if abs(r) < 1e-12 else (1 - exp(-r * t)) / r
VAR = ["A rent land; losses replaced on new land", "B buy land; losses replaced on new land", "C buy land; lost forest regrows in place",
       "E buy land; losses replaced by stored fermentation CO2", "F buy land; everything moved to stored fermentation CO2 in year 50"]
W = sum(d["net"] for d in D)
def fund(v, d, r, b, add0):
    """Renewal note's fund. b sets land; add0 is extra first cost per net tonne that is not land."""
    c0 = (b * d["k"] + d["m"]) / d["net"] + add0
    rent = b * LAND * DEF * d["L"] * (1 + d["O"]) / PVF / PHYS / d["g"] / ((1 - d["leak"]) * (1 - d["non"]))
    h, P_, B = d["h"], d["P"], 1 + d["h"] * LAG
    if v[0] == "A": return B * (c0 + (rent + d["guard"]) * ann(r) + h * c0 * ann(r))
    buy = c0 + rent / CAP
    if v[0] == "B": return B * (buy + d["guard"] * ann(r) + h * buy * ann(r))
    if v[0] == "C": return B * (buy + (d["guard"] + h * d["redo"]) * ann(r))
    if v[0] == "E": return buy + (d["guard"] + h * P_) * ann(r + h)
    return buy + (d["guard"] + h * P_) * ann(r + h, 50) + P_ * exp(-(r + h) * 50)
def stored(v, d):
    f, h = d["f"], d["h"]; hx = max(h, H_ATL) + 1e-9
    if v[0] in "ABC": return exp(-f * T) + f / (hx - f) * (exp(-f * T) - exp(-hx * T))
    s = 50 if v[0] == "F" else T
    a = f + h; keep = exp(-a * s); moved = h / a * (1 - keep)
    left = f / (hx - a) * (keep - exp(-hx * s)) if abs(hx - a) > 1e-7 else f * s * keep
    return moved + keep + left * (exp(-hx * (T - 50)) if v[0] == "F" else 1)
S1000 = {v: sum(d["net"] * stored(v, d) for d in D) / W for v in VAR}
BUSCH = avg_base((20 * G - M) / K)
E_first = lambda b: (b * K + M) / G
firsts = [("renewal note's own first cost (check)", E_first(BUSCH)), ("paper case, settled", SIM["paper"]["expected"]), ("Acre, settled", SIM["Acre"]["expected"])]
ren, LOW = [], []
SUB = D[:40_000]; WS = sum(d["net"] for d in SUB)
for lab, c in firsts:
    for v in VAR:
        for r in (0, .02, .03):
            full, S_ = (D, W) if lab.startswith("renewal") else (SUB, WS)
            up = sum(d["net"] * fund(v, d, r, (c * G - M) / K, 0) for d in full) / S_       # land scaled with cost
            lowb = sum(d["net"] * fund(v, d, r, BUSCH, c - E_first(BUSCH)) for d in full) / S_  # land as in the note
            ren.append([lab, sig(c), v, r, sig(lowb), sig(up), sig(S1000[v]), sig(lowb / S1000[v]), sig(up / S1000[v]),
                        "yes" if min(lowb, up) <= 20 else "no"])
            if not lab.startswith("renewal"): LOW.append((lowb, up, lab, v, r))
def write(name, head, rs):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rs)
write("renewal_at_settled_cost.csv", ["first_cost_case", "first_cost_usd_per_t", "variant", "real_discount_rate", "fund_steward_never_fails_land_cost_as_in_note",
      "fund_steward_never_fails_land_cost_scaled_up", "share_stored_year_1000_if_steward_can_fail", "usd_per_t_still_stored_with_failure_low",
      "usd_per_t_still_stored_with_failure_high", "any_at_or_below_20"], ren)
for c, r in ((8.5, .02), (9.5, .03)):          # the renewal note's stated thresholds, checked
    add(f"check: fund, variant C, first cost {c}, {r:.0%} real, steward never fails", sum(d["net"] * fund(VAR[2], d, r, (c * G - M) / K, 0) for d in SUB) / WS, tag="D on N")
add("check: fund, variant C, paper first cost, 5% real, steward never fails", sum(d["net"] * fund(VAR[2], d, .05, BUSCH, firsts[1][1] - E_first(BUSCH)) for d in SUB) / WS, why="the lowest-cost rate the renewal note tabulated")
add("lowest renewed cost at settled first costs, steward never fails", min(LOW)[0], why=f"{min(LOW)[2]}; {min(LOW)[3]}; {min(LOW)[4]:.0%} real")
write("settled.csv", ["quantity", "value", "unit", "tag", "basis"], rows)

# ---------------------------------------------------------------- differences
a, b, c = "renewal note (A)", "check on it (B)", "blind rebuild"
DIFF = [
 ["regrowth", "Busch modeled map, x0.9 (90 % range 0.54-1.5)", "same map, x0.8", "1.7 t C/ha/y aboveground (0.9-3.0), Amazon", "Acre 2.1 (1.0-3.0); Para 1.6 (0.8-2.1); paper 2.2 (1.2-3.2)", "Heinrich 2021 [S]: four regions. Check: eastern Acre is in the SOUTH-WEST region (Fig. 2a), not north-west; 2.1 holds there only as a blend of its undisturbed (about 2.7) and burnt (about 1.2) curves over 30 years [D on Fig. 3c, A]. Para 1.6 is favorable for its south-east zones (about 1.2) and low for its south-west zone (about 2.2)"],
 ["land: observed or modeled", "modeled quasi-rent; implies about $16/ha/y at my growth", "same x1.0-2.2", "$50-140/ha/y: national lease [S], frontier discount [A]", "Acre 55-91 (check: was 24-78); Para 50-145; paper 16 x 1.0-2.2", "INCRA land atlas 2025 [S] times the national lease/price ratio [D]: price observed by zone, rent derived. The atlas figure used is total property value (VTI); bare land (VTN) is about 15 % less. Check: about 89 % of Acre's cattle are in the dearest zone, so the mode is $73, not $45"],
 ["establishment", "Busch median $140/ha", "same", "$190-1,024/ha, mode 500", "500 on real land; 200 on paper land", "BNDES-IDB range for assisted regeneration, news report [S]; Busch median [S] suits passive regrowth"],
 ["protection and upkeep", "years 1-5 only, plus none", "$0.02-0.10 per stored tonne in years 6-30", "$10-45/ha/y for 30 years", "30 years: 10-45 real, 3-30 paper", "a loss rate below the unpaid one needs guarding; dollar values are [A] everywhere"],
 ["monitoring and verification", "median $1.5/t (0.13-11.4)", "same", "$2-15/ha/y plus $0.23/t levy", "rebuild's", "same size per tonne; Pearson range [S via N]"],
 ["overhead and landholder payments", "15 % overhead; +15 % on land", "same", "20 % overhead; +20 % on rent", "rebuild's", "COOPEAGRI [S]: staff cost added 27 % to payments; owners lost about $70/ha and did not renew"],
 ["leakage", "5-40 %, mode 20", "same", "5-55 %, mode 25", "rebuild's", "Verra module default 0.75 x 0.40 = 0.30 of lost output from new land [S]; share of carbon is [A]; evidence cannot separate the two"],
 ["additionality", "0-30 % beyond Busch", "same", "5-35 %", "rebuild's", "equal evidence. Not settled: Brazilian law may already require some restoration [U]"],
 ["yearly loss on paid land", "1.2 %", "2.0 %", "1.5 % (0.4-6)", "1.5 %, range kept", "nobody measured paid land. Unpaid: 35 % recleared in 5 years [S]. Cannot be decided"],
 ["how a loss is counted", "only carbon standing at year 30", "same", "booked in the year of loss, discounted", "only carbon standing at year 30", "the study's net accounting gives no credit for carbon that has gone again. This matters: booking losses when they happen lowers the expected cost by about 18 % (settled.csv)"],
 ["project failure or refusal", "none", "15 % add nothing", "10 % refused, 10 % collapse", "rebuild's", "E20 rules require it. Macintosh 2024 [S]: 143 of 182 Australian projects showed no real gain, so this may be light"],
 ["saturation", "Busch curve, 30 years", "same", "slows after year 20", "slows after year 20", "Heinrich [S]: disturbed stands plateau at 11-40 years"],
 ["albedo", "separate: 12.5 to 16", "not included", "0-15 % inside", "0-15 % inside", "Hasler 2024 [S]: only 6 % of moist tropical area has an offset over 50 %; 66 % of project pixels worldwide have 20 % or more"],
 ["time convention", "tonnes and cost at 5 % (Busch)", "same", "both at 7.5 %", "both at 7.5 %", "as a steady plant's cost per tonne; Richards and Stokes 2004 eq. 6 [S]. Check: the study's 7.5 % capital recovery factor equals a 6.3 % rate over 30 years; both rates are shown"],
 ["supply unit", "discounted tonnes", "discounted; physical added", "physical", "physical", "a yearly supply is a physical quantity"]]
write("differences.csv", ["line", a, b, c, "settled", "ruling_and_evidence"], DIFF)

# ---------------------------------------------------------------- ledger
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
        "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
INC = "land rent and owner premium; establishment; 30 years of upkeep; monitoring and levy; overhead; leakage; additionality; yearly loss; refusal and collapse; albedo; own emissions"
MISS = "loss on paid land, leakage share, premium, upkeep assumed; nothing paid after year 30"
SRC = "incra;btg;heinrich;bndes;vmd0054;nunes;hasler"
L = []
def row(v, net, low, scale, miss, src=SRC, ev="AI reconciliation of AI desk estimates", route="forest regrowth, class C (decades)", dur="C", inc=INC, bind="land rent; regrowth; loss"):
    L.append([route, v, ev, 2025, "", "", net if isinstance(net, str) else sig(net), low if isinstance(low, str) else sig(low), dur, scale, inc, miss, bind, src, "D on S and A"])
for k in ("Acre", "Para", "paper"):
    s = SIM[k]; site = ("zone prices and state pasture area documented; no contracted site; enrolled area assumed; " if k == "Acre" else "zone prices documented; no pasture area sourced; no contracted site; " if k == "Para" else "") if k != "paper" else "PAPER CASE: modeled land, no documented site; "
    row(f"{NAME[k]}, documented-worst" if k != "paper" else f"{NAME[k]}, worst", LEV[k, "worst"], "", "", site + MISS)
    row(f"{NAME[k]}, central", LEV[k, "central"], "", "", site + MISS)
    row(f"{NAME[k]}, best-defensible (floor)", LEV[k, "best"], LEV[k, "best"], "", "PAPER CASE: every input assumed at its favorable end; " + site + MISS)
    row(f"expected (E20), {NAME[k]}", s["expected"], s["p10"], sig(AREA[k] * s["t_ha"] / 1e6) if k in AREA else "", site + MISS)
row("real programme: Humbo, Ethiopia", "10.7-11.8", "", "0.017", "PARTIAL COST, not all-in (about 19-27 rough all-in); documented site; assumes community labor and lost grazing cost nothing; loss, leakage and later cost left out", "bio_note", "actual spending to 2011, then plans; one tonnage unverified", inc="establishment; implementation; transaction")
row("real programme: COOPEAGRI, Costa Rica (mixed activities)", coop * CPI[2025] / CPI[2008], "", "0.0036", "farmers' own cost; Bank cost; storage after 2012", "coopeagri", "completion report", inc="payments to landholders; agency staff")
for lowb, up, lab, v, r in LOW:
    row(f"{v}; {r:.0%} real; first cost {lab}; steward never fails", f"{sig(lowb)}-{sig(up)}", "", "", "not class A: a fund and a steward for 1,000 years are assumed; " + MISS, SRC + ";renewal_note;badgley",
        route="forest regrowth, class C renewed for 1,000 years by a fund", dur="class C renewed; financial equivalence", inc="first cost; land; guarding; replacement; spare stock", bind="discount rate; steward")
write("ledger.csv", HEAD, L)
if __name__ == "__main__":
    for r in rows: print(" | ".join(map(str, r[:3])))
    for r in ren: print(r)
