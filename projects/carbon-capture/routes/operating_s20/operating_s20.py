#!/usr/bin/env python3
"""Two operating alkalinity projects as established technologies (S20). AI desk model; 2025 USD per net tonne of air CO2.
Standard library only, deterministic. Reads calib_e20 and brucite_sea_s20 (sibling notes), changes neither."""
import csv, importlib.util, math, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.environ.get("ROUTES_DIR") or os.path.join(HERE, "..")
N, NS, SEED = 200000, 40000, 20261231
CRF = .1133                                   # 7.5 %, 15 years: small plant on a host that may close
RIVERC = 55442 / 5                            # net t a year promised by the river contract
PRICE_H, PRICE_R = 31.3e6 / 115211, 25.4e6 / 55442
def f3(x):
    if isinstance(x, str) or x is None: return "" if x is None else x
    if x == float("inf") or x != x: return "no net removal"
    return "%.3g" % x if abs(x) < 1000 else "%d" % int(float("%.3g" % x))
def w(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as h:
        c = csv.writer(h, lineterminator="\n"); c.writerow(head); c.writerows([[f3(x) for x in r] for r in rows])

# ------------------------------------------------ C0 for Nova Scotia: cold_wind_t3's Quebec plant with Nova Scotian power
def c0(power, carbon):                          # electricity line $9.8 at $47; net per t captured = 0.94 - 0.29 x t CO2 per MWh
    return (1010 - 9.8 + 9.8 * power / 47) * .911 / (.94 - .29 * carbon)

# ------------------------------------------------ Halifax: (b) value, low, mode, high, what, tag, basis
H = {
 "pick":  (15, 0, 15, 120, "$ per t of feed paid at the works", "A on S", "registry: waste, only a tipping fee (collection) paid, figure redacted; high end: the supplier asks a price once demand is steady"),
 "freight": (120, 70, 120, 190, "$ per t, works to outfall", "D on S, A", "carrier tariff Valencia-Halifax, January 2026: $1,750 a 20-ft box, $2,300 a 40-ft = $81-91 a tonne before surcharges; volume price 55 [A], surcharges and terminals 28, truck to port 18, bags 8, Halifax warehouse and truck 15, rounded down [A]"),
 "gross": (1.08, .85, 1.05, 1.15, "t CO2 taken up per t of feed, modeled", "S, A", "registry batches, by 24 September 2026: 1.08, 1.15, 1.05; low end: 15 % now modeled as particles that may sink"),
 "em":    (.13, .10, .13, .22, "t CO2e emitted per t of feed", "S, A", "0.14 in 2024 [S]; 17 % cut claimed in 2025 [S]; high: cooling pumps run for the project"),
 "hold":  (1., .80, .93, .98, "share credited", "A on S", "9,005 credits for 10,200 t dosed so far = 0.88 net per t (dates not matched)"),
 "wait":  (.8, .3, .8, 2., "mean wait for uptake, years, at 7.5 %", "D on S", "batch 1 near its ceiling after about two years"),
 "out":   (.95, .55, .82, .95, "share of planned feed dosed", "D on S, A", "467 operating days since October 2024 (57 % if counted to now); pauses for vanadium readings, holidays, staff; station pumps not needed by the station in September-October 2026"),
 "crew":  (6, 5, 6, 10, "people at 10,000 t of feed", "S, A", "five operators and a manager (calib_e20)"),
 "wage":  (80e3, 60e3, 80e3, 110e3, "$ per person-year, loaded", "A", ""),
 "cap":   (1.2e6, .8e6, 1.2e6, 3e6, "$ plant at 10,000 t", "A on S", "two containers, tanks, pumps; no price published (calib_e20)"),
 "site":  (.1e6, .05e6, .1e6, .4e6, "$ a year at 10,000 t: host fee, water, power, permits", "A", "payment to the host not published"),
 "mon":   (.55e6, .4e6, .55e6, 1.2e6, "$ a year at 10,000 t: boat, samples, sensors, modelers", "A on S", "calib_e20 rebuild; sediment transects added in December 2026 [S]"),
 "ovh":   (.30, .20, .30, .60, "overhead on crew and monitoring", "A", "head office and science staff; calib_e20 used 0.2 and left them out"),
 "study": (.15e6, .1e6, .15e6, .3e6, "$ a year: studies, permit renewals, community", "N", "calib_e20, $7 a tonne"),
}
HL = ["feed at the works", "freight", "crew", "overhead", "dosing plant with upkeep", "host and site", "monitoring", "registry and verifier", "studies and permits"]
ISO = [(5e3, 30.), (62.5e3, 8.), (1e5, 6.), (5e5, 3.)]
def iso(t):                                     # Isometric's fee with verifier, as calib_e20
    if t <= 5e3: return 30.
    for (a, x), (b, y) in zip(ISO, ISO[1:]):
        if t <= b: return x + (y - x) * math.log(t / a) / math.log(b / a)
    return 3.
def hal(F, v, kiln=0., close=1.):
    s = F / 1e4; t = F * v["out"]
    net = t * (v["gross"] * v["hold"] / 1.075 ** v["wait"] - v["em"] - kiln); phys = t * (v["gross"] - v["em"] - kiln)
    crew = v["crew"] * v["wage"] * s ** .65; mon = v["mon"] * s ** .26; cap = v["cap"] * s ** .6
    return [v["pick"] * t, v["freight"] * t, crew, v["ovh"] * (crew + mon), cap * (CRF * close + .04), v["site"] * s ** .6, mon, iso(max(net, 1)) * max(net, 0), v["study"]], net, phys

# ------------------------------------------------ rivers
COM = {
 "load":  (1500, 600, 1500, 3000, "t of stone per doser and year", "D on S, A", "Agder: 20,000 t by 31 plants = 645"),
 "doser": (300e3, 200e3, 300e3, 600e3, "$ per doser, installed", "D on S", "1998: CAD 160,000 and 100,000 for the site, in 2025 dollars (a page calib_e20 opened)"),
 "men":   (1., .5, 1., 2., "people per 5,000 t of stone", "A", ""),
 "mon":   (75e3, 50e3, 75e3, 200e3, "$ a year of sampling and modeling per river", "A on N", "about the sellers' median of $75 a tonne at 1,000 t"),
 "perriver": (5000, 2000, 5000, 9000, "t of stone per river and year", "A on S", "Kvina, a large river: 1,480 t extra in one season"),
 "ovh":   (.2, .1, .2, .35, "overhead on crew and monitoring", "N", ""),
 "hold":  (1., .80, .92, .98, "share credited", "A", "one standard deviation is deducted [S]"),
 "out":   (.95, .6, .85, .95, "share of planned stone dosed", "A", "freezing, floods, service"),
}
RV = {
 "NS": dict(name="Nova Scotia rivers", sit="quebec", place="Acid rivers, Nova Scotia", C0=1010., S=RIVERC / .13, wage=75e3, com={},
   stone=(57, 35, 57, 110, "$ per t ground and delivered", "N, A", "$57 in pruned_e20; farm lime at the works CAD 39 a ton in 2018 [S], about $36 now, before fine grinding and haulage"),
   y=(.13, .02, .12, .28, "net t CO2 per t of stone, before credit", "A", "no Nova Scotia yield is published; Kvina 0.052; a model of large rivers 0.27-0.35; chemistry 0.44")),
 "NO": dict(name="Norwegian rivers", sit="norway", place="Agder rivers with existing liming", C0=799., S=20000., wage=90e3, com={"load": (645, 400, 645, 1500, "t of stone per doser and year", "D on S", "Agder")},
   stone=(80, 45, 80, 130, "$ per t ground and delivered", "D on S", "2016 tender, four lots: NOK 690-980 a tonne if the stated value is one year's, half that if two years'; to 2025 prices x 1.35 [A], NOK 10.2"),
   y=(.084, .02, .052, .18, "net t CO2 per t of stone, before credit", "D on S, A", "most likely: 76.69 credits / 1,480 t extra stone, Kvina, 97 days of 2025 = 0.052; (b) takes 0.084, the mean of the spread that (c) averages (independent check)")),
}
RL = ["stone, ground and delivered", "dosers with upkeep", "crew", "overhead", "monitoring", "registry and verifier", "permits"]
def riv(p, v, existing=False):
    t = p["S"] * v["out"]; n = p["S"] / v["load"]; net = t * v["y"] * v["hold"]; crew = p["S"] / 5000 * v["men"] * p["wage"]; rv = p["S"] / v["perriver"]; mon = rv * v["mon"]
    plant = n * v["doser"] * (CRF + .05)
    if existing: plant, crew = .1 * plant, .1 * crew
    return [v["stone"] * t, plant, crew, v["ovh"] * (crew + mon), mon, iso(max(net, 1)) * max(net, 0), rv * 15e3], net, t * v["y"]

# ------------------------------------------------ engine
def mc(tab, f, n=N, on=None, fix=None, seed=SEED):
    r = random.Random(seed); tot = None; Q = P = 0.; per = []
    for _ in range(n):
        v = {}
        for k, d in tab.items():
            x = r.triangular(d[1], d[3], d[2]); v[k] = x if on is None or k in on else d[0]
        u = r.random(); cl = (1.6 if u < .3 else 1.) if on is None or "close" in on else 1.   # 30 % stop early [A]
        if fix: v.update(fix)
        L, q, ph = f(v, cl); tot = L[:] if tot is None else [a + b for a, b in zip(tot, L)]; Q += q; P += ph; per.append(sum(L) / q if q > 0 else float("inf"))
    per.sort(); return dict(c=sum(tot) / Q if Q > 0 else float("inf"), L=[x / Q if Q > 0 else float("inf") for x in tot], net=Q / n, phys=P / n, lo=per[n // 10], hi=per[9 * n // 10])
def point(tab, f, i=0, fix=None):
    v = {k: float(d[i]) for k, d in tab.items()}
    if fix: v.update(fix)
    L, q, ph = f(v, 1.); return (sum(L) / q if q > 0 else float("inf")), [x / q if q > 0 else float("inf") for x in L], q, ph
def bis(f, lo, hi):                             # largest x with f(x) <= 0, f rising
    if f(lo) > 0: return None
    for _ in range(36):
        m = (lo + hi) / 2
        if f(m) > 0: hi = m
        else: lo = m
    return lo
def best(tab, f, high): return point({k: (d[3] if k in high else d[1],) for k, d in tab.items()}, f)[0]
ALLOW = {("HFX", a): v for a, v in zip(HL + ["reserve"], (10, 100, 15, 15, 12, 8, 20, 10, 7, 5))}

def main():
    res, rat, led, bud, gap, chg, rec, chk, cases = [], [], [], [], [], [], [], [], []
    F = 26000.; hb = lambda size, kiln=0.: (lambda v, cl: hal(size, v, kiln, cl)); none = lambda z: "none" if z is None else z
    for nm, p, g in (("Quebec, as kept", 47, .10), ("Nova Scotia, contracted wind power, firmed ($75 [A])", 75, .10), ("Nova Scotia, grid power (0.5 t/MWh, $75 [A])", 75, .5)):
        chk += [["C0 " + nm, c0(p, g)], ["20 % of it", .2 * c0(p, g)]]
    def add(key, sit, place, C0, name, tab, f, lines, high, never, road, firstf, before, limit, missing):
        b, Lb, qb, pb = point(tab, f); e = mc(tab, f); fl = best(tab, f, high); T = .2 * C0
        d = e["c"] + road / (1 - never) * .0897 / e["net"] if e["net"] > 0 else float("inf"); first = mc(tab, firstf, NS)["c"] if firstf else None
        cases.append((b, Lb, e)); y = lambda x: "yes" if x <= T else "no"; q = lambda x: "%.3f" % (x / C0) if x < float("inf") else "no net removal"
        res.append([key, name, C0, T, fl, b, b / C0 * 100, e["c"], e["c"] / C0 * 100, e["lo"], e["hi"], d, d / C0 * 100, first, qb, e["net"], e["phys"]])
        rat.append([sit, place, "A (operates at small size)", C0, T, name, before, fl, b, e["c"], d, never, first, q(fl), q(b), q(e["c"]), q(d), y(e["c"]), y(d), max(e["phys"], 0.), limit])
        for var, c in (("current cost (T3)", C0), ("floor (T3)", fl), ("if it works (T3)", b), ("steady expected (S20)", e["c"]), ("expected (E20)", d)):
            cur = var.startswith("current")
            led.append(["operating (S20): " + name, var, "AI calculation on operating records", "2025", "", "", c, fl, "A", "" if cur else "%.3g" % (max(e["phys"], 0.) / 1e6), "machine in the same place, as designed" if cur else "; ".join(lines), "" if cur else missing, limit, "sources.csv", "N" if cur else "S,D,A,N"])
        for l, x, z in zip(lines, Lb, e["L"]): bud.append([key, l, ALLOW.get((key, l), ""), x, z])
        if key == "HFX": bud.append([key, "reserve", 5, 0., 0.])
        bud.append([key, "total", T, b, e["c"]]); return b, e
    good = ("gross", "hold", "out"); miss = "supplier's price, freight contract, host's terms; taxes; harm to sea life"; tc = "Tufts Cove, Halifax, Nova Scotia"
    bH, eH = add("HFX", "quebec", tc, 1010., "waste magnesia into power-station outfalls, contract size", H, hb(F), HL, good, .5, 5e6, hb(7500.), "about 5 sites with 5 years of record (1 operates)", "freight; waste status of the magnesia; operating permit", miss)
    add("HFX7", "quebec", tc, 1010., "waste magnesia into a power-station outfall, present size (7,500 t of feed a year)", H, hb(7500.), HL, good, .5, 5e6, None, "1 operates", "freight; fixed costs at small size", miss)
    add("HFXB", "quebec", tc, 1010., "magnesia bought as a product, its kiln's CO2 charged, contract size", {**H, "pick": (200, 150, 200, 320)}, hb(F, .91), HL, good, .5, 5e6, None, "none", "kiln CO2 cancels the uptake", miss)
    gr = ("load", "perriver", "hold", "out", "y")
    for k, p in RV.items():
        tab = {**COM, **p["com"], "stone": p["stone"], "y": p["y"]}; f = lambda v, cl, p=p: riv(p, v); g = lambda v, cl, p=p: riv(p, v, True); p1 = {**p, "S": 5000.}; T = .2 * p["C0"]
        b, e = add("RIV-" + k, p["sit"], p["place"], p["C0"], "ground limestone into acid rivers, " + p["name"], tab, f, RL, gr, .5, 5e6, lambda v, cl, p1=p1: riv(p1, v), "about 5 rivers with 5 years of record (1 credited)", "net CO2 per tonne of stone", "yield in Nova Scotia; stone quote; river biology")
        chk.append([p["name"] + ": all lines of (b), $ per t of stone dosed", b * point(tab, f)[2] / (p["S"] * .95)])
        for y in (.052, .084, .13, .30, .35, .44): chg.append(["RIV-" + k, "yield fixed at %g net t per t" % y, point(tab, f, fix={"y": y})[0], mc(tab, f, NS, fix={"y": y})["c"], T])
        for y in (.052, .30): chg.append(["RIV-" + k, "stone added to dosers that already run, yield %g" % y, point(tab, g, fix={"y": y})[0], mc(tab, g, NS, fix={"y": y})["c"], T])
        chg.append(["RIV-" + k, "free stone, yield as in the case", point(tab, f, fix={"stone": 0.})[0], mc(tab, f, NS, fix={"stone": 0.})["c"], T])
        chk.append([p["name"] + ": stone price at which (c) meets 20 % if the yield is 0.30", none(bis(lambda s: mc(tab, f, 10000, fix={"y": .30, "stone": s})["c"] - T, 0, 120))])
        z = bis(lambda m: point(tab, f, fix={"y": -m})[0] - PRICE_R, -.44, -.02); chk.append([p["name"] + ": yield at which (b) equals the contract price", "above 0.44" if z is None else -z])
    # Halifax: from (b) to (c)
    on = set(); prev = bH; gap.append(["(b)", bH, ""])
    for lab, ks in (("price asked for the waste", ("pick",)), ("freight spread", ("freight",)), ("uptake, wait and emissions", ("gross", "wait", "em")), ("credit withheld", ("hold",)), ("outages and dose cuts", ("out",)),
                    ("crew, overhead, monitoring, host, studies", ("crew", "wage", "ovh", "mon", "site", "study")), ("plant cost and early closure: (c)", ("cap", "close"))):
        on |= set(ks); x = mc(H, hb(F), N, on)["c"]; gap.append(["+ " + lab, x, x - prev]); prev = x
    for lab, fx in (("feed free at the works for ever", {"pick": 0.}), ("freight $30 (a source in the region)", {"freight": 30.}), ("feed free, freight $30", {"pick": 0., "freight": 30.}), ("feed free and delivered at no cost", {"pick": 0., "freight": 0.}),
                    ("everything credited, no outages", {"hold": 1., "out": .95}), ("free, freight $30, everything credited, no outages", {"pick": 0., "freight": 30., "hold": 1., "out": .95})):
        chg.append(["HFX", lab, point(H, hb(F), fix=fx)[0], mc(H, hb(F), NS, fix=fx)["c"], 202.])
    chg.append(["HFX", "100,000 t of feed a year (operator's figure for four outfalls; no such supply shown)", point(H, hb(1e5))[0], mc(H, hb(1e5), NS)["c"], 202.])
    chg.append(["HFX", "100,000 t a year, feed free, freight $30", point(H, hb(1e5), fix={"pick": 0., "freight": 30.})[0], mc(H, hb(1e5), NS, fix={"pick": 0., "freight": 30.})["c"], 202.])
    kind = {**H, "out": (.95, .75, .90, .95)}                  # independent check: a kinder reading of an established site
    cost = {k: float(H[k][0]) for k in ("crew", "wage", "cap", "site", "mon", "ovh", "study")}
    kf = {**cost, "hold": (.88 + .13) / 1.08}
    for lab, extra, early in (("check: kinder reading (cost lines as (b), outages 0.75/0.90/0.95, tonnes as record, no early closure)", {}, False),
                              ("check: kinder reading, feed free at the works", {"pick": 0.}, False),
                              ("check: kinder reading, feed free, freight $30", {"pick": 0., "freight": 30.}, False)):
        g = lambda v, cl, early=early: hal(F, v, 0., cl if early else 1.)
        chg.append(["HFX", lab, point(kind, g, fix=extra)[0], mc(kind, g, NS, fix={**kf, **extra})["c"], 202.])
    chg.append(["HFX", "check: feed at calib_e20's mean price, $190 at the works", point(H, hb(F), fix={"pick": 190.})[0], mc(H, hb(F), NS, fix={"pick": 190.})["c"], 202.])
    chg.append(["HFX", "check: 45,000 t of feed a year (middle of the supplier's stated 40-50 kt of by-product a year)", point(H, hb(45000.))[0], mc(H, hb(45000.), NS)["c"], 202.])
    rc = {"gross": 1.08, "em": .13, "hold": (.88 + .13) / 1.08}                # the record so far: 9,005 credits / 10,200 t dosed
    chg.append(["HFX", "net tonnes per tonne dosed as the record so far (0.88)", point(H, hb(F), fix=rc)[0], mc(H, hb(F), NS, fix=rc)["c"], 202.])
    dl = lambda s: {"pick": 0., "freight": s}
    o = mc(H, hb(F), NS); dosed = sum(H["out"][1:4]) / 3 * F; nm = o["net"] / dosed; nb0 = point(H, hb(F))[2] / (F * .95)
    chk += [["Halifax: delivered feed price at which (c) meets $202", none(bis(lambda s: mc(H, hb(F), 20000, fix=dl(s))["c"] - 202, 0, 300))], ["Halifax: delivered feed price at which (b) meets $202", none(bis(lambda s: point(H, hb(F), fix=dl(s))[0] - 202, 0, 300))],
            ["Halifax: delivered feed price at which (b) equals the contract price", none(bis(lambda s: point(H, hb(F), fix=dl(s))[0] - PRICE_H, 0, 300))], ["contract price, Halifax", PRICE_H], ["contract price, rivers", PRICE_R],
            ["project document's 40,000 t of feed (period not stated): net t at 0.95 dosed and 0.95 net per t", 40000 * .95 * .95], ["supplier's stated by-product, 45,000 t a year (40-50 kt), over contract-size feed", 45000 / F], ["feed the whole contract needs, t, at 0.95 net per t", 115211 / .95],
            ["dose at 24 kg a minute, 82 % running, t a year", 24 * 1.44 * 365 * .82], ["stone the river contract needs a year at a yield of 0.13", RIVERC / .13], ["same at Kvina's 0.052", RIVERC / .052], ["calib_e20's rebuilt total if its magnesia cost $15 at the works (its mean 190)", 484 - 1.13 * 175], ["credits so far per t dosed (dates not matched)", 9005.12 / 10200], ["CO2 from the stone per t of feed (514 kg hydroxide)", 514 / 17.007 / 2 * .04401]]
    # reconciliation by line against calib_e20 and brucite_sea_s20
    cal = {r["line"]: float(r["rebuilt_usd_per_net_t"]) for r in csv.DictReader(open(os.path.join(ROUTES, "calib_e20", "lines.csv"), encoding="utf-8")) if r["size"] == "contract size" and not r["line"].startswith(("check", "swing", "floor"))}
    bb = {r["line"]: (float(r["if_it_works"]), float(r["expected"])) for r in csv.DictReader(open(os.path.join(ROUTES, "brucite_sea_s20", "budget.csv"), encoding="utf-8")) if r["place"] == "NS"}
    Lb, Le = dict(zip(HL, cases[0][1])), dict(zip(HL, eH["L"]))
    for g, a, c, b in (("alkali, freight, grinding", ("feed at the works", "freight"), cal["alkali"], ("ore", "freight and handling", "grinding")), ("crew and overhead", ("crew", "overhead"), cal["crew"] + cal["overhead"], ("staff and overhead",)),
                       ("plant with upkeep (calib_e20: and site)", ("dosing plant with upkeep",), cal["capital"] + cal["upkeep, site"], ("dosing plant with upkeep",)),
                       ("monitoring, registry, host, permits, studies", ("host and site", "monitoring", "registry and verifier", "studies and permits"), cal["monitoring, registry, verifier"] + cal["studies and permits"], ("measuring, registry, host, permits",))):
        rec.append([g, sum(Lb[x] for x in a), sum(Le[x] for x in a), c, sum(bb[x][0] for x in b), sum(bb[x][1] for x in b)])
    rec.append(["total"] + [sum(r[i] for r in rec) for i in range(1, 6)])
    s = importlib.util.spec_from_file_location("bru", os.path.join(ROUTES, "brucite_sea_s20", "brucite_sea_s20.py")); B = importlib.util.module_from_spec(s); s.loader.exec_module(B)
    e = B.draws("NS"); nb = e["net"] / (300000 * (.70 + .88 + .97) / 3); Lx, qx, dx = B.run(B.PLACES["NS"], B.works(), 80, 65); nbb = qx / (300000 * .95)
    alk = (bb["ore"][1] + bb["freight and handling"][1] + bb["grinding"][1]) * nb; mine = (Le["feed at the works"] + Le["freight"]) * nm
    rec += [["net t (after wait) per t dosed", nb0, nm, 1 / 1.13, nbb, nb], ["cost, $ per t dosed", bH * nb0, eH["c"] * nm, cal["total"] / 1.13, sum(Lx) / qx * nbb, e["c"] * nb],
            ["step 1: brucite (c) if each tonne netted as much as waste magnesia", "", "", "", "", e["c"] * nb / nm], ["step 2: and if its alkali cost what the waste costs, delivered", "", "", "", "", (e["c"] * nb - alk + mine) / nm]]
    row = lambda d, k, v: [d, k, *map(str, v)]
    w("inputs.csv", ["design", "input", "if_works", "low", "mode", "high", "what", "tag", "basis"], [row("HFX", k, v) for k, v in H.items()] + [row("rivers", k, v) for k, v in COM.items()] + [row("RIV-" + a, k, p[k]) for a, p in RV.items() for k in ("stone", "y")] +
      [row("RIV-NO", "load", RV["NO"]["com"]["load"]), row("HFXB", "pick", (200, 150, 200, 320, "$ per t at the works", "N", "Spanish export values (calib_e20)")), row("HFXB", "kiln", (.91, .91, .91, .91, "t CO2 per t of feed", "D on S, A", "0.66 from the stone, 0.25 fuel [A]"))])
    w("results.csv", ["case", "design", "C0", "target", "floor_a", "works_b", "b_pct", "expected_c", "c_pct", "c_p10", "c_p90", "road_d", "d_pct", "first_site", "b_net_t_wait_charged", "c_net_t_credited_wait_charged", "c_net_t_physical"], res)
    w("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), rat)
    w("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    w("budget.csv", ["case", "line", "allowed", "if_it_works", "expected"], bud); w("gap.csv", ["Halifax, risk added in turn", "usd_per_net_t", "added"], gap)
    w("changes.csv", ["case", "single change", "b", "c", "target"], chg); w("reconcile.csv", ["line", "this note (b)", "this note (c)", "calib_e20 rebuilt", "brucite (b)", "brucite (c)"], rec); w("checks.csv", ["check", "value"], chk)
    for t in (res, bud, gap, chg, rec, chk):
        print()
        for r in t: print(*(f3(x) for x in r), sep=" | ")
if __name__ == "__main__": main()
