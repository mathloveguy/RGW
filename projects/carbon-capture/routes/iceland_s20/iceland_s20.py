#!/usr/bin/env python3
"""Steady-state expected cost of air capture beside geothermal plants on basalt (Iceland; Kenyan Rift) against 20 % of today's cost.
AI desk model; nothing measured. Standard library, deterministic (seed 20261231). 2025 USD per net tonne, class A, 7.5 % a year.
Cost functions and the fallback design come from geo_basalt_t3, run with its file output sent to a temporary directory.
Tags: S source opened, U search summary, N sibling note, D derived, A judged."""
import csv, math, os, random, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES", os.path.join(HERE, ".."))
SEED, N = 20261231, 200_000
TMP = tempfile.mkdtemp()
def load(note, stop):
    src = open(os.path.join(ROUTES, note, note + ".py"), encoding="utf-8").read(); src = src[:src.index(stop)]
    ns = {"__name__": "sibling", "__file__": os.path.join(TMP, note + ".py")}; exec(compile(src, note, "exec"), ns); return ns
geo = load("geo_basalt_t3", "\nR = {}\n"); shutil.rmtree(TMP)
ANN, sig = geo["ANN"], geo["sig"]
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
with open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline="") as f: C = {r["situation"]: r for r in csv.DictReader(f)}
C0 = {"Iceland": float(C["iceland"]["C0_middle"]), "Kenya": float(C["kenya"]["C0_middle"])}
PLACE = {"Iceland": "Hellisheidi and similar fields, Iceland", "Kenya": "Olkaria and similar fields, Kenyan Rift"}

# ------------------------------------------------ 1. physical sizing
YR = 3.156e7
flux = lambda T: 1.3e-5 * (8 / 1.3) ** ((T + 5) / 50)                    # mol/m2/s, 1 M potassium sarcosinate [S abstract; N]
DERATE = .7 * .6 * .9                                                    # wetting, loading, hours: spec_t3's factors [N]
area = lambda T, p=1.0: 1000 / (flux(T) * p * .044 * YR * DERATE)        # m2 of wet surface per t/y
A_cold, A_ice, A_ken = area(5), area(25), area(30, .80)
TAKE = .45                                                               # share of CO2 taken from the air [A]
CO2_KG = 420e-6 * 44.01 / 28.97                                          # kg CO2 per kg air
def plume(heat_mw, dh): return heat_mw / dh * 1000 * CO2_KG * YR / 1e6    # kt CO2 a year in the plume
ol2_heat = 2206 * 4.186 * 16 / 1000                                       # MW per 35 MWe unit, Olkaria II design [S]
per_mwe = ol2_heat / 35
host = {"Iceland": 303, "Kenya": 35 * 3 + 280}                           # MWe cooled by wet towers: Hellisheidi; Olkaria II, I units 4-5 and IV
air_kt = {"Iceland": plume(303 * per_mwe, 57), "Kenya": plume(host["Kenya"] * per_mwe, 52)}     # enthalpy rise kJ/kg [A]
pdrop = 100; fan = 1000 / (CO2_KG * TAKE) / 1.18 * pdrop / .65 / 3.6e6
def storage_cost(P, kw_price, well=2.5e6, kg_s=46., T_H=1.9):
    """One 0.1 Mt plant; surface dissolving at P bar. Water from the permit: 61 t/t at 21 bar, inverse in pressure [D on S]."""
    water = 61 * 21 / P; comp = 8.314 * 300 * math.log(P) / .044 / 3600 / .72 if P > 1 else 0
    pump = water * P * 1e5 / 1000 / .75 / 3.6e6 * 1000
    wells = water * 1e5 * 1000 / YR / kg_s
    cc = 45 * (comp / 66.) ** .65 if comp > 0 else 0
    return water, wells, comp, pump, (wells * well / 1e5 + cc) * (ANN + .03) + (comp + pump) / 1000 * kw_price
sto = [[P] + [sig(x) for x in storage_cost(P, 40)] for P in (1, 2, 6, 14, 21, 40)]
write("storage_pressure.csv", ["dissolving_pressure_bar", "water_t_per_t", "injection_wells_for_0.1Mt", "compression_kWh_per_t", "water_pumping_kWh_per_t", "storage_usd_per_t_stored"], sto)
KWH = dict(fans=fan, compression=storage_cost(21, 40)[2], injection_water=storage_cost(21, 40)[3], solvent_circulation=31, controls_and_rest=20)
el_mid = round(sum(KWH.values()), -1)

# ------------------------------------------------ 2. equipment at today's prices, $ per t/y nameplate
INFL = 1.19                                                              # 2021 to 2025 dollars [N]
unit = 110.1e6 * .1 ** .65 / 1e5                                         # amine capture unit at 0.1 Mt/y [S IEAGHG 2024-03 table 5]
comp = 15.7e6 * .1 ** .65 / 1e5                                          # compressor and condenser [S]
OWN = 1.3 * 1.1                                                          # engineering, contingency, owner [S table 6]
duty = (2.8 * 3.6 / 3.7) ** .65                                          # heat duty 10.1 against about 3.7 GJ/t [D on A]
RELEASE = unit * OWN * INFL * .5 * duty                                  # half the unit is release plant [A]
COMP = comp * OWN * INFL * .75                                           # 21 bar instead of about 110 [A]
fill = max(A_ice, A_ken) * 1.0                                           # installed $1/m2, twice the asking price [A on U]
TODAY = {"release": RELEASE, "compressor": COMP, "heat link": 50., "packed cells": 192 * .5 / TAKE + fill, "sorbent fill": 80.,
         "air duct": 50.}   # checker: tower exhaust to the cells, about 10,000 m3/s per plant; was not priced [A]; does not learn
LEARN = ("release", "compressor", "heat link", "packed cells")
STABLE = 100

# ------------------------------------------------ 3. inputs (low, mode, high)
IN = dict(price=(.75, 1., 1.6), lr=(.02, .08, .15), u=(.55, .85, .94), om=(.02, .03, .045), kg=(1, 4, 20), usdkg=(2.5, 4, 6), life=(6, 12, 20),
          el=(.8 * el_mid, el_mid, 1.6 * el_mid), heat=(2., 2.8, 6.), mrv=(1.9, 2.7, 8.), credit=(0., .03, .15), site=(.9, 1., 1.5), hostfee=(0., 4., 15.), clog=(3., 8., 20.))
S = {"Iceland": dict(pel=(25, 40, 65), pheat=(2, 6, 16), sto=(10, 18, 40), carbon=(.01, .02, .04), staff=(6 * 1.4375, 10 * 1.4375, 20 * 1.4375), loc=1.0),
     "Kenya": dict(pel=(78, 114, 205), pheat=(3, 8, 20), sto=(12, 24, 60), carbon=(.03, .08, .15), staff=(12 * .3125, 20 * .3125, 40 * .3125), loc=1.1)}
P_CLOSE, P_CLOG = .08, .30
SRC = dict(price="A: skew of T3 notes", lr="N buydown_e20", u="A on N: Petra Nova 0.69, Boundary Dam 0.85, gas and liquid plants 0.84", om="N", kg="N spec_t3", usdkg="N, A", life="A on U: fill 15-25 years in clean water",
           el="D on A, S", heat="N; high end S/U: 21 GJ/t in one abstract", mrv="N", credit="A; Orca's audited net share was 0.66", site="A: average against best field", hostfee="A, airstream_t3 0-30", clog="A",
           pel="U, N; Kenya: KSh 10 zone rate, 14.7 with a reported pass-through, 205 $/MWh industry average", pheat="N; cross-check: power lost by taking 2-bar steam", sto="N, A; EUR 20 chain cost U", carbon="N", staff="A")
NL = ("equipment capital", "upkeep", "staff", "sorbent and packing", "electricity", "heat", "storage and wells", "monitoring and host fee")
def capital(site, n, lr, price=1., spread=1., today=TODAY, over=1.):
    f = (1 - lr) ** math.log2(max(n, 1)) * over
    return sum(v * (f * price if k in LEARN else 1) * (spread if k in ("heat link", "packed cells") else 1) for k, v in today.items()) * S[site]["loc"]
def plant(site, d, n=STABLE, today=TODAY, closed=False, clog=False, over=1.):
    K = capital(site, n, d["lr"], d["price"], d["site"], today, over); u = d["u"] * (.95 if clog else 1) * (.5 if closed else 1)
    L = [K * ANN, d["om"] * K * (.5 if closed else 1), d["staff"] * (.5 if closed else 1), u * d["kg"] * d["usdkg"] + fill / d["life"] * (.5 if closed else 1), u * d["el"] / 1000 * d["pel"], u * d["heat"] * d["pheat"],
         u * (d["sto"] * d["site"] + (d["clog"] if clog else 0)), u * (d["mrv"] + d["hostfee"])]
    return L, u * (1 - .05 - d["el"] / 1000 * d["carbon"] - d["heat"] * .005) * (1 - d["credit"])
def spec(site, /, **over): r = dict(IN); r.update({k: v for k, v in S[site].items() if k != "loc"}); r.update(over); return r
def works(site, /, n=STABLE, today=TODAY, **o):
    d = {k: v[1] for k, v in spec(site).items()}; d.update(u=.90, credit=0., hostfee=4.); d.update(o)
    L, net = plant(site, d, n, today); return [x / net for x in L]
tri, phi = geo["tri"], geo["phi"]
KEYS = sorted(set(IN) | {"pel", "pheat", "sto", "carbon", "staff"})
rng = random.Random(SEED); Q = []; a2 = math.sqrt(.5)
for _ in range(N):
    z = rng.gauss(0, 1); q = [rng.random() for _ in KEYS]
    for k, s in (("price", 1), ("u", -1), ("kg", 1)): q[KEYS.index(k)] = phi(a2 * s * z + a2 * rng.gauss(0, 1))      # poor plants are poor together
    q += [rng.random(), rng.random(), rng.random()]; Q.append(q)
def tri_arr(v):                                                          # inverse, precomputed constants
    lo, m, hi = v; w = hi - lo
    if w <= 0: return lambda p: lo
    f, a, b = (m - lo) / w, w * (m - lo), w * (hi - m); s = math.sqrt
    return lambda p: lo + s(p * a) if p < f else hi - s((1 - p) * b)
def sim(site, /, n=STABLE, draws=N, today=TODAY, pclose=P_CLOSE, pclog=P_CLOG, over=None, dead=0., **o):
    fs = [(k, tri_arr(spec(site, **o)[k])) for k in KEYS]; ov = tri_arr(over) if over else None
    tot = [0.] * 8; nets = 0.; cs = []
    for q in Q[:draws]:
        d = {k: f(q[i]) for i, (k, f) in enumerate(fs)}
        if over: d["lr"] = 0.
        L, net = plant(site, d, n, today, q[-1] < pclose, q[-2] < pclog, ov(q[KEYS.index("price")]) if over else 1.)
        if q[-3] < dead: L = [L[0]] + [0.] * 7; net = 0.
        for j in range(8): tot[j] += L[j]
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
    cs.sort(); m = len(cs)
    return dict(net=nets / m, e=sum(tot) / nets, lines=[t / nets for t in tot], p10=cs[m // 10], p50=cs[m // 2], p90=cs[9 * m // 10], share=sum(c <= .2 * C0[site] for c in cs) / m)

# ------------------------------------------------ 4. chance that the stable state is never reached, and the fallback
FAIL = {"warm-plume amino-acid cells": .40, "brine-heated release without scaling": .40, "host and its clean plume": .30}    # N, N, N combo_t3
def never(rho=.5):
    r = random.Random(SEED + 7); a, b = math.sqrt(rho), math.sqrt(1 - rho); c = 0
    def inv(p):
        lo, hi = -8., 8.
        for _ in range(60):
            m = (lo + hi) / 2
            if phi(m) < p: lo = m
            else: hi = m
        return lo
    t = [inv(p) for p in FAIL.values()]
    for _ in range(N):
        z = r.gauss(0, 1); c += any([a * z + b * r.gauss(0, 1) < x for x in t])
    return c / N
PN = never()
geo["SITE"]["Kenya"]["pel"] = S["Kenya"]["pel"]                          # in memory only
FALL = {s: geo["sim"]("G", s, geo["MAT"], .02)["e"] if not geo.__setitem__("C0", {s: (1, 1, 1)}) else 0 for s in S}     # dry amine racks on brine, mature

R = {}
for s in S:
    w, c = works(s), sim(s); f = sum(geo["commodity_floor"](s))
    first = sim(s, 1, over=(1., 1.4, 2.5), dead=1 - (1 - .40) * (1 - .15), u=(.2, .5, .85), price=(1, 1, 1))
    R[s] = dict(floor=f, w=w, b=sum(w), c=c, d=(1 - PN) * c["e"] + PN * FALL[s], first=first, w1=sum(works(s, 1, price=1.4)))

GATE = dict(price=(.9, 1., 1.15), u=(.75, .87, .93), kg=(1, 4, 7), heat=(2., 2.8, 3.5), credit=(0., .03, .07), site=(.9, 1., 1.2), lr=(.079, .08, .081))
if __name__ == "__main__":
    tg = {s: .2 * C0[s] for s in S}
    # supply
    heat_kt = {"Iceland": 380 * 4.2 * 35 / 1000 * 8766 / 2.8 / 1000, "Kenya": 385 * 1.0 * 4.3 * 65 / 1000 * 8766 / 2.8 / 1000}      # MWth from brine cooled 35 / 65 C; 380 kg/s [U], 1 kg/s per MWe [A]
    store_kt = {"Iceland": 59, "Kenya": None}
    # checker: a stripper near 110 C can use brine only down to about 115 C (Iceland 120 C source, Kenya 150 C)
    brine_kt = {"Iceland": heat_kt["Iceland"] * (120 - 115) / 35, "Kenya": heat_kt["Kenya"] * (150 - 115) / 65}
    sup = []
    for s in S:
        a = air_kt[s] * TAKE; netshare = R[s]["c"]["net"]; R[s]["t"] = a * 1000 * netshare
        sup.append([s, sig(air_kt[s]), sig(a), sig(brine_kt[s]), sig(min(a, brine_kt[s]) * netshare), store_kt[s] or "no permit read", sig(a * netshare), sig(store_kt[s] * netshare) if store_kt[s] else "no permit read"])
    write("supply.csv", ["place", "co2_in_warm_tower_air_kt_y", "capturable_kt_y", "brine_above_115C_allows_kt_y", "net_kt_y_on_brine_alone", "injection_permitted_today_for_air_capture_kt_y", "net_kt_y_tower_air_limit_with_turbine_steam", "net_kt_y_within_todays_permit"], sup)
    write("sizing.csv", ["quantity", "value", "tag"], [["wet surface at 5 C, m2 per t/y", sig(A_cold), "D on S"], ["wet surface in 25 C plume, Iceland", sig(A_ice), "D on S"], ["wet surface in 30 C plume, 0.80 atm, Kenya", sig(A_ken), "D on S, A"],
        ["condenser heat per MWe, Olkaria II design, MW", sig(per_mwe), "D on S"]] + [["kWh per t: " + k, sig(v), "D"] for k, v in KWH.items()] + [["kWh per t, total used", sig(el_mid), "D"], ["capture unit at 0.1 Mt/y before owner costs, $ per t/y", sig(unit), "D on S"]] +
        [["today's price, $ per t/y: " + k, sig(v), "D on S, A" if k in ("release", "compressor") else "A, U, N"] for k, v in TODAY.items()] + [["sum today", sig(sum(TODAY.values())), "D"], ["sum after 100 plants, central", sig(capital("Iceland", 100, .08)), "D on N"],
        ["heat at 120 C valued at power lost (13 %), $/MWh: Iceland / Kenya", sig(.13 * 40) + " / " + sig(.13 * 114), "D on A"]])
    write("inputs.csv", ["input", "place", "low", "mode", "high", "source_or_tag"], [[k, "both"] + [sig(x) for x in v] + [SRC[k]] for k, v in IN.items()] + [[k, s] + [sig(x) for x in S[s][k]] + [SRC[k]] for s in S for k in ("pel", "pheat", "sto", "carbon", "staff")] +
          [["chance of early closure at half life", "both", "", P_CLOSE, "", "A"], ["chance of clogging and re-drilling", "both", "", P_CLOG, "", "A"]] + [["chance never: " + k, "both", "", v, "", "N"] for k, v in FAIL.items()])
    # budget
    today_tree = [414, 198, 0, 223, 34.5, 30, 13.3, 6.]; combo = [73, 50.1 - 20 * .9 / .8, 20 * .9 / .8, 42.7 + 1.6, 10.7, 18, 16.1, 2.7]
    share = [.30, .10, .09, .14, .08, .12, .13, .04]
    write("budget.csv", ["line", "today_Iceland", "allowed_at_20pct", "combo_t3_nets_mature_works", "P_works_Iceland", "P_steady_expected_Iceland", "gap_to_allowed", "P_works_Kenya", "P_steady_expected_Kenya"],
          [[NL[j], today_tree[j], sig(share[j] * tg["Iceland"]), sig(combo[j]), sig(R["Iceland"]["w"][j]), sig(R["Iceland"]["c"]["lines"][j]), sig(R["Iceland"]["c"]["lines"][j] - share[j] * tg["Iceland"]), sig(R["Kenya"]["w"][j]), sig(R["Kenya"]["c"]["lines"][j])] for j in range(8)] +
          [["TOTAL", 919, sig(tg["Iceland"]), sig(sum(combo)), sig(R["Iceland"]["b"]), sig(R["Iceland"]["c"]["e"]), sig(R["Iceland"]["c"]["e"] - tg["Iceland"]), sig(R["Kenya"]["b"]), sig(R["Kenya"]["c"]["e"])]])
    M = 50_000
    curve = [[s, n, sig(capital(s, n, .08)), sig(sum(works(s, n))), sig(sum(works(s, n)) / C0[s], 2), sig(sim(s, n, M)["e"]), sig(sim(s, n, M)["e"] / C0[s], 2)] for s in S for n in (1, 10, 30, 100, 300, 1000, 3000, 10000)]
    write("plants_curve.csv", ["place", "plants_built", "installed_usd_per_t_y", "steady_works", "ratio", "steady_expected", "ratio_expected"], curve)
    # tests: each risk set to its central value alone; single-number solves
    tests = []
    cold = dict(TODAY); cold["air duct"] = 0.; cold["packed cells"] = 192 * .5 / TAKE + A_cold
    for s in S:
        base = sim(s, draws=M)["e"]; tests.append([s, "base (first 50,000 draws)", sig(base), sig(base / C0[s], 3)])
        def t(lab, e): tests.append([s, lab, sig(e), sig(e / C0[s], 3)])
        t("all demonstration gates met (not the headline)", sim(s, draws=M, pclose=.03, pclog=.15, **GATE)["e"])
        for lab, o in (("equipment price at its mode", dict(price=(1, 1, 1))), ("output 0.90 every year", dict(u=(.9, .9, .9))), ("sorbent loss 4 kg, never more", dict(kg=(4, 4, 4))), ("sorbent loss 1 kg", dict(kg=(1, 1, 1))), ("heat 2.8 MWh, never more", dict(heat=(2.8, 2.8, 2.8))),
                       ("heat 1.5 MWh", dict(heat=(1.5, 1.5, 1.5))), ("heat free", dict(pheat=(0, 0, 0))), ("no credit shortfall", dict(credit=(0, 0, 0))), ("best site", dict(site=(.9, .9, .9))), ("power at $78 (Kenya zone rate without pass-through)", dict(pel=(78, 78, 78))), ("power at $205 (Kenya industry average)", dict(pel=(205, 205, 205)))):
            if "Kenya" in lab and s == "Iceland": continue
            t(lab, sim(s, draws=M, **o)["e"])
        t("no closures, no clogging", sim(s, draws=M, pclose=0, pclog=0)["e"])
        t("cold outdoor air instead of the plume: surface only", sim(s, draws=M, today=cold)["e"] if s == "Iceland" else base)
        t("no duct (as first written)", sim(s, draws=M, today=dict(TODAY, **{"air duct": 0.}))["e"])
        t("duct at $175 per t/y (ten ducts 11 m across, 100 m long)", sim(s, draws=M, today=dict(TODAY, **{"air duct": 175.}))["e"])
        t("release part is 70 % of the amine unit, not 50 %", sim(s, draws=M, today=dict(TODAY, release=RELEASE * 1.4))["e"])
        t("capital falls 5 % a doubling, not 8 %", sim(s, draws=M, lr=(.02, .05, .08))["e"])
        big = {"Iceland": .17, "Kenya": .28}[s]
        def sized(x): return dict(today={k: v * (x / .1) ** (-.35 if k in ("release", "compressor", "heat link") else 0) for k, v in TODAY.items()}, staff=tuple(v * (x / .1) ** -.7 for v in S[s]["staff"]))
        t("unit of 0.05 Mt (a 90-150 MWe station)", sim(s, draws=M, **sized(.05))["e"])
        t("one unit for the whole field, %.2f Mt" % big, sim(s, draws=M, **sized(big))["e"])
        st = dict(pclose=.03, pclog=.15, **GATE); t("stack 1: gates met + whole-field unit", sim(s, draws=M, **st, **sized(big))["e"])
        st["heat"] = (1.5, 1.5, 1.5); t("stack 2: + heat 1.5 MWh", sim(s, draws=M, **st, **sized(big))["e"])
        st["kg"] = (1, 1, 1); t("stack 3: + sorbent loss 1 kg", sim(s, draws=M, **st, **sized(big))["e"])
        t("stacks 2 and 3 on the 0.1 Mt unit", sim(s, draws=M, **st)["e"])
        def need(fn, lo, hi):
            if fn(hi) > tg[s] and fn(lo) > tg[s]: return None
            for _ in range(22):
                m = (lo + hi) / 2
                if fn(m) > tg[s]: lo = m
                else: hi = m
            return hi
        g = need(lambda x: sim(s, draws=8000, today={k: v * (1 - x) for k, v in TODAY.items()})["e"], 0., 1.)
        tests.append([s, "whole plant must be cheaper by this share for (c) = 20 %", sig(g) if g else "not enough even free", sig(capital(s, 100, .08) * (1 - g)) + " $ per t/y" if g else ""])
    write("tests.csv", ["place", "case", "steady_expected_or_value", "ratio"], tests)
    hdr = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
    rat = []; led = []
    for s in S:
        r = R[s]; c0 = C0[s]; yn = lambda x: "yes" if x <= .2 * c0 else "no"
        rat.append([s + ": geothermal heat beside basalt", PLACE[s], "A", sig(c0), sig(.2 * c0), "P plume-fed amino-acid tower on brine, 0.1 Mt/y", STABLE, sig(r["floor"]), sig(r["b"]), sig(r["c"]["e"]), sig(r["d"]), sig(PN, 2), sig(r["first"]["e"]),
                    sig(r["floor"] / c0, 2), sig(r["b"] / c0, 3), sig(r["c"]["e"] / c0, 3), sig(r["d"] / c0, 3), yn(r["c"]["e"]), yn(r["d"]), sig(r["t"], 2), "equipment capital with upkeep; then sorbent loss (tonnes: tower air; needs turbine steam and new permits)"])
        for v, x, lo in (("current cost (T3)", c0, float(C[s.lower()]["C0_low"])), ("floor (T3)", r["floor"], r["floor"]), ("if it works (T3): after 100 plants", r["b"], r["floor"]), ("steady expected (S20)", r["c"]["e"], r["c"]["p10"]), ("expected (E20)", r["d"], r["c"]["p10"]), ("expected (E20): first plant", r["first"]["e"], r["first"]["p10"])):
            led.append(["iceland_s20 " + s, v, "sibling baseline (routes/baseline_t3)" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(x), sig(lo), "A", sig(r["t"] / 1e6, 2), "capital, upkeep, staff, sorbent, packing, power, heat, storage, wells, monitoring, host fee, net factor", ("PAPER CASE: " if x <= 100 else "") + ("audited cost" if v[:3] == "cur" else "no such plant; permits, land, grid link"), "equipment capital; sorbent loss", "ieaghg;permit;ksar_flux;geo_basalt_t3", "D"])
    write("ratios.csv", hdr, rat); write("ledger.csv", geo["csv"] and "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    write("spread.csv", ["place", "steady_expected", "p10", "median", "p90", "share_of_draws_at_or_below_20pct", "first_plant_if_it_works", "first_plant_expected", "fallback_mature_expected"], [[s, sig(R[s]["c"]["e"]), sig(R[s]["c"]["p10"]), sig(R[s]["c"]["p50"]), sig(R[s]["c"]["p90"]), sig(R[s]["c"]["share"], 2), sig(R[s]["w1"]), sig(R[s]["first"]["e"]), sig(FALL[s])] for s in S])
    for f in ("sizing.csv", "storage_pressure.csv", "supply.csv", "budget.csv", "spread.csv", "plants_curve.csv", "tests.csv", "ratios.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())
