#!/usr/bin/env python3
"""Air supplied to brucite in nickel tailings that would be buried. Standard library, deterministic. Writes the CSVs beside it."""
import csv, math, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for name in ("mineral_t3", "tailings_world_t3"):
    for p in ("../", "../../../../projects/carbon-capture/routes/"):
        d = os.path.join(HERE, p, name)
        if os.path.isdir(d):
            sys.path.insert(0, d); break
import mineral_t3 as m
import tailings_world_t3 as tw

SEED, N = 20261231, 200000
YEAR = 3.156e7
MU = 1.78e-5                                   # air viscosity, Pa s
C_AIR = 425e-6 * 0.04401 * 101325 / (8.314 * 283.0)   # kg CO2 per m3 of air, 10 C
CAP = tw.CO2_PER_BRUCITE                       # t CO2 per t brucite as hydromagnesite
RHO = 1.5                                      # t/m3 drained sand [A]
g3 = lambda x: "none" if x is None or x == float("inf") else f"{x:.3g}" if x < 1000 else f"{round(x, 2 - int(math.floor(math.log10(x)))):.0f}"
crf = lambda n: 0.075 / (1 - 1.075 ** -n)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# name, row in tailings_world_t3.W, C0, C0 low, part of the year above freezing, $/kWh, t CO2/MWh, waste rock Mt/y, chance mine lays tailings within 15 y, program years
SITES = [
 dict(n="Dumont, Quebec", w=3, c0=1010, lo=616, sea=.60, el=.045, gr=.002, rock=32.5, built=.40, yrs=15),
 dict(n="Baptiste, British Columbia", w=1, c0=873, lo=552, sea=.60, el=.055, gr=.012, rock=20.0, built=.35, yrs=15),
 dict(n="Mount Keith, Western Australia", w=0, c0=607, lo=329, sea=1.0, fansea=.30, el=.05, gr=.03, rock=30.0, built=.35, yrs=12),
]
for s in SITES:
    r = tw.W[s["w"]]; s["mt"], s["ha"], s["b"] = r[3], r[4], r[5]
    tw.setup(r); s["passive"] = m.PASSIVE; s["full"] = m.FULL

# ------------------------------------------------ air through a lift
def air(k, kgm3, eff, sea, el, pipe, fan, fankw, rockusd, L, yrs, feta=.6, lat=50.0, blanket=False):
    """$ per t CO2 (pipe or blanket, fan, power), pressure Pa, kWh per t, for lift height L. kgm3: CO2 taken per m3 of lift."""
    v = 1000.0 / (eff * C_AIR)                 # m3 of air per t CO2
    t = yrs * sea * YEAR
    wait = 1.075 ** (yrs / 2)
    if blanket:                                # plane flow between 0.3 m rock blankets, feed pipes 10 m apart
        q = L * kgm3 / 1000 * v / t            # m3/s per m2
        dp = q * MU / k * L + q * 10 * MU / 1e-9 / 0.3 * 2.5 / 2 + 50   # run-of-mine rock 1e-9 m2
        Dp = max(.1, math.sqrt(4 * q * 10 * lat / math.pi / 12))
        lay = (pipe * Dp / .1 / 10 + .3 * 1.9 * rockusd) / (L * kgm3 / 1000)
    else:                                      # one pipe per L x L of section, line-source convergence
        q = L * L * kgm3 / 1000 * v / t        # m3/s per m of pipe
        Dp = max(.1, math.sqrt(4 * q * lat / math.pi / 12))             # 12 m/s in the pipe
        dp = q * MU / k * (1 + max(0, math.log(L / (math.pi * Dp))) / math.pi) + 50
        lay = pipe * Dp / .1 / (L * L * kgm3 / 1000)
    kwh = v * dp / feta / 3.6e6
    flow = v / (sea * YEAR)                    # m3/s per t a year
    fans = (flow * fan + kwh / (sea * 8766) * fankw) * (crf(10) + .04)
    return lay * wait, fans, kwh * el, dp, kwh

LS, YS = (.5, 1, 1.5, 2.5, 4, 7, 12, 20, 40), (3, 6, 10)
def best_air(k, kgm3, eff, sea, el, gr, other, pipe, fan, fankw, rockusd, Ls=LS, Ys=YS):
    """Cheapest layout per t left after the power's own emissions; other = handling per t gross."""
    b = None
    for L in Ls:
        for y in Ys:
            for bl in (False, True):
                a = air(k, kgm3, eff, sea, el, pipe, fan, fankw, rockusd, L, y, blanket=bl)
                c = (a[0] + a[1] + a[2] + other * 1.075 ** (y / 2)) / max(1e-3, 1 - a[4] / 1000 * gr)
                if b is None or c < b[0]:
                    b = (c, a, L, y, "rock blankets" if bl else "pipes")
    return b

# ------------------------------------------------ design A (fan cells in cycloned sand) and C (tailings in waste rock)
def design(s, kind, x, mult=1.0, Ls=LS, Ys=YS):
    if kind == "A":
        mass = s["mt"] * x["sand"]                                          # Mt/y of sand
        y = s["b"] / 100 * CAP * x["rich"] * x["u"] * 1000                  # kg CO2 per t of sand
        kgm3 = RHO * y
        handling = s["mt"] * 1e6 * x["split"] + mass * 1e6 * x["place"]
        blanketrock = x["rock"]
    else:
        mass = s["rock"] * x["fill"]                                        # Mt/y of tailings that fit in the voids
        y = s["b"] / 100 * CAP * x["u"] * 1000
        kgm3 = 2.1 * x["fill"] / (1 + x["fill"]) * y
        handling = mass * 1e6 * (x["dewater"] + x["place"])
        blanketrock = 1e9                                                   # no extra blankets: the dump is the blanket
    gross = mass * 1e6 * y / 1000
    lost = s["passive"] * mass / s["mt"]                                    # what that material takes up anyway
    extra = max(0.0, gross - lost)
    c, a, L, yr, lay = best_air(x["k"], kgm3, x["eff"], s.get("fansea", s["sea"]), s["el"], s["gr"], handling / gross, x["pipe"], x["fan"], x["fankw"], blanketrock, Ls, Ys)
    lines = {"layers that carry air": a[0] * gross * mult, "fans": a[1] * gross * mult, "power": a[2] * gross,
             "splitting, dewatering, placing": handling * mult * 1.075 ** (yr / 2), "monitoring": x["mrv"] + 30 * s["ha"] * mass / s["mt"],
             "permits, engineering": crf(20) * x["oneoff"]}
    lines["overhead"] = x["ovh"] * (lines["layers that carry air"] + lines["fans"] + lines["splitting, dewatering, placing"])
    net = (extra - gross * a[4] / 1000 * s["gr"] - .03 * extra) * x["credit"]
    lines["registry fee"] = x["fee"] * max(net, 0)
    return lines, net, dict(L=L, yrs=yr, lay=lay, dp=a[3], kwh=a[4], gross=gross, mass=mass, y=y)

FLOOR_A = dict(k=1e-11, eff=.9, sand=.5, rich=1.0, u=.9, split=0.0, place=.02, pipe=2.0, fan=250, fankw=150, rock=.3, mrv=.2e6, oneoff=.5e6, ovh=.10, fee=1.0, credit=.95)
WORKS_A = dict(k=2e-12, eff=.6, sand=.5, rich=.7, u=.6, split=.08, place=.10, pipe=3.5, fan=600, fankw=300, rock=1.0, mrv=.5e6, oneoff=3e6, ovh=.15, fee=4.0, credit=.85)
FLOOR_C = dict(k=1e-9, eff=.9, fill=.10, u=.9, dewater=.30, place=.10, pipe=2.0, fan=250, fankw=150, mrv=.2e6, oneoff=.5e6, ovh=.10, fee=1.0, credit=.95)
WORKS_C = dict(k=3e-10, eff=.6, fill=.075, u=.6, dewater=.40, place=.40, pipe=3.5, fan=600, fankw=300, mrv=.5e6, oneoff=3e6, ovh=.15, fee=4.0, credit=.85)
def first(x):  return dict(x, u=x["u"] * .8, oneoff=x["oneoff"] + 5e6, mrv=x["mrv"] * 1.6)
FIRST_MULT = 1.4
cost = lambda r: sum(r[0].values()) / r[1] if r[1] > 0 else float("inf")

# ------------------------------------------------ design B (churned flows)
def churn(s, gain, passes, usd, mrv, ovh, credit, fee, oneoff, share):
    tw.setup(tw.W[s["w"]])
    lines, net, _ = m.tail(gain * s["sea"], 0.0, passes * s["sea"], usd, 0.0, 0.0, share, mrv, ovh, fee, credit, oneoff)
    return lines, net
B_PUB = dict(gain=155.0, passes=365.0, usd=10.0, mrv=.2e6, ovh=.10, credit=.95, fee=1.0, oneoff=.5e6, share=.7)     # the modelled ceiling, turned daily, cheapest pass
# check: the cells gained 0.042 g/kg a day turned daily (24 days) and 0.039 turned about weekly (59 days); weekly is the cheaper tested schedule
B_WORKS = dict(gain=24.0, passes=52.0, usd=25.0, mrv=.5e6, ovh=.15, credit=.85, fee=4.0, oneoff=2e6, share=.5)      # the cell tests: 1 g/kg in 24 days, 3.3 in 83

# check: a floor must not rest on a rate the cells contradict: best study gain (28 t/ha), weekly, cheapest pass
B_FLOOR = dict(gain=28.0, passes=52.0, usd=10.0, mrv=.2e6, ovh=.10, credit=.95, fee=1.0, oneoff=.5e6, share=.7)

# ------------------------------------------------ expected (E20)
LS2, YS2 = (1, 2, 4, 8, 20), (4, 8)
P = dict(refuse=.30, gas={"A": .40, "C": .35}, slow=.35)
def draws(s, kind, n=N, salt=0, built=None, gate=None, known_gas=None, kmin=0.0):
    """Mine built? owner agrees? pilot ($3M): gas passes? brucite reacts? Then build only if the projected cost is under the gate."""
    r = random.Random(SEED + salt)
    t = lambda a, b, c: r.triangular(a, c, b)
    built = s["built"] if built is None else built
    gate = s["c0"] if gate is None else gate
    C = X = 0.0; go = 0; per = []
    for _ in range(n):
        if r.random() >= built: C += .5e6; per.append(1e18); continue        # desk and bench work before the mine is dropped
        if r.random() < P["refuse"]: C += 1e6; per.append(1e18); continue
        x = dict(WORKS_A if kind == "A" else WORKS_C)
        pg = P["gas"][kind] if known_gas is None else 1 - known_gas
        gas = r.random() >= pg
        slow = r.random() < P["slow"]
        if kind == "A":
            x["k"] = math.exp(r.gauss(math.log(1.5e-12), 1.0))
            while x["k"] < kmin: x["k"] = math.exp(r.gauss(math.log(1.5e-12), 1.0))
            x.update(sand=t(.3, .5, .6), rich=t(.4, .7, 1.0), split=t(.0, .08, .25), place=t(.03, .10, .30), rock=t(.4, 1.0, 2.0))
        else:
            x["k"] = math.exp(r.gauss(math.log(2e-10), 1.0))
            x.update(fill=t(.03, .075, .10), dewater=t(.3, .4, 1.4), place=t(.1, .4, .8))
        x.update(u=t(.3, .6, .8) * (.25 if slow else 1), eff=t(.4, .6, .9), pipe=t(2, 3.5, 8), fan=t(300, 600, 1500),
                 mrv=t(.3e6, .5e6, .9e6), ovh=t(.1, .15, .3), credit=t(.7, .85, .9))
        C += 3e6                                                            # pilot
        if not gas: per.append(1e18); continue
        d = design(s, kind, x, t(1.0, 1.2, 1.8), LS2, YS2)
        c = cost(d)
        if c > gate: per.append(1e18); continue
        go += 1
        C += s["yrs"] * sum(d[0].values()); X += s["yrs"] * d[1]; per.append(c)
    per.sort()
    return (C / X if X > 0 else float("inf")), X / n / s["yrs"], go / n, per[n // 10]

def solve(f, lo, hi, want, rising=False):
    """First x on a 300-step log scale with f(x) <= want, from the top down if rising."""
    zs = [lo * (hi / lo) ** (i / 300) for i in range(301)]
    for z in (reversed(zs) if rising else zs):
        if f(z) <= want: return z
    return None

def main():
    res, tree, ratios, ledger = [], [], [], []
    for s in SITES:
        rows = {}
        for kind, fx, wx, label in (("A", FLOOR_A, WORKS_A, "A. fans, cycloned sand"), ("C", FLOOR_C, WORKS_C, "C. tailings in waste rock")):
            f, w, ff = design(s, kind, fx), design(s, kind, wx), design(s, kind, first(wx), FIRST_MULT)
            e, en, go, p10 = draws(s, kind, salt=1 if kind == "A" else 2)
            eb, ebn, gob, _ = draws(s, kind, salt=1 if kind == "A" else 2, built=1.0)
            rows[kind] = (label, cost(f), cost(w), cost(ff), e, eb, w[1], en, go, gob, f, w)
            for tier, d in (("floor", f), ("if it works, mature", w), ("if it works, first", ff)):
                for k, v in d[0].items():
                    tree.append([s["n"], label, tier, k, g3(v / d[1]) if d[1] > 0 else "none"])
                i = d[2]
                tree.append([s["n"], label, tier, "layout", f"{i['lay']}; lift {i['L']} m; air for {i['yrs']} years; {g3(i['dp'])} Pa; {g3(i['kwh'])} kWh per t gross; {g3(i['mass'])} Mt/y; {g3(i['y'])} kg per t"])
        fb, nb = churn(s, **B_FLOOR); wb, nw = churn(s, **B_WORKS)
        # expected B: as tailings_world's odds, mine-built chance added
        c_b = sum(wb.values()); pgo = s["built"] * (1 - P["refuse"]); ok = .65
        eB = (pgo * (ok * s["yrs"] * c_b + (1 - ok) * 2 * c_b) + (1 - s["built"]) * .5e6 + s["built"] * P["refuse"] * 1e6) / (pgo * ok * s["yrs"] * nw) if nw > 0 else float("inf")
        rows["B"] = ("B. churned flows", sum(fb.values()) / nb if nb > 0 else float("inf"), c_b / nw if nw > 0 else float("inf"), None, eB, None, nw, pgo * ok * nw, pgo * ok, ok, None, None)
        for k in "ABC":
            l, f, w, fi, e, eb, nw_, en, go, gob, *_ = rows[k]
            p = lambda v: "none" if v is None or v == float("inf") else g3(100 * v / s["c0"])
            res.append([s["n"], l, s["c0"], g3(.03 * s["c0"]), g3(f), g3(w), g3(fi) if fi else "", g3(e), g3(eb) if eb else "", p(f), p(w), p(fi) if fi else "", p(e),
                        g3(nw_), g3(en), g3(go)])
            ratios.append([l, s["n"], "A", s["c0"], s["lo"], "model: baseline_t3/common_c0.csv", g3(.03 * s["c0"]), l, "mature; none exists", g3(f), g3(w), g3(e),
                           f"{f/s['c0']:.3f}", f"{w/s['c0']:.3f}" if w < 1e9 else "none", f"{e/s['c0']:.3f}" if e < 1e9 else "none", "yes" if w <= .03 * s["c0"] else "no", "yes" if e <= .03 * s["c0"] else "no",
                           {"A": "air permeability of the sand and brucite per tonne", "B": "extra uptake per pass", "C": "dewatering per tonne of tailings; brucite per tonne"}[k]])
            for v, x, sc in (("floor (T3)", f, nw_), ("if it works (T3)", w, nw_), ("expected (E20)", e, en)):
                if x == float("inf"): continue
                ledger.append([l, f"{v}: {s['n']}", "AI model " + ("floor" if v[0] == "f" else "design"), 2025, "", "", g3(x), g3(f), "A", g3(sc / 1e6), "air layers, fans, power, handling, monitoring, overhead, capital 7.5 %",
                               ("PAPER CASE: " if x <= 100 else "") + "no built operation; permeability not measured; dust, dam safety and mine schedule not priced", "see ratios.csv", "sources.csv", "D on A, S, N"])
    head = ["site", "design", "machine_c0", "target_3pct", "floor", "works_mature", "works_first", "expected", "expected_if_mine_runs", "pct_floor", "pct_works_mature", "pct_works_first", "pct_expected", "net_t_y_works", "net_t_y_average", "share_built"]
    write("results.csv", head, res); write("cost_tree.csv", ["site", "design", "tier", "line", "usd_per_net_t_or_note"], tree)
    write("ratios.csv", ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low", "current_cost_basis", "target_usd_per_net_t", "design", "maturity", "floor", "if_it_works", "expected", "ratio_floor", "ratio_works", "ratio_expected", "meets_if_it_works", "meets_expected", "main_limit"], ratios)
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"], ledger)
    for r in res: print(r)

    # ---- physics: what air can do
    ph = []
    add = lambda q, v, u, n: ph.append([q, g3(v), u, n])
    add("CO2 in outdoor air", C_AIR * 1000, "g per m3", "425 ppm, 10 C")
    for e in (1.0, .6): add(f"air per tonne of CO2, {int(e*100)} % taken out", 1000 / (e * C_AIR) / 1e6, "million m3", "")
    add("power per 100 Pa of fan pressure, 60 % taken out, fan 60 %", 1000 / (.6 * C_AIR) * 100 / .6 / 3.6e6, "kWh per t", "")
    add("fan flow for 50,000 t a year, 60 % of the year", 5e4 * 1000 / (.6 * C_AIR) / (.6 * YEAR), "m3 per s", "")
    add("heap-leach practice, 0.1 to 0.4 m3/m2/h: most CO2 it could carry, low", .1 * 8766 * C_AIR, "kg per m2 a year", "rates from a patent, search excerpt")
    add("same, high", .4 * 8766 * C_AIR, "kg per m2 a year", "")
    # laboratory column chamber of Power 2020
    sol, wat = 450.0, 80.0; area = 22.1 * sol / (sol + wat) / (2.6 * (1 - .46)) / 10 * 1e-4 * 10   # m2, ten tubes of 10 cm
    sup = 50e-6 * 60 * 24 * 365 * 400e-6 * .04401 / .0240 / area
    add("Power 2020 chamber: CO2 blown past the ten tubes", sup, "kg per m2 of tube a year", "50 mL/min, 400 ppm; tube area from mass, 2.6 g/cm3, 46 % pores")
    add("same: first-week uptake measured", 3.5, "kg per m2 a year", "Power 2020"); add("same: 'aeration model'", 19, "kg per m2 a year", "diffusion raised until CO2 is even through 10 cm")
    for s in SITES:
        add(f"{s['n']}: all brucite laid down, per m2", s["full"] / s["ha"] / 10, "kg CO2 per m2 a year", "")
        add(f"{s['n']}: 3 % of a machine, per tonne of tailings if every gram of brucite reacts", .03 * s["c0"] * s["b"] / 100 * CAP, "$ per t of tailings", "")
    # free drives: depth reached after 3 years of thawed time; kgm3 for 2 % brucite
    kg = RHO * 2.0 / 100 * CAP * 1000
    for k in (1e-13, 2e-12, 1e-11, 1e-10):
        for nm, dp in (("wind, 10 Pa", 10.0), ("winter warmth, 20 Pa", 20.0)):
            add(f"depth reached in 3 years by {nm}, permeability {k:.0e} m2", math.sqrt(2 * dp * k * 3 * YEAR * C_AIR / (MU * kg)), "m", "front, path = depth; 2 % brucite")
    for lab, De in (("20 % wet", 2.6e-6), ("40 % wet", 1.0e-6), ("60 % wet", .26e-6), ("80 % wet", .026e-6)):
        add(f"depth reached in 3 years by diffusion alone, {lab}", math.sqrt(2 * De * C_AIR * 3 * YEAR / kg), "m", "diffusivities of minerals/deposition")
    add("weather pumping, 20 m of tailings, 20 % air-filled, 1 % pressure swing a day", 20 * .2 * .01 * 365 * C_AIR * 1000, "g CO2 per m2 a year", "")
    add("pore space filled if 2 % brucite becomes hydromagnesite", 100 * (RHO * 1e6 * .02 / 58.32 * (208.0 / 5 - 24.6)) * 1e-6 / .44, "% of pores", "by volume only; crusts and hydrates can block more")
    write("physics.csv", ["quantity", "value", "unit", "basis"], ph)
    for r in ph: print(r)

    # ---- permeability and single-input requirements
    sens = []
    for s in SITES:
        T = .03 * s["c0"]
        for k in (1e-14, 1e-13, 1e-12, 2e-12, 1e-11, 1e-10, 1e-9):
            for nm, x in (("works", WORKS_A), ("floor", FLOOR_A)):
                sens.append([s["n"], "A", nm, f"air permeability {k:.0e} m2", g3(cost(design(s, "A", dict(x, k=k))))])
        for nm, x, kind in (("works", WORKS_A, "A"), ("floor", FLOOR_A, "A"), ("works", WORKS_C, "C"), ("floor", FLOOR_C, "C")):
            base = cost(design(s, kind, x)); sens.append([s["n"], kind, nm, "base", g3(base)])
            kk = solve(lambda z: cost(design(s, kind, dict(x, k=z))), 1e-14, 1e-5, T)
            sens.append([s["n"], kind, nm, "permeability needed for 3 %", f"{kk:.1e} m2, {g3(kk / x['k'])} times" if kk else "not reached at any permeability"])
            b0 = s["b"]
            def fb(z):
                s["b"] = z; v = cost(design(s, kind, x)); s["b"] = b0; return v
            bb = solve(fb, b0 * .5, 60.0, T)
            sens.append([s["n"], kind, nm, "brucite needed for 3 %", f"{g3(bb)} % of the rock, {g3(bb / b0)} times" if bb else "not reached at 60 %"])
            def fh(z):
                y = {q: x[q] * z for q in ("split", "place", "dewater", "pipe", "rock", "fan", "fankw") if q in x}; return cost(design(s, kind, dict(x, **y)))
            hh = solve(fh, 1e-4, 1.0, T, rising=True)
            sens.append([s["n"], kind, nm, "all equipment and handling prices needed for 3 %", f"divided by {g3(1 / hh)}" if hh else "not reached even free"])
        for lab, kind, ch in (("no cost for dewatering and placing (mine does it for itself)", "C", dict(dewater=0.0, place=0.0)), ("free power", "A", None), ("brucite fully reached", "A", dict(u=.9)),
                              ("brucite fully reached", "C", dict(u=.9)), ("filtered instead of paste", "C", dict(dewater=1.35)), ("no cyclone cost", "A", dict(split=0.0)), ("brucite not lost to slimes", "A", dict(rich=1.0))):
            x = WORKS_A if kind == "A" else WORKS_C
            if ch is None:
                e0 = s["el"]; s["el"] = 0.0; v = cost(design(s, kind, x)); s["el"] = e0
            else: v = cost(design(s, kind, dict(x, **ch)))
            sens.append([s["n"], kind, "works", lab, g3(v)])
        v = cost(design(s, "C", dict(FLOOR_C, dewater=0.0, place=0.0))); sens.append([s["n"], "C", "floor", "no cost for dewatering and placing (mine does it for itself)", g3(v)])
    for s in SITES:                                # the earlier note's line, as it stood
        v, n = tw.scaled(tw.W[s["w"]], dict(m.T_WORKS, gain_till=155.0, passes=100.0), False)
        sens.append([s["n"], "B", "earlier note", "published model, 100 passes a year", g3(v)])
        v, n = tw.scaled(tw.W[s["w"]], dict(m.T_WORKS, gain_till=25.0, passes=100.0), False)
        sens.append([s["n"], "B", "earlier note", "same 100 passes with the cell tests' gain (25 t/ha a year)", g3(v)])
        v, n = tw.best(tw.W[s["w"]], dict(m.T_WORKS, gain_till=3.7))[0]
        sens.append([s["n"], "B", "earlier note", "its 20 passes credited with the cell tests' gain per pass (0.18 t/ha, so 3.7 t/ha)", g3(v)])
        T = .03 * s["c0"]
        for nm, b in (("works", B_WORKS), ("published ceiling", B_PUB)):
            f = lambda d: (lambda l, n: sum(l.values()) / n if n > 0 else float("inf"))(*churn(s, **d))
            z = solve(lambda q: f(dict(b, gain=q)), b["gain"] * .5, 2000.0, T)
            sens.append([s["n"], "B", nm, "extra uptake needed for 3 %, passes unchanged", f"{g3(z)} t/ha a year, {g3(z / b['gain'])} times" if z else "not reached: brucite runs out"])
            z = solve(lambda q: f(dict(b, usd=q)), .01, b["usd"], T, rising=True)
            sens.append([s["n"], "B", nm, "price per pass needed for 3 %", f"${g3(z)} a hectare, {g3(b['usd'] / z)} times cheaper" if z else "not reached even free"])
            l, n = churn(s, **b); sens.append([s["n"], "B", nm, "net tonnes a year", g3(n)])
        sens.append([s["n"], "B", "published ceiling", "if it delivered only the cell tests' gain", g3(f(dict(B_PUB, gain=25.0)))])
    for s in SITES:
        for kind in "AC":
            for gate in (.25, .35, .5):
                e, en, go, _ = draws(s, kind, n=60000, salt=5, gate=gate * s["c0"])
                sens.append([s["n"], kind, "expected", f"built only if the pilot projects under {int(gate*100)} % of a machine", f"{g3(e)} (built in {g3(100 * go)} % of cases)"])
    for s in SITES:                                # checker rows: the per-pass question
        l, n = churn(s, **B_PUB); sens.append([s["n"], "B", "check", "published model ceiling, turned daily (author's floor, not physical as measured)", g3(sum(l.values()) / n)])
        l, n = churn(s, **dict(B_WORKS, gain=25.0, passes=130.0)); sens.append([s["n"], "B", "check", "author's schedule: 25 t/ha, 130 passes", g3(sum(l.values()) / n)])
        v, n = tw.scaled(tw.W[s["w"]], dict(m.T_WORKS, gain_till=24.0, passes=52.0), False)
        sens.append([s["n"], "B", "check", "earlier note's arithmetic, cells' weekly gain at weekly turning (24 t/ha, 52 passes)", g3(v)])
    orig = m.tail
    for lab, gain, passes in (("mineral_t3 as it stands: 15 t/ha, 20 passes", 15.0, 20), ("pooled per-turn reading: 3.7 t/ha, 20 passes", 3.7, 20),
                              ("weekly-phase per-turn reading: 8.4 t/ha, 20 passes", 8.4, 20), ("cells' weekly schedule: 24 t/ha, 52 passes", 24.0, 52),
                              ("turning gains nothing: thinner lifts only, no passes", 0.0, 0)):
        l, n, _ = m.tail(**dict(m.T_WORKS, gain_till=gain, passes=passes)) if (tw.setup(tw.W[0]) or True) else None
        sens.append(["Mount Keith (mineral_t3 design)", "T", "if it works", lab, g3(sum(l.values()) / n)])
    for lab, sc in (("as it stands", 1.0), ("turning gain scaled to 3.7 of 15", 3.7 / 15), ("turning gain scaled to 8.4 of 15", 8.4 / 15)):
        tw.setup(tw.W[0]); m.tail = lambda gain_till, *a, **k: orig(gain_till * sc, *a, **k)
        sens.append(["Mount Keith (mineral_t3 design)", "T", "expected", lab, g3(m.expected(m.tail_draw, 1))]); m.tail = orig
    for lab, v in (("phase 1, daily: extra per turn", .168 * 1 / 24 * 10), ("phase 2, about weekly (8 turns): extra per turn", .168 * 2.3 / 8 * 10),
                   ("phase 1, daily: extra as a yearly rate", .168 * 1 / 24 * 365 * 10), ("phase 2, weekly: extra as a yearly rate", .168 * 2.3 / 59 * 365 * 10)):
        sens.append(["Baptiste cells (outdoor, company)", "B", "measured", lab, f"{g3(v)} t per ha"])
    cell = .12 * 1400 * 1e-3                       # kg CO2 per m2 per g/kg, 12 cm cells at 1.4 t/m3
    for lab, v, u in (("cells, 24 days of daily churning: extra", cell * 1 * 10, "t per ha"), ("cells, 83 days, about 30 turns: extra", cell * 3.3 * 10, "t per ha"), ("same, per turn", cell * 3.3 * 10 / 30, "t per ha"),
                      ("cells, 24 days of daily churning: total as a yearly rate", cell * 2 * 365 / 24, "kg per m2 a year"), ("same, untouched", cell * 1 * 365 / 24, "kg per m2 a year")):
        sens.append(["Baptiste cells (outdoor, company)", "B", "measured", lab, f"{g3(v)} {u}"])
    write("sensitivity.csv", ["site", "design", "tier", "change", "usd_per_net_t"], sens)
    for r in sens: print(r)

    # ---- value of the field test
    te = []
    for s in SITES:
        for kind, lab, kw in (("A", "today", {}), ("A", "test: gas passes, any permeability", dict(known_gas=1.0)), ("A", "test: gas passes, above 5e-12 m2", dict(known_gas=1.0, kmin=5e-12)),
                              ("C", "today", {}), ("C", "test: gas passes", dict(known_gas=1.0))):
            n = 60000
            e, en, go, _ = draws(s, kind, n=n, salt=5, **kw); eb, _, gb, _ = draws(s, kind, n=n, salt=5, built=1.0, **kw)
            te.append([s["n"], kind, lab, g3(e), g3(100 * e / s["c0"]) if e < 1e9 else "none", g3(eb), g3(100 * eb / s["c0"]) if eb < 1e9 else "none", g3(go)])
        for lab, ch in (("test: churning gives the cell tests' gain", {}), ("test: churning gives the published model's rate, turned daily", dict(gain=155.0, passes=365.0, share=.7)),
                        ("test: half the published rate, turned daily", dict(gain=77.5, passes=365.0, share=.7))):
            l, nn = churn(s, **dict(B_WORKS, **ch)); c = sum(l.values()); go = s["built"] * (1 - P["refuse"])
            e = (go * (s["yrs"] * c + 3e6) + (1 - s["built"]) * .5e6 + s["built"] * P["refuse"] * 1e6) / (go * s["yrs"] * nn); eb = ((1 - P["refuse"]) * (s["yrs"] * c + 3e6) + P["refuse"] * 1e6) / ((1 - P["refuse"]) * s["yrs"] * nn)
            te.append([s["n"], "B", lab, g3(e), g3(100 * e / s["c0"]), g3(eb), g3(100 * eb / s["c0"]), g3(go)])
    pk = lambda k: 1 - .5 * (1 + math.erf((math.log(k) - math.log(1.5e-12)) / math.sqrt(2)))
    te.append(["any", "A", "chance that permeability is above 5e-12 m2, if gas passes", g3(pk(5e-12)), "", "", "", ""])
    write("test.csv", ["site", "design", "state_of_knowledge", "expected_usd", "expected_pct", "expected_usd_if_mine_runs", "pct_if_mine_runs", "share_built"], te)
    for r in te: print(r)

if __name__ == "__main__":
    main()
