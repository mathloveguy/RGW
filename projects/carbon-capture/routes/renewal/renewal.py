"""Class C forest regrowth at expected cost, and the cost of renewing it for 1,000 years.

Labeled rule change: nothing here is class A supply. Standard library, no network, deterministic.
Tags: [S] read in source, [D] derived, [A] assumed, [U] unverified, [N] sibling note.
Writes forest_costs.csv, supply.csv, renewal.csv, survival.csv, conditions.csv, methods.csv,
special_cases.csv, ledger.csv. sources.csv is kept by hand.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
N = 200_000
exp, log = math.exp, math.log

# ---------------------------------------------------------------- inputs
# Busch et al. 2024 Fig. 4, natural regeneration: (2020$/t, Gt over 30 years, both discounted at
# 5 %). 20, 50 and 100 are quoted in the text [S]; the rest read by eye from the figure [S].
CURVE = [(0, 0), (5, 3.3), (10, 5.9), (15, 8.8), (20, 12.0), (25, 14.8), (30, 17.0), (35, 18.7),
         (40, 20.0), (50, 21.8), (60, 23.0), (80, 24.4), (100, 25.1)]
DEF = 1.22                        # 2020$ -> 2025$, GDP deflator [U, recalled]
MEDIAN = 23.8                     # median site, 2020$/t [S]
LAND = 4770 / (4770 + 140)        # land share of cost, Busch medians [D from S]
PVF = (1 - 0.95 ** 30) / 0.05     # Busch discount sum, 30 years [D]
PHYS = 30 / PVF                   # physical per discounted tonne if growth is even [D]
H_ATL = 1.37 / (3.1 * 15.6 + 1.37 * 7.9)  # Atlantic Forest loss per year of standing [D from S]
F_AAA = -log(1 - 0.20) / 100      # 20 % default in 100 years [S, via Badgley 2022]
F_BBB = -log(1 - 0.60) / 100      # 60 % [S, same]
CAP = 0.04                        # rent/price ratio when land is bought [A]
LAG = 20                          # years for a replacement to grow; extra stock held [A]
RATES = [0, 0.01, 0.02, 0.03, 0.05]
T = 1000

def sig(x, n=3):
    if isinstance(x, str): return x
    if x is None: return ""
    if math.isinf(x): return "no removal"
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")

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

def occ(h): return (1 - exp(-30 * h)) / (30 * h)   # payments stop on cleared land
def alive(h): return exp(-30 * h)                   # carbon left at year 30

def cost(base, L, O, mrv, leak, non, h, g):
    return (base * DEF * L * (1 + O) * occ(h) / g + mrv) / ((1 - leak) * (1 - non) * alive(h))

# ---------------------------------------------------------------- draws
def draw(rng):
    tri, ln = rng.triangular, lambda med, ratio: exp(rng.gauss(log(med), log(ratio) / 3.29))
    return dict(
        L=tri(1.0, 1.6, 1.15),     # payment above modeled land cost; offsite cost [A]
        O=tri(0.10, 0.30, 0.15),   # programme overhead [A]
        mrv=ln(1.5, 20),           # transaction + MRV, 2025$/t; Pearson's range is 0.13-11.4 [S range]
        leak=tri(0.05, 0.40, 0.20),  # displaced farming; top is Pan's 39.6 % forest mean [S top, A rest]
        non=tri(0, 0.30, 0.10),    # non-additional beyond Busch's own deduction [A]
        h=min(0.08, ln(0.012, 8.75)),  # yearly loss under a paid steward [A, below the S rates]
        g=ln(0.9, 2.8),            # growth against the model; site-selection bias [A]
        alb=tri(0, 0.5, 0.2),      # albedo offset, separate column [S range, A shape]
        guard=tri(0.02, 0.10, 0.04),  # guarding + satellite checks, $/stored t/y [A]
        f=exp(rng.uniform(log(F_AAA), log(F_BBB))),  # yearly chance the steward stops [S ends]
        P=tri(45, 75, 60),         # fermentation CO2 stored underground, class A [N]
        redo=tri(1, 6, 3))         # re-establish and re-verify on land already owned, $/t [A]         # fermentation CO2 stored underground, class A [N]
rng = random.Random(20261231)
D = [draw(rng) for _ in range(N)]
for d in D:
    d["net"] = d["g"] * (1 - d["leak"]) * (1 - d["non"]) * alive(d["h"])
    d["k"] = DEF * d["L"] * (1 + d["O"]) * occ(d["h"])
    d["m"] = d["mrv"] * d["g"]
K, M, G = (sum(d[x] for d in D) / N for x in ("k", "m", "net"))
ALB = sum(d["net"] * (1 - d["alb"]) for d in D) / N
expected = lambda base: (base * K + M) / G
base_marg = (20 * G - M) / K                      # dearest site whose own expected cost is $20
lo, hi = 1.0, 40.0
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if expected(avg_base(mid)) <= 20 else (lo, mid)
base_avg = lo                                     # portfolio whose AVERAGE expected cost is $20
mt = lambda p: supply(p) * 1000 / 30 * G          # discounted Gt / 30 y, net

def spread(base):
    c = sorted((base * d["k"] + d["m"]) / d["net"] for d in D)
    q = lambda x: c[int(x * N)]
    return q(.1), q(.5), q(.9), sum(x <= 20 for x in c) / N, sum(x <= 50 for x in c) / N, sum(x <= 100 for x in c) / N

# ---- second model's judgment (independent check, 31 Dec 2026): same land, five changes, all [A]
r2 = random.Random(777)
ALT = [dict(h=min(.08, exp(r2.gauss(log(.020), log(8) / 3.29))),    # paid steward; unpaid measures 2.3-7.4 %
            g=exp(r2.gauss(log(.8), log(2.9) / 3.29)),             # delivery against model (Humbo 54 %)
            W=r2.triangular(1.0, 2.2, 1.3),                        # cheapest modeled land rent is biased low
            fail=r2.random() < .15) for _ in range(N)]             # project adds nothing (Australian HIR)
PARTS = ("h", "g", "W", "fail", "guard")                           # guard: years 6-30, guard x 20 per tonne
def second(on=PARTS):
    out = []
    for d, a in zip(D, ALT):
        h, g = a["h"] if "h" in on else d["h"], a["g"] if "g" in on else d["g"]
        k = DEF * d["L"] * (1 + d["O"]) * occ(h) * (a["W"] if "W" in on else 1)
        m = (d["mrv"] + (20 * d["guard"] if "guard" in on else 0)) * g
        out.append((k, m, 0 if "fail" in on and a["fail"] else g * (1 - d["leak"]) * (1 - d["non"]) * alive(h)))
    return out
def means(S): return [sum(x[i] for x in S) / N for i in range(3)]

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---------------------------------------------------------------- A. forest costs
CEN = (1.15, .15, 1.5, .2, .1, .012, 1)
doc = cost(MEDIAN, 1.3, .3, 11.38, .396, .3, H_ATL, 1)
cen_med = cost(MEDIAN, *CEN)
cen = cost(avg_base(base_marg), *CEN)
best = cost(avg_base(5), 1, .1, .13, .05, 0, .003, 1)
B0 = avg_base(base_marg)
E0 = expected(B0)
anr_add = (1.30e6 / 2728 - 140) / (60.2 * 3.67)    # Humbo spend/ha against Busch's $140/ha [D from N]
F = [("stress: median site, high loads (partly assumed)", doc),
     ("central: median site", cen_med),
     ("central: cheapest-land deployment", cen),
     ("frontier's $5 tier (sites up to 2020$4.02): central", cost(avg_base(4.02), *CEN)),
     ("frontier's $5 tier (sites up to 2020$4.02): expected", expected(avg_base(4.02))),
     ("best: cheapest tier, every load favorable", best),
     ("expected (E20): cheapest-land deployment", E0),
     ("expected, same, albedo-corrected (climate-equivalent)", E0 * G / ALB),
     ("expected (E20): median site", expected(MEDIAN)),
     ("expected: assisted regeneration, same land", expected(B0 + anr_add)),
     ("plantation, no wood revenue, medians, before loads (2020$)", (3729 + 5054) / (44.6 * 3.67)),
     ("plantation, wood products not counted, before loads (2020$)", (3729 + 5054) / (21.1 * 3.67))]
sp = spread(B0)
S2 = second(); K2, M2, G2 = means(S2)
expected2 = lambda base: (base * K2 + M2) / G2
c2 = sorted((B0 * k + m) / n if n > 0 else math.inf for k, m, n in S2)
F += [("second judgment: expected, cheapest-land deployment", expected2(B0)),
      ("second judgment: expected, median site", expected2(MEDIAN))]
for part, label in zip(PARTS, ("loss rate", "delivery", "land-rent selection bias", "project failure", "guarding")):
    k_, m_, g_ = means(second((part,)))
    F.append((f"second judgment: only the {label} change", (B0 * k_ + m_) / g_))
frozen = {"documented": 203.5, "central median": 67.2, "best": 3.80, "expected cheapest-land": 12.5,
          "supply Mt/y each site <= 20": 41.0, "supply Mt/y average <= 20": 78.6}
rows = [[a, sig(b)] for a, b in F]
rows += [["E20 deployment " + n, sig(v)] for n, v in zip(("p10", "median", "p90", "share <=20", "share <=50", "share <=100"), sp)]
rows += [["second judgment " + n, sig(v)] for n, v in (("p10", c2[int(.1 * N)]), ("median", c2[int(.5 * N)]), ("p90", c2[int(.9 * N)]), ("share <=20", sum(x <= 20 for x in c2) / N))]
rows += [["frozen blind: " + k, sig(v)] for k, v in frozen.items()]
write("forest_costs.csv", ["case", "usd2025_per_net_t_or_share"], rows)
# Busch's supply is in DISCOUNTED tonnes. Physical tonnes per discounted tonne: 1.48 (front-loaded
# growth) to 2.1 (S-shaped), 1.91 if even; see the separate check, kept outside the repository [D].
phys = lambda x: f"{sig(1.48 * x, 2)}-{sig(2.1 * x, 2)}"
marg2 = (20 * G2 - M2) / K2
lo, hi = 0.0, 40.0
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if expected2(avg_base(mid)) <= 20 else (lo, mid)
mt2 = lambda p: supply(p) * 1000 / 30 * G2
SUP = [("note: every site expected <= 20", base_marg, E0, mt(base_marg)), ("note: average expected <= 20", base_avg, 20, mt(base_avg)),
       ("second judgment: every site expected <= 20", marg2, expected2(avg_base(marg2)), mt2(marg2)),
       ("second judgment: average expected <= 20", lo, 20, mt2(lo))]
write("supply.csv", ["rule", "top_site_cost_2020usd", "average_expected_cost", "discounted_t_basis_mt_per_y",
                     "physical_mt_per_y_30y_average", "discounted_basis_at_20pct_uptake_assumed"],
      [[n, sig(p), sig(c), sig(x), phys(x), sig(.2 * x)] for n, p, c, x in SUP]
      + [["note: every site expected <= 5", "none", "", "0", "0", "0"]])
assert (5 * G - M) / K < 0.5

# ---------------------------------------------------------------- B. renewal
ann = lambda r, t=T: t if abs(r) < 1e-12 else (1 - exp(-r * t)) / r
VARIANTS = ["A rent land; losses replaced on new land", "B buy land; losses replaced on new land",
            "C buy land; lost forest regrows in place",
            "D buy land; new-land price rises 1 %/y to the durable price",
            "E buy land; losses replaced by stored fermentation CO2",
            "F buy land; everything moved to stored fermentation CO2 in year 50"]

def fund(v, d, r, b=None):
    """Endowment in year 0 per net tonne delivered. Year 0 is when the forest is grown."""
    b = B0 if b is None else b                     # average site cost, 2020$/t
    c0 = (b * d["k"] + d["m"]) / d["net"]
    rent = b * LAND * DEF * d["L"] * (1 + d["O"]) / PVF / PHYS / d["g"] / ((1 - d["leak"]) * (1 - d["non"]))
    h, P, B = d["h"], d["P"], 1 + d["h"] * LAG     # B: spare stock while replacements grow
    if v[0] == "A": return B * (c0 + (rent + d["guard"]) * ann(r) + h * c0 * ann(r))
    buy = c0 + rent / CAP
    if v[0] == "B": return B * (buy + d["guard"] * ann(r) + h * buy * ann(r))
    if v[0] == "C": return B * (buy + (d["guard"] + h * d["redo"]) * ann(r))
    if v[0] == "D":
        top = max(P, buy); t = min(T, log(top / buy) / .01)
        later = top * (ann(r) - ann(r, t))
        return B * (buy + d["guard"] * ann(r) + h * (buy * ann(r - .01, t) + later))
    if v[0] == "E": return buy + (d["guard"] + h * P) * ann(r + h)
    return buy + (d["guard"] + h * P) * ann(r + h, 50) + P * exp(-(r + h) * 50)

def stored(v, d, t, fail=True):
    """Expected fraction of the tonne still out of the air at year t."""
    if v == "none": return exp(-d["h"] * t)
    if v == "abandoned": return exp(-max(d["h"], H_ATL) * t)
    f, h = (d["f"] if fail else 0), d["h"]
    hx = max(h, H_ATL) + 1e-9                      # after the steward stops
    if v[0] in "ABCD":
        return exp(-f * t) + (f / (hx - f) * (exp(-f * t) - exp(-hx * t)) if f else 0)
    s = min(t, 50) if v[0] == "F" else t
    a = f + h
    keep = exp(-a * s); moved = h / a * (1 - keep)
    left = f / (hx - a) * (keep - exp(-hx * s)) if abs(hx - a) > 1e-7 else f * s * keep
    if v[0] == "F" and t >= 50: return moved + keep + left * exp(-hx * (t - 50))
    return moved + keep + left

W = sum(d["net"] for d in D)
mean = lambda fn, S=D, w=None: sum(d["net"] * fn(d) for d in S) / (w or W)
S1000 = {v: mean(lambda d: stored(v, d, T)) for v in VARIANTS}
ren, PV = [], {}
for v in VARIANTS:
    for r in RATES:
        PV[v, r] = mean(lambda d: fund(v, d, r))
        ren.append([v, r, sig(PV[v, r]), "1", sig(PV[v, r]), sig(S1000[v]), sig(PV[v, r] / S1000[v])])
write("renewal.csv", ["variant", "real_discount_rate", "fund_needed_usd_per_t", "stored_1000y_if_steward_lasts",
      "usd_per_t_still_stored_if_steward_lasts", "stored_1000y_with_steward_failure", "usd_per_t_still_stored_with_failure"], ren)
surv = [[n] + [sig(mean(lambda d: stored(v, d, t))) for t in (100, 300, 1000)] for n, v in
        [("no renewal, steward guards forest forever", "none"), ("no renewal, abandoned at year 0", "abandoned")]
        + [(v + "; steward can fail", v) for v in VARIANTS]]
write("survival.csv", ["case", "stored_100y", "stored_300y", "stored_1000y"], surv)

# conditions for <= $20, on a 20,000-draw subset
SUB = D[:20000]; WS = sum(d["net"] for d in SUB)
def solve(fn, a, b):                               # fn decreasing in x; smallest x with fn(x) <= 20
    if fn(b) > 20: return None
    if fn(a) <= 20: return a
    for _ in range(22):
        m = (a + b) / 2
        a, b = (a, m) if fn(m) <= 20 else (m, b)
    return b
cond = []
for v in VARIANTS:
    r1 = solve(lambda r: mean(lambda d: fund(v, d, r), SUB, WS), 0, .25)
    r2 = solve(lambda r: mean(lambda d: fund(v, d, r), SUB, WS) / S1000[v], 0, .25)
    cond.append([v, "minimum real discount rate", "steward never fails", sig(r1) if r1 is not None else "none up to 0.25"])
    cond.append([v, "minimum real discount rate", "steward can fail; per tonne still stored", sig(r2) if r2 is not None else "none up to 0.25"])
    for r in (.02, .03):
        x = solve(lambda s: mean(lambda d: fund(v, d, r, 2.5 * (1 - s)), SUB, WS), 0, .999)
        if x is None: cond.append([v, f"highest first cost at {r:g}", "steward never fails", "none: over 20 even on free land"])
        else:                                      # average cost is half the top cost up to $5
            b = 2.5 * (1 - x)
            cond.append([v, f"highest first cost at {r:g}", "steward never fails", f"{sig(expected(b))} (sites up to 2020${sig(2*b)}; {sig(mt(2*b))} Mt/y potential)"])
vc = VARIANTS[2]
for r in (0, .02, .03):
    for keep in (.1, .25, .5, 1):
        s = S1000[vc] + (1 - S1000[vc]) * keep     # forest that outlives its steward unaided
        cond.append([vc, f"per tonne still stored at {r:g}", f"steward can fail; {keep:.0%} of forest survives anyway", sig(PV[vc, r] / s)])
    cond.append([vc, f"fund at {r:g} on almost free land", "steward never fails", sig(mean(lambda d: fund(vc, d, r, .01)))])
# a favorable single case, every input at a favorable value
fav = dict(D[0], L=1, O=.1, mrv=.13, redo=1, leak=.05, non=0, h=.003, g=1, guard=.02, f=F_AAA, P=45)
fav["net"] = .95 * alive(.003); fav["k"] = DEF * 1.1 * occ(.003); fav["m"] = .13
for r in RATES:
    cond.append(["C, every input favorable (PAPER CASE)", f"fund at {r:g}", "steward never fails; then with AAA failure rate",
                 sig(fund(vc, fav, r)) + "; " + sig(fund(vc, fav, r) / stored(vc, fav, T))])
write("conditions.csv", ["variant", "quantity", "steward", "value"], cond)

# ---------------------------------------------------------------- checks and published methods
sc = [[f"renew $1 every {n} years", r, "unbounded" if r == 0 else sig(1 / (1 - exp(-r * n)), 4),
       sig(sum(exp(-r * n * i) for i in range(math.ceil(T / n))), 4)] for n in (30, 50, 100) for r in RATES]
sc += [["$1, then replace losses at 1.5 %/y", r, "unbounded" if r == 0 else sig(1 + .015 / r, 4), sig(1 + .015 * ann(r), 4)] for r in RATES]
write("special_cases.csv", ["case", "real_discount_rate", "forever_formula", "cut_at_1000_years"], sc)
IRF = [(.2173, None), (.2240, 394.4), (.2824, 36.54), (.2763, 4.304)]  # Joos et al. 2013 [U, recalled]
air = lambda a, b: sum(k * (b - a) if t is None else k * t * (exp(-a / t) - exp(-b / t)) for k, t in IRF)
meth = [["buffer pool 8.7-19.2 % (Badgley 2022)", "100 years only; shown there to be too small", f"{1/(1-.087):.2f}-{1/(1-.192):.2f}"],
        ["Moura-Costa tonne-years, 30 y stored, 100 y horizon", "ignores re-release; CarbonPlan calls it physically invalid", f"{air(0,100)/30:.2f}"],
        ["Lashof tonne-years, 30 y stored, 100 y horizon", "ignores all warming after year 100", f"{air(0,100)/air(70,100):.2f}"],
        ["Lashof tonne-years, 30 y stored, 1,000 y horizon", "same, longer horizon", f"{air(0,1000)/air(970,1000):.1f}"],
        ["social value, 50 y (Groom and Venmans 2023, 0.33-0.5)", "avoided damage in money; needs a discount rate", f"{1/.5:.2f}-{1/.33:.2f}"],
        ["PACT equivalent permanence (Balmford 2023, 0.26-0.39)", "discounted damage; forest-protection archetypes, not regrowth", f"{1/.39:.2f}-{1/.26:.2f}"]]
def scale(m): return "-".join(sig(float(x) * E0) for x in m.split("-"))
write("methods.csv", ["method", "what_it_assumes", "multiplier", "applied_to_the_expected_first_cost"], [m + [scale(m[2])] for m in meth])

# ---------------------------------------------------------------- ledger
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
        "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
INC = "land rent to year 30; establishment; protection (years 1-5 only, as in Busch); overhead; MRV and transaction; leakage; non-additional land; loss to year 30"
MISS = "PAPER CASE (no documented site; modeled land); NOT 1,000-YEAR STORAGE; nothing paid after year 30. Assumed: loss rate under a paid steward, leakage below the top value, overhead, landholder premium, growth bias; no site documented; albedo and later loss left out"
def row(v, gross, nf, net, low, cls, scale_, inc, miss, bind, src, tag="D on S and A"):
    return ["renewal", v, "AI model on published inputs", 2025, gross, nf, net, low, cls, scale_, inc, miss, bind, src, tag]
S_ = "busch2024;piffer2022;wang2020;pearson2014;pan2020"
L_ = [row("natural regeneration, stress: median site and high loads (partly assumed)", "", "", sig(doc), "", "C", "", INC, "later loss; albedo", "land rent", S_),
      row("natural regeneration, central: median site", "", "", sig(cen_med), "", "C", "", INC, "later loss; albedo", "land rent", S_),
      row("natural regeneration, best: cheapest tier with every load favorable", "", "", sig(best), "", "C", "", INC, "PAPER CASE: every load at its favorable end; no documented programme; " + MISS, "land rent", S_),
      row("expected (E20) natural regeneration, every site at or below 20", sig((B0 * K + M) / (sum(d["g"] for d in D) / N)), sig(G / (sum(d["g"] for d in D) / N)), sig(E0), sig(sp[0]), "C", f"{sig(mt(base_marg))} discounted-tonne basis ({phys(mt(base_marg))} physical); {sig(.2*mt(base_marg))} at assumed 20 % uptake", INC, MISS, "cheap land; uptake", S_),
      row("expected (E20) natural regeneration, average at 20", "", "", "20", "", "C", f"{sig(mt(base_avg))} discounted-tonne basis ({phys(mt(base_avg))} physical); {sig(.2*mt(base_avg))} at assumed 20 % uptake", INC, MISS + "; dearest sites cost more than 20", "cheap land; uptake", S_),
      row("expected (E20) natural regeneration, albedo-corrected climate-equivalent", "", "", sig(E0 * G / ALB), "", "C", "", INC + "; albedo", MISS.replace("albedo and later", "later"), "albedo", S_ + ";hasler2024"),
      row("expected (E20) natural regeneration, median site", "", "", sig(expected(MEDIAN)), "", "C", "", INC, "later loss; albedo", "land rent", S_),
      row("expected (E20) assisted regeneration, same land", "", "", sig(expected(B0 + anr_add)), "", "C", "", INC, MISS + "; establishment cost from one project (Humbo)", "cheap land; labor", S_ + ";bio_note"),
      row("expected (E20) natural regeneration, second model's judgment, same land", "", sig(G2 / (sum(x["g"] for x in ALT) / N)), sig(expected2(B0)), sig(c2[int(.1 * N)]), "C", f"{sig(mt2(marg2))} discounted-tonne basis at 20 ({phys(mt2(marg2))} physical)", INC + "; guarding to year 30; 15 % project failure", "PAPER CASE (no documented site); NOT 1,000-YEAR STORAGE. Assumed: every changed input; albedo and loss after year 30 left out; not at or below 20", "loss; delivery; selection bias; project failure", S_ + ";reid2018;macintosh2024", "D on A"),
      row("comparison: buried wood, central (sibling note)", "", "", "72-91", "25-32", "B", "1", "as in replication/biomass", "as in replication/biomass", "wood handling; methane", "biomass_note", "N"),
      row("comparison: field biochar, central (sibling note)", "", "", "112", "22", "B", "1", "as in replication/biomass", "as in replication/biomass", "labor; soot", "biomass_note", "N")]
EQ = "class C renewed; financial equivalence"
for v in VARIANTS:
    for r in (0, .02, .03):
        for fail in (0, 1):
            x = PV[v, r] / (S1000[v] if fail else 1)
            miss = "not class A; assumes a fund earning the stated real rate for 1,000 years" + ("" if fail else ", a steward that never fails") + (", and every forest assumption above" if x <= 20 else "")
            L_.append(row(f"{v}; {r:.0%} real; " + ("steward can fail, per tonne still stored" if fail else "steward never fails"), "", "", sig(x), "", EQ, "",
                          "first cost; land; guarding; replacement; spare stock", miss, "discount rate; steward", S_ + ";badgley2022" + (";biogenic_note" if v[0] in "DEF" else "")))
write("ledger.csv", HEAD, L_)

# ---------------------------------------------------------------- print
for f_ in ("forest_costs", "supply", "survival", "renewal", "conditions", "methods", "special_cases"):
    print("\n== " + f_)
    with open(os.path.join(HERE, f_ + ".csv")) as fh: print(fh.read().strip())
print("\nmean h (tonne-weighted)", sig(mean(lambda d: d["h"])), "Atlantic h", sig(H_ATL), "f", sig(F_AAA), sig(F_BBB),
      "rent $/t/y", sig(mean(lambda d: B0 * LAND * DEF * d["L"] * (1 + d["O"]) / PVF / PHYS / d["g"] / ((1 - d["leak"]) * (1 - d["non"])))),
      "ANR add", sig(anr_add), "air100", sig(air(0, 100), 4), "fav", sig(stored(VARIANTS[1], fav, T)))
