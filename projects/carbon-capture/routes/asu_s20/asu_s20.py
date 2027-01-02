#!/usr/bin/env python3
"""CO2 that oxygen plants already take out of ordinary air and vent: stable-state expected cost against 20 % of today's cost.
AI desk model; nothing measured. Standard library, deterministic (seed 20261231). 2025 USD per net tonne, class A, 7.5 % a year.
Tags: S source opened, N sibling note, D derived here, A judged. Sources in sources.csv."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.path.join(HERE, "..")
SEED, N = 20261231, 200_000
IDC = 1.0556 ** 1.5 - 1; SFF = .0556 / (1.0556 ** 25 - 1); ANN = (1 + IDC) * (.075 + .10 * SFF)      # as the sibling notes [N]
def sig(x, n=3): return x if not isinstance(x, (int, float)) else float(f"{x:.{n}g}") if abs(x) < 10 ** (n - 1) else int(float(f"{x:.{n}g}"))
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ---------------------------------------------------------------- 1. the gas
PPM = 425e-6; RHO = 44.01 / 22.414                                       # kg per Nm3
REGEN = .135                                                             # regeneration nitrogen per air: 12-15 % [S US5156657]
FEED, HEATED, COOL = 40.2e6, 745e3 * 70 / 60, 1350e3 * 170 / 60          # scf per cycle, heated and cooling nitrogen [S US10105637 case 2]
CASE_CO2 = 450e-6 * FEED
PEAKGAS = 1.5                                                            # peak gas taken, times the heated gas [A]
PEAKSHARE = .88                                                          # share of the CO2 in it [A]
Y_AVG = PPM / (REGEN + PPM); Y_PEAK = PPM * PEAKSHARE * FEED / (PEAKGAS * HEATED)
def air(tpd, rec=.95): return tpd * 1000 / 24 / 1.429 / .2095 / rec       # Nm3/h
def passing(tpd): return air(tpd) * 8760 * PPM * RHO / 1000               # t CO2 a year at full load

# ---------------------------------------------------------------- 2. second stage, one set per oxygen plant
CYC = 8.                                                                 # h per host bed [S Process Engineering]
LOAD13X, WORK = 1.6e-3 * 44.01, .80                                      # kg/kg at about 15 mbar [A]; share released
CEPCI = 797.9 / 390.6                                                    # 1999 to about 2025 [S EPA; 2023 value of the index carried]
GEO = {}
def bed(tpd):
    co2 = air(tpd) * CYC * PPM * RHO * PEAKSHARE                          # kg per cycle
    gas = co2 / RHO / Y_PEAK; flow = gas / 3. * 1.07                     # Nm3/h over a 3 h window, near ambient
    z = co2 / (LOAD13X * WORK); area = flow / 3600 / .30; vol = z / 650
    L = area / 4.; surf = math.pi * 4. * (L + .6 + 2.) * 10.764          # horizontal vessel 4 m across
    nv = max(1, math.ceil(surf / 2110)); cv = nv * 271 * (surf / nv) ** .778 * CEPCI    # EPA eq. 1.25
    cz = z * 2.43; acfm = flow * .5886; rc = 5.82 * acfm ** -.133        # eq. 1.26
    A = rc * (cv + cz); tci = A * 1.18 * 1.48 * 1.10 * 1.10              # table 1.4, contractor 10 %, contingency 10 %
    return dict(co2_kg=co2, gas=gas, flow=flow, z=z, area=area, depth=vol / area, vessels=nv, tci=tci, cz=cz)
INFL = 1.19; OWN = 1.3 * 1.1                                             # [N], [S IEAGHG table 6]
def amine(t): return 110.1e6 * (t / 1e6) ** .65 * OWN * INFL             # whole amine unit [S IEAGHG table 5]
def liquefier(t): return 4.45e6 * 1.13 * (t / 2e4) ** .65                # with tank [S Aalborg]; euro at 1.13 [A]

# ---------------------------------------------------------------- 3. places
NM3 = 1.429 * 24 / 1000                                                  # t/d per Nm3/h
with open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline="") as f: C = {r["situation"]: r for r in csv.DictReader(f)}
def c0(k): return float(C[k]["C0_middle"]), float(C[k]["C0_low"])
# n units, t/d each, C0, building factor, power $/MWh, power carbon, heat $/GJ, transport+storage per t stored, extra haul, lateral km, staff $ per head, heads
P = {
 "Ningxia": dict(sit="Ningdong, Ningxia, China", n=6, tpd=100000 * NM3, c0=(661., 547.), loc=(.5, .65, .85), pel=(45, 56, 75), cel=(.03, .15, .6), ph=(3, 5, 9), sto=(12, 24, 35), haul=(0, 0, 0), km=5, wage=30e3, heads=(2, 3, 5)),
 "Korea": dict(sit="Gwangyang or Pohang, Korea", n=2, tpd=3725., c0=c0("korea"), loc=(.8, .9, 1.1), pel=(110, 128, 150), cel=(.15, .35, .45), ph=(6, 9.2, 13), sto=(30, 60, 110), haul=(8, 15, 30), km=0, wage=90e3, heads=(1, 1.5, 3)),
 "Rotterdam": dict(sit="Rozenburg, Rotterdam, Netherlands", n=1, tpd=3000., c0=c0("niederaussem"), loc=(.95, 1.05, 1.3), pel=(70, 95, 130), cel=(.03, .12, .25), ph=(8, 12, 18), sto=(60, 75, 110), haul=(0, 0, 0), km=2, wage=110e3, heads=(.5, 1, 2)),
 "Texas coast": dict(sit="Port Neches, Texas", n=1, tpd=2400 * .907, c0=c0("gulf_us"), loc=(.9, 1., 1.25), pel=(50, 65, 85), cel=(.05, .20, .37), ph=(3, 4, 7), sto=(20, 30, 50), haul=(8, 15, 30), km=0, wage=150e3, heads=(.5, 1, 2)),
 "Alberta": dict(sit="Sturgeon refinery, Alberta", n=1, tpd=2000., c0=c0("alberta"), loc=(1., 1.15, 1.5), pel=(45, 60, 90), cel=(.10, .30, .45), ph=(2, 3, 6), sto=(12, 24, 45), haul=(0, 0, 0), km=.5, wage=140e3, heads=(.5, 1, 2)),
 "Qatar": dict(sit="Pearl, Ras Laffan, Qatar", n=8, tpd=107500 * NM3, c0=c0("arabian_gulf"), loc=(.85, 1., 1.25), pel=(30, 40, 60), cel=(.20, .38, .45), ph=(2, 3, 6), sto=(12, 24, 35), haul=(0, 0, 0), km=5, wage=80e3, heads=(2, 3, 5))}
LOW_C0_TAG = {"Ningxia": "N china_t3, Ordos", "Rotterdam": "N airstream_t3, Niederaussem at German prices"}

IN = dict(q=(0., .5, 1.),                                                # place between the two published retrofit prices, log scale
          lr=(.02, .08, .15), load=(.65, .88, .95), peak=(.70, .88, .95), rec=(.60, .80, .90), liqloss=(.02, .04, .10), om=(.025, .035, .05),
          kwh=(330, 560, 760), gj=(1.6, 2.5, 5.2), tie=(.2e6, .4e6, 1.0e6), lat=(.15e6, .25e6, .6e6), zlife=(3, 5, 8), mfix=(40e3, 80e3, 200e3), mvar=(1.9, 2.7, 8.), fee=(0., 5., 25.), credit=(0., .03, .15), cheat=(.02, .06, .10))
SRC = dict(q="S both ends, A centre: EPA fixed-bed method to IEAGHG amine unit", lr="N buydown_e20", load="A: host running hours times load", peak="A on S: 1.5 times the heated nitrogen", rec="S: 13X pilots 0.645-0.864, on 15 % gas; lower end A", liqloss="A", om="N, A",
           kwh="D on S: see energy.csv", gj="D, A: 120 C swing with 30 % recovered; high end 225 C, none recovered", tie="A per oxygen plant", lat="A per km", zlife="S 5 years, A range", mfix="A a site a year", mvar="N", fee="A: no host has published a charge", credit="N iceland_s20", cheat="A, t CO2 per GJ")
STABLE = 32; P_WET, P_CLOSE = .25, .06
ENERGY = [["booster fan, 6 kPa, 65 %", 1000 / RHO / Y_PEAK / .8 * 1.07 * 6000 / .65 / 3.6e6, "D on A"], ["vacuum and hot-gas loop", 250, "A inside S: 13X vacuum pilots on 15 % gas 339-583 for everything"], ["cooling water and controls", 25, "A"], ["liquefier", 135, "S Aalborg: 2,700 MWh for 20,000 t"]]
ENERGY.append(["sum (mode used: 560)", sum(r[1] for r in ENERGY), "D"])
NL = ("equipment capital", "upkeep", "staff", "zeolite", "electricity", "heat", "transport and storage", "monitoring and host fee")
def tonnes(p, d): return p["n"] * passing(p["tpd"]) * d["peak"] * d["rec"]           # captured at full load
LIQ = 1.
def price(p, d, learn):                                                  # $ installed
    lo = p["n"] * bed(p["tpd"])["tci"]; hi = max(lo, amine(p["n"] * passing(p["tpd"]) * .88 * .8))
    s2 = lo * (hi / lo) ** d["q"]; t = tonnes(p, IN_MODE); cap = (s2 + LIQ * liquefier(t)) * (1.25 if d["wet"] else 1)
    return (cap * (1 - d["lr"]) ** math.log2(learn) + p["n"] * d["tie"] + p["km"] * d["lat"]) * d["loc"]
def plant(p, d, learn=STABLE, closed=False, over=1.):
    h = .5 if closed else 1.; K = price(p, d, learn) * over; t = tonnes(p, d) * d["load"] * h; out = t * (1 - d["liqloss"])
    kwh = d["kwh"] - 135 * (1 - LIQ) + (80 if d["wet"] else 0); z = p["n"] * bed(p["tpd"])["cz"]
    L = [K * ANN, K * d["om"] * h, d["heads"] * p["wage"] * h, z / d["zlife"] * h, t * kwh / 1000 * d["pel"], t * d["gj"] * d["ph"], out * (d["sto"] + d["haul"]), d["mfix"] * h + out * (d["mvar"] + d["fee"])]
    return L, (out - t * (kwh / 1000 * d["cel"] + d["gj"] * d["cheat"]) - .01 * out) * (1 - d["credit"])
STO = {"Ningxia": "N china_t3 Ordos", "Korea": "N korea_s20 hub", "Rotterdam": "S Porthos tariff EUR 53 before 2022, raised to dollars of 2025 A", "Texas coast": "S pipeline tariff 12.72 plus N storage", "Alberta": "N cold_wind_t3", "Qatar": "N desert_t3 Gulf coast"}
IN_MODE = {k: v[1] for k, v in IN.items()}
def spec(p): r = dict(IN); r.update({k: p[k] for k in ("loc", "pel", "cel", "ph", "sto", "haul", "heads")}); return r
def works(p, learn=STABLE, end=None, **o):
    d = {k: (v[1] if end is None else v[0]) for k, v in spec(p).items()}; d.update(credit=0., wet=False, load=.90)
    if end is not None:
        for k in ("load", "peak", "rec", "zlife", "lr"): d[k] = IN[k][2]
    d.update(o); L, n = plant(p, d, learn); return [x / n for x in L]
def tri(v):
    lo, m, hi = v
    if hi <= lo: return lambda u: lo
    f = (m - lo) / (hi - lo); return lambda u: lo + math.sqrt(u * (hi - lo) * (m - lo)) if u < f else hi - math.sqrt((1 - u) * (hi - lo) * (hi - m))
KEYS = sorted(set(IN) | {"loc", "pel", "cel", "ph", "sto", "haul", "heads"}); rng = random.Random(SEED); Q = [[rng.random() for _ in range(len(KEYS) + 3)] for _ in range(N)]
def sim(p, draws=N, learn=STABLE, pwet=P_WET, pclose=P_CLOSE, dead=0., over=1., **o):
    s = spec(p); s.update(o); fs = [(k, tri(s[k])) for k in KEYS]; tot = [0.] * 8; nets = 0.; cs = []; mk = 0.
    for q in Q[:draws]:
        d = {k: f(q[i]) for i, (k, f) in enumerate(fs)}; d["wet"] = q[-1] < pwet
        L, n = plant(p, d, learn, q[-2] < pclose, over)
        if q[-3] < dead: L = [L[0]] + [0.] * 7; n = 0.
        for j in range(8): tot[j] += L[j]
        nets += n; cs.append(sum(L) / n if n > 0 else math.inf)
    cs.sort(); m = len(cs); return dict(e=sum(tot) / nets, lines=[t / nets for t in tot], net=nets / m, p10=cs[m // 10], p50=cs[m // 2], p90=cs[9 * m // 10], share=sum(c <= .2 * p["c0"][0] for c in cs) / m)
NEVER = {"peak gas behaves and second stage reaches grade": .30, "hosts accept it at a modest charge": .35}
PN = 1 - math.prod(1 - v for v in NEVER.values())

if __name__ == "__main__":
    R = {}
    for k, p in P.items():
        R[k] = dict(floor=sum(works(p, end=0)), w=works(p), c=sim(p), first=sim(p, 50_000, learn=1, dead=.35, over=1.3, load=(.4, .7, .9), rec=(.4, .65, .85)))
        R[k]["b"] = sum(R[k]["w"]); # (d): where the state is never reached, the plant stays at first-plant capital (as in texas_s20, korea_s20)
        R[k]["stuck"] = sim(p, 50_000, learn=1, over=1.3)["e"]; R[k]["d"] = (1 - PN) * R[k]["c"]["e"] + PN * R[k]["stuck"]
    M = 40_000; b = {k: bed(p["tpd"]) for k, p in P.items()}
    write("gas.csv", ["quantity", "value", "tag"], [["CO2 in air, ppm", 425, "A"], ["regeneration nitrogen per air", REGEN, "S US5156657: 12-15 %"], ["average CO2 in the whole regeneration gas, %", sig(100 * Y_AVG), "D"], ["patent case: heated nitrogen per air, %", sig(100 * HEATED / FEED), "D on S US10105637"],
        ["patent case: heated plus cooling nitrogen per air, %", sig(100 * (HEATED + COOL) / FEED), "D on S"], ["CO2 if all left in the heated nitrogen alone, %", sig(100 * CASE_CO2 / HEATED * 425 / 450), "D on S"], ["CO2 in the peak gas taken, %", sig(100 * Y_PEAK), "D on S, A"],
        ["times richer than air", sig(Y_PEAK / PPM), "D"], ["kg CO2 passing per t of oxygen", sig(passing(1) / 365 * 1000), "D; 95 % oxygen recovery A"]])
    write("energy.csv", ["use", "kWh_per_t_captured", "tag"], [[a, sig(x), t] for a, x, t in ENERGY])
    write("sizing.csv", ["place", "oxygen_plants", "t_oxygen_per_day_each", "air_kNm3_h_each", "co2_passing_t_y_each", "captured_t_y_each_at_90pct", "zeolite_t_per_set", "bed_area_m2", "bed_depth_m", "vessels", "EPA_low_price_musd_site", "amine_high_price_musd_site", "liquefier_musd_site", "stable_installed_musd_site", "stable_installed_usd_per_t_y"],
        [[k, p["n"]] + [sig(x) for x in (p["tpd"], air(p["tpd"]) / 1000, passing(p["tpd"]), passing(p["tpd"]) * .88 * .8 * .9, b[k]["z"] / 1000, b[k]["area"], b[k]["depth"], b[k]["vessels"], p["n"] * b[k]["tci"] / 1e6, amine(tonnes(p, IN_MODE)) / 1e6, liquefier(tonnes(p, IN_MODE)) / 1e6,
          price(p, dict({a: v[1] for a, v in spec(p).items()}, wet=False), STABLE) / 1e6, price(p, dict({a: v[1] for a, v in spec(p).items()}, wet=False), STABLE) / (tonnes(p, IN_MODE) * .9))] for k, p in P.items()])
    write("inputs.csv", ["input", "place", "low", "mode", "high", "source_or_tag"], [[k, "all"] + [sig(x) for x in v] + [SRC[k]] for k, v in IN.items()] + [[k, s] + [sig(x) for x in p[k]] + [{"sto": STO[s], "haul": "A" if max(p["haul"]) else "none: store's line is near", "cel": "A, N", "pel": "N, A", "loc": "N, A"}.get(k, "A")] for s, p in P.items() for k in ("loc", "pel", "cel", "ph", "sto", "haul", "heads")] +
        [["today's cost C0, $", k, sig(p["c0"][1]), sig(p["c0"][0]), "", LOW_C0_TAG.get(k, "N baseline_t3")] for k, p in P.items()] + [["chance that water or nitrogen needs a further step", "all", "", P_WET, "", "A"], ["chance of host closing at half life", "all", "", P_CLOSE, "", "A"]] + [["chance never: " + k, "all", "", v, "", "A"] for k, v in NEVER.items()])
    write("budget.csv", ["line"] + [f"{k} {x}" for k in P for x in ("works", "expected")], [[NL[j]] + [sig(v) for k in P for v in (R[k]["w"][j], R[k]["c"]["lines"][j])] for j in range(8)] + [["TOTAL"] + [sig(v) for k in P for v in (R[k]["b"], R[k]["c"]["e"])]])
    T = []
    for k, p in P.items():
        base = sim(p, M)["e"]; t = lambda lab, e: T.append([k, lab, sig(e), sig(e / p["c0"][0]), "yes" if e <= .2 * p["c0"][0] else "no"])
        t("base, first 40,000 draws", base); t("retrofit at the EPA price", sim(p, M, q=(0, 0, 0))["e"]); t("retrofit at the amine-unit price", sim(p, M, q=(1, 1, 1))["e"])
        t("no learning", sim(p, M, lr=(0, 0, 0))["e"]); t("no water or nitrogen trouble", sim(p, M, pwet=0)["e"]); t("host fee zero", sim(p, M, fee=(0, 0, 0))["e"]); t("host fee $25", sim(p, M, fee=(25, 25, 25))["e"])
        t("transport and storage free", sim(p, M, sto=(0, 0, 0), haul=(0, 0, 0))["e"]); t("carbon-free power", sim(p, M, cel=(0, 0, 0))["e"]); t("peak cut and recovery at their best", sim(p, M, peak=(.95, .95, .95), rec=(.9, .9, .9))["e"]); t("staff and fixed monitoring free", sim(p, M, heads=(0, 0, 0), mfix=(0, 0, 0))["e"])
        free = sim(p, M, over=0.)["e"]; t("all equipment free", free)
        for n in (1, 2, 4, 8, 12, 16): t(f"site with {n} oxygen plants of this size", sim(dict(p, n=n), M)["e"])
        LIQ = 0.; t("no liquefier: host's own CO2 compressor takes the raw gas free of charge", sim(p, M)["e"]); LIQ = 1.
        o = {}; n = p["n"]
        for lab, add in (("best recovery", dict(peak=(.95,) * 3, rec=(.9,) * 3)), ("no water or nitrogen trouble, no closures", dict(pwet=0, pclose=0)), ("EPA retrofit price", dict(q=(0, 0, 0))), ("no host fee, full credit", dict(fee=(0, 0, 0), credit=(0, 0, 0))), ("carbon-free power", dict(cel=(0, 0, 0))), ("half the heat", dict(gj=(1.25,) * 3))):
            o.update(add); t("stacked: + " + lab, sim(p, M, **o)["e"])
        LIQ = 0.; t("stacked: + no liquefier", sim(p, M, **o)["e"]); t("stacked: + 12 oxygen plants on the site", sim(dict(p, n=12), M, **o)["e"]); LIQ = 1.
        if free < .2 * p["c0"][0]:
            lo, hi = 0., 3.
            for _ in range(20):
                m = (lo + hi) / 2
                if sim(p, 4000, over=m)["e"] > .2 * p["c0"][0]: hi = m
                else: lo = m
            T.append([k, "equipment price, times the design's, at which (c) = 20 %", sig(lo), "", ""])
    write("tests.csv", ["place", "case", "steady_expected_or_factor", "ratio", "within_20pct"], T)
    sup = [("Pearl, Qatar", 8 * 107500 * NM3, "S"), ("Ningxia, 6 running", 6e5 * NM3, "S"), ("Ningxia, 6 more planned in 2017", 6e5 * NM3, "S, not confirmed running"), ("Jamnagar, India, 5 units", 26250, "S"), ("Secunda, South Africa, newest unit", 5000, "S"), ("Gwangyang and Pohang, 4 contracted units", 2 * 3700 + 2 * 3750, "S contracts"), ("Rotterdam", 3000, "S"), ("Port Neches", 2400 * .907, "S"), ("Sturgeon", 2000, "S plan"), ("World, 146 bn m3 of oxygen in 2024", 146e9 * 1.429 / 1000 / 365, "S, market report; weak; includes small plants")]
    write("supply.csv", ["where", "oxygen_t_d", "units_of_3000_t_d", "co2_passing_t_y", "captured_t_y", "tag"], [[a, sig(x), sig(x / 3000), sig(passing(x)), sig(passing(x) * .88 * .8 * .9), g] for a, x, g in sup])
    # independent check: how low (c) goes if the units of the largest sites share one bed set, and with favorable ends added
    own_bed = bed; B = []
    for k, n in (("Ningxia", 6), ("Ningxia", 12), ("Qatar", 8)):
        p = dict(P[k], n=n); tci = own_bed(p["tpd"] * n)["tci"] / n
        one = dict(tie=tuple(v / n for v in IN["tie"])); best = dict(one, q=(0, 0, 0), fee=(0, 0, 0), pwet=0, pclose=0)
        ends = dict(best, peak=(.95,) * 3, rec=(.9,) * 3, kwh=(IN["kwh"][0],) * 3, gj=(IN["gj"][0],) * 3)
        def b(lab, shared=True, liq=1., **o):
            global bed, LIQ
            if shared: bed = lambda tpd: dict(own_bed(tpd), tci=tci)
            LIQ = liq; e = sim(p, M, **o)["e"]; bed, LIQ = own_bed, 1.
            B.append([k, n, lab, sig(e), sig(e / p["c0"][0]), "yes" if e <= .2 * p["c0"][0] else "no"])
        b("as designed, one bed set per oxygen plant", shared=False)
        b("one shared bed set and concentrator")
        b("shared, EPA price, one tie, no fee, no water or nitrogen step, no closure", **best)
        b("and every capture and energy input at its favorable end", **ends)
        b("and the host's compressor takes the raw gas free", liq=0., **ends)
    write("bound.csv", ["place", "oxygen_plants", "case", "steady_expected", "ratio", "within_20pct"], B)
    hdr = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
    rat = []; led = []
    for k, p in P.items():
        r = R[k]; c = p["c0"][0]; e = r["c"]["e"]; yn = lambda x: "yes" if x <= .2 * c else "no"; big = NL[max(range(8), key=lambda j: r["c"]["lines"][j])]
        rat.append([k, p["sit"], "A", sig(c), sig(.2 * c), "peak of the purifier vent gas, second 13X stage, liquefier", f"{STABLE} oxygen plants retrofitted", sig(r["floor"]), sig(r["b"]), sig(e), sig(r["d"]), sig(PN, 2), sig(r["first"]["e"])] + [sig(x / c) for x in (r["floor"], r["b"], e, r["d"])] + [yn(e), yn(r["d"]), sig(r["c"]["net"], 2), big])
        for v, x, lo in (("current cost (T3)", c, p["c0"][1]), ("floor (T3)", r["floor"], r["floor"]), ("if it works (T3)", r["b"], r["floor"]), ("steady expected (S20)", e, r["c"]["p10"]), ("expected (E20)", r["d"], r["c"]["p10"])):
            led.append(["asu_s20 " + k, v, "sibling baseline" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(x), sig(lo), "A", sig(r["c"]["net"] / 1e6, 2), "capital, upkeep, staff, zeolite, power, heat, liquefying, transport, storage, monitoring, host fee, net factor", ("PAPER CASE: " if x <= 100 else "") + "host consent, permits, a store that accepts the stream", big, "us10105637;us5156657;us11654393;epa_adsorbers;ieaghg;aalborg", "D"])
    write("ratios.csv", hdr, rat)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    write("spread.csv", ["place", "steady_expected", "p10", "median", "p90", "share_of_draws_within_20pct"], [[k] + [sig(r["c"][x]) for x in ("e", "p10", "p50", "p90", "share")] for k, r in R.items()])
    for f in ("gas.csv", "energy.csv", "sizing.csv", "supply.csv", "budget.csv", "spread.csv", "tests.csv", "bound.csv", "ratios.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())
