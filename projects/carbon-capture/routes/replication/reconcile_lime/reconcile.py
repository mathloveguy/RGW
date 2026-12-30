#!/usr/bin/env python3
"""Reconcile two AI desk models of thin-lift carbide lime in open air.
Stdlib only, no network. Reads ../../inplace/{arid,sensitivity,ledger}.csv and ../lime/{results,lines}.csv.
Writes bridge.csv and quote.csv here. Physics comparison is printed. Tags: S source, D derived, A assumed."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
def read(*p):
    with open(os.path.join(HERE, *p), newline="") as f: return list(csv.DictReader(f))
YR, C, D0, T = 3.156e7, 0.0172, 1.6e-5, 0.44          # s; mol/m3; m2/s; mol/m2 -> t CO2/ha

# ------------------------------------------------ study's physics and cost (from inplace.py lift())
class Mat:
    def __init__(s, x, sat):
        phi = .64; s.N = 800 * x; s.De = D0 * (phi * (1 - sat)) ** (10 / 3) / phi ** 2
        s.R = 1 / .005 + 1 / math.sqrt(s.De * 6.6)
    def up(s, h, frac, t):
        """mol/m2 taken up by a layer h with share frac of its reactive lime left, after t moist seconds"""
        N = s.N * frac
        if N <= 0: return 0.0
        a = N / C; b = s.R
        y = s.De * (-b + math.sqrt(b * b + 2 * t / (a * s.De)))
        return N * min(h, y)
MAT = {"central": Mat(.75 * 13.5 * .8, .40), "favorable": Mat(.80 * 13.5 * .9, .30)}
def study_uptake(case, h, n, eff, wet, form="sqrt", mult=1.0, years=1):
    """gross t/ha/y for one lift h laid a year with n exposures (laying is the first).
    form sqrt: only moist time drives the front. linear: always-moist uptake times the moist share."""
    m = MAT[case]; t = years * YR * mult ** 2 * (wet if form == "sqrt" else 1); left = tot = m.N * h; got = 0
    for i in range(n):
        und = m.up(h, 1, t * (i + 1) / n) - m.up(h, 1, t * i / n)
        u = min(left, und + eff * max(0.0, m.up(h, left / tot, t / n) - und)); got += u; left -= u
    return got * T * (1 if form == "sqrt" else wet), tot * T
def pile(case, wet, mult): return mult * MAT[case].up(10, 1, 100 * YR * wet) / (MAT[case].N * 10)
def wet_cake(h): return h * 800 * 10 / .65
ISO = [(5e3, 30), (1e4, 25), (1.5e4, 20), (2.5e4, 15), (5e4, 10), (7.5e4, 8), (1e5, 7), (1.5e5, 6), (2e5, 5), (2.5e5, 4),
       (3e5, 3.5), (3.5e5, 3.4), (4e5, 3.3), (4.5e5, 3.2), (5e5, 3.1), (9e99, 3.0)]
PURO = [(1e4, 7.75), (2e4, 7.5), (3e4, 7), (4e4, 6.66), (5e4, 6.33), (6e4, 6), (7e4, 5.5), (8e4, 5), (9e4, 4.5), (1e5, 4),
        (1.25e5, 3.5), (1.5e5, 3.25), (1.75e5, 3), (2e5, 2.75), (2.5e5, 2.5), (3e5, 2.25), (3.5e5, 2.2), (4e5, 2.1), (4.5e5, 2),
        (5e5, 1.75), (6e5, 1.5), (7e5, 1.35), (8e5, 1.2), (9e5, 1.05), (1e6, .9), (2e6, .75), (3e6, .7), (9e99, .66)]
def fee(kind, q):
    if kind == "iso": return next(p for l, p in ISO if q < l)
    return 1.13 * next(p for l, p in PURO if q <= l) + 104e3 / q
SK = {"central": dict(pas=93, eff=.5, fuel=.05, bm=3, place=621, wt=1.31, land=5000 * .075 + 100 + 50 + 200 * .075 + 50, staff=386e3, per_ha=25e3 / 250 + 120 * 120 / 250, ovh=.15, fee="iso"),
      "favorable": dict(pas=53.7, eff=1., fuel=.03, bm=1, place=107.4, wt=.22, land=50 * .075 + 10, staff=195e3, per_ha=15e3 / 250 + 120 * 60 / 250, ovh=.10, fee="puro")}
def study(case, A, wet, h, n):
    k = SK[case]; g, cap = study_uptake(case, h, n, k["eff"], wet); base = pile(case, wet, k["bm"]) * cap
    net = g - base - (n + 2) * k["fuel"] - .05
    if net <= 0: return None
    pl = max(k["place"], k["wt"] * wet_cake(h)); st = k["staff"] / A + k["per_ha"]
    sub = (n - 1) * k["pas"] + pl + k["land"] + st; f = fee(k["fee"], net * A)
    return dict(usd=sub * (1 + k["ovh"]) / net + f, net=net, gross=g, h=h, n=n, paid=n - 1, pas=k["pas"], place=pl, land=k["land"], staff=st, ovh=k["ovh"], fee=f)
HS, NS = (.03, .05, .1, .15, .2), (1, 2, 4, 6, 12, 26, 52)
def best(f): return min((r for h in HS for n in NS for r in [f(h, n)] if r), key=lambda r: r["usd"])
def best_rec(f):   # a lift may stay 1-4 years; the study replaces it every year, the replication works it until spent
    return min((r for h in HS for y in (1, 2, 3, 4) for n in NS for r in [f(h, n, y)] if r), key=lambda r: r["usd"])

# ------------------------------------------------ replication's uptake law (from replication.py uptake())
RU = {"central": dict(D=1.5e-6, N=650 * .90 / .074093 * .85, X=.85, field=.5, k=.006, humid=.60, arid=.30),
      "favorable": dict(D=3e-6, N=700 * .95 / .074093 * .92, X=.92, field=1., k=.010, humid=.80, arid=.50)}
def repl_uptake(case, N, wet, form="linear"):
    p = RU[case]; c = 420e-6 * 101325 / (8.314 * 288.15)
    bed = math.sqrt(2 * p["D"] * c * p["N"] * N * YR) * p["X"] / (2 * (1 - math.sqrt(1 - p["X"]))) * p["field"] * (wet if form == "linear" else math.sqrt(wet))
    return 1 / (1 / bed + 1 / (p["k"] * c * YR * wet)) * .44009
RES = {(r["climate"], int(r["area_ha"]), r["case"].replace("_stack", "")): r for r in read("..", "lime", "results.csv")}
LIN = {}
for r in read("..", "lime", "lines.csv"): LIN.setdefault((r["climate"], int(r["area_ha"]), r["case"].replace("_stack", "")), {})[r["line"]] = float(r["usd_per_net_t"])
def repl(clim, A, case):
    r, L = RES[clim, A, case], LIN[clim, A, case]; N = int(r["passes_per_yr"])
    g = repl_uptake(case, N, RU[case][clim]); assert abs(g - float(r["gross_t_co2_ha_yr"])) < .06, (g, r)
    net = float(r["net_t_ha_yr"]); usd = float(r["usd_per_net_t"]); f = L["registry_verification"]
    land = net * (L["land_rent"] + L["ground_prep"] + L["closure"]); st = net * (L["staff"] + L["monitoring"])
    pas, pl = net * L["working"] / N, net * L["load_haul_spread"]; sub = N * pas + pl + land + st
    return dict(usd=usd, net=net, gross=g, n=N, paid=N, pas=pas, place=pl, land=land, staff=st, ovh=(usd - f) * net / sub - 1, fee=f)

# ------------------------------------------------ bridge: swap one input group at a time
VERDICT = {
 "uptake law at equal exposures": ("study", "One undisturbed year: outdoor trays gave 5-10 t/ha in one week (Paulsen), lime paste and mortar fronts give 36-50 t/ha/y; the replication's central law gives 10 t/ha in a year"),
 "moisture form: root or proportional": ("study", "Front law run on moist time only (derivation in README)"),
 "moist share of the year": ("neither", "Both assumed; 0.12-0.35 for a Wuhai-type site"),
 "passes per year": ("study (few)", "Daily-tilled MgO bed gave 22-125 t/ha/y (Rausis); churned tailings kept about 0.3 of the ideal gain"),
 "deductions (pile baseline, fuel)": ("neither", "Both assumed; no pile has been cored"),
 "cost per pass": ("study (nearer)", "Surveyed farm disking is $38-66/ha; a pass over wet cake is unmeasured; study's $93 assumes twice the farm rate; $20 and $8 have no source"),
 "moving and spreading cake": ("replication", "Project must move cake across the site; both rates assumed; surveyed custom rate is $32.6/t"),
 "land, pad, closure, hazard": ("neither", "All assumed; replication's rent is nearer cropland, study alone prices dust"),
 "staff, sites, sampling": ("neither", "All assumed"),
 "overhead rate": ("neither", "Assumed, 15/10 % against 12/5 %"),
 "registry fee": ("study", "Replication's fees leave out the verifier (central) or have no method that fits (favorable)")}
ORDER = list(VERDICT)
def bridge(clim, A, case):
    wet = {"humid": {"central": .6, "favorable": .9}, "arid": {"central": .35, "favorable": .35}}[clim][case]
    s = best(lambda h, n: study(case, A, wet, h, n)); r = repl(clim, A, case); rw = RU[case][clim]
    def usd(on):
        o = lambda k: k in on
        n = r["n"] if o("passes per year") else s["n"]; w = rw if o("moist share of the year") else wet
        form = "linear" if o("moisture form: root or proportional") else "sqrt"
        g = repl_uptake(case, n, w, form) if o("uptake law at equal exposures") else study_uptake(case, s["h"], n, SK[case]["eff"], w, form)[0]
        q = r if o("deductions (pile baseline, fuel)") else s; net = g * q["net"] / q["gross"]
        pick = lambda key, name: (r if o(name) else s)[key]
        sub = pick("paid", "passes per year") * pick("pas", "cost per pass") + pick("place", "moving and spreading cake") + pick("land", "land, pad, closure, hazard") + pick("staff", "staff, sites, sampling")
        return sub * (1 + pick("ovh", "overhead rate")) / net + pick("fee", "registry fee")
    fwd, on = {}, set(); prev = usd(on); assert abs(prev - s["usd"]) < 1e-9
    for k in ORDER: on.add(k); x = usd(on); fwd[k] = x - prev; prev = x
    assert abs(prev - r["usd"]) < .02, (prev, r["usd"])
    rev, on = {}, set(); prev = usd(on)
    for k in reversed(ORDER): on.add(k); x = usd(on); rev[k] = x - prev; prev = x
    # order-free share (Shapley): average effect of each swap over every order; sums to the gap exactly
    m = len(ORDER); val = [usd({ORDER[i] for i in range(m) if b >> i & 1}) for b in range(1 << m)]; w = [math.factorial(j) * math.factorial(m - 1 - j) / math.factorial(m) for j in range(m)]
    shp = {k: sum(w[bin(b).count("1")] * (val[b | 1 << i] - val[b]) for b in range(1 << m) if not b >> i & 1) for i, k in enumerate(ORDER)}
    assert abs(sum(shp.values()) - (r["usd"] - s["usd"])) < .02
    return s, r, fwd, rev, shp

# ------------------------------------------------ reconciled model
def haul(A, load, spread, tkm): return load + spread + tkm * (1 + .7 * math.sqrt(A * 1e4 / math.pi) / 1000)
gm = lambda *x: math.exp(sum(map(math.log, x)) / len(x))
def rec(case, clim, A, **o):
    c = case == "central" or case == "documented"; mat = "central" if c else "favorable"; k = SK[mat]
    wet = {"humid": .6 if c else .8, "arid": gm(.12, .35) if c else .35}[clim]
    p = dict(u=1., eff=.3 if c else .6, wet=wet, pas={"documented": 66, "central": 93, "favorable": 38}[case],
             wt=32.6 if case == "documented" else haul(A, .5, .8, .25) if c else haul(A, .3, .4, .1),
             rent=(400 if clim == "humid" else 50) if c else 40, pad=5000 if c else 500, other=165 if c else 13.75,
             staff=gm(k["staff"] / A + k["per_ha"], (1.5e6 / A + 270) if c else (.65e6 / A + 90)))
    p.update(o)
    def f(h, n, y):    # n exposures over the y years the lift stays; everything below is per hectare and year
        g, cap = study_uptake(mat, h, n, p["eff"], p["wet"], mult=p["u"], years=y)
        g, cap = g / y, cap / y; net = g - pile(mat, p["wet"], k["bm"]) * cap - (n + 2) / y * k["fuel"] - .05
        if net <= 0: return None
        sub = (n - 1) / y * p["pas"] + p["wt"] * wet_cake(h) / y + p["rent"] + .075 * p["pad"] + p["other"] + p["staff"]
        return dict(usd=sub * (1 + k["ovh"]) / net + fee(k["fee"], net * A), net=net, gross=g, h=h, n=n, y=y, cake=wet_cake(h) / y / net)
    return best_rec(f)
SWINGS = {"uptake per fresh surface x0.5 / x2": (dict(u=.5), dict(u=2.)), "mixing gain kept 0.1 / 1.0": (dict(eff=.1), dict(eff=1.)),
          "moving cake x3 / ÷3": ("wt", 3), "cost per pass x2 / ÷2": ("pas", 2), "moist share": ("wet", None)}
def spread(case, clim, A):
    b = rec(case, clim, A)["usd"]; out = {}; dflt = haul(A, .5, .8, .25) if case == "central" else haul(A, .3, .4, .1); pas = 93 if case == "central" else 38
    for k, (a, c) in SWINGS.items():
        if a == "wt": hi, lo = dict(wt=dflt * c), dict(wt=dflt / c)
        elif a == "pas": hi, lo = dict(pas=pas * c), dict(pas=pas / c)
        elif a == "wet": hi, lo = (dict(wet=.35), dict(wet=.9)) if clim == "humid" else (dict(wet=.12), dict(wet=.35 if case == "central" else .5))
        else: hi, lo = a, c
        out[k] = (rec(case, clim, A, **hi)["usd"], rec(case, clim, A, **lo)["usd"])
    up = math.exp(math.sqrt(sum(math.log(max(1, h / b)) ** 2 for h, _ in out.values())))
    dn = math.exp(math.sqrt(sum(math.log(max(1, b / l)) ** 2 for _, l in out.values())))
    return b, out, up, dn

def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)

def physics():
    print("PHYSICS, t CO2/ha")
    def study1(case, d): return MAT[case].up(10, 1, d * 86400) * T
    def rep1(case, d): return math.sqrt(2 * RU[case]["D"] * .01776 * RU[case]["N"] * d * 86400) * .44009
    for d in (7, 24, 365): print(f"  undisturbed, always moist, {d} d: study {study1('central', d):.1f}/{study1('favorable', d):.1f}; replication before derating {rep1('central', d):.1f}/{rep1('favorable', d):.1f}")
    lo, hi = [g / 1000 / .032 * 10 for g in (67, 73)]
    print(f"  Dostie 24 d, 67-73 g on 320 cm2: {lo:.0f}-{hi:.0f}; root-of-time to a year {lo*math.sqrt(365/24):.0f}-{hi*math.sqrt(365/24):.0f}; law's flux at day 22: {hi/10/(2*22/365):.0f} kg/m2/y against 15-20 measured")
    for h, x in ((5, .62), (10, .30), (20, .13)): print(f"  Paulsen {h} mm, 7 d outdoors, {x:.0%} less 6% start, porosity 0.74 assumed: {(x-.06)*h/1000*.26*2210*44/74.1*10:.1f}")
    for a, b, nm in ((.66, .91, "lime paste"), (1.23, 1.23, "mean of 28 mortars")):
        Nm = MAT["central"].N if nm == "lime paste" else 200 / .0741       # mortar 200 kg lime/m3 assumed in the study
        sc = 1 if nm == "lime paste" else math.sqrt(MAT["central"].N / Nm)
        print(f"  {nm}, {a}-{b} mm/day^0.5 at cake capacity: {a*math.sqrt(365)/1000*Nm*sc*T:.0f}-{b*math.sqrt(365)/1000*Nm*sc*T:.0f} per year")
    print(f"  Baptiste cells: kept share = (5.8/2.5 - 1)/(sqrt(30) - 1) = {(5.8/2.5-1)/(math.sqrt(30)-1):.2f}")
    for c in ("central", "favorable"):
        print(f"  10 cm lift, humid, {c}: exposures", [(n, round(study_uptake(c, .1, n, SK[c]['eff'], .6 if c == 'central' else .9)[0]), round(repl_uptake(c, n, RU[c]['humid']))) for n in (1, 4, 12, 26, 52, 365)], "(study, replication)")
    print(f"  reconciled law, 10 cm, humid central: {[(n, round(study_uptake('central', .1, n, .3, .6)[0])) for n in (1, 4, 12, 52, 365)]}")
    f = .3; print(f"  moisture: 52 blind passes, one moist block: {f*math.sqrt(52):.2f}; {f*52:.1f} passes made only in it: {math.sqrt(f*f*52):.2f} (units of one always-moist undisturbed year)")

def ledger(q):
    """Rows for the study's merged ledger, taken from the quote table."""
    led = []
    for r in q:
        c, clim, A = r["case"], r["climate"], r["area_ha"]
        if c in ("documented", "central", "favorable"): name = c
        elif c.startswith("favorable, plant delivers to the field edge"): name = "favorable, plant drops the cake at the field edge (load and spread charged; sensitivity)"
        elif c == "central, lift at least 10 cm" and A == 5000: name = "central, lift worked no thinner than 10 cm (sensitivity)"
        else: continue
        missing = ["no site", "uptake per fresh surface unmeasured", "liner and runoff control not included",
                   "moist share unsupported (no site data for the humid value)" if clim == "humid" else "moist share from dry north China data or assumed",
                   "no rate for working wet cake; permitting; unused lime supply unverified"]
        if "field edge" in name: missing.insert(0, "no existing disposal trip ends spread over such a field, so free delivery is not established")
        usd = r["usd_per_net_t"]; nf = r["net_t_ha_y"] / r["gross_t_ha_y"]
        assert usd > 5
        led.append(dict(route="replication/reconcile_lime", variant=f"thin fresh lime, reconciled, {name}, {clim}, {A:,} ha",
            evidence_class="AI reconciliation of two AI desk estimates", basis_year="mixed", gross_cost_usd_per_t=round(usd * nf, 1), net_factor=round(nf, 2),
            net_cost_usd_per_net_t=usd, lowest_credible_usd_per_net_t=usd, durability_class="A", scale_mt_per_yr_at_that_cost=round(r["net_t_ha_y"] * A / 1e6, 3),
            items_included="cake moving and spreading; working passes; land rent; pad capital and closure where assumed; dust allowance; staff, sites, sampling; overhead; registry fee; fuel; pile baseline",
            items_missing="; ".join(missing),
            binding_constraint=("uptake per fresh surface and cake movement; " + ("lift floor of 10 cm" if "10 cm" in name else f"{r['lift_m'] * 100:.0f} cm working depth, not shown workable")),
            source_keys="criado2022;study;replication;carbide_sites", tag="D on A"))
    write("ledger.csv", led)

def main():
    physics(); rows = []
    csvs = {("humid", "favorable", 25000): float(read("..", "..", "inplace", "sensitivity.csv")[0]["usd_per_net_t_humid"])}
    for r in read("..", "..", "inplace", "arid.csv"):
        if r["route"] == "thin lifts" and "0.35" in r["treatment"]: csvs["arid", r["inputs"], int(r["area_ha"])] = float(r["usd_per_net_t"])
    for r in read("..", "..", "inplace", "ledger.csv"):
        if "thin lifts" in r["variant"]: csvs["humid", "central" if "central" in r["variant"] else "favorable", 5000] = float(r["net_cost_usd_per_net_t"])
    print("\nBRIDGE")
    for case in ("central", "favorable"):
        for clim in ("humid", "arid"):
            for A in (5000, 25000):
                s, r, fwd, rev, shp = bridge(clim, A, case)
                if (clim, case, A) in csvs: assert abs(round(s["usd"], 1) - csvs[clim, case, A]) < .051, (clim, case, A, s["usd"])
                key = dict(case=case, climate=clim, area_ha=A)
                rows.append({**key, "step": "study figure", "usd_change": "", "usd_change_in_listed_order": "", "usd_change_reverse_order": "", "running_usd": round(s["usd"], 2), "better_supported": "", "reason": f"{s['h']} m lift, {s['n']} exposures, gross {s['gross']:.0f} t/ha/y"})
                x = s["usd"]
                for k in ORDER:
                    x += shp[k]; rows.append({**key, "step": k, "usd_change": round(shp[k], 2), "usd_change_in_listed_order": round(fwd[k], 2), "usd_change_reverse_order": round(rev[k], 2), "running_usd": round(x, 2), "better_supported": VERDICT[k][0], "reason": VERDICT[k][1]})
                rows.append({**key, "step": "replication figure", "usd_change": round(r["usd"] - s["usd"], 2), "usd_change_in_listed_order": round(sum(fwd.values()), 2), "usd_change_reverse_order": round(sum(rev.values()), 2), "running_usd": r["usd"], "better_supported": "", "reason": f"{r['n']} passes, gross {r['gross']:.0f} t/ha/y"})
                grp = [("uptake law", [0]), ("moisture form", [1]), ("moist share", [2]), ("number of passes", [3]), ("price of a pass", [5]), ("cake", [6]), ("land, pad", [7]), ("staff, overhead, deductions", [4, 8, 9]), ("fee", [10])]
                print(f"  {case} {clim} {A}: {s['usd']:.1f} -> {r['usd']:.1f} | " + "; ".join(f"{g} {sum(shp[ORDER[i]] for i in ix):+.1f}" for g, ix in grp))
    write("bridge.csv", rows)
    print("\nRECONCILED"); q = []
    for case in ("documented", "central", "favorable"):
        for clim in ("humid", "arid"):
            for A in (5000, 25000):
                z = rec(case, clim, A); lo = hi = up = dn = ""; top = ""
                if case != "documented":
                    b, out, up, dn = spread(case, clim, A); lo, hi = round(b / dn, 1), round(b * up, 1)
                    top = "; ".join(f"{k}: {h:.1f} / {l:.1f}" for k, (h, l) in out.items())
                q.append(dict(case=case, climate=clim, area_ha=A, usd_per_net_t=round(z["usd"], 1), low=lo, high=hi, factor_up=up and round(up, 2), factor_down=dn and round(dn, 2),
                              gross_t_ha_y=round(z["gross"], 1), net_t_ha_y=round(z["net"], 1), lift_m=z["h"], years_per_lift=z["y"], exposures_per_lift=z["n"], wet_cake_t_per_net_t=round(z["cake"], 1), one_change_at_a_time_usd=top, tag="D on A"))
                print("  ", *list(q[-1].values())[:-1])
    for nm, case, o in (("favorable, plant delivers to the field edge (load and spread $0.70/t)", "favorable", dict(wt=.7)), ("favorable, no charge for moving cake", "favorable", dict(wt=0)),
                        ("favorable, mixing gain fully kept", "favorable", dict(eff=1.)), ("favorable, both: delivered and full mixing", "favorable", dict(wt=.7, eff=1.)),
                        ("favorable, all of: free moving, full mixing, uptake x2", "favorable", dict(wt=0, eff=1., u=2.)), ("favorable, no charge for moving cake and full mixing", "favorable", dict(wt=0, eff=1.)), ("favorable, uptake x2", "favorable", dict(u=2.)), ("favorable, central pad $5,000/ha", "favorable", dict(pad=5000)),
                        ("central, moist share at the ends", "central", None)):
        for clim in ("humid", "arid"):
            for A in (5000, 25000):
                if o is None:
                    if clim == "humid": continue
                    a, b = rec(case, clim, A, wet=.12), rec(case, clim, A, wet=.35); z = rec(case, clim, A); lo, hi = round(b["usd"], 1), round(a["usd"], 1)
                else: z = rec(case, clim, A, **o); lo = hi = ""
                q.append(dict(case=nm, climate=clim, area_ha=A, usd_per_net_t=round(z["usd"], 1), low=lo, high=hi, factor_up="", factor_down="", gross_t_ha_y=round(z["gross"], 1),
                              net_t_ha_y=round(z["net"], 1), lift_m=z["h"], years_per_lift=z["y"], exposures_per_lift=z["n"], wet_cake_t_per_net_t=round(z["cake"], 1), one_change_at_a_time_usd="", tag="D on A"))
                print("  ", *list(q[-1].values())[:-1])
    # second check: the model always picks the thinnest lift offered (3 cm), so repeat with higher floors
    global HS
    for floor in (.05, .1):
        old, HS = HS, tuple(h for h in HS if h >= floor)
        for case in ("central", "favorable"):
            for clim in ("humid", "arid"):
                for A in (5000, 25000):
                    z = rec(case, clim, A)
                    q.append(dict(case=f"{case}, lift at least {round(floor * 100)} cm", climate=clim, area_ha=A, usd_per_net_t=round(z["usd"], 1), low="", high="", factor_up="", factor_down="",
                                  gross_t_ha_y=round(z["gross"], 1), net_t_ha_y=round(z["net"], 1), lift_m=z["h"], years_per_lift=z["y"], exposures_per_lift=z["n"], wet_cake_t_per_net_t=round(z["cake"], 1), one_change_at_a_time_usd="", tag="D on A"))
                    print("  ", *list(q[-1].values())[:-1])
        HS = old
    write("quote.csv", q)
    ledger(q)
    print("\nUPTAKE NEEDED FOR $5, favorable stack, 25,000 ha")
    for clim in ("humid", "arid"):
        for nm, o in (("project moves cake", {}), ("plant delivers, load and spread", dict(wt=.7)), ("moving free", dict(wt=0))):
            if rec("favorable", clim, 25000, u=40., **o)["usd"] > 5: print(f"  {clim}, {nm}: not reached at 40 times the uptake"); continue
            a, b = .2, 40.
            for _ in range(40):
                c = math.sqrt(a * b)
                if rec("favorable", clim, 25000, u=c, **o)["usd"] > 5: a = c
                else: b = c
            z = rec("favorable", clim, 25000, u=b, **o); w = rec("favorable", clim, 25000, u=1, **o)
            print(f"  {clim}, {nm}: uptake x{b:.2f}, one undisturbed always-moist year {MAT['favorable'].up(10, 1, YR * b * b) * T:.0f} t/ha, net {z['net']:.0f} t/ha/y with {z['h']} m, {z['n']} exposures in {z['y']} y; at x1 ${w['usd']:.2f}")
main()
