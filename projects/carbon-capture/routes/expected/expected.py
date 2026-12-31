#!/usr/bin/env python3
"""Expected cost per net tonne of CO2, route by route: the $20 test on averages, not best cases.
Stdlib only, no network, deterministic. Reads sibling notes' scripts (their models) without changing them.
Run: python3 -B expected.py      Writes results, prune, conditional, spread, supply, doubled, what_if, ethanol, inputs and ledger CSVs here.
Tags on inputs: N sibling note, S opened source, D derived, A judged by the author of this note."""
import sys; sys.dont_write_bytecode = True
import contextlib, csv, io, math, os, random, statistics
from array import array
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.path.dirname(HERE)
SEED, N, N2, NOPT = 20261231, 200_000, 40_000, 3_000
CRF = .075
INF = math.inf

def load(rel, until=None):
    """Run a sibling script's definitions with its file writers switched off, and return its names."""
    p = os.path.join(ROUTES, *rel.split("/"))
    with open(p, encoding="utf-8") as f: s = f.read()
    if until: s = s[:s.rindex(until)]
    s = s.replace("\ndef write(", "\ndef _write(").replace("\ndef w(", "\ndef _w(")
    off = lambda *a, **k: None
    ns = {"__name__": "sibling", "__file__": p, "write": off, "w": off}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, p, "exec"), ns)
    return ns
LIME = load("replication/reconcile_lime/reconcile.py", "\nmain()")
YARD = load("replication/limeyards/replication.py")
POOL = load("pools/pools.py")
EFF = load("replication/effluent/replication.py")
LEA = load("replication/leachate/replication.py")
BIO = load("replication/biomass/replication.py")
SEA = load("replication/ocean/replication.py")
ANC = load("replication/ancillary/replication.py")
RED = load("redteam/redteam.py")
FILM = load("replication/reconcile_lowest/reconcile.py")

# ================================================================ unknowns as quantile tables
M = 4000
ND = statistics.NormalDist()
def quant(kind, a, u):
    if kind == "tri":                                   # low, mode, high
        lo, mo, hi = a; c = (mo - lo) / (hi - lo)
        return lo + math.sqrt(u * (hi - lo) * (mo - lo)) if u < c else hi - math.sqrt((1 - u) * (hi - lo) * (hi - mo))
    if kind == "log":                                   # median, factor to the 95th percentile, floor, cap
        return min(a[3], max(a[2], a[0] * math.exp(ND.inv_cdf(u) * math.log(a[1]) / 1.6449)))
    raise ValueError(kind)
class U:
    """One unknown. kinds: tri, log, chance (value 1 with probability p, else 0), pick (values with weights)."""
    def __init__(s, name, kind, a, tag, why, lo=None, hi=None):
        s.name, s.kind, s.a, s.tag, s.why, s.lo, s.hi = name, kind, a, tag, why, lo, hi
    def table(s, k=1.0):
        """k scales the spread about the median (chances: the odds of the unlikely outcome)"""
        if s.kind == "chance":
            p = s.a
            if k != 1:
                rare = min(p, 1 - p); o = k * rare / (1 - rare); rare = o / (1 + o); p = rare if s.a <= .5 else 1 - rare
            n = round(p * M); return [0.0] * (M - n) + [1.0] * n
        if s.kind == "pick":
            out = []
            for v, w in zip(*s.a): out += [v] * round(w * M)
            return (out + [s.a[0][-1]] * M)[:M]
        t = [quant(s.kind, s.a, (i + .5) / M) for i in range(M)]
        if k != 1:
            m = quant(s.kind, s.a, .5)
            if s.kind == "log": t = [min(s.a[3], max(s.a[2], m * (x / m) ** k)) for x in t]
            else:
                lo = s.lo if s.lo is not None else 0.0; hi = s.hi if s.hi is not None else INF
                t = [min(hi, max(lo, m + k * (x - m))) for x in t]
        return t
    def text(s):
        if s.kind == "chance": return f"chance {s.a:g}"
        if s.kind == "pick": return "; ".join(f"{v:g} ({w:.0%})" for v, w in zip(*s.a))
        if s.kind == "tri": return "triangle %g / %g / %g" % tuple(s.a)
        return f"median {s.a[0]:g}, 5-95% range {max(s.a[2], s.a[0]/s.a[1]):.3g} to {min(s.a[3], s.a[0]*s.a[1]):.3g}"
def lerp(b, c, w, L):
    """linked price-and-upkeep level: 0 = the note's best input, 1 = its central input, 2 = its worst"""
    return b + (c - b) * L if L <= 1 else c + (w - c) * (L - 1)
LEVEL = ("tri", (0, 1, 2), "A", "all small cost lines move together: 0 is the note's best input, 1 its central, 2 its worst (or the same distance again)")
def level(): return U("price level of all other lines", *LEVEL, lo=0, hi=2)

class Route:
    def __init__(s, key, name, model, designs, unknowns, cls, deploy, documented, central, best, checks, tests=(), klass="ambient air", missing=""):
        s.key, s.name, s.model, s.designs, s.unknowns, s.cls = key, name, model, designs, unknowns, cls
        s.deploy, s.documented, s.central, s.best, s.checks, s.tests, s.klass, s.missing = deploy, documented, central, best, checks, tests, klass, missing
        s.design = None
    def tables(s, k={}, cut={}):
        out = []
        for u in s.unknowns:
            t = u.table(k.get(u.name, 1.0))
            if u.name in cut:
                a, b = cut[u.name]; t = t[int(a * M):int(b * M)]; t = [t[i * len(t) // M] for i in range(M)]
            out.append(t)
        return out
    def run(s, n, tabs, design, keep=0):
        r = random.Random(SEED).random; f = s.model; cost, net, xs = array("d"), array("d"), []
        for i in range(n):
            x = [t[int(r() * M)] for t in tabs]
            c, q = f(design, *x); cost.append(c); net.append(q)
            if i < keep: xs.append(x)
        return cost, net, xs
    def choose(s):
        tabs = s.tables(); best = (INF, None)
        for d in s.designs:
            c, q, _ = s.run(NOPT, tabs, d); e = ratio(c, q)
            if best[1] is None or e < best[0]: best = (e, d)
        s.design = best[1]
def ratio(c, q):
    b = math.fsum(q); return math.fsum(c) / b if b > 0 else INF

# ================================================================ route models: each returns (USD a year, net t a year)
# Rule used everywhere: a refusal or a missing site is learned BEFORE building, so only the study and application money is spent.
# What nature does is learned AFTER building, so the full cost is spent even when nothing is removed.
STUDY = .5e6                                            # A: application, survey and design money lost when a site is refused
# ---- 1 thin waste lime
SKc, SKf = LIME["SK"]["central"], LIME["SK"]["favorable"]; study_uptake, fee, wet_cake = LIME["study_uptake"], LIME["fee"], LIME["wet_cake"]
PILE = {m: LIME["MAT"][m].up(10, 1, 1) for m in ("central", "favorable")}
def lime(d, u, eff, wet, lift, pas, wt, L, unlined, idle):
    A, rent_c, plans, mat = d; n, y = plans[lift]
    if unlined < .5: return STUDY * CRF, 0.0
    g, cap = study_uptake(mat, lift, n, eff, wet, mult=u, years=y); g /= y; cap /= y
    bm, ovh, pad, other = lerp(1, 3, 5, L), lerp(.10, .15, .20, L), lerp(500, 5000, 10000, L), lerp(13.75, 165, 330, L)
    rent = lerp(40, rent_c, 2 * rent_c, L); fuel = lerp(.03, .05, .07, L)
    sf = math.sqrt((SKf["staff"] / A + SKf["per_ha"]) * (.65e6 / A + 90)); sc = math.sqrt((SKc["staff"] / A + SKc["per_ha"]) * (1.5e6 / A + 270))
    staff = lerp(sf, sc, 2 * sc - sf, L)
    net = g - bm * LIME["MAT"][mat].up(10, 1, 100 * 3.156e7 * wet) / (LIME["MAT"][mat].N * 10) * cap - (n + 2) / y * fuel - .05
    sub = ((n - 1) / y * pas + wt * wet_cake(lift) / y + rent + CRF * pad + other + staff) * (1 + ovh)
    if net <= 0: return sub * A, net * A
    return (sub + net * fee("iso" if L > .5 else "puro", net * A)) * A, net * A * idle
def lime_unknowns(wet, area):
    return [U("uptake per fresh surface (1 = note's law)", "log", (1, 2, .25, 4), "N+A", "the note swings it by 2 either way"),
     U("share of mixing gain kept", "tri", (.1, .3, .6), "N", "note: central 0.3, favorable 0.6, swing low 0.1", 0, 1),
     U("moist share of the year", "tri", wet, "N+A", "note's range", .02, 1),
     U("thinnest lift that can be worked, m", "pick", ((.03, .05, .10), (.4, .3, .3)), "A", "3 cm has never been shown workable"),
     U("cost per pass, USD/ha", "log", (93, 2, 30, 400), "N", "note swings it by 2"),
     U("moving wet cake, USD/t", "log", (LIME["haul"](area, .5, .8, .25), 2.5, .3, 33), "N+A", "note swings it by 3; surveyed custom rate 32.6"),
     level(),
     U("unlined spreading allowed", "chance", .25, "A", "China's GB 18599 Class II rule asks for a composite liner; a refusal ends the project"),
     U("lime would otherwise stay unused", "chance", .85, "A", "one works went from burying all to selling about 94%")]
def lime_designs(A, rent, mats=("central",)):
    out = []
    for n3 in (4, 6, 12):
        for y3 in (1, 2):
            for n10 in (6, 12, 26): out.append((A, rent, {.03: (n3, y3), .05: (max(6, n3), max(2, y3)), .10: (n10, 4)}, "central"))
    return out
def lime_check(case, clim, A):
    z = LIME["rec"](case, clim, A); c = case == "central"; rent = 400 if clim == "humid" else 50
    d = (A, rent, {z["h"]: (z["n"], z["y"])}, "central" if c else "favorable")
    wet = {("central", "humid"): .6, ("central", "arid"): math.sqrt(.12 * .35), ("favorable", "humid"): .8, ("favorable", "arid"): .35}[case, clim]
    x = (1, .3, wet, z["h"], 93, LIME["haul"](A, .5, .8, .25), 1, 1, 1) if c else (1, .6, wet, z["h"], 38, LIME["haul"](A, .3, .4, .1), 0, 1, 1)
    c_, q = lime(d, *x); return c_ / q, z["usd"]
# ---- 2 slurry pools
PC, PB = POOL["CENP"], POOL["FAVP"]; pcase = POOL["case"]; FAVUP = POOL["FAV"]
PKEYS = ("base", "em", "pipe", "upkeep", "solids", "head", "kwh", "cover", "staff", "per_ha", "ovh")
def pools(d, flux, season, skin, pond, passes, pas, water, L, unlined, idle):
    A, evap, rent_c, liner = d                            # liner price already includes the central 1 USD/m2 of earthworks
    if unlined < .5 and not liner: return STUDY * CRF, 0.0
    q = {k: lerp(PB[k], PC[k], 2 * PC[k] - PB[k], L) for k in PKEYS}
    z = pcase("_", up=flux * season * skin, pond=pond + (liner - 1. if liner else 0), passes=passes, pass_usd=pas, water=water, rent=lerp(40, rent_c, 2 * rent_c, L),
              evap=evap, credit=max(0, 1 - L), area=A, **q)
    return z["total"] * z["net"] * A, z["net"] * A * idle
def pool_unknowns(): return [
     U("uptake of clean lime water, t/ha/y", "tri", (105, 117.3, 172), "N", "film law 117; pond readings 121-281, middle 174"),
     U("season factor", "tri", (.55, .75, 1), "N+A", "note's 0.75 central", 0, 1), U("factor for calcite skin", "tri", (.2, .6, 1), "N+A", "note's 0.60 central", 0.02, 1),
     U("earthworks, USD/m2", "tri", (.5, 1, 3.64), "N", "0.5 favorable, 3.64 published formula"), U("crust-breaking passes a year", "tri", (4, 12, 24), "N+A", "4 favorable, 12 central"),
     U("cost per pass, USD/ha", "log", (93, 2, 30, 400), "N", "as thin lime"), U("make-up water, USD/m3", "tri", (.05, .30, .60), "N", "note's two values and twice the central"),
     level(), U("no liner required", "chance", .20, "A", "Class II rule; standing caustic liquid is a harder case than spread cake"),
     U("lime would otherwise stay unused", "chance", .85, "A", "as thin lime")]
def pool_check(case):
    p, L = (PC, 1) if case == "central" else (PB, 0); evap = 0; up = p["up"]
    c, q = pools((5000, evap, 400, 0), up, 1, 1, p["pond"], p["passes"], p["pass_usd"], p["water"], L, 1, 1)
    return c / q, (397.9 if case == "central" else 13.4)
# ---- 3 old lime heaps
YC, YB, YW, yeval = YARD["CC"], YARD["CB"], YARD["CW"], YARD["evaluate2"]
YKEYS = [k for k in YC if k not in ("d_eff", "active", "eff", "x_max", "stock_mt", "heap_m", "additional", "fee", "cap", "project_ha", "pass_cost")]
def yards(d, de, active, eff, xmax, pas, L, allowed, fresh):
    passes, ha = d
    if allowed < .5: return STUDY * CRF, 0.0
    p = {k: lerp(YB[k], YC[k], YW[k], L) for k in YKEYS}
    p.update(d_eff=de, active=active, eff=eff, x_max=xmax, pass_cost=pas, cap=25. if L > .5 else 50., additional=1., fee=0., project_ha=ha)
    r = yeval(p, passes); n = r["net_t_ha_yr"]
    return ((r["site_usd_ha_yr"] + r["mrv_usd_ha_yr"] + max(n, 0) * r["fee"]) * ha, n * ha * (fresh if n > 0 else 1))
def yard_check(case):
    p = YC if case == "central" else YB; r = YARD["best2"](p)
    c, q = yards((r["passes"], p["project_ha"]), p["d_eff"], p["active"], p["eff"], p["x_max"], p["pass_cost"], 1 if case == "central" else 0, 1, 1)
    return c / q, (235.8 if case == "central" else 21.5)
# ---- 4 wastewater not neutralized
EW, EC, EB = (EFF["CHECK"][k] for k in ("worst", "central", "best"))
def effluent(d, load, eta, L, iso, clean, granted, big):
    base = d; mix = lambda k: lerp(EB[k], EC[k], EW[k], L)
    if granted < .5 or big < .5: return mix("permit") * CRF, 0.0
    s = base * load * eta * (1 if clean > .5 else .125) * lerp(.98, .95, .90, L) * (lerp(1, 1, .8, L)); s = max(s, 1.)
    lo, hi = (lerp(EB["mrv"][i], EC["mrv"][i], EW["mrv"][i], L) for i in (0, 1)); mrv = lo * (s / 1e5) ** math.log10(hi / lo)
    if iso > .5: rf, rv = 0.0, EFF["iso_fee"](s)
    else: rf, rv, _ = EFF["registry"]("puro", s)
    cap = mix("capex"); people = mrv + mix("fte") * EFF["FTE"]
    fixed = cap * 1.1 * CRF + mix("permit") * CRF + cap * mix("om") + people * (1 + mix("ovh")) + rf
    return fixed + (mix("mrv_var") + rv) * s, s
def eff_unknowns(load, why, p_big=None):
    return [U("alkali thrown away, against the stated size", *load, "N+A", why), U("share of alkali that ends as stored CO2", "tri", (.6, .7, .8), "N", "note's three cases", 0, .85),
     level(), U("dearer registry", "chance", .3, "A", "note prices both"), U("no runaway mineral formation at the outfall", "chance", .9, "N+A", "runaway cuts uptake from 0.8 to 0.1"),
     U("discharge consent granted", "chance", .15, "A", "one works was forced below pH 9.5; the largest permitted trial is 1,000 t; US cap is pH 9 for many works"),
     U("load is as large as stated", "chance", 1 if p_big is None else p_big, "N+A", "Rosignano: 500-700 million eq a year is inferred, a narrow reading gives 12" if p_big else "size is part of the hypothesis")]
def eff_check(case, size):
    c = EFF["CHECK"][case]; e = c["eta"]; L = 1 if case == "central" else 0
    a, q = effluent(size / (e * c["life"] * c["addl"]), 1, e, L, 0, 1, 1, 1); return a / q, EFF["check_cost"](case, size)
# ---- 5 recirculated leachate
LW, LC, LB, lcheck = LEA["CHECK"]["worst"], LEA["CHECK"]["central"], LEA["CHECK"]["favorable"], LEA["check"]
def leach(d, strong, weak_drop, strong_drop, up, L, new):
    ha, plan = d; drop = strong_drop if strong > .5 else weak_drop
    p = {k: lerp(LB[k], LC[k], LW[k], L) for k in LC if k not in ("drop", "up", "ha")}; m = p["mrv"]; p.update(drop=drop, up=up, ha=ha, mrv=0.)
    r = lcheck(p); t = up * 10 * ha; q = r["nf"] * t
    return r["gross"] * t + m * (.6 * t + .4 * plan * 10 * ha), q * (new if q > 0 else 1)
def leach_check(case):
    p = LC if case == "central" else LB
    c, q = leach((p["ha"], p["up"]), 0, p["drop"], 0, p["up"], 1 if case == "central" else 0, 1); return c / q, (232 if case == "central" else 17.3)
# ---- 6 farm microbes: not simulated here. The settled result of ../microbial/fieldcheck (field data re-analysed) is read from its e20.csv.
def field_rows():
    with open(os.path.join(ROUTES, "microbial", "fieldcheck", "e20.csv"), newline="", encoding="utf-8") as f: return {z["case"]: z for z in csv.DictReader(f)}
# ---- 8 waste-lime film with every lever
LEV = ("lagoon", "contactor", "water", "staff", "levy", "additional"); FS = {}
for b in range(64):
    on = {k: b >> i & 1 for i, k in enumerate(LEV)}
    for pad in (0, 1): FS[b, pad] = FILM["film_stack"](**on, pad=(True if pad or not on["lagoon"] else False))[1]
FILM_GAP = 219 - FILM["base0"]                             # USD/net t between the note's central and best machine
def film(d, *x):
    *lev, pad, gap, idle = x; b = sum(1 << i for i, v in enumerate(lev) if v > .5)
    t = .15e6; return (FS[b, int(pad)] + gap * FILM_GAP) * t, t * idle
# ---- 9 costs after capture
def anc_lines(scale):
    o = []
    for c in ("low", "central", "high"):
        g = {r[1]: float(r[3]) for r in ANC["results"]() if r[0] == scale and r[2] == c}
        o.append([g["a_compression_total"], g["b_pipeline"], g["c_storage"], g["e_owner_decommissioning_inject"] + g["registry_fee_inject_extra"], g["TOTAL_inplace"]])
    return list(zip(*o))
AL = {s: anc_lines(s) for s in ("1Mt", "100kt")}
def after(d, *x): q = d; return sum(x) * q, q
def anc_unknowns(s, inplace=False):
    n = ("compression", "pipeline", "storage well", "overhead, closure and registry", "monitoring and registry in place")
    return [U(n[i] + ", USD/t", "tri", AL[s][i], "N", "note's low, central, high") for i in ((4,) if inplace else (0, 1, 2, 3))]
# ---- 10 class B and C
rwood = RED["wood"]
def slash(d, h, keep, ch4, L, burned):
    c = dict(h=h, keep=keep, ch4=ch4, fuel=lerp(.02, .05, .08, L), fee=lerp(1.02, 6, 6, L), mon=lerp(.25, 3, 6, L), eng=lerp(.1, 1, 2, L))
    n, l = rwood(c); q = n * d
    if q <= 0: return h * 1.1 * d, q
    return sum(l.values()) * q, q * burned
def slash_check(case):
    c = RED["WOOD"]["A2 slash piles buried beside the pile instead of burned"][case]; n, l = rwood(c)
    a, q = slash(1e6, c["h"], c["keep"], c["ch4"], 1 if case == "central" else 0, 1); return a / q, sum(l.values())
VV, BB = BIO["V"], BIO["B"]
def pool3(tab, keys, L): return {k: lerp(tab[k][2], tab[k][1], tab[k][0], L) for k in keys}
VK = ("carbon_frac", "buffer", "ops_t_per_dry_t", "owner_payment", "density", "dig_factor", "cap_usd_m2", "thickness", "place", "land_usd_t", "overhead")
def vault(d, collect, haul, loss, base, L):
    c, nf, _ = BIO["vault"](0 if L > 1.5 else 1 if L > .5 else 2, "programme_1Mt", collect=collect, haul=haul, loss100=loss, baseline_left=base, **pool3(VV, VK, L))
    return c * nf * d, nf * d                              # d is gross t CO2 in the wood buried
CK = ("carbon", "fperm100", "other_co2e", "soil_baseline", "yield", "margin", "residue_usd_t", "kiln_price", "move", "overhead")
SOOT = .033                                             # N: t CO2e per t char, registry default used in the note's reconciled figures
def with_soot(k): k["other_co2e"] += SOOT; return k
def char(d, wage, days, ch4, L):
    c, nf, _ = BIO["char"](0 if L > 1.5 else 1 if L > .5 else 2, "programme_1Mt", wage=wage, kiln_days=days * .6, other_days=days * .4, ch4_kg_t=ch4, **with_soot(pool3(BB, CK, L)))
    return c * nf * d, nf * d
IR = SEA["IRON"]; IK = [k for k in IR if k not in ("c_fe", "export_m2", "uptake100", "area_km2")]
def iron(area, works, cfe, export, up, L):
    p = {k: lerp(IR[k][2], IR[k][1], IR[k][0], L) for k in IK}
    z = SEA["iron"](1, export_m2=export, c_fe=cfe, uptake100=up, area_km2=area, **p) if works > .5 else None
    if z is None:                                         # money at sea is spent all the same
        days = p["doses"] * p["transit"] / (444 * p["lane_km"]); fe = export * 1e6 / cfe * 278 / 1e6
        return (1.15 * (days * p["ship_day"] + fe * p["feso4_price"]) * area + 1.15 * p["mrv_year"] + p["permit_year"]), -(days * 15 * 3.206 + fe * .1) * area
    t = export * 1e6 * (up - p["n2o"]) * 44.01e-6 * z["net_factor"] * area
    return z["cost"] * t, t
# ---- 11 fermentation CO2 from ethanol works (point source, kept apart)
KT_PER_MGY = 2.853                                         # N: 2,853 t CO2 per million gallons
# S: ethanolrfa.org biorefinery list, opened through a page reader 31 Dec 2026; state and existing capacity, million gallons a year
RFA = """IA 128 237 300 240 113 130 71 130 75 150 120 83 95 65 200 90 165 125 88 65 132 68 65 90 68 132 90 80 112 90 132 131 37 70 140 65 140 165 150 150 110 60
IL 60 375 90 60 100 129 135 130 138 55 95 60 400 150;IN 135 55 37 90 60 90 95 90 90 98 140 140 140 100 100;KS 50 120 70 70 45 80 3 10 55 55 15 100 52
NE 313 100 55 210 75 48 50 100 130 121 55 65 110 83 135 130 48 26 50 131 55 100 50 140;MN 18 48 140 90 50 36 63 120 60 48 160 150 68 70 35 48 68 55 150
SD 100 65 40 162 148 150 105 125 68 80 86 12 35 70 100 150;WI 54 108 81 64 50 65 100 60 65;ND 17 150 80 75 67 170;OH 75 90 90 155 150 55 140
MI 55 55 80 145 80;TX 45 120 130 130;CO 40 55 55;MO 20 50 60 80 55 70;TN 5 130 110;KY 50 5;CA 70 55 2 60;OR 40;ID 60;NC 62;VA 2;PA 120;AZ 55;NY 63"""
FLEET = [(l.split()[0], float(v)) for l in RFA.replace("\n", ";").split(";") for v in l.split()[1:]]
# A: chance that a works in this state can inject under or beside its own fence. States where a works already injects or holds a permit rank high.
ONSITE = dict(ND=.8, IL=.7, IN=.7, KS=.5, CO=.5, OH=.4, MI=.5, NE=.35, TX=.5, KY=.4, CA=.4, MO=.15)
CAPEX, KWH, puro = 39e6 * 122.361625 / 112.000017, 33.4e6 / 180e3, fee   # N: Red Trail spend in 2022 dollars, moved to 2025
CEXP, TEXP = ANC["SCALE_EXP"], math.log(4.4 / 1.7) / math.log(4.3)
def works(q, km, mult, om, price, util, nf, reg=None):
    """q: design t a year. Red Trail's reported spend, scaled with size; own pipeline at the note's price."""
    t = q * util; reg = puro("puro", t) + 1.0 if reg is None else reg     # A: 1.0 for verification beyond the published fee
    return CAPEX * (q / 180e3) ** CEXP * mult * (CRF + om + .02) + t * (KWH * price + reg + 4.4 * km / 100 * (1e6 / t) ** TEXP), t * nf
# name, design t/y, chance it runs [A], known cost against the scaled Red Trail figure, known share of design captured. Sizes S: EPA permits, press, N
ADM = 208e6 * 122.361625 / 91.500690 / (CAPEX * (1e6 / 180e3) ** CEXP)                     # N: $208M project value, taken as 2014 dollars, includes research
NAMED = (("Red Trail ND, injecting", 180e3, 1., 1., .86), ("Blue Flint ND, injecting", 200e3, 1., None, None), ("ADM Decatur IL, injecting", 1e6, 1., ADM, .51),
         ("Cardinal IN, permitted", 450e3, .9, None, None), ("PureField KS, permitted", 150e3, .9, None, None), ("Front Range CO, permitted", 127.8e3, .9, None, None))
def one_named(i, mult, om, price, util, nf):
    _, q, _, m, ut = NAMED[i]; return works(q, 0, m or mult, om, price, ut or util, nf)
def bio_named(d, which, mult, om, price, util, nf, opens):
    p = NAMED[int(which)][2]
    if opens > p: return STUDY * CRF * 6, 0.0
    c, n = one_named(int(which), mult, om, price, util, nf); return c * 6, n * 6
def bio_typical(q, onsite, km, mult, om, price, util, nf, granted):
    if granted < .5: return STUDY * CRF, 0.0
    return works(q, 0 if onsite > .5 else km, mult, om, price, util, nf)
def bio_u(extra0, extra1): return extra0 + [
     U("plant and well cost, against Red Trail's", "tri", (.6, 1, 2.5), "N+D", "size-adjusted, a 2018 design is 0.65 of it and ADM Decatur 2.5; Red Trail and ADM use their own reported figure"),
     U("operation and upkeep, share of capital", "tri", (.02, .03, .07), "N", "note's range"), U("power, USD/kWh", "tri", (.05, .06, .08), "N", "note's range"),
     U("share of design tonnes captured", "tri", (.75, .86, 1), "N+D", "Red Trail 154 of 180 kt", 0, 1), U("net factor", "tri", (.80, .872, .93), "N", "157 of 180; 0.93 modeled", 0, 1)] + extra1
def bio_check(case):
    if case == "central": c, n = works(180e3, 0, 1, .03, .06, 1, 157 / 180, .85); return c / n, 48.0
    return None

# ================================================================ the short list
WUH = POOL["EVAP"]
GONE = "PAPER CASE: no site documented; "
POINT = "biogenic point source, not direct air capture"
ROUTES_ = [
 Route("lime_dry", "Thin waste lime, dry stock (Wuhai scale)", lime, lime_designs(2000, 50), lime_unknowns((.12, .205, .35), 2000), "A", "one 2,000 ha field, about 0.2-0.3 Mt/y of lime", "stock partly (0.56 Mt/y mixed waste, lime share unknown); field no", "116-117", "17.5-19.9",
   lambda: [("central", *lime_check("central", "arid", 5000)), ("best", *lime_check("favorable", "arid", 5000))],
   [("L3 outdoor boxes", "uptake per fresh surface (1 = note's law)", (.55, 1), .45, "uptake in the best 45%")]),
 Route("lime_wet", "Thin waste lime, humid (hypothetical)", lime, lime_designs(25000, 400), lime_unknowns((.35, .6, .9), 25000), "A", "25,000 ha, no such stock found", "no", "79-82", "12.7-14.5",
   lambda: [("central", *lime_check("central", "humid", 5000)), ("best", *lime_check("favorable", "humid", 5000))],
   [("L3 outdoor boxes", "uptake per fresh surface (1 = note's law)", (.55, 1), .45, "uptake in the best 45%")]),
 Route("pool_dry", "Lime slurry pools, dry site", pools, [(1500, WUH, 50, 0), (1500, WUH, 50, POOL["LINED_MIN"])], pool_unknowns(), "A", "1,500 ha at a Wuhai-type site", "stock partly; pools no", "268-542", "22-49",
   lambda: [], [("L3 slurry tanks", "factor for calcite skin", (.55, 1), .45, "skin factor in the best 45%")]),
 Route("pool_wet", "Lime slurry pools, humid (hypothetical)", pools, [(5000, 0, 400, 0), (5000, 0, 400, POOL["LINED_MIN"])], pool_unknowns(), "A", "5,000 ha, no such stock found", "no", "124-398", "13-41",
   lambda: [("central", *pool_check("central")), ("best", *pool_check("best")), ("sim. central, lined", (lambda z: z[0] / z[1])(pools((5000, 0, 400, POOL["LINED_MIN"]), 117.3, .75, .6, 1, 12, 93, .30, 1, 1, 1)), 397.9),
      ("sim. central, unlined", (lambda z: z[0] / z[1])(pools((5000, 0, 400, 0), 117.3, .75, .6, 1, 12, 93, .30, 1, 1, 1)), 124.0)], [("L3 slurry tanks", "factor for calcite skin", (.55, 1), .45, "skin factor in the best 45%")]),
 Route("yard", "Old lime heaps tilled (hypothetical)", yards, [(p, ha) for p in (2, 4, 6, 8, 12) for ha in (316, 500)],
   [U("air movement in the bed, m2/s", "log", (6e-7, 5, 1e-7, 3e-6), "N", "note's three cases"), U("moist share of the year", "tri", (.12, .35, .60), "N", "note's range", .02, 1),
    U("share of mixing gain kept", "tri", (.1, .3, .6), "N", "as thin lime", 0, 1), U("share of lime that can react", "tri", (.5, .6, .85), "N", "note's range", .1, 1),
    U("cost per pass, USD/ha", "log", (93, 2, 30, 400), "N", "as thin lime"), level(), U("working the heap allowed", "chance", .7, "A", "dust, caustic runoff, dam safety"),
    U("lime is still fresh and unsold", "chance", .75, "A", "no heap has been cored; China sells old slag to kilns")], "A", "one 316-500 ha heap field", "no", "236", "21.5-25.6",
   lambda: [("central", *yard_check("central")), ("best", *yard_check("best"))], [("L2 core one yard", "lime is still fresh and unsold", (.25, 1), .20, "the heap proves fresh and unsold")]),
 Route("eff20", "Alkaline wastewater, 20,000 t/y (hypothetical)", effluent, [20e3 / .665], eff_unknowns(("log", (1, 1.3, .5, 2)), "titration error"), "A", "one works", "no", "68", "31",
   lambda: [("central", *eff_check("central", 20e3)), ("best", *eff_check("best", 20e3))], [("a regulator's written answer", "discharge consent granted", (.85, 1), .15, "consent granted")]),
 Route("eff100", "Alkaline wastewater, 100,000 t/y (hypothetical)", effluent, [1e5 / .665], eff_unknowns(("log", (1, 1.3, .5, 2)), "titration error"), "A", "one works", "no", "19", "10",
   lambda: [("central", *eff_check("central", 1e5)), ("best", *eff_check("best", 1e5))], [("a regulator's written answer", "discharge consent granted", (.85, 1), .15, "consent granted (and E1 finds such a site, 20%)")]),
 Route("eff200", "Alkaline wastewater, 200,000 t/y (hypothetical)", effluent, [2e5 / .665], eff_unknowns(("log", (1, 1.3, .5, 2)), "titration error"), "A", "one works about 11 times Rosignano's inferred load", "no", "11.7", "6.3",
   lambda: [("central", eff_check("central", 2e5)[0], EFF["check_cost"]("central", 2e5)), ("best", *eff_check("best", 2e5))], [("a regulator's written answer", "discharge consent granted", (.85, 1), .15, "consent granted (no such works is known)")]),
 Route("eff_ros", "Alkaline wastewater, Rosignano (real works)", effluent, [600e6 * 44.01e-6], eff_unknowns(("tri", (.833, 1, 1.167)), "500-700 million eq a year [N]", .75), "A", "the one real works, 15-24 kt/y if allowed", "works yes; alkali load inferred", "87 (at 15 kt/y)", "27",
   lambda: [("central, 500 m eq", (lambda z: z[0] / z[1])(effluent(500e6 * 44.01e-6, 1, .7, 1, 0, 1, 1, 1)), 87.09)], [("a regulator's written answer", "discharge consent granted", (.85, 1), .15, "consent granted")]),
 Route("leach", "Recirculated leachate (hypothetical)", leach, [(100, 5), (200, 5), (300, 5)],
   [U("strong-water heap", "chance", .15, "A", "field waters 1-5 mmol/L; a few old slags 18-27"), U("lime dropped per pass, ordinary heap, mmol/L", "tri", (1, 2.4, 4), "N", "note's worst and central; 4 is the study's drop"),
    U("lime dropped per pass, strong heap, mmol/L", "tri", (5, 10, 15), "N", "15 is the note's favorable"), U("uptake, kg/m2/y", "log", (5, 2.5, 1, 19), "N", "2 worst, 5 central, 19 favorable"), level(),
    U("uptake is additional", "chance", .85, "A", "such waters already absorb CO2 where they emerge")], "A", "one 100-300 ha heap", "no (largest measured seep 8-78 t/y)", "232", "13-17",
   lambda: [("central", *leach_check("central")), ("best", *leach_check("best"))], [("H1 leachate column", "strong-water heap", (.85, 1), .40, "water stays strong in the field, not only in the column")]),
 Route("film", "Waste-lime film machine, every lever tried", film, [None], [U(k, "chance", p, "A", w) for k, p, w in (("lime lagoon works", .25, "never built"), ("cheap sheet contactor lasts", .25, "never tested in wind"),
    ("water is free", .3, "needs waste water or a wet site"), ("five-person crew is enough", .4, "no plant this size"), ("registry accepts the levy price", .4, "no method accepted"), ("all uptake counted as additional", .4, "lime partly reacts anyway"))]
    + [U("lagoon must be lined", "chance", .6, "A", "Class II rule"), U("rest of the machine: 0 best, 1 central", "tri", (0, 1, 2), "A", "no unit has been built; 2 is the same distance again above the note's central", 0, 2), U("lime would otherwise stay unused", "chance", .85, "A", "as thin lime")],
   "A", "one 0.15 Mt/y site", "no", "219 (note's machine)", "19.6", lambda: [("all levers, best machine", (lambda z: z[0] / z[1])(film(None, 1, 1, 1, 1, 1, 1, 0, 0, 1)), 19.6), ("no lever, central machine", (lambda z: z[0] / z[1])(film(None, 0, 0, 0, 0, 0, 0, 0, 1, 1)), 223.6)],
   [("C2 sheets and lagoon jars", None, None, .10, "both the lagoon and the sheets work")]),
 Route("inj1", "Compress and inject only, 1 Mt/y (no capture)", after, [1e6], anc_unknowns("1Mt"), "A", "floor under any injecting route", "wells exist", "31.8", "18.3", lambda: [("central", sum(AL["1Mt"][i][1] for i in range(4)), 31.8), ("best", sum(AL["1Mt"][i][0] for i in range(4)), 18.3)], klass="floor, not a route"),
 Route("inj01", "Compress and inject only, 0.1 Mt/y (no capture)", after, [1e5], anc_unknowns("100kt"), "A", "floor under a small injecting route", "wells exist", "103.5", "63.4", lambda: [("central", sum(AL["100kt"][i][1] for i in range(4)), 103.5), ("best", sum(AL["100kt"][i][0] for i in range(4)), 63.4)], klass="floor, not a route"),
 Route("inp1", "Monitor and register in place only, 1 Mt/y", after, [1e6], anc_unknowns("1Mt", True), "A", "floor under a large in-place route", "not applicable", "6.1", "2.1", lambda: [], klass="floor, not a route"),
 Route("inp01", "Monitor and register in place only, 0.1 Mt/y", after, [1e5], anc_unknowns("100kt", True), "A", "floor under a small in-place route", "not applicable", "14.6", "8.3", lambda: [], klass="floor, not a route"),
 Route("slash", "Forest slash piles buried, not burned", slash, [1e6], [U("handling, USD per bone-dry t", "tri", (15, 38, 54.4), "N", "note's three cases; one machine pass alone is 23"),
    U("carbon still buried after 100 years", "tri", (.30, .50, .95), "N", "note's three cases", 0, 1), U("carbon leaving as methane", "tri", (.001, .010, .044), "N", "note's range; 0.044 is the registry default for moist wood", 0, .1), level(),
    U("pile would really have been burned", "chance", .85, "A", "unburned piles rot over decades and count for less")], "B", "1 Mt/y of dry slash", "partly: 11 US national forests, about 1.15 Mt/y modeled; no burial site", "77", "11 (25-32 after a later rebuild)",
   lambda: [("central", *slash_check("central")), ("best", *slash_check("favorable"))], klass="class B"),
 Route("wood", "Buried wood in clay vaults", vault, [1e6], [U("collecting wood, USD/dry t", "tri", (12, 39, 54.5), "N", "note's three cases"), U("haul, USD/dry t", "tri", (7, 16.4, 23.4), "N", "note's three cases"),
    U("carbon lost in 100 years", "tri", (.014, .05, .30), "N+A", "1.4-8.8% for logs; branches lose far more in landfill tests", 0, 1), U("carbon that would have stayed on the ground", "tri", (.02, .05, .15), "N+A", "note's range, widened", 0, .5), level()], "B", "1 Mt/y programme", "no", "72-91", "25-32",
   lambda: [("central", BIO["vault"](1, "programme_1Mt")[0], 91.2), ("best", BIO["vault"](2, "programme_1Mt")[0], 24.7)], klass="class B"),
 Route("char", "Field-kiln biochar", char, [1e6], [U("wage, USD/day", "tri", (3.45, 4.6, 6), "N", "note's three cases"), U("work days per t of char", "log", (18.8, 1.4, 7.5, 40), "N", "note: 7.5 best, 18.8 central, 25.9 documented"),
    U("methane, kg per t of char", "tri", (5, 15, 45), "N+A", "note's 5-30, widened", 0, 100), level()], "B", "1 Mt/y programme", "no", "112", "20-26",
   lambda: [("central", (lambda z: z[0] / z[1])(char(1e6, 6.5, 10.5, 15, 1)), 114.8), ("best", (lambda z: z[0] / z[1])(char(1e6, 6.5, 4.5, 5, 0)), 22.4)], klass="class B"),
 Route("iron", "Ocean iron, 100-year count", iron, [1e5, 5e5], [U("added carbon sinks at all", "chance", .3, "A", "1 of 13 experiments showed induced deep export; most did not or could not look"),
    U("carbon exported per iron", "log", (5000, 3, 1000, 17200), "N", "note's three cases"), U("extra export, mol C/m2", "log", (.5, 3, .1, 3.7), "N", "note: 0.25-1 central, 3.7 best"),
    U("share still out of the air at 100 y", "tri", (.10, .30, .55), "N", "note's range", 0, 1), level()], "B", "100,000-500,000 km2 a year", "no; only research is allowed", "161", "16", lambda: [("central", SEA["iron"](1, export_m2=.25)["cost"], 161.)], klass="class B"),
 Route("bio6", "Ethanol fermentation CO2, six named works", bio_named, [None], bio_u([U("which works", "pick", (tuple(range(6)), (1/6,) * 6), "S+N", "three inject today, three hold permits")], [U("permitted project opens", "tri", (0, .5, 1), "A", "0.9 for the three not yet running", 0, 1)]), "A",
   "Red Trail, Blue Flint, ADM Decatur, Cardinal, PureField, Front Range", "yes", "48 (Red Trail)", "17.5", lambda: [("Red Trail", *bio_check("central"))], klass=POINT),
 Route("biot", "Ethanol fermentation CO2, typical works", bio_typical, [90 * KT_PER_MGY * 1000], bio_u([U("storage rock under the works", "chance", .35, "A", "tonnage-weighted state guesses in the script"), U("own pipeline otherwise, km", "tri", (20, 100, 300), "N+A", "note's 100 km")], [U("injection permit granted", "chance", .8, "A", "about 400 applications were pending in the US")]), "A",
   "one works of 90 million gallons a year", "class of 202 works; no single site", "65", "17.5", lambda: [], klass=POINT)]

# ================================================================ statistics
def sig(x, k=3):
    if x is None or x == INF: return "no removal"
    if x == 0: return "0"
    d = k - 1 - math.floor(math.log10(abs(x))); y = round(x, d); return f"{y:.{max(d, 0)}f}"
def pct(c, p): return c[min(len(c) - 1, int(p * len(c)))]
def ranks(v):
    o = sorted(range(len(v)), key=v.__getitem__); r = [0.] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r
def corr(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b); sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    return 0. if sa == 0 or sb == 0 else sum((x - ma) * (y - mb) for x, y in zip(a, b)) / sa / sb
def writecsv(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def analyse(r):
    r.choose(); tabs = r.tables(); c, q, xs = r.run(N, tabs, r.design, keep=8000); o = {"r": r}
    o["exp"] = ratio(c, q); o["net"] = math.fsum(q) / N
    per = sorted(a / b if b > 0 else INF for a, b in zip(c, q)); o["per"] = [pct(per, p) for p in (.1, .5, .9)]
    o["none"] = sum(1 for x in q if x <= 0) / N; o["le"] = [sum(1 for x in per if x <= t) / N for t in (20, 50, 100)]
    k = N // 10; b = [ratio(c[i * k:(i + 1) * k], q[i * k:(i + 1) * k]) for i in range(10)]
    o["se"] = statistics.stdev(b) / math.sqrt(10) / o["exp"] if all(x < INF for x in b) else INF
    good = [a / z for a, z in zip(c, q) if z > 0]; o["mean_ratio"] = statistics.fmean(good) if good else INF
    built = [(a, z) for a, z in zip(c, q) if z != 0]; o["cond"] = ratio([a for a, _ in built], [z for _, z in built]) if built else INF
    v = ranks([max(0., z / a) for a, z in zip(c[:8000], q[:8000])]); o["rho"] = []
    for i, u in enumerate(r.unknowns):
        col = [x[i] for x in xs]
        o["rho"].append((corr(ranks(col), v) if min(col) < max(col) else 0., u.name))
    o["rho"].sort(key=lambda z: -abs(z[0])); o["spread"] = []
    for _, nm in o["rho"][:2]:
        o["spread"].append((nm, *(ratio(*r.run(N2, r.tables({nm: f}), r.design)[:2]) for f in (.5, 2.))))
    o["tests"] = []
    for name, nm, cut, p, what in r.tests:
        cuts = {nm: cut} if nm else {"lime lagoon works": (.75, 1), "cheap sheet contactor lasts": (.75, 1)}
        mine = cut[1] - cut[0] if nm else .25 * .25
        c2, q2, _ = r.run(N2, r.tables(cut=cuts), r.design); o["tests"].append((name, what, mine, p, ratio(c2, q2)))
    return o

# prune table: documented, central, best (USD/net t; None = no net removal or never given), class, folder
PRUNE = [("Lime heaps tilled", 5610, 236, 21.5, "A", "replication/limeyards"), ("Slag on a tidal shore", None, 130, 32.8, "A", "replication/reconcile_slag"), ("Ground slag in cooling water", None, 168, 39, "A", "replication/slag"),
 ("Red mud farming", 1933, 311, 20.3, "A", "redteam2/industrial"), ("Gypsum on red mud", None, 2980, 44, "A", "redteam2/industrial"), ("Mine tailings, thin lifts", 1000, 350, 33, "A", "replication/tailings"), ("Mine tailings, tilled", None, 420, 44, "A", "replication/tailings"),
 ("Oil-shale ash, Estonia", None, 370, 36, "A", "replication/ash"), ("Oil-shale ash, Attarat", 12694, 377, 27, "A", "redteam3"), ("Crushed concrete", 31182, 3858, 59, "A", "redteam3"), ("River limestone fines (middle of 470-810)", None, 640, 25, "A", "replication/riverfines"),
 ("Crushed rock on cropland", None, 417, 127, "A", "replication/croprock"), ("Hydroxide and kiln machine", 390, 249, 184, "A", "replication/reconcile_machine"), ("Solid-amine machine", 1020, 371, 165, "A", "replication/reconcile_amine"),
 ("Humidity-swing resin", 1518, 365, 56, "A", "replication/reconcile_lowest"), ("Waste-lime film, no levers", 1068, 219, 77, "A", "replication/reconcile_lowest"), ("Lime looping", 1018, 421, 186, "A", "replication/looping"), ("Magnesia looping", 8840, 681, 222, "A", "replication/looping"),
 ("Electro-base from desalination", 2151, 576, 185, "A", "redteam3"), ("CO2 stripped from seawater", 994, 544, 544, "A", "redteam3"), ("Cooling-tower retrofit", 471, 288, 220, "A", "redteam3"), ("Soda brine to the sea (Magadi; central is the low pipe price)", None, 54, 30, "A", "evidence/soda_lakes"),
 ("Mangroves, alkalinity export", None, 1150, 49, "A", "redteam3"), ("Salt marsh, alkalinity export", None, 135000, 690, "A", "redteam3"),
 ("Buried wood", 254, 82, 25, "B", "replication/biomass"), ("Forest slash piles", 375, 77, 11.4, "B", "redteam"), ("Floating Sargassum sunk", 1518, 210, 25, "B", "redteam"), ("Field biochar", 1071, 112, 22, "B", "replication/biomass"),
 ("Ocean iron", None, 161, 16, "B", "replication/ocean"), ("Ocean phosphate", None, 107, 34, "B", "replication/ocean"), ("Ocean urea", None, 270, 110, "B", "replication/ocean")]
W3 = (.3, .5, .2)                                       # A: weights on documented, central, best
def coarse(d, c, b): return 1 / sum(w / x for w, x in zip(W3, (d, c, b)) if x)   # equal money spent in each case

def what_if(out):
    """what would have to be true: rerun with some unknowns fixed at a favorable slice"""
    by = {o["r"].key: o["r"] for o in out}; rows = []
    def go(key, label, cut, design=None, chance=""):
        r = by[key]; c, q, _ = r.run(N2, r.tables(cut=cut), design or r.design); e = ratio(c, q); rows.append([key, label, sig(e), sig(math.fsum(q) / N2 / 1e6), chance]); return e
    yes, C = (.999, 1), "discharge consent granted"
    by["eff_ros_exp"] = next(o["exp"] for o in out if o["r"].key == "eff_ros")
    tag = "sensitivity, 15 % all-or-nothing consent, no acid leakage, carbonate share or method work: "
    for kt in (20, 100, 150, 200):
        go("eff100", tag + f"{kt},000 t/y works", {}, kt * 1e3 / .665)
        go("eff100", tag + f"{kt},000 t/y works, consent granted", {C: yes}, kt * 1e3 / .665, "0.15")
    rows.append(["eff_ros", tag + "Rosignano", sig(by["eff_ros_exp"]), "", ""])
    for kt in (200, 300, 400, 500, 700, 1000):
        c, q, _ = paper_works(kt * 1e3, N2); rows.append([f"eff{kt}", f"site-note model: paper works of {kt * 1000:,} t/y of alkali, consent weights 3/17/80", sig(ratio(c, q)), sig(math.fsum(q) / N2 / 1e6), ""])
    X, Z, P, F = "unlined spreading allowed", "lime would otherwise stay unused", "price level of all other lines", "uptake per fresh surface (1 = note's law)"
    for k in ("lime_dry", "lime_wet"):
        go(k, "thin lime: unlined allowed and lime truly unused", {X: yes, Z: yes}, None, "0.21")
        go(k, "thin lime: the same, 3 cm lifts work, uptake best tenth, costs best tenth", {X: yes, Z: yes, F: (.9, 1), P: (0, .1), "thinnest lift that can be worked, m": (0, .4)}, None, "0.001")
        go(k, "thin lime: every number in its best tenth", {u.name: (.9, 1) if u.name in (F, "share of mixing gain kept", "moist share of the year", X, Z) else (0, .1) for u in by[k].unknowns}, None, "about 1e-8")
    for k in ("pool_dry", "pool_wet"): go(k, "pools built with the cheapest liner everywhere", {}, by[k].designs[1])
    r = by["lime_dry"]; c, q, _ = r.run(N2, r.tables(cut={X: yes}), r.design)
    rows.append(["lime_dry", "thin lime with the cheapest $12/m2 liner under it", sig((math.fsum(c) + N2 * 2000 * 1e4 * POOL["LINED_MIN"] * CRF * 1.15) / math.fsum(q)), sig(math.fsum(q) / N2 / 1e6), "0.75"])
    go("leach", "leachate: water stays strong and uptake is additional", {"strong-water heap": yes, "uptake is additional": yes}, None, "0.13")
    go("slash", "slash: pile truly burned otherwise, storage in its best fifth, handling in its cheapest fifth", {"pile would really have been burned": yes, "carbon still buried after 100 years": (.8, 1), "handling, USD per bone-dry t": (0, .2)}, None, "0.03")
    go("iron", "iron: blooms sink, export in its best fifth", {"added carbon sinks at all": yes, "extra export, mol C/m2": (.8, 1)}, None, "0.06")
    big = [u.table() for u in bio_u([], [])]; rn = random.Random(SEED)
    for q, m in ((.45e6, None), (1e6, None), (1e6, .65), (2e6, .65)):
        z = []
        for _ in range(4000):
            x = [t[int(rn.random() * M)] for t in big]; x[0] = m or x[0]; z.append(works(q, 0, *x))
        rows.append(["bio6", f"ethanol hub storing on site, {q/1e6:g} Mt/y design" + (f", plant cost {m:g} of Red Trail's" if m else ""), sig(ratio(*zip(*z))), sig(statistics.fmean([b for _, b in z]) / 1e6), ""])
    for key, i, a, label in (("slash", 0, (RED["PILE"], 38, 54.4), "slash: handling low end raised from 15 to one machine pass (23 USD/t)"),
                             ("bio6", 1, (.6, 1, 1.5), "six works: plant cost upper end 1.5 instead of 2.5 of Red Trail's")):
        r = by[key]; u = r.unknowns[i]; old = u.a; u.a = a; c, q, _ = r.run(N, r.tables(), r.design or r.designs[0]); u.a = old
        rows.append([key, label, sig(ratio(c, q)), sig(math.fsum(q) / N / 1e6), ""])
    W = RED["WOOD"]["A2 slash piles buried beside the pile instead of burned"]["favorable"]
    rows.append(["slash", "slash best case with handling at one machine pass (redteam uses 15 USD/t)", sig(sum(RED["wood"](dict(W, h=RED["PILE"]))[1].values())), "", ""])
    return rows

BAD = ("dearer registry", "lagoon must be lined")        # chances where 1 is the unfavorable outcome
def doubled(out):
    """every judged chance moved in the route's favor: probability doubled (capped at 1), then certain"""
    rows = []
    for o in out:
        r = o["r"]
        if r.key in EFFKEYS or not any(u.kind == "chance" for u in r.unknowns): continue
        got = []
        for mode in (2, None):
            tabs = []
            for u in r.unknowns:
                if u.kind != "chance": tabs.append(u.table()); continue
                p = (u.a / 2 if mode else 0.) if u.name in BAD else (min(1., 2 * u.a) if mode else 1.)
                n = round(p * M); tabs.append([0.] * (M - n) + [1.] * n)
            c, q, _ = r.run(N2, tabs, r.design); got.append(ratio(c, q))
        rows.append([r.key, r.klass, r.documented, sig(o["exp"]), *map(sig, got)])
    return rows

# ---- wastewater: the settled site-level model (../effluent_sites). Its Rosignano figures are read, not re-derived.
ES = load("effluent_sites/effluent_sites.py")
EFFKEYS = ("eff20", "eff100", "eff200", "eff_ros")                  # the 15 % consent versions stay only as sensitivities
def paper_works(size, n, consent=(.03, .17), leak=.15):
    """A hypothetical soda-works-like site whose measured alkali would make `size` net t/y before losses (hydroxide, uptake 0.7).
    Consent weights, chemistry, acid leakage, staged spending and costs are the site note's, through its own functions."""
    meq = size / (ES["MCO2"] * 1e6 * .70 * .95)
    ES["destroyed_eq"] = lambda rng, site: meq
    ES["CONSENT"]["rosignano"], ES["LEAK"]["rosignano"] = consent, leak
    rng = random.Random(SEED); cost, net, built = [], [], []
    for _ in range(n):
        shared = rng.random(); c = ES["site_costs"](rng); state, t, _ = ES["site_draw"](rng, "rosignano", shared)
        protocol = ES["tri"](rng, .3e6, 1e6, 3e6); go = state not in ES["OUT"]
        cost.append(ES["standalone_cost"](c, state, t, protocol)); net.append(t if go else 0.0); built.append(go)
    ES["CONSENT"]["rosignano"], ES["LEAK"]["rosignano"] = (.03, .17), .15
    return cost, net, built
def settled():
    with open(os.path.join(ROUTES, "effluent_sites", "expected.csv"), newline="", encoding="utf-8") as f:
        t = {(z["scenario"], z["deployment"]): z for z in csv.DictReader(f)}
    base = t["base", "rosignano"]
    out = [dict(key="eff_ros", name="Alkaline wastewater, Rosignano (real works; figures of ../effluent_sites)", deploy="the one real works, staged programme", documented="works yes; alkali load inferred",
                central="87 (at 15 kt/y)", best="27", s=base, built=t["base", "rosignano_if_it_proceeds"]["expected_usd_per_net_t"], chance=.20,
                proceed=None, half=t["harsh consent 0, 0.05", "rosignano"]["expected_usd_per_net_t"], dbl=t["lenient consent 0.3 clean, 0.4 costly, 0.3 refused", "rosignano"]["expected_usd_per_net_t"],
                certain=t["consent certain (not E20: shows what consent is worth)", "rosignano"]["expected_usd_per_net_t"], halflabel="harsh consent 0/5", dbllabel="generous consent 30/40")]
    for key, size, central, best in (("eff20", 20e3, "68", "31"), ("eff100", 1e5, "19", "10"), ("eff200", 2e5, "11.7", "6.3")):
        c, q, b = paper_works(size, N)
        go = [(x, y) for x, y, z in zip(c, q, b) if z]
        e = lambda *a: sig(ratio(*paper_works(size, N2, *a)[:2]))
        out.append(dict(key=key, name=f"Alkaline wastewater, {size/1e3:g},000 t/y of alkali (hypothetical; ../effluent_sites model)", deploy="one soda-works-like site, none known", documented="no", central=central, best=best,
                        s=ES["stats"](c, q), built=sig(ratio(*zip(*go))), chance=len(go) / N, proceed=ratio(*zip(*go)),
                        half=e((.015, .085)), dbl=e((.06, .34), .075), certain=e((1., 0.), 0.), halflabel="consent halved", dbllabel="consent doubled, leakage halved"))
    return out

def supply_bio():
    """expected cost of every works on the list that could store on site; tonnes weighted by the state guess"""
    r = random.Random(SEED); us = {u.name: u.table() for u in bio_u([], [])}; draws = [[t[int(r.random() * M)] for t in us.values()] for _ in range(4000)]
    cost = {m: ratio(*zip(*[works(m * KT_PER_MGY * 1000, 0, *x) for x in draws])) for m in (50, 100, 150, 240, 400)}   # paper sizes, no site
    named = {z[0]: ratio(*zip(*[one_named(i, *x) for x in draws])) for i, z in enumerate(NAMED)}
    nt = {z[0]: statistics.fmean([one_named(i, *x)[1] for x in draws]) * z[2] for i, z in enumerate(NAMED)}
    return cost, named, nt

SRC = dict(lime_dry="reconcile_lime;carbide_sites", lime_wet="reconcile_lime", pool_dry="pools;carbide_sites", pool_wet="pools", yard="limeyards", eff20="effluent", eff100="effluent", eff200="effluent", eff_ros="effluent",
           leach="leachate", film="reconcile_lowest", inj1="ancillary", inj01="ancillary", inp1="ancillary", inp01="ancillary", slash="redteam", wood="biomass", char="biomass", iron="ocean",
           bio6="biogenic;epa_purefield;epa_cardinal;epa_frontrange;blueflint", biot="biogenic;rfa;ancillary")
LED = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
       "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]
def main():
    print("MODEL CHECKS (this script at the note's inputs, against the note's figure)")
    bad = 0
    for r in ROUTES_:
        for label, mine, note in r.checks():
            off = mine / note - 1; bad += abs(off) > .02; print(f"  {r.key:9s} {label:26s} {mine:8.2f} {note:8.2f} {off:+.1%}{'  <-- over 2%' if abs(off) > .02 else ''}")
    out = [analyse(r) for r in ROUTES_]
    rows, inp, spr, con, led = [], [], [], [], []
    for o in out:
        if o["r"].key in EFFKEYS: continue
        r = o["r"]; top = o["rho"][0]; num = next((z for z in o["rho"] if next(u for u in r.unknowns if u.name == z[1]).kind != "chance"), ("", ""))
        rows.append([r.key, r.name, r.klass, r.cls, r.deploy, r.documented, sig(o["net"] / 1e6), sig(o["exp"]), *(sig(x) for x in o["per"]), f"{o['none']:.0%}", *(f"{x:.1%}" for x in o["le"]), r.central, r.best,
                     f"{top[1]} ({top[0]:+.2f})", f"{num[1]} ({num[0]:+.2f})" if num[1] != "" else "", sig(o["cond"]), sig(o["mean_ratio"]), f"{o['se']:.2%}", str(r.design)])
        for u in r.unknowns: inp.append([r.key, u.name, "UNKNOWN", u.text(), u.tag, u.why])
        inp.append([r.key, "design chosen", "DECISION", str(r.design), "D", f"cheapest expected cost of {len(r.designs)} tried"])
        for nm, h, d in o["spread"]: spr.append([r.key, nm, sig(h), sig(o["exp"]), sig(d)])
        for nm, what, mine, p, e in o["tests"]: con.append([r.key, r.name, nm, what, f"{mine:.1%}", f"{p:.1%}", sig(o["exp"]), sig(e)])
        e, p10 = o["exp"], o["per"][0]
        paper = "" if r.documented.startswith(("yes", "wells", "works", "not app")) else GONE
        if e <= 5 or p10 <= 5: paper = "PAPER CASE: " + paper.replace("PAPER CASE: ", "")
        if o["exp"] == INF: e_txt = ""
        else: e_txt = sig(e)
        led.append(["expected/" + r.key, "expected (E20): " + r.name, "AI simulation on sibling notes' models", 2025, "", "", e_txt, "" if p10 == INF else sig(p10), r.cls, sig(max(0, o["net"]) / 1e6),
                    "all lines of the note's model; refusals (application money only); chance of no removal", paper + ("floor only: capture not included; " if r.klass.startswith("floor") else "") + "chances of consent, idle lime and real effect are judgments"
                    + ("; biogenic point source, not direct air capture: counts only if the owner accepts it; coarse cross-check, superseded for plant-level figures by ../biogenic_e20" if r.klass == POINT else "") + ("; average at or under $20 assumes the case as stated; site: " + r.documented if e <= 20 else "") + ("; assumes only the note's monitoring and registry cost per tonne: no capture, compression, storage or site is costed" if r.key.startswith("inp") else "") + ("; assumes one works discarding alkali worth about 200,000 t/y (none known) and a 15% chance of discharge consent" if r.key == "eff200" else ""), top[1], SRC[r.key], "D on N, A"])
    fr = field_rows(); b = fr["base"]; pc = lambda v: f"{float(v):.1%}"
    name = "Farm microbes (field data re-analysed: ../microbial/fieldcheck)"
    rows.insert(next(i for i, z in enumerate(rows) if z[0] == "film"), ["micro", name, "ambient air", "A", "200,000 ha of fields (paper case)", "no; company reports about 30,000 ha", b["supply_mt_y"], b["expected_usd_t"], b["p10"], b["median"], b["p90"], f'{float(b["share_no_removal"]):.0%}',
        pc(b["share_le20"]), pc(b["share_le50"]), pc(b["share_le100"]), "none (224 if 0.5 t is real)", "17", "whether the effect is real (prior; see fieldcheck)", "true yearly gain (prior; see fieldcheck)", "", "", "", "200,000 ha, sampling at protocol minimum"])
    inp.append(["micro", "all inputs", "UNKNOWN", "see ../microbial/fieldcheck/cost_inputs.csv and posterior.csv", "N", "60% prior on no effect, silicate origin 40%: judgment, barely moved by one field season"])
    spr.append(["micro", "prior on the effect: generous / planned / skeptical", fr["generous prior"]["expected_usd_t"], b["expected_usd_t"], fr["skeptical prior"]["expected_usd_t"]])
    led.append(["expected/micro", "expected (E20): " + name, "result taken from ../microbial/fieldcheck", 2025, "", "", b["expected_usd_t"], b["p10"], "unproven; A by argument only if silicate-sourced", b["supply_mt_y"], "as ../microbial/fieldcheck", GONE + "prior judgment dominates; no independent proof of effect", "true silicate-sourced gain per hectare", "microbial/fieldcheck", "N"])
    mg = fr["2 Mha, generous prior, silicate 0.7"]; mb = b
    ww = settled(); pc = lambda v: f"{float(v):.1%}"; more_r = []; more_l = []
    for w in ww:
        z, k = w["s"], w["key"]; e = z["expected_usd_per_net_t"]; t = sig(float(z["expected_net_t_per_yr"]) / 1e6)
        more_r.append([k, w["name"], "ambient air", "A", w["deploy"], w["documented"], t, e, z["p10"], z["median"], z["p90"], f'{float(z["share_no_removal"]):.0%}', pc(z["share_le_20"]), pc(z["share_le_50"]), pc(z["share_le_100"]),
                       w["central"], w["best"], "discharge consent (see ../effluent_sites)", "alkali load, site costs (see ../effluent_sites)", w["built"], "", "", "staged: titrate, ask, then apply"])
        inp.append([k, "all inputs", "UNKNOWN", "see ../effluent_sites: consent 3 % granted, 17 % costly conditions, 80 % refused; acid leakage 15 %", "N", "judgment in the site note"])
        spr.append([k, f'discharge consent: {w["halflabel"]} / settled 3/17 / {w["dbllabel"]}', w["half"], e, w["dbl"]])
        con.append([k, w["name"], "a regulator's answer", "consent, with or without conditions", sig(100 * w["chance"]) + "%", "", e, w["built"]])
        note = "" if k == "eff_ros" else GONE
        if float(e) <= 20: note += "average at or under $20 assumes a hypothetical works of this size; no site documented; "
        more_l.append(["expected/" + k, "expected (E20): " + w["name"], "result of ../effluent_sites model", 2025, "", "", e, "" if z["p10"] == "no removal" else z["p10"], "A", t,
                       "titration, application and studies (also when refused), method work, capital, monitoring, registry, acid leakage, carbonate share, CaCO3 loss",
                       note + "no titrated load; no measured uptake; no works found permitted to stop neutralizing; consent weights are judgment; acid saving not credited", "discharge consent", "effluent_sites", "D on N, A"])
    rows[:0] = more_r; led[:0] = more_l
    head = ["key", "route", "kind", "durability", "deployment", "documented_site", "expected_net_Mt_per_y", "expected_usd_per_net_t", "p10", "median", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100",
            "earlier_central", "earlier_best", "top_unknown_rank_corr", "top_number_rank_corr", "expected_if_built", "mean_of_ratios_where_removal", "monte_carlo_se", "design"]
    writecsv("results.csv", head, rows); writecsv("inputs.csv", ["key", "input", "kind", "value_or_distribution", "tag", "basis"], inp)
    writecsv("spread.csv", ["key", "unknown", "expected_spread_halved", "expected", "expected_spread_doubled"], spr)
    writecsv("conditional.csv", ["key", "route", "test", "favorable_result", "chance_in_this_model", "chance_in_tests_csv_or_judged", "expected_before", "expected_after"], con)
    pr = [[n, "none" if d is None else sig(d), sig(c), sig(b), cl, sig(b - 20) if b > 20 else "0", "cannot pass without a new design" if b > 20 else "simulated", sig(coarse(d, c, b)), src] for n, d, c, b, cl, src in PRUNE]
    writecsv("prune.csv", ["route", "documented", "central", "best", "durability", "gap_best_to_20", "verdict", "coarse_expected", "note"], pr)
    for n, d, c, b, cl, src in PRUNE:
        if n in ("Slag on a tidal shore", "Red mud farming"):
            led.append(["expected/coarse", "expected (E20), coarse three-case average: " + n, "AI three-case average", 2025, "", "", sig(coarse(d, c, b)), sig(b), cl, "0", "as the note", GONE + "weights 0.3 / 0.5 / 0.2 are judged", "best case is above $20", src, "A on N"])
    dbl = [[w["key"], "ambient air", w["documented"], w["s"]["expected_usd_per_net_t"], w["dbl"], w["certain"]] for w in ww] + doubled(out) + [["micro", "ambient air", "no; company reports about 30,000 ha", mb["expected_usd_t"], mg["expected_usd_t"], "not computed"]]
    writecsv("doubled.csv", ["key", "kind", "documented_site", "expected", "expected_with_judged_chances_doubled", "expected_with_every_judged_chance_certain"], dbl)
    wi = what_if(out) + [["micro", "microbes: generous prior on the effect (../microbial/fieldcheck)", fr["generous prior"]["expected_usd_t"], fr["generous prior"]["supply_mt_y"], "prior"], ["micro", "microbes: 2 Mha, generous prior, silicate chance 0.7", mg["expected_usd_t"], mg["supply_mt_y"], "prior"]]; writecsv("what_if.csv", ["key", "if", "expected_usd_per_net_t", "net_Mt_per_y", "judged_chance"], wi)
    for o in out:                                         # an average can never beat the note's best case
        lo = float(o["r"].best.split("-")[0].split(" ")[0]); assert o["exp"] >= lo, (o["r"].key, o["exp"], lo)
    cost, named, nt = supply_bio(); air = {t: 0. for t in (20, 50, 100)}; paper = dict(air); eff = dict(air)
    for o in out:
        if o["r"].klass != "ambient air" or o["r"].key in EFFKEYS: continue
        for t in air:
            if o["exp"] > t: continue
            (air if o["r"].documented.startswith("yes") else paper)[t] += o["net"] / 1e6
    for t in air:
        for w in ww:
            if float(w["s"]["expected_usd_per_net_t"]) > t: continue
            tonnes = float(w["s"]["expected_net_t_per_yr"]) / 1e6
            if w["documented"] == "no": eff[t] = max(eff[t], tonnes)      # alternative sizes of one paper works
            else: air[t] += tonnes
    s = [[t, sig(air[t]), sig(paper[t] + eff[t]), sig(sum(nt[n] for n in named if named[n] <= t) / 1e6)] for t in (20, 50, 100)]
    writecsv("supply.csv", ["expected_cost_at_or_below", "ambient_air_documented_site_Mt_y", "ambient_air_hypothetical_site_Mt_y", "biogenic_not_air_six_named_works_coarse_see_biogenic_e20_Mt_y"], s)
    writecsv("ethanol.csv", ["works_or_size", "design_t_per_y", "expected_usd_per_net_t", "label"], [[z[0], int(z[1]), sig(named[z[0]]), POINT + "; coarse, superseded by ../biogenic_e20"] for z in NAMED] + [[f"{m:g} million gal/y, storage on site", int(m * KT_PER_MGY * 1000), sig(cost[m]), POINT + "; PAPER CASE: size only, no site"] for m in cost])
    writecsv("ledger.csv", LED, led)
    for a in rows: print(" | ".join(str(a[i]) for i in (0, 6, 7, 8, 9, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 22)))
    for t in (con, spr, wi, s, dbl): print(); [print(" | ".join(map(str, a))) for a in t]
    print({n: sig(v) for n, v in named.items()}, "fleet Mt/y design", sum(m for _, m in FLEET) * KT_PER_MGY / 1000, len(FLEET), sum(m for _, m in FLEET), "checks over 2%:", bad)
if __name__ == "__main__": main()
