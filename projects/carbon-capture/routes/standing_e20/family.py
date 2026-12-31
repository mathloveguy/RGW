#!/usr/bin/env python3
"""Second part of standing_e20: the other forest figures (CLASS C, decades; not durable removal)
re-priced with the survival evidence as settled in standing.py. Writes family.csv only.

Standard library, no network, deterministic. The loss inputs come from one function, loss(), which
calls standing.py's own draws(); every sibling model is read from its script and not restated.
"Before" figures are recomputed and checked against the published ones. Ranges are computed on
40,000 draws and scaled to the 200,000-draw value.
"""
import ast, csv, io, contextlib, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.path.dirname(HERE)
exp, INF = math.exp, math.inf

def source(*path):
    p = os.path.join(ROUTES, *path)
    with open(p, encoding="utf-8") as f: return p, f.read()

def upto(marker, *path):
    """Run a sibling script's definitions, stopping before it computes or writes anything."""
    p, src = source(*path); assert marker in src, (p, marker)
    ns = {"__name__": "sibling", "__file__": p}
    exec(compile(src.split(marker)[0], p, "exec"), ns)
    return ns

def pick(names, ns, *path):
    """Run only the named top-level definitions of a sibling script."""
    p, src = source(*path); want, body = set(names.split()), []
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef): got = {node.name}
        elif isinstance(node, ast.Assign): got = {x.id for t in node.targets for x in ast.walk(t) if isinstance(x, ast.Name)}
        else: continue
        if got & want: body.append(node); want -= got
    assert not want, (p, want)
    exec(compile(ast.Module(body=body, type_ignores=[]), p, "exec"), ns)
    return ns

ST = upto("# ================================================================ survival table", "standing_e20", "standing.py")
N, FEW, SEED = ST["N"], ST["FEW"], ST["SEED"]
RF = upto("\nSIM = ", "replication", "reconcile_forest", "reconcile.py")
CC = upto("\nRES = {}", "classc_e20", "classc.py")
FD = pick("""rebuild HH LANDE LABE DEVL TIG_CROP ETB US05 COF CO_HA K_AREA KH KC Hc humbo30 CURVE DEF LANDSH PVF PHYS
             supply avg_base occ F_AAA F_BBB rdraw ann VAR fund""",
          {"random": random, "exp": exp, "log": math.log, "INF": INF, "N": N, "SEED": SEED}, "forest_design", "design.py")

# ================================================================ the one shared loss function
_LOSS = {}
def loss(mfix=None, n=N):
    """(paid loss h = ratio x unpaid rate, after-payment loss ha, unpaid rate hu) per draw, from standing.draws().
    mfix=None is the settled treatment (ratio triangular .10/.25/.50, 10 % chance of no effect); 1.0 = payment does nothing."""
    if mfix not in _LOSS:
        _LOSS[mfix] = [(p["h"], p["ha"], p["hu"]) for p in ST["draws"](ST["SETTLED"], N, mfix=mfix)]
    return _LOSS[mfix][:n]

RANGE = (.10, .50, .13, .47)

def sig(x, n=3):
    if x is None or x == "": return ""
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    return format(float(f"{x:.{n}g}"), "g")

ROWS = []
def row(item, note, cell, published, before, after, rng=("",) * 4, unpaid="", hazard="", reason="", carry="after"):
    """carry (added by the independent check): which column the study should use: after, before, or none (test value)."""
    if published != "" and before != "":
        assert abs(before - float(published)) <= max(.6, .006 * float(published)), (note, cell, published, before)
    moved = "" if carry == "none" and published == "" else "no" if after == "" or (before != "" and sig(after) == sig(before)) else "yes"
    ROWS.append([item, note, cell, published, sig(before), sig(after), *(sig(x) for x in rng), sig(unpaid), moved, hazard, reason, carry])

def scaled(after, f):
    """Range and unpaid values: f(mfix, n) on FEW draws, scaled so that the settled case equals `after`."""
    base = f(None, FEW)
    return [after * f(m, FEW) / base for m in RANGE], after * f(1.0, FEW) / base

PAID = "paid: ratio x unpaid rate"

# ---------------------------------------------------------------- 1. ordinary programme (reconcile_forest's model)
def rf_draws(fn):
    rng = random.Random(SEED); return [fn(rng) for _ in range(N)]
def rf_cost(draws, mfix):
    C = T = 0.0
    for p, (h, _, _) in zip(draws, loss(mfix, len(draws))):
        o = RF["run"](dict(p, h=h)); C += o["c"]; T += o["surv"]
    return C / T
for key, label, fn, central_pub, exp_pub in (("Acre", "Acre degraded pasture", "acre", "40.9", "63"), ("Para", "Para pasture", "para", "59.1", "96.2"),
                                             ("paper", "cheapest modeled land (PAPER CASE)", "paper", "13.9", "24.1"),
                                             (None, "Acre zones 01 and 02", "acre_west", "", "47.7"), (None, "western Amazonas", "amaz", "", "36.5")):
    D = rf_draws(RF[fn])
    if key:
        c = dict(RF["CASES"][key]["central"])
        price = lambda h: (lambda o: o["c"] / o["surv"])(RF["run"](dict(c, h=h)))
        hu, m = ST["HU"][2], ST["M"][2]
        row(1, "replication/reconcile_forest", f"{label}, central", central_pub, price(c["h"]), price(m * hu),
            [price(x * hu) for x in RANGE], price(hu), PAID, "central inputs; loss at the two central values")
    before = sum(o["c"] for o in (RF["run"](p) for p in D)) / sum(RF["run"](p)["surv"] for p in D)
    after = rf_cost(D, None)
    rng, unp = scaled(after, lambda m_, n: rf_cost(D[:n], m_))
    row(1, "replication/reconcile_forest", f"{label}, expected", exp_pub, before, after, rng, unp, PAID, "assumed loss (median 1.5 %/y) replaced")

# ---------------------------------------------------------------- 2. real programmes rebuilt (forest_design's rebuild)
def rebuilt(cash, land, labor, ha_t, later, admin, hz):
    """forest_design.rebuild's draw order; hz = None for its own assumed loss, else one hazard per draw."""
    rng = random.Random(SEED); C = T = 0.0; tr = rng.triangular
    for i in range(N if hz is None else len(hz)):
        leak, bau = tr(.05, .55, .25), tr(.05, .35, .12)
        h = min(.3, .015 * exp(.84 * rng.gauss(0, 1)))
        c = tr(*cash) + ((tr(*land) if land else 0) + (tr(*labor) if labor else 0)) * ha_t + (tr(*admin) if admin else 0)
        C += c; T += (1 - leak) * (1 - bau) * exp(-(h if hz is None else hz[i]) * later)
    return C / T
def hz_after(rat, n):                       # rat=None: standing.py's after-payment draw; else that multiple of the unpaid rate
    return [ha if rat is None else rat * hu for _, ha, hu in loss(None, n)]

HH, LANDE, LABE, DEVL, Hc = (FD[k] for k in ("HH", "LANDE", "LABE", "DEVL", "Hc"))
COF = (FD["COF"] * .999, FD["COF"] * 1.001, FD["COF"]); KC, CO_HA = FD["KC"], FD["CO_HA"]
PRG = "forest_design (programmes.csv)"
for cell, pub, a, why in (
        ("Humbo, land and labor free, no later loss", "19", (Hc, None, None, HH, 0, None), "tonnes are the stock measured 2006-2017 [U in the source note]"),
        ("Humbo, land, labor and preparation, no later loss", "33", (Hc, LANDE, LABE, HH, 0, DEVL), "tonnes are the stock measured 2006-2017"),
        ("COOPEAGRI, no later loss", "54.5", (COF, None, None, CO_HA, 0, None), "tonnes are the verified stock change 2006-2012"),
        ("Khasi Hills, land free, no later loss", "19.2", (KC, None, None, 1746 / 5047, 0, None), "tonnes credited from plot measurements"),
        ("Khasi Hills, land and labor, no later loss", "30.9", (KC, (5, 40, 15), None, 1746 / 5047, 0, None), "tonnes credited from plot measurements")):
    v = rebuilt(*a, None)
    row(2, PRG, cell, pub, v, v, (v,) * 4, v, "none applied", "observed survival to verification: " + why)
for cell, pub, a in (("Humbo, standing 30 years after the start", "46.7", (Hc, LANDE, LABE, HH, 19, DEVL)),
                     ("COOPEAGRI, standing 30 years after the start", "83.4", (COF, None, None, CO_HA, 24, None)),
                     ("Khasi Hills, 20 more years", "44.5", (KC, (5, 40, 15), None, 1746 / 5047, 20, None))):
    before = rebuilt(*a, None)
    if cell.startswith("Khasi"):             # independent check: later loss is charged directly here, so the credit buffer is not also taken off
        a = ((KC[0] * .999, KC[0] * 1.001, KC[0]),) + a[1:]
    after = rebuilt(*a, hz_after(None, N))
    base = rebuilt(*a, hz_after(None, FEW))
    lo, hi = (after * rebuilt(*a, hz_after(r, FEW)) / base for r in (ST["AFTER"][0], ST["AFTER"][1]))
    row(2, PRG, cell + ": no cost counted later, so after-payment rate", pub, before, after, (lo, hi, "", ""), "",
        "after payments end", "low/high here are after-payment rate 0.25 and 1.0 of unpaid; the paid ratio does not enter; rate is an Amazon transfer", "none" if cell.startswith("COOPE") else "after")
    paid = rebuilt(*a, [h for h, _, _ in loss(None)])
    rng, unp = scaled(paid, lambda m_, n: rebuilt(*a, [h for h, _, _ in loss(m_, n)]))
    row(2, PRG, cell + ": if someone keeps paying (cost not counted)", pub, before, paid, rng, unp, PAID, "favorable: the later payment is not priced", "none")
    if cell.startswith("COOPE"):             # independent check: unpaid regrowth was measured in Costa Rica (50 % gone in 20 y, Reid 2018: 3.5 %/y)
        local = lambda n: [ha / hu * .035 for _, ha, hu in loss(None, n)]
        v = rebuilt(*a, local(N)); b = rebuilt(*a, local(FEW))
        lo, hi = (v * rebuilt(*a, [x * .035] * FEW) / b for x in (ST["AFTER"][0], ST["AFTER"][1]))
        row(2, PRG, cell + ": same, with Costa Rica's own unpaid rate (3.5 %/y)", pub, before, v, (lo, hi, "", ""), "",
            "after payments end", "low/high as in the after-payment row; local rate preferred to the Amazon one")

def humbo_fc(hz):
    """forest_design's Humbo 30-year forecast; hz = paid hazard per draw, None = its assumed loss."""
    rng = random.Random(SEED)
    if hz is None:
        xs = [FD["humbo30"](rng) for _ in range(N)]; return sum(c for c, _ in xs) / sum(t for _, t in xs)
    C = T = 0.0
    for h in hz:
        state = rng.getstate(); c, t = FD["humbo30"](rng)
        rng.setstate(state); rng.triangular(.05, .55, .25); rng.triangular(.05, .35, .12)
        h0 = min(.3, .015 * exp(.84 * rng.gauss(0, 1)))
        rng.setstate(state); FD["humbo30"](rng)
        C += c; T += t * exp(30 * (h0 - h))
    return C / T
after = humbo_fc([h for h, _, _ in loss(None)])
rng, unp = scaled(after, lambda m_, n: humbo_fc([h for h, _, _ in loss(m_, n)]))
row(2, PRG, "Humbo forecast for all 30 years", "47.1", humbo_fc(None), after, rng, unp, PAID, "payments run all 30 years")

# ---------------------------------------------------------------- first costs under the new loss (standing.py's own model)
CASES = ST["CASES"]
ACRE, JURUA = CASES["Acre, all degraded pasture"], CASES["Acre far west: Jurua only"]
RT = RF["RENT_TIER"]
PAPER = dict({**ST["SETTLED"], **ST["DESIGN"], "est": (50, 600, 200), "ag": (1.4, 3.2, 2.4)},
             up=(3, 30, 10), ovh=(.05, .35, .15), rent=(RT, RT * 2.2, RT * 1.3))     # forest_design's PAPER site
def st_cost(case, mfix, n, lk="new"):
    s = ST["simulate"](case, n, loss=lk, mfix=mfix)
    return s[30]["e"]
FIRST = {}                                   # name: (before, after, range, unpaid)
for name, case, pub in (("designed, Acre far west (Jurua)", JURUA, "36.7"), ("designed, Acre all", ACRE, "48.2"),
                        ("PAPER designed", PAPER, "21.6"), ("ordinary programme, Acre", ST["SETTLED"], "63"),
                        ("RF paper case", None, "24.1")):
    if case is None:
        r = next(x for x in ROWS if x[2] == "cheapest modeled land (PAPER CASE), expected")
        FIRST[name] = (float(r[4]), float(r[5]), [float(x) for x in r[6:10]], float(r[10])); continue
    after = st_cost(case, None, N)
    rng, unp = scaled(after, lambda m_, n: st_cost(case, m_, n))
    FIRST[name] = (st_cost(case, None, N, "fd"), after, rng, unp)
    assert abs(FIRST[name][0] - float(pub)) < .6, (name, FIRST[name])

for name, cell in (("designed, Acre all", "best design, documented Acre land"), ("designed, Acre far west (Jurua)", "best design, far-western zone"),
                   ("PAPER designed", "best design, modeled land (PAPER CASE)")):
    b, a, rg, up = FIRST[name]
    row(0, "standing_e20 (anchor, already re-priced)" if name != "PAPER designed" else "forest_design", cell,
        {"designed, Acre all": "48.2", "designed, Acre far west (Jurua)": "36.7", "PAPER designed": "21.6"}[name], b, a, rg, up, PAID, "same function")

# ---------------------------------------------------------------- 5. agenda_e20
b, a, rg, up = FIRST["ordinary programme, Acre"]
row(5, "agenda_e20", "Acre forest without the four design choices", "76.5", a, a, rg, up, PAID,
    "already uses this loss (re-run of standing.py); the settled $63 is the old-loss value of the same case")

# ---------------------------------------------------------------- 3. 1,000 years by renewal (forest_design's fund)
rr = random.Random(SEED); DD = [FD["rdraw"](rr) for _ in range(N)]
BASEH = [d["h"] for d in DD]
def funds(hz, c, variants):
    """{variant: (low, high)} fund cost at 3 % for a first cost c, with per-draw loss hz (forest_design section F)."""
    K = M = G = 0.0; S = []
    for i, d in enumerate(DD):
        h = hz[i]; net = d["g"] * (1 - d["leak"]) * (1 - d["non"]) * exp(-30 * h)
        k = FD["DEF"] * d["L"] * (1 + d["O"]) * FD["occ"](h); m = d["mrv"] * d["g"]
        K += k; M += m; G += net
        if i < FEW: S.append(dict(d, h=h, net=net, k=k, m=m))
    K, M, G = K / N, M / N, G / N
    busch = FD["avg_base"]((20 * G - M) / K); first = (busch * K + M) / G; ws = sum(d["net"] for d in S)
    out = {}
    for v in variants:
        hi = sum(d["net"] * FD["fund"](v, d, .03, (c * G - M) / K, 0) for d in S) / ws
        lo = sum(d["net"] * FD["fund"](v, d, .03, busch, c - first) for d in S) / ws
        out[v[0]] = (min(lo, hi), max(lo, hi))
    return out
C_, E_ = FD["VAR"][2], FD["VAR"][3]
NOTE3 = "forest_design (renewal.csv), method of renewal/"
HZ = {m: [h for h, _, _ in loss(m)] for m in (None,) + RANGE + (1.0,)}
PUB = {"designed, Acre far west (Jurua)": (("56.5", "77.1"), None), "designed, Acre all": (("70.8", "101"), ("70.7", "94.4")),
       "PAPER designed": (("37.7", "45.5"), None), "ordinary programme, Acre": (("89.3", "132"), None), "RF paper case": (("40.8", "50.8"), None)}
for name, (pc, pe) in PUB.items():
    b, a, rg, up = FIRST[name]
    pubfirst = {"designed, Acre far west (Jurua)": 36.7, "designed, Acre all": 48.2, "PAPER designed": 21.6,
                "ordinary programme, Acre": 63.0, "RF paper case": 24.1}[name]
    vs = [C_, E_]
    old = funds(BASEH, pubfirst, vs); new = funds(HZ[None], a, vs); loss_only = funds(HZ[None], pubfirst, vs)
    first_only = funds(BASEH, a, vs)          # independent check: bought, guarded land keeps the fund's own loss
    fix = {m: funds(HZ[m], v, vs) for m, v in zip(RANGE + (1.0,), list(rg) + [up])}
    for v, pubs in (("C", pc), ("E", pe)):
        if pubs is None: continue
        vn = {"C": "buy land, regrow lost forest", "E": "buy land, replace losses with stored fermentation CO2"}[v]
        for j, end in enumerate(("low", "high")):
            row(3, NOTE3, f"{name}; 1,000 years; {vn}; {end}", pubs[j], old[v][j], new[v][j], [fix[m][v][j] for m in RANGE], fix[1.0][v][j],
                "paid for 1,000 years", f"first cost {sig(pubfirst)} -> {sig(a)}; renewal loss alone would give {sig(loss_only[v][j])}", "after (upper of two)")
            row(3, NOTE3, f"{name}; 1,000 years; {vn}; {end}; only the first cost re-priced", pubs[j], old[v][j], first_only[v][j], hazard="fund's own (median 1.2 %/y)",
                reason="the borrowed ratio is about contracts, not about land the fund owns and guards", carry="after (lower of two)")

# share of a stand still there if the fund stops paying at year 30 and nobody renews
for H in (50, 100, 200, 1000):
    s = [exp(-ha * (H - 30)) for _, ha, _ in loss(None)]
    row(3, "renewal/ (the premise)", f"share of the year-30 stand left in year {H} if payments end at year 30", "", "", sum(s) / len(s),
        hazard="after payments end", reason="share, not dollars; a 1,000-year count needs the payments and the replanting to continue")
row(3, "renewal/ (own figures)", "$28 (2 %) and $26 (3 %) on a $12.5 first cost", "28", "", "", hazard="not re-priced",
    reason="superseded before this check by reconcile_forest and forest_design (first cost $12.5 is no longer carried)", carry="none")

# ---------------------------------------------------------------- 4. classc_e20's tree rows
def cc_sim(r, hz):
    """classc.simulate with the yearly loss taken from hz (None = its own); returns expected cost. Same random stream."""
    rng = random.Random(SEED); C = T = 0.0
    for i in range(N if hz is None else len(hz)):
        p = {k: CC["draw_one"](s, rng) for k, s in r["p"].items()}
        p["zero"] = rng.random() < r["zero"]; p["refused"] = rng.random() < r["refuse"]
        y = rng.randint(3, 30); p["col"] = y if rng.random() < r["collapse"] else 0
        if hz is not None: p["h"] = hz[i]
        c, t, _ = CC["hectare"](p, r["shape"]); C += c; T += t
    return C / T
CCR = {}
def own_loss(r):
    """The route's own yearly loss, in cc_sim's random stream."""
    rng = random.Random(SEED); out = []
    for _ in range(N):
        out.append({k: CC["draw_one"](s, rng) for k, s in r["p"].items()}["h"])
        rng.random(); rng.random(); rng.randint(3, 30); rng.random()
    return out
for key, cell, pub in (("agrof", "trees among crops, Uganda (documented; the 'about $79')", "79.1"), ("fmnr", "farmer-managed regeneration, Sahel (the '$90 at programme scale')", "89.6"),
                       ("silvo", "trees in pasture, Colombia (documented)", "97"), ("kenya", "improved cropping with trees, Kenya (trees and soil together)", "133"),
                       ("imperata", "assisted regrowth of Imperata grassland (not documented)", "147")):
    r = CC["ROUTES"][key]; before = cc_sim(r, None); after = cc_sim(r, [h for h, _, _ in loss(None)])
    rng, unp = scaled(after, lambda m_, n: cc_sim(r, [h for h, _, _ in loss(m_, n)]))
    CCR[key] = (before, after, rng, unp)
    row(4, "classc_e20", cell, pub, before, after, rng, unp, PAID,
        "transfer: Amazon re-clearing applied to trees on working land; none of these pays for keeping trees, so the unpaid column is as defensible", "before")
    for lab, hs in (("the note's own", own_loss(r)), ("borrowed", HZ[None])):      # independent check: why the row moves
        for what, v in (("mean yearly loss, %", 100 * sum(hs) / N), ("mean share standing at year 30 before collapse", sum((1 - h) ** 30 for h in hs) / N)):
            row(4, "classc_e20 (why it moves)", f"{key}: {what}; {lab}", "", "", v, hazard="not dollars", carry="none")
    own = own_loss(r); m = (sum(own) / N) / (sum(HZ[None]) / N)
    row(4, "classc_e20 (why it moves)", f"{key}: borrowed loss scaled to the note's own mean", "", before, cc_sim(r, [h * m for h in HZ[None]]), hazard="test", carry="none")
for key, cell in (("soil", "soil carbon on smallholder cropland"), ("graze", "grazing management on rangeland (soil)"), ("mangrove", "mangrove replanting")):
    r = CC["ROUTES"][key]; v = cc_sim(r, None)
    row(4, "classc_e20", cell, "", v, v, hazard="not re-priced", reason="soil carbon or mangrove: the evidence is on secondary upland forest")

# classc_e20's 1,000-year figures for the two documented routes (same fund)
A_, C2 = FD["VAR"][0], FD["VAR"][2]
for key, pubs in (("agrof", {"A": ("155", "235"), "C": ("109", "166")}), ("fmnr", {"A": ("174", "267"), "C": ("123", "188")})):
    before, a, rg, up = CCR[key]; pf = {"agrof": 79.1, "fmnr": 89.6}[key]
    old = funds(BASEH, pf, [A_, C2]); new = funds(HZ[None], a, [A_, C2])
    fix = {m: funds(HZ[m], v, [A_, C2]) for m, v in zip(RANGE + (1.0,), list(rg) + [up])}
    for j, end in enumerate(("low", "high")):
        row(4, "classc_e20 (renewal.csv)", f"{key}; 1,000 years; buy land, regrow; {end}", pubs["C"][j], old["C"][j], new["C"][j],
            [fix[m]["C"][j] for m in RANGE], fix[1.0]["C"][j], "paid for 1,000 years", f"first cost {sig(pf)} -> {sig(a)}", "before")

HEAD = ("item,note,cell,published_before,before_recomputed,after,at_ratio_0.10,at_ratio_0.50,at_ratio_0.13,at_ratio_0.47,"
        "payment_does_nothing_ratio_1,moved,loss_rate_used,reason,carry").split(",")
with open(os.path.join(HERE, "family.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(HEAD); w.writerows(ROWS)
for r in ROWS: print(" | ".join(str(x) for x in r[:13]))
