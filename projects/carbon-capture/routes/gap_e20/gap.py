#!/usr/bin/env python3
"""Gap map: what separates best case, central and expected cost, route by route.
Runs each sibling note's own functions (read by relative path, writers switched off) and switches one part at a
time to its best end. Standard library, no network, deterministic (each evaluation restarts the note's own seed,
20261231). 200,000 draws per evaluation. Writes switches.csv, groups.csv, paths.csv, routes.csv, lines.csv,
facts.csv, ledger.csv. Run from its own folder's place beside the other route folders: python3 -B gap.py
(GAP_ROUTES may point at the routes folder; GAP_N lowers the draws for a smoke test only.)"""
import sys; sys.dont_write_bytecode = True
import contextlib, csv, io, math, os, random
from multiprocessing import get_context

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("GAP_ROUTES") or os.path.dirname(HERE)
N = int(os.environ.get("GAP_N", 200_000))
SEED, INF, NSEL = 20261231, math.inf, 20_000

def read(rel):
    with open(os.path.join(ROUTES, *rel.split("/")), encoding="utf-8") as f: return f.read()

def load(rel, until=None, src=None):
    """A sibling script's definitions, with its file writers switched off."""
    p = os.path.join(ROUTES, *rel.split("/")); s = src if src is not None else read(rel)
    if until: assert until in s, (rel, until); s = s[:s.index(until)]
    off = lambda *a, **k: None
    s = s.replace("\ndef write(", "\ndef _write(").replace("\ndef w(", "\ndef _w(")
    ns = {"__name__": "sibling", "__file__": p, "write": off, "w": off}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, p, "exec"), ns)
    return ns

@contextlib.contextmanager
def patched(ns, **kw):
    old = {k: ns[k] for k in kw}; ns.update(kw)
    try: yield
    finally: ns.update(old)

# ---------------------------------------------------------------- a route = name, facts, switches, evaluate(on)
# switch = (id, category, label). evaluate(frozenset of ids) -> (total yearly cost, total net tonnes)
class R:
    def __init__(s, key, note, name, switches, ev, klass="A", real="paper", central=None, best=None, excluded=()):
        s.key, s.note, s.name, s.sw, s.ev, s.klass, s.real, s.central, s.best = key, note, name, switches, ev, klass, real, central, best
        s.excluded = set(excluded)          # shown as single switches but not allowed in the design path (break a study rule)
ROUTE = {}
def add(*a, **k): r = R(*a, **k); ROUTE[r.key] = r

CATS = ("refusal / missing site", "effect or technical failure", "physical performance", "building and running cost lines",
        "monitoring, registry, overheads", "losses that cut net tonnes", "capital charge", "scale or design", "breaks a study rule")
REF, FAIL, PERF, COST, MRV, LOSS, CAP, SCALE, RULE = CATS

# ================================================================ 1. expected.py routes
X = load("expected/expected.py") if os.path.isdir(ROUTES) else None
M = X["M"]
const = lambda v: [v] * M

def x_build():
    rt = {r.key: r for r in X["ROUTES_"]}
    rc = {k: X["ratio"] for k in ()}
    catmap = {
        "unlined spreading allowed": REF, "no liner required": REF, "working the heap allowed": REF, "permitted project opens": REF,
        "lime would otherwise stay unused": REF, "lime is still fresh and unsold": REF, "uptake is additional": LOSS,
        "strong-water heap": FAIL, "lime lagoon works": FAIL, "cheap sheet contactor lasts": FAIL, "added carbon sinks at all": FAIL,
        "pile would really have been burned": LOSS, "water is free": PERF, "five-person crew is enough": COST,
        "registry accepts the levy price": MRV, "all uptake counted as additional": LOSS, "lagoon must be lined": REF,
        "price level of all other lines": COST, "rest of the machine: 0 best, 1 central": COST, "cost per pass, USD/ha": COST,
        "moving wet cake, USD/t": COST, "make-up water, USD/m3": COST, "earthworks, USD/m2": COST, "handling, USD per bone-dry t": COST,
        "collecting wood, USD/dry t": COST, "haul, USD/dry t": COST, "wage, USD/day": COST, "work days per t of char": COST,
        "plant and well cost, against Red Trail's": COST, "operation and upkeep, share of capital": COST, "power, USD/kWh": COST,
        "share of design tonnes captured": LOSS, "net factor": LOSS, "carbon lost in 100 years": LOSS,
        "carbon that would have stayed on the ground": LOSS, "carbon leaving as methane": LOSS, "methane, kg per t of char": LOSS,
        "carbon still buried after 100 years": LOSS, "share still out of the air at 100 y": LOSS}
    names = dict(lime_dry=("thin waste lime, dry stock, Wuhai scale", "A", "stock partly", 116, 17.5),
                 lime_wet=("thin waste lime, humid", "A", "paper", 80, 12.7), pool_dry=("lime pools, dry", "A", "stock partly", 268, 22),
                 pool_wet=("lime pools, humid", "A", "paper", 124, 13), yard=("old lime heaps tilled", "A", "paper", 236, 21.5),
                 leach=("recirculated slag leachate", "A", "paper", 232, 13), film=("waste-lime film machine", "A", "paper", 219, 19.6),
                 slash=("forest slash buried", "B", "partly documented supply, no burial site", 77, 11),
                 wood=("buried wood in clay vaults", "B", "paper", 91, 25), char=("field-kiln biochar", "B", "paper", 112, 22),
                 iron=("ocean iron, 100-year count", "B", "paper, research only", 161, 16),
                 bio6=("ethanol CO2, six named works (point source)", "A", "real works", None, 17.5))
    for key, (name, cls, real, central, best) in names.items():
        r = rt[key]; r.choose(); base = r.tables(); sw, how = [], {}
        for i, u in enumerate(r.unknowns):
            if u.kind == "chance":
                t = const(0.0 if u.name in X["BAD"] else 1.0)
            else:
                # best end = the input's own stated bounds: triangle ends, 5th/95th percentile of a log input, every value of a pick
                if u.kind == "pick": ends = list(u.a[0])
                elif u.kind == "tri": ends = [u.a[0], u.a[2]]
                else: ends = [base[i][int(.05 * M)], base[i][int(.95 * M)]]
                got = {}
                for v in ends:
                    tb = list(base); tb[i] = const(v); c, q, _ = r.run(20000, tb, r.design); got[v] = X["ratio"](c, q)
                t = const(min(got, key=got.get))
            cat = catmap.get(u.name, SCALE if u.name == "which works" else PERF)
            sid = u.name; sw.append((sid, cat, f"{u.name} -> {t[0]:.3g}")); how[sid] = (i, t)
        if key in ("lime_dry", "lime_wet"):
            sw.append(("fee0", MRV, "registry fee set to zero")); sw.append(("study0", REF, "refused-site study money set to zero"))
        elif key in ("pool_dry", "pool_wet", "yard"):
            sw.append(("study0", REF, "refused-site study money set to zero"))
        if key in ("lime_dry", "lime_wet", "pool_dry", "pool_wet", "leach", "bio6"):
            sw.append(("crf0", CAP, "capital charge set to zero (weight of the line, not a design)"))
        def ev(on, r=r, base=base, how=how, key=key):
            tb = list(base)
            for sid, (i, t) in how.items():
                if sid in on: tb[i] = t
            kw = {}
            if "fee0" in on: kw["fee"] = lambda *a, **k: 0.0
            if "study0" in on: kw["STUDY"] = 0.0
            saved = []
            if "crf0" in on:
                kw["CRF"] = 1e-9
                for nm in ("POOL", "YARD", "LEA", "BIO"):
                    ns = X[nm]
                    if "CRF" in ns: saved.append((ns, ns["CRF"])); ns["CRF"] = 1e-9
            with patched(X, **kw): c, q, _ = r.run(N, tb, r.design)
            for ns, v in saved: ns["CRF"] = v
            return math.fsum(c), math.fsum(q)
        add(key, "expected", name, sw, ev, cls, real, central, best)
x_build()

# ================================================================ 2. wastewater (consent_e20)
sys.path.insert(0, os.path.join(ROUTES, "consent_e20"))
import consent_e20 as CE
CSW = [("consent", REF, "discharge consent certain and full"), ("early", REF, "every refusal plain at the desk stage"),
       ("load", SCALE, "works destroys the high end of the inferred load (Rosignano) / size doubled (paper)"),
       ("chem", PERF, "all alkali hydroxide, uptake 0.8"), ("noloss", LOSS, "no CaCO3 loss and never zero uptake"),
       ("noleak", LOSS, "spared acid never sent to limestone"), ("desk", MRV, "desk stage and application at low end"),
       ("protocol", MRV, "method and protocol work free (done by someone else first)"), ("mrv", MRV, "site monitoring at low end"),
       ("staff", MRV, "staff at 0.5 FTE"), ("ovh", MRV, "overhead 10%"), ("fee", MRV, "registry fee zero"),
       ("capex", COST, "site capital at low end"), ("var", COST, "variable cost at low end"), ("crf0", CAP, "capital charge set to zero")]

WWL = ("study and application, yearly charge", "method and protocol, yearly charge", "site capital and closure, yearly charge", "site upkeep, 4% of capital",
       "site monitoring", "staff", "overhead", "variable cost", "registry fee")
def consent_eval(on, size, acc=None):
    rng = random.Random(SEED); tri = CE.tri; crf = 1e-9 if "crf0" in on else CE.CRF
    pf, pp, share = (1.0, 0.0, CE.CHECK_SHARE) if "consent" in on else (0.02, 0.10, CE.CHECK_SHARE)
    C = T = 0.0
    for _ in range(N):
        if size:
            eq = size / (CE.MCO2 * 1e6) * (2 if "load" in on else 1)          # t CO2-eq a year -> million equivalents
        else:
            u = rng.random(); eq = rng.uniform(400, 700) if u < .70 else rng.uniform(150, 400) if u < .95 else CE.ROS_M33
            if "load" in on: eq = 700.0
        hyd = rng.uniform(.75, 1.0); eta = tri(rng, .5, .70, .8); v = rng.random()
        loss = .15 if v < .10 else .6 if v < .45 else 1.0
        if rng.random() < .05: loss = 0.0
        leaks = rng.random() < CE.LEAK
        desk, permit, capex = tri(rng, 1e5, 2e5, 4e5), tri(rng, .5e6, 2e6, 5e6), tri(rng, 1e6, 3e6, 6e6)
        mrv1, fte1, ovh = tri(rng, 3e5, 5.5e5, 1e6), tri(rng, .5, 1.5, 4.0), tri(rng, .10, .20, .30)
        var, cm, prot = tri(rng, .2, 1.0, 3.0), tri(rng, 1.2, 1.5, 2.5), tri(rng, .3e6, 1e6, 3e6)
        early = rng.random() < CE.EARLY; share_u = rng.random(); rng.random()
        known = eq * 1e6 * CE.MCO2 * (hyd + (1 - hyd) * .41) * .70 * .95
        if "chem" in on: hyd, eta = 1.0, .8
        if "noloss" in on: loss = 1.0
        if "noleak" in on: leaks = False
        if "early" in on: early = True
        if "desk" in on: desk, permit = 1e5, .5e6
        if "protocol" in on: prot = 0.0
        if "mrv" in on: mrv1 = 3e5
        if "staff" in on: fte1 = .5
        if "ovh" in on: ovh = .10
        if "capex" in on: capex = 1e6
        if "var" in on: var = .2
        full = eq * 1e6 * CE.MCO2 * (hyd + (1 - hyd) * .41) * eta * loss * (CE.LEAK_FACTOR if leaks else 1.0) * .95
        for state, p in (("full", pf), ("partial", pp), ("no", 1 - pf - pp)):
            if p <= 0: continue
            if known < CE.MIN_NET or (state == "no" and early):
                C += p * desk * crf
                if acc: acc[0] += p * desk * crf
                continue
            if state == "no":
                C += p * (desk + permit) * crf
                if acc: acc[0] += p * (desk + permit) * crf
                continue
            left = 1.0 if state == "full" else share[0] + share_u * (share[1] - share[0])
            net = full * left
            mrv = mrv1 * (max(net, 5000.0) / 1e5) ** math.log10(1 / .55) * (cm if state == "partial" else 1.0)
            cap = capex * (1.5 if state == "partial" else 1.0); fte = fte1 * CE.FTE
            cost = (desk + permit + prot) * crf + cap * (1 + CE.CLOSURE) * crf + cap * .04 + mrv + fte + ovh * (mrv + fte) + var * net
            if "fee" not in on:
                rf, rv = CE.puro_fee(net); cost += rf + rv * net
            C += p * cost; T += p * net
            if acc:
                for j, v in enumerate(((desk + permit) * crf, prot * crf, cap * (1 + CE.CLOSURE) * crf, cap * .04, mrv, fte, ovh * (mrv + fte), var * net)): acc[j] += p * v
                acc[8] += p * (rf + rv * net)
    return C, T
for key, size, name, real, central, best in (("ww_rosignano", 0, "wastewater, Rosignano (real works)", "real works", 87, 27),
        ("ww_150k", 150e3, "wastewater, paper works 150,000 t CO2-eq/y", "paper", 19, 10),
        ("ww_300k", 300e3, "wastewater, paper works 300,000 t CO2-eq/y", "paper", 12, 6.3)):
    add(key, "consent_e20", name, CSW, lambda on, s=size: consent_eval(on, s), "A", real, central, best)

# ================================================================ 3. ethanol hubs (hub_e20)
sys.path.insert(0, os.path.join(ROUTES, "hub_e20"))
import hub_e20 as H
HSW = [("permit", REF, "permit never refused or late", dict(grant=0.0, delay=0.0)),
       ("R", COST, "built at the engineering estimate (ratio 1.0)", dict(R=1.0, idxR=.98, idxA=H.cap25(2015))),
       ("power", COST, "power $42-45/MWh", dict(pND=45, pIL=45, pIN=45, pNE=42)),
       ("motor", COST, "compression energy at low end", dict(gas=100, liq=175)),
       ("site", COST, "wells, site work, connection and rock at low end", dict(site=5e6, conn=1e6, wells=.6, store=.8)),
       ("pipe", COST, "pipeline and tariff at low end", dict(pipe=51e3, fee=14)),
       ("mva", MRV, "monitoring programme $2M", dict(mva=2e6)),
       ("closure", MRV, "closure, assurance, land, insurance at low end", dict(closure=7e6, assure=1e5, land=.25, ins=.005)),
       ("rem", FAIL, "no repair or remediation spend", dict(rem=0.0)),
       ("reg", MRV, "registry $0.5/t", dict(reg=.5)),
       ("capture", LOSS, "highest tonnage captured (93%, or the plant's own high figure), no outages", dict(u=.93, out=0.0, rte=180e3, adm_t=650e3)),
       ("chain", LOSS, "clean grid and low chain losses", dict(gW=.25, gE=.30, other=.005, nfR=.90)),
       # two inputs the first version left at their drawn values, so its "all best" was not all best (independent check)
       ("upkeep", COST, "capture upkeep and labour at the note's own floor input, $1.4M a year at ADM's size", dict(A=1.4e6)),
       ("extend", REF, "six-year permit certainly extended (Marquis)", dict(ext=1.0)),
       ("old", COST, "older compressor never replaced, extra capital at low end", dict(old=1.0, addcap=2e6, extra=1e6, rep=3e6)),
       ("crf0", CAP, "capital charge set to zero", None)]
def hub_eval(on, f):
    rng = random.Random(H.SEED); C = T = 0.0
    over = {}
    for sid, _, _, d in HSW:
        if sid in on and d: over.update(d)
    chg = H.CHG
    if "crf0" in on: H.CHG = 1e-9
    for _ in range(N):
        w = H.world(rng)
        w.update(over)
        L, n = f(w); C += sum(L); T += n
    H.CHG = chg
    return C, T
DES = {d[0]: d for d in H.DESIGNS}
for key, d, name, real in (("eth_redtrail", "1a", "ethanol CO2, Red Trail as built", "real, injecting"),
                           ("eth_adm", "1c", "ethanol CO2, ADM Decatur as built", "real, injecting"),
                           ("eth_marquis", "3", "ethanol CO2, Marquis (unbuilt, permit appealed)", "permitted, unbuilt"),
                           ("eth_marquis7b", "7b", "ethanol CO2, Marquis stacked savings", "what-if")):
    add(key, "hub_e20", name, [s[:3] for s in HSW], lambda on, f=DES[d][3]: hub_eval(on, f), "A", real, None, 17.9)

# ================================================================ 4. forest regrowth (standing_e20)
ST = load("standing_e20/standing.py", "# ================================================================ survival table")
AC, JU = ST["CASES"]["Acre, all degraded pasture"], ST["CASES"]["Acre far west: Jurua only"]
FSW = [("rent", COST, "land rent at low end"), ("prem", COST, "owner premium at low end"), ("est", COST, "establishment at low end"),
       ("up", COST, "upkeep at low end"), ("mrv", MRV, "monitoring at low end"), ("ovh", MRV, "overhead at low end"),
       ("levy", MRV, "registry levy zero"), ("growth", PERF, "growth and soil gain at high end"), ("leak", LOSS, "leakage at low end"),
       ("bau", LOSS, "almost nothing would regrow anyway (low end)"), ("alb", LOSS, "no albedo loss"),
       ("noeffect", FAIL, "payment certainly slows re-clearing (no 10% null)"), ("clear", FAIL, "no re-clearing on paid land"),
       ("collapse", FAIL, "no programme collapse"), ("refused", REF, "never refused")]
def forest_eval(on, case):
    c = dict(case); kw = {}; fail = [.10, .10]
    end = lambda k, j: (c[k][j],) * 3
    for sid, k, j in (("rent", "rent", 0), ("prem", "prem", 0), ("est", "est", 0), ("up", "up", 0), ("mrv", "mrv", 0), ("ovh", "ovh", 0),
                      ("leak", "leak", 0), ("bau", "bau", 0), ("alb", "alb", 0)):
        if sid in on: c[k] = end(k, j)
    if "growth" in on: c["ag"] = (case["ag"][1],) * 3; c["soil"] = (case["soil"][1],) * 3
    if "noeffect" in on: kw["pnone"] = 0.0
    if "clear" in on: kw["mfix"] = 0.0
    if "collapse" in on: fail[0] = 0.0
    if "refused" in on: fail[1] = 0.0
    C = T = 0.0
    with patched(ST, LEVY=0.0 if "levy" in on else ST["LEVY"]):
        for p in ST["draws"](c, N, fail=tuple(fail), **kw):
            a, t = ST["run"](p); C += a; T += t
    return C, T
for key, case, name, real, central, best in (("forest_acre", AC, "forest regrowth, Acre, best design", "documented land", 33, None),
        ("forest_jurua", JU, "forest regrowth, Acre far west", "area derived, no site", None, None),
        ("forest_ordinary", ST["SETTLED"], "forest regrowth, Acre, ordinary design", "documented land", 46, 5.3)):
    add(key, "standing_e20", name, FSW, lambda on, c=case: forest_eval(on, c), "C", real, central, best)

# ================================================================ 5. short-lived storage on working land (classc_e20)
CC = load("classc_e20/classc.py", "\nRES = {}")
CCAT = dict(rate=PERF, success=FAIL, s=LOSS, leak=LOSS, h=LOSS, ch4=LOSS, life=LOSS, prog_once=COST, prog_year=COST, prog_early=COST,
            farm_once=COST, farm_year=COST, days=COST, wage=COST, mrv=MRV, ovh=MRV)
def cc_build(key, name, real):
    r = CC["ROUTES"][key]; best = CC["fixed"](r, "best"); sw = []
    for k, spec in r["p"].items():
        if spec[0] != "fix": sw.append((k, CCAT[k], f"{k} -> {best[k]:.3g}"))
    if r["zero"]: sw.append(("zero", FAIL, "the carbon gain is certainly real"))
    if r["refuse"]: sw.append(("refused", REF, "land always enrolled"))
    if r["collapse"]: sw.append(("col", FAIL, "no programme collapse"))
    sw.append(("levy0", MRV, "registry levy zero"))
    def ev(on, r=r, best=best):
        hold = {k: best[k] for k in r["p"] if k in on}
        if "zero" in on: hold["zero"] = False
        if "refused" in on: hold["refused"] = False
        if "col" in on: hold["col"] = 0
        with patched(CC, LEVY=0.0 if "levy0" in on else CC["LEVY"]):
            x = CC["simulate"](r, hold, N)
        return x["pv"] * N, x["pv"] * N / x["e"] if x["e"] < INF else 0.0
    cen = CC["price"](CC["fixed"](r, "central"), r["shape"]); bst = CC["price"](best, r["shape"])
    add(key, "classc_e20", name, sw, ev, "C", real, cen, bst)
for key, name, real in (("fmnr", "farmer-managed regeneration, Sahel", "documented programme"), ("silvo", "trees in pasture, Colombia", "documented programme"),
        ("agrof", "trees among crops, Uganda", "documented programme"), ("kenya", "cropping with trees, Kenya", "documented programme"),
        ("graze", "rangeland grazing, Kenya", "no measured gain"), ("mangrove", "mangroves, Senegal", "documented programme"),
        ("imperata", "grassland fire protection", "paper")):
    cc_build(key, name, real)

# ================================================================ 6. char at a sugar mill (boiler_char_e20)
sys.path.insert(0, os.path.join(ROUTES, "boiler_char_e20"))
import boiler_char as BC
BKEYS = [("surplus", PERF), ("persist", LOSS), ("f0", LOSS), ("cchar", PERF), ("ch4", LOSS), ("water", COST), ("km", COST), ("tkm", COST),
         ("spread", COST), ("labour", COST), ("maint", COST), ("overhead", MRV), ("lab", MRV), ("audit", MRV), ("mrvstaff", MRV),
         ("dev", COST), ("f", PERF), ("capex", COST)]
BEST = BC.values("addon", "best")
BSW = [(k, c, f"{k} -> {BEST[k]:.3g}") for k, c in BKEYS if k in BEST] + [
    ("nofail", FAIL, "pyrolyser certainly works"), ("surplusreal", REF, "surplus certainly exists"), ("permit", REF, "permit certain, no costly conditions"),
    ("addl", LOSS, "registry certainly finds it additional"), ("fee", MRV, "registry fee zero"), ("big", SCALE, "12,000 t/day mill (2.4x fuel)"),
    ("crf0", CAP, "capital charge set to zero")]
def boiler_eval(on):
    items = {k: tuple(v[:3]) for k, v in BC.TRI.items()}; d = dict(BC.DESIGNS["addon"])
    for k, _ in BKEYS:
        if k in on and k in BEST:
            v = (BEST[k],) * 3
            if k in ("f", "capex"): d[k] = v
            else: items[k] = v + tuple(BC.TRI[k][3:])
    if "nofail" in on: d["p_fail"] = 0.0
    tri_ = {k: tuple(items[k]) + tuple(BC.TRI[k][len(items[k]):]) for k in BC.TRI}
    saved = BC.TRI, BC.DESIGNS, BC.P_NO_SURPLUS, BC.P_REFUSED, BC.P_COSTLY, BC.P_NOT_ADD, BC.N, BC.tri
    BC.TRI, BC.DESIGNS, BC.N = tri_, {"addon": d}, N
    BC.tri = lambda r, lo, md, hi: lo if lo == hi else saved[7](r, lo, md, hi)
    # a fixed input must still consume its random number, so the other draws do not shift
    BC.tri = lambda r, lo, md, hi: (r.random(), lo)[1] if lo == hi else saved[7](r, lo, md, hi)
    if "surplusreal" in on: BC.P_NO_SURPLUS = 0.0
    if "permit" in on: BC.P_REFUSED = BC.P_COSTLY = 0.0
    if "addl" in on: BC.P_NOT_ADD = 0.0
    x = BC.simulate("addon", fuel=BC.FUEL_DRY * (2.4 if "big" in on else 1.0), crf=1e-9 if "crf0" in on else .075, fee="fee" not in on)
    BC.TRI, BC.DESIGNS, BC.P_NO_SURPLUS, BC.P_REFUSED, BC.P_COSTLY, BC.P_NOT_ADD, BC.N, BC.tri = saved
    return x["tonnes"] * x["expected"] * N, x["tonnes"] * N
add("boiler_char", "boiler_char_e20", "char from a pyrolyser at a sugar mill", BSW, boiler_eval, "B", "no mill with measured surplus", 78, 19.9)

# ================================================================ 7. Kansas brine, tequila stillage, storm wood (sweep_e20)
SW = load("sweep_e20/sweep_e20.py", "\nres, inp, led, out = [], [], [], {}")
def swcat(k):
    if k in ("mrv_M", "fee"): return MRV
    if k in ("net", "loss", "ox", "base", "dry"): return LOSS
    if k in ("water_Mm3", "vol_Mm3", "wet_kt", "cake_kt", "share"): return SCALE
    if k in ("load_kg_m3", "load", "uptime"): return PERF
    return COST
def sw_build(key, P, f, name, real, cls, extra):
    sw = []; bp = SW["point"](SW[P], "best")
    for k in SW[P]: sw.append((k, swcat(k), f"{k} -> {bp[k]:.3g}"))
    sw += extra + [("crf0", CAP, "capital charge set to zero")]
    def ev(on, P=P, f=f, key=key, bp=bp):
        crf = 1e-9 if "crf0" in on else SW["CRF"]; study = .5e6 * crf
        rng = random.Random(SEED); C = T = 0.0
        with patched(SW, CRF=crf):
            for _ in range(N):
                # the note's samplers, restated with switches; same draw order as sA, sV, sW
                if key == "kansas":
                    u = rng.random(); x = SW["draw"](SW[P], rng)
                    for k in bp:
                        if k in on: x[k] = bp[k]
                    if u < .40:
                        if "permit" not in on: C += study; continue
                        u = .40 + 1.5 * u                 # consent certain: same odds of storage-well terms as among consents
                    ex = 0.0 if u < .55 else rng.triangular(1.0, 4.0, 2.0)
                    if "classvi" in on: ex = 0.0
                    c, n = SW["fA"](x, ex)
                elif key == "tequila":
                    u = rng.random(); v = rng.random(); x = SW["draw"](SW[P], rng)
                    for k in bp:
                        if k in on: x[k] = bp[k]
                    test = rng.triangular(3, 10, 5) * 1e6 * crf
                    if u < .50:
                        if "permit" not in on: C += study; continue
                        u += .50                          # consent certain: same odds of a dry test well as among consents
                    if u < .80 and "rock" not in on: C += study + test; continue
                    c, n = SW["fV"](x); c += test * (0 if "notest" in on else 1); n *= .4 if v < .2 and "noleak" not in on else 1.0
                else:
                    x = SW["draw"](SW[P], rng)
                    for k in bp:
                        if k in on: x[k] = bp[k]
                    if rng.random() < .15 and "permit" not in on: C += study; continue
                    c, n = SW["fW"](x)
                C += c; T += n
        return C, T
    add(key, "sweep_e20", name, sw, ev, cls, real, None, None)
sw_build("kansas", "A", "fA", "ethanol CO2 dissolved in Kansas disposal water", "not built", "A",
         [("permit", REF, "consent certain"), ("classvi", REF, "no storage-well (Class VI) terms")])
sw_build("tequila", "V", "fV", "tequila stillage down wells", "real plants, no wells", "A",
         [("permit", REF, "consent certain"), ("rock", FAIL, "suitable rock certain"), ("noleak", FAIL, "no early closure by leakage"), ("notest", COST, "no test well to pay for")])
sw_build("stormwood", "W", "fW", "storm wood in existing landfills", "paper", "B", [("permit", REF, "landfill always accepts")])

# ================================================================ 8. coverage_e20 priced cases
_src = read("coverage_e20/coverage_e20.py")
_head = _src[:_src.index("def sig(")]
_body = _src[_src.index("# ------------------------------------------------------------------ C. priced cases"):_src.index("pct = lambda x")]
CV = load("coverage_e20/coverage_e20.py", src=_head + _body)
CVCAT = dict(bale=COST, buy=COST, store=COST, km=COST, tkm=COST, pit=COST, dig=COST, cell=COST, oh=MRV, mrv=MRV, carbon=PERF, lost=LOSS, displaced=LOSS,
             decay=LOSS, own=LOSS, plough=COST, fert=COST, prog=MRV, gain=PERF, n2o=LOSS, base=LOSS, loss=LOSS, flip=COST, stock=LOSS)
def cv_build(k, name, real, cls):
    K = CV["CASES"][k]; sw = []; best = {n: (v[2] if v[3] > 0 else v[0]) for n, v in K["p"].items()}
    for n in K["p"]: sw.append((n, CVCAT[n], f"{n} -> {best[n]:.3g}"))
    sw += [("nofail", FAIL, "no technical failure"), ("permit", REF, "never refused"), ("fee0", MRV, "registry fee zero")]
    def ev(on, k=k, K=K, best=best):
        rng = random.Random(CV["SEED"]); C = T = 0.0
        with patched(CV, FEE=0.0 if "fee0" in on else CV["FEE"]):
            for _ in range(N):
                q = {n: rng.triangular(v[0], v[2], v[1]) for n, v in K["p"].items()}
                f, r = rng.random() < K["fail"], rng.random() < K["refuse"]
                for n in q:
                    if n in on: q[n] = best[n]
                c, t = CV["year"](k, q, f and "nofail" not in on, r and "permit" not in on); C += c; T += t
        return C, T
    add("cov_" + k, "coverage_e20", name, sw, ev, cls, real, CV["point"](k, "c"), CV["point"](k, "b"))
cv_build("straw", "rice straw kept dry in desert cells, Egypt", "supply documented, no cell", "B")
cv_build("fit", "full inversion ploughing of old pasture", "trials only", "C")
cv_build("flip", "deep soil flipping, New Zealand", "practice documented", "C")

# ================================================================ 9. idle lime heap (idle_lime_e20)
IL = load("idle_lime_e20/idle_lime_e20.py", '\nif __name__ == "__main__":')
def il_build(i, key, name):
    s = IL["CASES"][i]
    with contextlib.redirect_stdout(io.StringIO()): A, pick = IL["design"](s)
    mid = lambda d: d[2] if d[0] == "t" else d[1]
    tm = {"u": 2.0, "eff": .6, "pas": 46.5, "mv": .4, "bm": 1.0, "level": 0.0, "price": 0.0, "tkm": .1, "lean": .12e6, "setup": .1e6, "inquiry": .05e6}
    sm = {"f": s["f"][3], "moist": s["moist"][3], "stock": s["stock"][3], "km": s["km"][1]}
    cat = dict(u=PERF, eff=PERF, pas=COST, mv=COST, bm=LOSS, level=COST, price=COST, tkm=COST, lean=MRV, setup=COST, inquiry=REF,
               f=PERF, moist=PERF, stock=PERF, km=COST)
    sw = [(k, cat[k], f"{k} -> {v:.3g}") for k, v in {**tm, **sm}.items()]
    sw += [(f"gate{j}", REF, g + " (certain)") for j, (g, _) in enumerate(s["gates"])]
    sw += [("idle", REF, "lime certainly unused"), ("lift", PERF, "3 cm lift is workable"), ("fresh", PERF, "the note's favorable material physics (FAV)")]
    def ev(on, s=s, A=A, pick=pick, tm=tm, sm=sm):
        gp = [p for _, p in s["gates"]]
        st = dict(s, gates=tuple((g, 1.0 if f"gate{j}" in on else p) for j, (g, p) in enumerate(s["gates"])))
        def fix(x):
            for k, v in {**tm, **sm}.items():
                if k in on: x[k] = v
            if "idle" in on: x["idle"] = True
            if "lift" in on: x["lift"] = 0
        with patched(IL, CEN=IL["FAV"] if "fresh" in on else IL["CEN"]):
            r = IL["simulate"](st, A, pick, N, False, fix)
        return (r["exp"] * r["total"] * N, r["total"] * N) if r["exp"] < INF else (1.0, 0.0)
    add(key, "idle_lime_e20", name, sw, ev, "A", "listed 2018, state unknown", 129, 17.2)
il_build(0, "qingzhen", "idle carbide-slag yard, Qingzhen")

# ================================================================ running
def ratio(c, t): return c / t if t > 0 else INF
def line_job(k):
    """Expected cost of one low-cost route, line by line, USD per expected net tonne (spending before a refusal included)."""
    if k == "ww_300k":
        acc = [0.0] * 9; c, t = consent_eval(frozenset(), 300e3, acc); return k, c / t, list(zip(WWL, (v / t for v in acc)))
    if k in ("forest_jurua", "forest_acre"):                                       # each line carries its own share of overhead
        case = JU if k == "forest_jurua" else AC; c0, t0 = forest_eval(frozenset(), case); out = []
        for lab, ch in (("establishment", dict(est=(0,) * 3)), ("land rent and owner premium", dict(rent=(0,) * 3)), ("yearly upkeep", dict(up=(0,) * 3)), ("monitoring", dict(mrv=(0,) * 3))):
            # a zero-width triangle still consumes its random number, so the other draws do not shift
            c, t = forest_eval(frozenset(), dict(case, **ch)); out.append((lab, (c0 - c) / t0))
        with patched(ST, DEV=0.0): c, _ = forest_eval(frozenset(), case)
        out.append(("preparing the project", (c0 - c) / t0)); c, _ = forest_eval(frozenset(["levy"]), case); out.append(("registry levy", (c0 - c) / t0))
        return k, c0 / t0, out
    r = CC["ROUTES"]["graze"]; p = lambda h: CC["simulate"](r, h, N)               # graze: no overhead line in the note's inputs
    x = p(None); t = x["pv"] / x["e"]; out = [(lab, (x["pv"] - p({n: 0.0})["pv"]) / t) for n, lab in
        (("prog_once", "programme set-up, once"), ("prog_year", "programme running, yearly"), ("mrv", "monitoring"))]
    with patched(CC, LEVY=0.0): out.append(("registry levy", (x["pv"] - p(None)["pv"]) / t))
    return k, x["e"], out
def run_one(job):
    global N
    key, on, N = job; c, t = ROUTE[key].ev(frozenset(on)); return ratio(c, t), t / N
def sig(x, n=3):
    if x is None: return ""
    if x == INF: return "no removal"
    if x == 0: return "0"
    d = n - 1 - math.floor(math.log10(abs(x))); y = round(x, d); return f"{y:.{max(d, 0)}f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def main():
    memo = {}
    with get_context("fork").Pool(min(10, os.cpu_count() or 4)) as pool:
        def many(jobs, n=N):
            jobs = [(k, tuple(sorted(on)), n) for k, on in jobs]
            new = [j for j in dict.fromkeys(jobs) if j not in memo]
            for j, v in zip(new, pool.map(run_one, new, 1)): memo[j] = v
            return [memo[j] for j in jobs]
        keys = list(ROUTE)
        base = dict(zip(keys, many([(k, ()) for k in keys])))
        print("baselines", {k: sig(v[0]) for k, v in base.items()}, flush=True)
        singles = [(k, (s[0],)) for k in keys for s in ROUTE[k].sw]
        one = dict(zip(singles, many(singles)))
        print("singles done", flush=True)
        groups = [(k, c, tuple(s[0] for s in ROUTE[k].sw if s[1] == c)) for k in keys for c in CATS]
        groups = [g for g in groups if g[2]]
        grp = many([(k, ids) for k, c, ids in groups])
        allb = many([(k, [s[0] for s in ROUTE[k].sw if s[1] not in (CAP, RULE) and s[0] not in ("fee", "fee0", "levy", "levy0", "protocol")]) for k in keys])
        print("groups done", flush=True)
        small = pool.map(line_job, ["forest_jurua", "graze", "ww_300k", "forest_acre"], 1)
        # greedy path: add the largest remaining switch (capital charge and free registry excluded) until <= $20 or 8 steps
        skip = {"crf0", "fee0", "fee", "levy", "levy0", "protocol", "study0", "notest"}
        paths, live, on = [], set(keys), {k: [] for k in keys}
        now = {k: base[k][0] for k in keys}
        for step in range(1, 9):
            live = {k for k in live if now[k] > 20}
            if not live: break
            jobs = [(k, on[k] + [s[0]]) for k in keys if k in live for s in ROUTE[k].sw if s[0] not in skip and s[0] not in on[k]]
            got = dict(zip([(j[0], j[1][-1]) for j in jobs], many(jobs, min(N, NSEL))))   # choose the next switch at 20,000 draws
            pick = []
            for k in [k for k in keys if k in live]:
                c = [(v[0], sid) for (kk, sid), v in got.items() if kk == k]
                if not c: live.discard(k); continue
                e, sid = min(c)
                if e >= now[k] * .995: live.discard(k); continue
                pick.append((k, sid))
            for (k, sid), (e, t) in zip(pick, many([(k, on[k] + [sid]) for k, sid in pick])):   # the chosen steps again at the full draw count
                on[k].append(sid); now[k] = e
                lab = next(s for s in ROUTE[k].sw if s[0] == sid)
                paths.append([k, step, lab[1], lab[2], sig(e), sig(t, 3)])
            print("step", step, flush=True)
    label = {(k, s[0]): s for k in keys for s in ROUTE[k].sw}
    sw_rows = []
    for (k, (sid,)), (e, t) in one.items():
        b = base[k][0]; s = label[k, sid]
        sw_rows.append([k, s[1], sid, s[2], sig(b), sig(e), sig(b - e) if b < INF and e < INF else "", sig(t)])
    order = {k: i for i, k in enumerate(keys)}
    sw_rows.sort(key=lambda r: (order[r[0]], -(float(r[6]) if r[6] else -1e18), r[2]))
    write("switches.csv", ["route", "part", "switch", "what_is_set", "expected_baseline", "expected_with_switch", "usd_removed_per_net_t", "expected_net_t_per_y"], sw_rows)
    write("groups.csv", ["route", "part", "switches_in_part", "expected_baseline", "expected_with_whole_part_at_best", "usd_removed_per_net_t", "sum_of_single_switches", "interaction"],
          [[k, c, len(ids), sig(base[k][0]), sig(v[0]), sig(base[k][0] - v[0]), sig(sum(base[k][0] - one[k, (i,)][0] for i in ids)),
            sig((base[k][0] - v[0]) - sum(base[k][0] - one[k, (i,)][0] for i in ids))] for (k, c, ids), v in zip(groups, grp)])
    write("paths.csv", ["route", "step", "part", "switch_added", "expected_after", "expected_net_t_per_y"], sorted(paths, key=lambda r: (order[r[0]], r[1])))
    rr = []
    for k, a in zip(keys, allb):
        r = ROUTE[k]; e = base[k][0]
        s = sorted([(e - one[k, (x[0],)][0], x) for x in r.sw if x[0] not in skip], key=lambda z: -z[0])
        p = [row for row in paths if row[0] == k]
        to = lambda lim: next((row[1] for row in p if row[4] != "no removal" and float(row[4]) <= lim), "not in 8 switches")
        rr.append([k, r.note, r.name, r.klass, r.real, sig(r.best), sig(r.central), sig(e), sig(base[k][1]), sig(a[0]), s[0][1][2], sig(e - s[0][0]),
                   s[1][1][2], sig(e - s[1][0]), 0 if e <= 50 else to(50), 0 if e <= 20 else to(20)])
    write("routes.csv", ["route", "note", "name", "class", "site_status", "best_published", "central_published_or_script", "expected_rerun", "expected_net_t_per_y",
                         "all_switches_at_best_capital_and_registry_kept", "largest_single_switch", "expected_with_it", "second_switch", "expected_with_second",
                         "switches_to_reach_50", "switches_to_reach_20"], rr)
    # accounting lines already written by the notes
    ln = []
    with open(os.path.join(ROUTES, "hub_e20", "lines.csv"), newline="", encoding="utf-8") as f:
        t = list(csv.reader(f))
    for row in t[1:]:
        if row[0] in ("1a", "1c", "3", "7b"):
            ln += [["hub_e20 " + row[0], h, v, "hub_e20/lines.csv, USD per net t at expected"] for h, v in zip(t[0][2:], row[2:])]
    for k, e, rows in small:
        assert abs(sum(v for _, v in rows) - e) < 1e-6 * e, (k, e, rows)           # the lines add up to the expected cost
        ln += [[k, a, "%.1f" % v, "this script, USD per net t at expected"] for a, v in rows] + [[k, "total", "%.1f" % e, "this script, USD per net t at expected"]]
    write("lines.csv", ["route", "line", "usd_per_net_t", "source"], ln)
    parts = []
    for c in CATS:
        v = [(base[k][0] - x[0], k, x[0]) for (k, cc, ids), x in zip(groups, grp) if cc == c]
        if not v: continue
        v.sort(reverse=True); d = sorted(z[0] for z in v)
        parts.append([c, len(v), sig(sum(d)), sig(d[len(d) // 2] if len(d) % 2 else (d[len(d) // 2 - 1] + d[len(d) // 2]) / 2), v[0][1], sig(v[0][0]),
                      sum(1 for k in keys if max(((base[k][0] - x[0]), cc) for (kk, cc, ids), x in zip(groups, grp) if kk == k and cc != CAP)[1] == c),
                      "; ".join(k for _, k, e in v if e <= 50 and base[k][0] > 50), "; ".join(k for _, k, e in v if e <= 20),
                      sum(1 for k in keys if max((base[k][0] - one[k, (x[0],)][0], x[1]) for x in ROUTE[k].sw if x[0] not in skip)[1] == c)])
    write("parts.csv", ["part", "routes_that_have_it", "usd_removed_summed_over_routes", "median_usd_removed", "largest_in_route", "usd_there",
                        "routes_where_it_is_the_largest_part", "routes_it_alone_brings_from_above_50_to_50_or_less", "routes_it_alone_brings_to_20_or_less", "routes_where_its_best_switch_is_the_largest_single_switch"], parts)
    write("facts.csv", ["route", "switch", "part", "what_is_set", "expected_baseline", "expected_with_this_one_change"],
          [[r[0], r[2], r[1], r[3], r[4], r[5]] for r in sw_rows if r[2] not in skip and r[4] != "no removal" and r[5] != "no removal" and float(r[4]) > 50 >= float(r[5])])
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), [])
    notes = sorted({ROUTE[k].note for k in keys})
    write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"],
          [[n, "../" + n + "/", "sibling note's script and figures; no web page opened", "2027-01-01", "sibling note"] for n in notes])
    for row in rr: print(" | ".join(map(str, row[:1] + row[5:])))

if __name__ == "__main__":
    main()
