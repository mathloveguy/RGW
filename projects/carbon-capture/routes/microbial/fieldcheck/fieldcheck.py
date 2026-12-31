#!/usr/bin/env python3
"""Independent field-level check of the seller's field trial of a soil microbe, and its expected cost.
Run: python3 -I -B fieldcheck.py   (standard library only, no network, deterministic, under 1 minute)
Reads ../reanalysis/data/field_trial_dataset.xlsx (Zenodo 15215207, CC BY 4.0). If absent: writes nothing, exits 0.
Never writes frozen.csv; it stops if its primary estimate no longer matches that file.
Tags: S source opened, N sibling note, D derived, A assumed."""
import zipfile, hashlib, math, itertools, csv, random, os, re, sys, bisect
import xml.etree.ElementTree as ET
from statistics import mean, stdev

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "reanalysis", "data", "field_trial_dataset.xlsx")
MD5 = "cc63f6677a6d716b88487292534b442a"
T_PER_CCE = 17.84                     # t CO2/ha per 1 % CCE: 30.5 cm, 1.33 g/cm3 (article) x 44/100.09


# ---------- small statistics toolkit ----------
def betainc(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    if x > (a + 1) / (a + b + 2): return 1 - betainc(b, a, 1 - x)
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)) / a
    f, c, d = 1.0, 1.0, 0.0
    for i in range(400):
        m = i // 2
        if i == 0: num = 1.0
        elif i % 2 == 0: num = m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m))
        else: num = -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))
        d = 1 / (1 + num * d); c = 1 + num / c; f *= c * d
        if abs(1 - c * d) < 1e-13: break
    return front * (f - 1)


def tcdf(t, df):
    p = 0.5 * betainc(df / 2, 0.5, df / (df + t * t))
    return 1 - p if t > 0 else p


def tinv(p, df):
    lo, hi = -200.0, 200.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if tcdf(mid, df) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def welch(a, b):
    va, vb = stdev(a) ** 2 / len(a), stdev(b) ** 2 / len(b)
    se = math.sqrt(va + vb)
    return mean(a) - mean(b), se, (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))


def ols(X, y):
    n, k = len(X), len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(k)] + [1.0 if i == j else 0.0 for j in range(k)] for i in range(k)]
    for i in range(k):
        p = max(range(i, k), key=lambda r: abs(A[r][i])); A[i], A[p] = A[p], A[i]
        d = A[i][i]; A[i] = [v / d for v in A[i]]
        for r in range(k):
            if r != i:
                f = A[r][i]; A[r] = [u - f * v for u, v in zip(A[r], A[i])]
    inv = [r[k:] for r in A]
    xy = [sum(r[i] * v for r, v in zip(X, y)) for i in range(k)]
    b = [sum(inv[i][j] * xy[j] for j in range(k)) for i in range(k)]
    s2 = sum((v - sum(p * q for p, q in zip(r, b))) ** 2 for r, v in zip(X, y)) / (n - k)
    return b, [math.sqrt(s2 * inv[i][i]) for i in range(k)], n - k, X, inv


def load():
    raw = open(DATA, "rb").read()
    if hashlib.md5(raw).hexdigest() != MD5:
        sys.exit("md5 of the workbook does not match; stopping")
    z = zipfile.ZipFile(DATA); m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    ss = ["".join(t.text or "" for t in s.iter(m + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    pts = []
    for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(m + "row"):
        if not 4 <= int(row.get("r")) <= 50: continue
        c = {}
        for q in row:
            v = q.find(m + "v")
            if v is not None: c[re.sub(r"\d", "", q.get("r"))] = ss[int(v.text)] if q.get("t") == "s" else v.text
        p = dict(id=c["B"], field=c["C"][3:], stratum=c["D"], arm=1 if c["K"] == "MP1" else 0, acres=float(c.get("G", 0)), bd=float(c["L"]))
        for k, a, b in (("ph", "N", "U"), ("ca", "P", "W"), ("cec", "Q", "X"), ("tc", "R", "Y"), ("cce", "S", "Z")):
            p[k + "0"], p[k + "1"] = float(c[a]), float(c[b]); p["d" + k] = p[k + "1"] - p[k + "0"]
        p["unit"] = p["field"] + ("+" if p["arm"] else "-")
        pts.append(p)
    return pts


def units(pts):
    out = []
    for p in pts:
        if p["unit"] not in out: out.append(p["unit"])
    return out


def umeans(pts, f):
    """unit means by arm: (treated list, control list)"""
    r = ([], [])
    for u in units(pts):
        g = [p for p in pts if p["unit"] == u]
        r[0 if g[0]["arm"] else 1].append(mean(f(p) for p in g))
    return r


def perm(t, c):
    v = t + c; n, k = len(v), len(t); tot = sum(v); obs = mean(t) - mean(c); up = two = cnt = 0
    for s in itertools.combinations(range(n), k):
        a = sum(v[i] for i in s); d = a / k - (tot - a) / (n - k); cnt += 1
        up += d >= obs - 1e-12; two += abs(d) >= abs(obs) - 1e-12
    return up / cnt, two / cnt, cnt


def mixed(pts, f, covs=()):
    """REML random intercept per field-by-arm unit; point-level covariates. Returns arm effect, se, df, sd_unit, sd_point."""
    G = [[p for p in pts if p["unit"] == u] for u in units(pts)]
    def fit(lam):
        X, y, ld = [], [], 0.0
        for g in G:
            n = len(g); th = 1 - 1 / math.sqrt(1 + n * lam); ld += math.log(1 + n * lam)
            R = [[1.0, float(p["arm"])] + [c(p) for c in covs] for p in g]; v = [f(p) for p in g]
            m = [mean(c) for c in zip(*R)]; vm = mean(v)
            X += [[a - th * b for a, b in zip(r, m)] for r in R]; y += [a - th * vm for a in v]
        b, s, df, _, inv = ols(X, y); s2 = (s[0] ** 2) / inv[0][0]; k = len(inv)
        M = [r[:] for r in inv]; det = 1.0        # log det of (X'X)^-1; positive definite, no pivoting needed
        for i in range(k):
            det *= M[i][i]
            for r in range(i + 1, k):
                q = M[r][i] / M[i][i]; M[r] = [a - q * c for a, c in zip(M[r], M[i])]
        return -0.5 * (df * math.log(s2) + ld - math.log(det)), b[1], s[1], s2
    grid = [0.0] + [10 ** (-3 + 5 * i / 300) for i in range(301)]
    lam = max(grid, key=lambda l: fit(l)[0]); _, d, se, s2 = fit(lam)
    return d, se, len(G) - 2 - len(covs), math.sqrt(lam * s2), math.sqrt(s2)


# ---------- posterior and expected cost ----------
SPIKES = {"plan": (0.6, 1.0), "generous": (0.3, 2.5), "skeptical": (0.85, 0.5)}   # A: P(no effect), half-normal scale t/ha/y
BIAS = 3.7               # A on N: half a centimetre of systematic depth difference (1 cm = about 7.5 t CO2/ha)
P_SIL = 0.4              # A: chance that the calcium is of silicate origin (range 0.2-0.7)
YEARS = 10               # A: programme length
STEP = 0.01


class Posterior:
    def __init__(self, prior, est, se, df, bias=BIAS):
        w0, sc = prior; s = math.sqrt(se ** 2 + bias ** 2)
        like = lambda g: (1 + ((est - g) / s) ** 2 / df) ** (-(df + 1) / 2)
        self.x = [STEP * (i + 0.5) for i in range(int(6 * sc / STEP))]
        pr = [math.exp(-0.5 * (g / sc) ** 2) for g in self.x]; t = sum(pr)
        slab = [(1 - w0) * p / t * like(g) for p, g in zip(pr, self.x)]; spike = w0 * like(0.0)
        tot = spike + sum(slab)
        self.p0 = spike / tot; self.w = [v / tot for v in slab]; self.cum, a = [], self.p0
        for v in self.w: a += v; self.cum.append(a)
        self.bf = (1 - self.p0) / self.p0 / ((1 - w0) / w0)

    def above(self, c): return sum(v for g, v in zip(self.x, self.w) if g >= c)
    def mean(self): return sum(g * v for g, v in zip(self.x, self.w))
    def draw(self, rng):
        u = rng.random()
        return 0.0 if u < self.p0 else self.x[min(bisect.bisect_left(self.cum, u), len(self.x) - 1)]


COST = [  # USD/ha/y unless noted: name, low, mode, high, tag, kind, basis
    ("product", 5, 22.5, 30, "A on S", "unknown (price)", "settled note: 5 best, 9.10 USD/acre comparable blend central"),
    ("application", 0, 1, 2, "A", "unknown", "settled note's three cases"),
    ("agronomy_and_enrolment", 2, 6, 15, "A", "unknown", "settled note's three cases"),
    ("sample_usd_each", 19, 55, 80, "N, A", "unknown (price)", "settled note 19 and 55; high end judged"),
    ("modelling_data", 0.3, 1, 2, "A", "unknown", "settled note's three cases"),
    ("programme_fixed_musd_y", 1.5, 1.5, 3.0, "A", "unknown", "settled note 1.5-2.0; overrun judged; divided by area"),
    ("development_capital_musd", 10, 38, 60, "A", "unknown", "settled note 10 and 38; overrun judged; 7.5 %/y; divided by area"),
    ("farmer_payment", 7.4, 25.45, 30, "S, A", "unknown (market)", "seller's published 10 USD/treated acre plus 3 USD on a tenth more land; low = 3 USD/acre"),
]
POINTS_HA = 0.06         # decision, at the protocol floor (settled note, best case); 2 visits
AREA = 2.0e5             # decision, ha: settled central programme; company reports about 3.0e4 ha enrolled


def simulate(post, area=AREA, p_sil=P_SIL, n=200000):
    rng = random.Random(20261231); C, N, X = [], [], []
    for _ in range(n):
        g = post.draw(rng); sil = rng.random() < p_sil
        rep = 1.0 if rng.random() < 0.5 else rng.uniform(0.1, 1.0)            # A: later years as a share of the first
        stock = rng.triangular(6, 67, 15)                                     # N: silicate Ca 6-30, mode 15, Ca+Mg 67 t CO2/ha
        avg = min(g * rep, stock / YEARS) if sil else 0.0
        keep = rng.triangular(0.70, 0.95, 0.85); proc = rng.triangular(0.002, 0.004, 0.003)   # N
        v = [rng.triangular(lo, hi, mo) for _, lo, mo, hi, *_ in COST]
        c = v[0] + v[1] + v[2] + POINTS_HA * 2 * v[3] + v[4] + v[5] * 1e6 / area + 0.075 * v[6] * 1e6 / area + v[7]
        net = avg * keep - proc
        C.append(c + 0.27 * max(net, 0)); N.append(net); X.append(g if sil else 0.0)
    per = sorted(c / x if x > 0 else math.inf for c, x in zip(C, N)); q = lambda p: per[min(n - 1, int(p * n))]
    sn = sum(N)
    return dict(cost_ha=sum(C) / n, net_ha=sn / n, expected=sum(C) / sn if sn > 0 else math.inf, p10=q(.1), median=q(.5), p90=q(.9),
                none=sum(x <= 0 for x in N) / n, le20=sum(v <= 20 for v in per) / n, le50=sum(v <= 50 for v in per) / n,
                le100=sum(v <= 100 for v in per) / n, N=N, X=X)


def after_test(r, se):
    """Chance that, after a test measuring the silicate-sourced gain with standard error se, E[cost]/E[net | result] <= 20."""
    need = r["cost_ha"] / 20; n = len(r["N"]); bins = {}
    for x, v in zip(r["X"], r["N"]):
        b = bins.setdefault(round(x / 0.05), [0, 0.0]); b[0] += 1; b[1] += v
    if se == 0: return sum(k for k, s in bins.values() if s / k >= need) / n
    pdf = lambda z: math.exp(-0.5 * z * z)
    y = -2.0
    while y < 20:
        w = [(k * pdf((y - 0.05 * b) / se), s * pdf((y - 0.05 * b) / se)) for b, (k, s) in bins.items()]
        t = sum(a for a, _ in w)
        if t > 0 and sum(b for _, b in w) / t >= need: break
        y += 0.02
    else: return 0.0
    return sum(k * 0.5 * math.erfc((y - 0.05 * b) / se / math.sqrt(2)) for b, (k, _) in bins.items()) / n


def sig(x, n=3):
    if isinstance(x, str): return x
    if x == math.inf: return "no removal"
    return f"{x:.{n}g}" if abs(x) < 1000 else f"{float(f'{x:.{n}g}'):.0f}"


def save(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def main():
    if not os.path.exists(DATA):
        print("Data file absent (../reanalysis/data/field_trial_dataset.xlsx); nothing computed, nothing written."); return
    P = load(); T = T_PER_CCE; d = lambda p: p["dcce"]; by = lambda k: (lambda p: p[k])
    arm = lambda pts, a: [p for p in pts if p["arm"] == a]; res = [["group", "quantity", "value", "se", "df", "ci95_low", "ci95_high", "p_two_sided", "unit", "status"]]
    def add(group, name, x, unit, scale=1.0, status="planned"):
        e, s, df = x[:3]; k = tinv(.975, df)
        res.append([group, name] + [sig(v) for v in (e * scale, s * scale, df, (e - k * s) * scale, (e + k * s) * scale, 2 * (1 - tcdf(abs(e / s), df)))] + [unit, status])
    def num(group, name, v, unit, status="planned"): res.append([group, name, sig(v), "", "", "", "", "", unit, status])

    # a. effect
    prim = welch(*umeans(P, d)); e, s, df = prim; pm = perm(*umeans(P, d)); U = "t CO2/ha/y"
    with open(os.path.join(HERE, "frozen.csv")) as f: fz = next(csv.DictReader(f))
    if abs(float(fz["effect_tco2_ha_y"]) - e * T) > 0.001 or abs(float(fz["se_tco2_ha_y"]) - s * T) > 0.001: sys.exit("primary estimate differs from frozen.csv")
    add("effect", "PRIMARY unit means, Welch", prim, U, T)
    num("effect", "primary one-sided 90% lower bound", (e - tinv(.9, df) * s) * T, U); num("effect", "primary one-sided 90% upper bound", (e + tinv(.9, df) * s) * T, U)
    num("effect", "exact permutation p, one-sided", pm[0], "3003 relabelings"); num("effect", "exact permutation p, two-sided", pm[1], "3003 relabelings")
    mm = mixed(P, d); add("effect", "random field effect (REML)", mm, U, T)
    num("effect", "REML between-unit SD", mm[3] * T, "t CO2/ha"); num("effect", "REML within-unit point SD", mm[4] * T, "t CO2/ha")
    def ancova(pts):
        g = [[p for p in pts if p["unit"] == u] for u in units(pts)]
        b, se, dg, _, _ = ols([[1, q[0]["arm"], mean(p["cce0"] for p in q)] for q in g], [mean(map(d, q)) for q in g]); return (b[1], se[1], dg), (b[2], se[2], dg)
    adj, slope = ancova(P); add("effect", "unit means adjusted for starting carbonate", adj, U, T)
    st = [lambda p: float(p["stratum"] == "B"), lambda p: float(p["stratum"] == "C")]
    add("effect", "random field effect + stratum", mixed(P, d, st), U, T, "added after plan")
    add("effect", "random field effect + stratum + starting carbonate", mixed(P, d, st + [by("cce0")]), U, T, "added after plan")
    for S in "AB":
        Q = [p for p in P if p["stratum"] == S]; add("effect", f"stratum {S} only, unit means", welch(*umeans(Q, d)), U, T)
        num("effect", f"stratum {S} only, permutation p one-sided", perm(*umeans(Q, d))[0], "")
    pv = [p for p in P if p["field"] == "PV"]; num("effect", "field PV, treated point minus mean of 3 control points", (mean(map(d, arm(pv, 1))) - mean(map(d, arm(pv, 0)))) * T, U)
    add("effect", "field PV dropped, unit means", welch(*umeans([p for p in P if p["field"] != "PV"], d)), U, T)
    add("effect", "own bulk density per point, unit means", welch(*umeans(P, lambda p: p["dcce"] * p["bd"] * 30.5 * 44.01 / 100.09)), U)
    pt = welch([d(p) for p in arm(P, 1)], [d(p) for p in arm(P, 0)]); add("effect", "article's way: points as replicates", pt, U, T)
    noug = [p for p in P if p["field"] != "UG"]
    add("effect", "field UG dropped, points as replicates", welch([d(p) for p in arm(noug, 1)], [d(p) for p in arm(noug, 0)]), U, T, "added after plan")
    add("effect", "field UG dropped, random field effect + stratum", mixed(noug, d, st), U, T, "added after plan")
    add("effect", "field UG dropped, random field effect + stratum + starting carbonate", mixed(noug, d, st + [by("cce0")]), U, T, "added after plan")
    # b. balance
    for k, u in (("cce0", "% CCE"), ("ph0", "pH"), ("ca0", "cmol(+)/kg"), ("cec0", "cmol(+)/kg"), ("tc0", "% C"), ("bd", "g/cm3")):
        add("baseline", k + " treated minus control", welch(*umeans(P, by(k))), u)
    for a, n in ((1, "treated"), (0, "control")):
        for S in "ABC": num("baseline", f"{n} points in stratum {S}", sum(p["stratum"] == S for p in arm(P, a)), f"points; {sum(p['acres'] for p in arm(P, a) if p['stratum'] == S):.1f} acres")
    add("baseline", "slope of carbonate change on starting carbonate (unit means, arm-adjusted)", slope, "% per %")
    # c. balances
    add("balance", "total carbon change, treated minus control", welch(*umeans(P, by("dtc"))), "% C")
    num("balance", "  expected from the carbonate difference (0.12 x primary)", 0.12 * e, "% C"); num("balance", "  expected from the article's point-level difference", 0.12 * pt[0], "% C")
    add("balance", "exchangeable Ca change, treated minus control", welch(*umeans(P, by("dca"))), "cmol(+)/kg")
    num("balance", "  Ca needed for the primary carbonate difference (20 x)", 20 * e, "cmol(+)/kg"); num("balance", "  Ca needed for the article's difference", 20 * pt[0], "cmol(+)/kg")
    add("balance", "pH change, treated minus control", welch(*umeans(P, by("dph"))), "pH"); add("balance", "CEC change, treated minus control", welch(*umeans(P, by("dcec"))), "cmol(+)/kg")
    def reg(Q, k): b, se, dg, _, _ = ols([[1, d(p)] for p in Q], [p[k] for p in Q]); return b[1], se[1], dg
    for n, Q in (("all 47 points", P), ("treated points", arm(P, 1)), ("control points", arm(P, 0)), ("without field UG", noug)):
        add("balance", f"slope of total C change on carbonate change, {n} (0.12 if new carbonate)", reg(Q, "dtc"), "% C per % CCE")
    rel = 1 - stdev(map(d, arm(P, 0))) ** 2 / stdev(map(d, arm(P, 1))) ** 2
    num("balance", "  0.12 after shrinking for noise, if all control scatter is noise (treated points)", 0.12 * rel, "% C per % CCE", "added after plan")
    ug = [p for p in P if p["field"] == "UG"]; r_ = lambda p: p["dtc"] - 0.12 * p["dcce"]
    num("balance", "field UG: mean carbonate gain", mean(map(d, ug)), "% CCE", "added after plan"); num("balance", "field UG: Ca needed", 20 * mean(map(d, ug)), "cmol(+)/kg", "added after plan")
    num("balance", "field UG: gain", T * mean(map(d, ug)), "t CO2/ha", "added after plan")
    num("balance", "rough silicate-held Ca in one other county soil (preprint total minus extracted Ca; 0.47 % CaO)", 0.0047 * 1000 / 56.08 * 200, "cmol(+)/kg", "added after plan")
    num("balance", "field UG: total C rise needed", 0.12 * mean(map(d, ug)), "% C", "added after plan"); num("balance", "field UG: total C rise measured", mean(p["dtc"] for p in ug), "% C", "added after plan")
    num("balance", "field UG: shortfall in standard errors (point scatter of other fields)", -mean(map(r_, ug)) / (stdev(map(r_, noug)) / 2), "SE", "added after plan")
    tot = sum(map(d, arm(P, 1))); num("balance", "share of the summed treated gain in field UG (4 of 23 points)", sum(map(d, ug)) / tot, "share")
    acid = [p for p in arm(P, 1) if p["ph1"] < 7]; num("balance", "share of the summed treated gain at points with final pH below 7", sum(map(d, acid)) / tot, "share")
    num("balance", "treated points with final pH below 6 and carbonate of 1 % or more", sum(p["ph1"] < 6 and p["cce1"] >= 1 for p in arm(P, 1)), "points")
    # added by the independent check: the article's weighting (every point equal) with field-clustered errors
    def clustered(f):
        var = 0.0; means = []
        for a in (1, 0):
            q = arm(P, a); m = mean(map(f, q)); means.append(m); s = {}
            for p in q: s[p["unit"]] = s.get(p["unit"], 0.0) + f(p) - m
            var += sum(v * v for v in s.values()) / len(q) ** 2 * len(s) / (len(s) - 1)
        return means[0] - means[1], math.sqrt(var), len(units(P)) - 2
    add("check", "point-weighted carbonate difference, field-clustered SE", clustered(d), "t CO2/ha/y", T, "added by check")
    add("check", "point-weighted exchangeable Ca difference, field-clustered SE", clustered(by("dca")), "cmol(+)/kg", 1.0, "added by check")
    add("check", "point-weighted total C difference, field-clustered SE", clustered(by("dtc")), "% C", 1.0, "added by check")
    def within(Q):
        pairs = []
        for u in units(Q):
            g = [p for p in Q if p["unit"] == u]; mx = mean(map(d, g)); my = mean(p["dtc"] for p in g)
            pairs += [(d(p) - mx, p["dtc"] - my) for p in g]
        sxx = sum(x * x for x, _ in pairs); b = sum(x * y for x, y in pairs) / sxx; dg = len(pairs) - len(units(Q)) - 1
        return b, math.sqrt(sum((y - b * x) ** 2 for x, y in pairs) / dg / sxx), dg
    add("check", "slope of total C on carbonate change within field groups, treated points", within(arm(P, 1)), "% C per % CCE", 1.0, "added by check")
    add("check", "slope of total C on carbonate change, treated points without field UG", reg([p for p in arm(P, 1) if p["field"] != "UG"], "dtc"), "% C per % CCE", 1.0, "added by check")
    # d. resolution
    low = [p for p in P if p["ph0"] < 6.5 and p["ph1"] < 6.5]
    num("resolution", "carbonate readings that are exactly 0: before", sum(p["cce0"] == 0 for p in P), "of 47"); num("resolution", "carbonate readings that are exactly 0: after", sum(p["cce1"] == 0 for p in P), "of 47")
    num("resolution", "mean carbonate at control points with pH below 6.5 at both dates, after", mean(p["cce1"] for p in arm(low, 0)), "% CCE")
    ca = stdev(map(d, arm(low, 0))); num("resolution", "SD of change at those control points (empirical blank)", ca, "% CCE")
    num("resolution", "smallest change detectable at one point, 95 % (1.96 SD)", 1.96 * ca * T, "t CO2/ha")
    num("resolution", "smallest treated-control difference this trial could detect, 80 % power, 5 % two-sided", (tinv(.975, df) + tinv(.8, df)) * s * T, U)
    save("effects.csv", res)
    # e. influence, unit summaries
    rows = [["unit", "arm", "strata", "points", "cce_before", "cce_change", "ph_before", "ph_change", "xca_before", "xca_change", "cec_before", "totalc_before", "totalc_change", "estimate_without_unit_tco2_ha", "se_without_unit"]]
    for u in units(P):
        g = [p for p in P if p["unit"] == u]; w = welch(*umeans([p for p in P if p["unit"] != u], d))
        rows.append([u[:-1], "treated" if g[0]["arm"] else "control", "+".join(sorted({p["stratum"] for p in g})), len(g)] + [f"{mean(p[k] for p in g):.3f}" for k in ("cce0", "dcce", "ph0", "dph", "ca0", "dca", "cec0", "tc0", "dtc")] + [f"{w[0] * T:.2f}", f"{w[1] * T:.2f}"])
    save("units.csv", rows)
    # posterior
    rows = [["likelihood", "prior", "p_no_effect_prior", "slab_scale", "odds_multiplier_from_data", "p_gain_zero", "p_ge_0.5", "p_ge_1.2", "p_ge_2.5", "mean_gain", "mean_after_silicate", "status"]]
    strat = mixed(P, d, st)
    for ln, x, b in (("primary, with 3.7 t/ha design bias", prim, BIAS), ("primary, no bias term", prim, 0.0), ("stratum-adjusted model, no bias term", strat, 0.0), ("article's points, no bias term", pt, 0.0)):
        for pn, pr in SPIKES.items():
            q = Posterior(pr, x[0] * T, x[1] * T, x[2], b)
            rows.append([ln, pn, pr[0], pr[1]] + [sig(v) for v in (q.bf, q.p0, q.above(.5), q.above(1.2), q.above(2.5), q.mean(), q.mean() * P_SIL)] + ["planned" if x is prim else "added after plan"])
    save("posterior.csv", rows)
    # E20
    head = ["case", "area_ha", "p_silicate", "cost_usd_ha", "net_t_ha", "expected_usd_t", "p10", "median", "p90", "share_no_removal", "share_le20", "share_le50", "share_le100", "supply_mt_y", "gain_needed_for_20usd", "chance_le20_after_test", "chance_le20_after_perfect_test", "same_test_if_cost_fell_to_best_22.7_usd_ha"]
    rows = [head]; led = [["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]]
    F, NPT, YRS, INTER = 20, 18, 2, 1.0               # proposed test: fields, points per strip, seasons, field-to-field SD of the effect (A)
    se_t = math.sqrt((mm[4] * T * math.sqrt(2 / (F * NPT)) / YRS) ** 2 + INTER ** 2 / F)
    keep = (0.70 + 0.85 + 0.95) / 3; post = {k: Posterior(v, e * T, s * T, df) for k, v in SPIKES.items()}
    out = {}
    for name, pr, ar, ps in (("base", "plan", AREA, .4), ("generous prior", "generous", AREA, .4), ("skeptical prior", "skeptical", AREA, .4), ("silicate chance 0.7", "plan", AREA, .7), ("silicate chance 0.2", "plan", AREA, .2),
                             ("programme of 2 Mha", "plan", 2e6, .4), ("2 Mha, generous prior, silicate 0.7", "generous", 2e6, .7), ("company's present 30,000 ha", "plan", 3e4, .4)):
        r = simulate(post[pr], ar, ps); out[name] = r; g = post[pr].mean()
        rows.append([name, f"{ar:.0f}", ps] + [sig(r[k]) for k in ("cost_ha", "net_ha", "expected", "p10", "median", "p90", "none", "le20", "le50", "le100")] + [sig(r["net_ha"] * ar / 1e6), sig(r["cost_ha"] / 20 / keep), sig(after_test(r, se_t)), sig(after_test(r, 0)), sig(after_test({**r, "cost_ha": 22.69}, se_t))])
        led.append(["microbial/fieldcheck", f"expected (E20) {name}", "AI calculation; prior judgment dominates; one seller field season", 2025, sig(r["cost_ha"] / g), sig(r["net_ha"] / g), sig(r["expected"]), sig(r["p10"]), "unproven; A by argument only if silicate-sourced", sig(r["net_ha"] * ar / 1e6),
                    "product; application; agronomy; sampling and lab; data; verification and overhead; development capital; farmer payment; registry fee; river and acid losses; process emissions", "no documented site; no independent proof of effect or calcium source; 20% buffer; cost of the test itself", "true silicate-sourced gain per hectare", "dataset15215207; timmermann2025; rebuild; firstpass", "D on A, S data"])
    save("e20.csv", rows); save("ledger.csv", led)
    save("cost_inputs.csv", [["line", "low", "mode", "high", "tag", "decision_or_unknown", "basis"]] + [list(c) for c in COST] + [["points_per_ha", "", POINTS_HA, "", "A", "decision", "protocol floor in settled note; 2 visits"], ["programme_area_ha", "", f"{AREA:.0f}", "", "A", "decision", "settled central programme; 2 Mha shown as sensitivity"]])
    k = [1440 * 35, 4320 * 20, 1440 * 30, 300 * 300, 2.5 * 120000, 20 * 5000]
    save("next_test.csv", [["item", "value", "unit", "tag"], ["fields, each split into treated and untreated strips", F, "", "decision"], ["points per strip", NPT, "", "decision"], ["seasons", YRS, "", "decision"], ["assumed field-to-field SD of the effect", INTER, U, "A"],
        ["standard error of the yearly gain", sig(se_t), U, "D"], ["gain detectable with 80 % power, one-sided 5 %", sig((1.645 + 0.8416) * se_t), U, "D"]] + [["cost: " + a, sig(b), "USD", "A on N"] for a, b in zip(("1,440 cores and visits at 35", "4,320 carbonate assays at 20", "1,440 cation and total carbon sets at 30", "300 isotope analyses at 300", "2.5 staff years at 120,000", "field payments and placebo seed, 20 at 5,000"), k)] + [["cost: total with 15 % contingency", sig(1.15 * sum(k)), "USD", "A"]])
    for r in res[1:]: print(" | ".join(map(str, r)))
    for fn in ("posterior.csv", "e20.csv", "next_test.csv"): print("\n" + open(os.path.join(HERE, fn)).read())


if __name__ == "__main__":
    main()
