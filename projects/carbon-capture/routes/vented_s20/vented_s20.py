#!/usr/bin/env python3
"""CO2 that flash desalination plants vent, alone and with oxygen-plant purifiers, and a purifier swept by product nitrogen.
AI desk model; nothing measured. Standard library, deterministic (seed 20261231). 2025 USD per net tonne, class A, 7.5 % a year.
Tags: S source opened, X search summary only, N sibling note, D derived here, A judged. Sources in sources.csv."""
import csv, importlib.util, math, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec_ = importlib.util.spec_from_file_location("asu_s20", os.path.join(HERE, "..", "asu_s20", "asu_s20.py"))
asu = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(asu); asu.Q = None                 # purifier model [N]
ANN, sig = asu.ANN, asu.sig
SEED, N, M = 20261231, 200_000, 40_000
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ------------------------------------------------ 1. does the vented CO2 come back from the AIR?
DEPTH = 38.                                                     # m, mean depth of the Gulf [S Xue and Eltahir]
WIND, SCHMIDT, DIC, CO2AQ, REVELLE = 5.5, 430., 2150., 12.6, 9. # m/s; at 27 C; umol/kg; umol/kg at 458 uatm [X] and K0 .0275; buffer factor [A]
KGAS = .251 * WIND ** 2 * (SCHMIDT / 660) ** -.5 * .24          # m/day
TEQ = DEPTH / KGAS * DIC / (CO2AQ * REVELLE) / 365.25           # years for the deficit to fill
STAY = (1.2, 3., 5.)                                            # years water stays in the Gulf [X: 14 months to about 5 years]
IN_GULF = [s / (s + TEQ) for s in STAY]

# ------------------------------------------------ 2. inputs
MIGD = 4546.09                                                  # m3 a day
V = dict(g=(60., 82., 100.), run=(.50, .80, .92), spare=(.10, .50, .90), gather=(.50, .80, .95), y=(.35, .65, .90), back=(.65, .82, .93), credit=(0., .03, .15),
         unit=(.2e6, .5e6, 1.5e6), lr=(.02, .08, .15), om=(.025, .035, .05), mfix=(40e3, 80e3, 200e3), mvar=(1.9, 2.7, 8.), fee=(0., 5., 25.))
SRC = dict(g="X mode (82 at 100 C, recycle type); ends A, inside D on S: 21.9-32.3 g a tonne of feed x 3.5", run="A: water demand, outages, attack damage of 2026", spare="A; gas would harden all water to 187 mg/L (X) and plants there already use it; no split published",
           gather="A: CO2 lost to ejector condensers and stages not tapped", y="A: no measured composition found; D: feed gas alone would give about one half without a deaerator", back="D box model in return.csv, widened A: share back from the air in ten years", credit="N iceland_s20",
           unit="A, $ per distiller: pipes, valves, blower", lr="N buydown_e20", om="N", mfix="N asu_s20", mvar="N", fee="A: no host has published a charge")
BOIL, PRESS = 6.8, 30.                                          # bar: CO2 over its liquid at -50 C; liquefier pressure
def liqrec(y): return max(0., 1 - (1 - y) / y * BOIL / (PRESS - BOIL))       # CO2 lost with the rejected air [D]
STABLE, P_ACID, P_CLOSE = 16, .05, .30
C0 = asu.c0("arabian_gulf"); C0B = asu.c0("gulf_us")
SITES = {
 "Ras Laffan": dict(sit="Ras Laffan A and B, Qatar", m3=100 * MIGD, units=8, c0=C0, loc=(.85, 1., 1.25), pel=(30, 40, 60), cel=(.20, .38, .45), sto=(12, 24, 35), haul=(0, 0, 0), km=5, wage=80e3, heads=(1, 2, 3)),
 "Jebel Ali": dict(sit="Jebel Ali, Dubai", m3=427 * MIGD, units=43, c0=C0, loc=(.85, 1., 1.25), pel=(45, 60, 80), cel=(.20, .38, .45), sto=(30, 50, 90), haul=(0, 0, 0), km=5, wage=80e3, heads=(2, 3, 5)),
 "Ras Al Khair": dict(sit="Ras Al Khair, Saudi Arabia", m3=728000., units=8, c0=C0, loc=(.85, 1., 1.25), pel=(40, 50, 70), cel=(.35, .5, .6), sto=(12, 24, 35), haul=(8, 12, 25), km=0, wage=80e3, heads=(1, 2, 3))}
NL = ("equipment capital", "upkeep", "staff", "zeolite", "electricity", "heat", "transport and storage", "monitoring and host fee")
PSITE = ("loc", "pel", "cel", "sto", "haul", "heads")
MODE = {k: v[1] for k, v in V.items()}
def caught(s, d, run=None): return s["m3"] * 365 * d["g"] / 1e6 * (run or d["run"]) * d["spare"] * d["gather"]          # t a year into the liquefier
def liq_price(t, y): return asu.liquefier(t) * (.5 + .5 * (.65 / y) ** .65)
SIZE = .9                                                       # equipment is sized for the modal spare stream at 90 % running
def vent(s, d, learn=STABLE, closed=False, acid=False, over=1., pearl=None):
    """yearly cost lines and credited net tonnes; pearl = draws for the purifiers, None if alone"""
    h = .5 if closed else 1.; t = caught(s, d) * h; out = t * liqrec(d["y"]); t0 = caught(s, MODE, SIZE)
    L = [0.] * 8; net = 0.; extra = 0.
    if pearl:
        asu.LIQ = 0.; L, net = asu.plant(asu.P["Qatar"], pearl, asu.STABLE if learn > 1 else 1, False, over); asu.LIQ = 1.; L = list(L)
        p = asu.P["Qatar"]; tp = asu.tonnes(p, pearl) * pearl["load"]; op = tp * (1 - pearl["liqloss"]); extra = asu.tonnes(p, asu.IN_MODE)
        L[4] += tp * .135 * pearl["pel"]; net -= tp * .135 * pearl["cel"] * (1 - pearl["credit"])
        L[7] = d["mfix"] + op * (pearl["mvar"] + pearl["fee"]); L[2] = pearl["heads"] * p["wage"]
    K = (s["units"] * d["unit"] * (1 - d["lr"]) ** math.log2(learn) + liq_price(t0 + extra, d["y"] if not pearl else .85) + (0 if pearl else s["km"] * .25e6)) * d["loc"] * over
    kwh = 60 + 130 / d["y"]
    add = [K * ANN, K * d["om"] * h, d["heads"] * s["wage"] * h * (.25 if pearl else 1), 0., t * kwh / 1000 * d["pel"], 0., out * (d["sto"] + d["haul"]), (0 if pearl else d["mfix"] * h) + out * (d["mvar"] + d["fee"])]
    n = 0. if acid else (out * d["back"] - t * kwh / 1000 * d["cel"] - .01 * out) * (1 - d["credit"])
    return [a + b for a, b in zip(L, add)], net + n

# case B: the ammonia plant's oxygen plant
NH3, CO2_SITE = 1.4e6, 2.3e6                                    # t a year [X announcements]
O2 = CO2_SITE / 44.01 * .60 * 32.0                              # t a year; 0.60 mol of oxygen per mol of carbon [A]
AIRB = O2 * 1000 / 1.429 / .2095 / .95                          # Nm3 a year
PASSB = AIRB * asu.PPM * asu.RHO / 1000; PEAKN = asu.PEAKGAS * asu.HEATED / asu.FEED * AIRB; NEEDN = NH3 * .823 * 1000 / 1.2506
KWHN = 1000 / asu.RHO / asu.Y_PEAK * .006, 1000 / asu.RHO / asu.Y_PEAK * .085               # kWh/t: pressure drop only; lifted from 1 to 6 bar as well
B = dict(peak=(.70, .88, .95), wash=(.90, .97, .99), run=(.75, .90, .95), cap=(1e6, 3e6, 7e6), om=V["om"], kwh=(KWHN[0], 700., KWHN[1]), gj=(1.5, 3., 4.), pel=(50, 65, 85), cel=(.05, .20, .37), ph=(3, 4, 7), sto=(20, 30, 50), heads=(.25, .5, 1.), mfix=V["mfix"], mvar=V["mvar"], fee=V["fee"], credit=V["credit"])
def plant_b(d, learn=STABLE, over=1., closed=False):
    h = .5 if closed else 1.; t = PASSB * d["peak"] * d["wash"] * d["run"] * h; K = d["cap"] * .92 ** math.log2(learn) * over
    L = [K * ANN, K * d["om"] * h, d["heads"] * 150e3 * h, 0., t * d["kwh"] / 1000 * d["pel"], t * d["gj"] * d["ph"], t * d["sto"], d["mfix"] * h + t * (d["mvar"] + d["fee"])]
    return L, t * (1 - d["kwh"] / 1000 * d["cel"] - d["gj"] * .06 - .01) * (1 - d["credit"])

# ------------------------------------------------ 3. simulation
tri = asu.tri
AKEYS = sorted(asu.spec(asu.P["Qatar"]))
VKEYS = sorted(V) + list(PSITE); BKEYS = sorted(B)
rng = random.Random(SEED); Q = [[rng.random() for _ in range(len(VKEYS) + len(AKEYS) + 3)] for _ in range(N)]
def summary(tot, nets, cs, c0):
    cs.sort(); m = len(cs); return dict(e=sum(tot) / nets, lines=[x / nets for x in tot], net=nets / m, p10=cs[m // 10], p50=cs[m // 2], p90=cs[9 * m // 10], share=sum(c <= .2 * c0 for c in cs) / m)
def sim(s, draws=N, pearl=False, learn=STABLE, over=1., dead=0., pacid=P_ACID, pclose=P_CLOSE, **o):
    r = dict(V); r.update({k: s[k] for k in PSITE}); r.update(o); fs = [(k, tri(r[k])) for k in VKEYS]
    ap = asu.spec(asu.P["Qatar"]); fa = [(k, tri(ap[k])) for k in AKEYS]; nv = len(VKEYS); tot = [0.] * 8; nets = 0.; cs = []
    for q in Q[:draws]:
        d = {k: f(q[i]) for i, (k, f) in enumerate(fs)}; pd = None
        if pearl:
            pd = {k: f(q[nv + i]) for i, (k, f) in enumerate(fa)}; pd["wet"] = q[-1] < asu.P_WET
            for k in ("loc", "pel", "cel", "sto"): pd[k] = d[k]                                   # one site, one price
        L, n = vent(s, d, learn, q[-2] < pclose, (q[-3] < pacid), over, pd)
        if (q[-3] * 7.77) % 1 < dead: L = [L[0]] + [0.] * 7; n = 0.
        for j in range(8): tot[j] += L[j]
        nets += n; cs.append(sum(L) / n if n > 0 else math.inf)
    return summary(tot, nets, cs, s["c0"][0])
def sim_b(draws=N, learn=STABLE, over=1., dead=0., **o):
    r = dict(B); r.update(o); fs = [(k, tri(r[k])) for k in BKEYS]; tot = [0.] * 8; nets = 0.; cs = []
    for q in Q[:draws]:
        L, n = plant_b({k: f(q[i]) for i, (k, f) in enumerate(fs)}, learn, over, q[-2] < .06)
        if (q[-3] * 7.77) % 1 < dead: L = [L[0]] + [0.] * 7; n = 0.
        for j in range(8): tot[j] += L[j]
        nets += n; cs.append(sum(L) / n if n > 0 else math.inf)
    return summary(tot, nets, cs, C0B[0])
UP = ("g", "run", "spare", "gather", "y", "back", "lr", "peak", "wash", "rec", "load", "zlife")       # inputs whose best end is the high one
def point(s, best=False, pearl=False):
    r = dict(V); r.update({k: s[k] for k in PSITE}); pk = lambda rr: {k: (v[1] if not best else v[2] if k in UP else v[0]) for k, v in rr.items()}
    d = pk(r); d["credit"] = 0.; pd = None
    if pearl: pd = pk(asu.spec(asu.P["Qatar"])); pd.update(credit=0., wet=False, load=.95 if best else .90)
    if not best: d["run"] = .85
    L, n = vent(s, d, pearl=pd); return [x / n for x in L]
def point_b(best=False):
    d = {k: (v[1] if not best else v[2] if k in UP else v[0]) for k, v in B.items()}; d["credit"] = 0.; L, n = plant_b(d); return [x / n for x in L]
NEVER = {"vent gas is rich enough and can be tapped": .30, "hosts accept it at a modest charge": .35}; PN = 1 - math.prod(1 - v for v in NEVER.values())

if __name__ == "__main__":
    R = {}
    for k, s in SITES.items(): R[k] = dict(s=s, floor=sum(point(s, True)), w=point(s), c=sim(s), first=sim(s, M, learn=1, over=1.3, dead=.35)["e"])
    s = SITES["Ras Laffan"]; R["Ras Laffan with Pearl"] = dict(s=dict(s, sit="Ras Laffan A and B with Pearl, Qatar"), floor=sum(point(s, True, True)), w=point(s, pearl=True), c=sim(s, pearl=True), first=sim(s, M, pearl=True, learn=1, over=1.3, dead=.35)["e"])
    R["Louisiana"] = dict(s=dict(sit="Blue Point, Ascension Parish, Louisiana", c0=C0B), floor=sum(point_b(True)), w=point_b(), c=sim_b(), first=sim_b(M, learn=1, over=1.3, dead=.35)["e"])
    for k, r in R.items():       # (d): if the stable state never comes, the plant stays at first-plant capital (as asu_s20)
        stuck = sim_b(M, learn=1, over=1.3)["e"] if k == "Louisiana" else sim(r["s"], M, pearl="Pearl" in k, learn=1, over=1.3)["e"]
        r["b"] = sum(r["w"]); r["d"] = (1 - PN) * r["c"]["e"] + PN * stuck
    write("return.csv", ["quantity", "value", "tag"], [["mean depth of the Gulf, m", DEPTH, "S xue"], ["mean wind, m/s", WIND, "A"], ["gas transfer speed, m/day", sig(KGAS), "D"], ["sea CO2 pressure near Qatar, uatm", 458, "X; the air was 412, so this sea gives off CO2"], ["years to fill a CO2 deficit in a mixed Gulf", sig(TEQ), "D on A"]] +
          [[f"filled before the water leaves, if it stays {a} years", sig(b), "D on X"] for a, b in zip(STAY, IN_GULF)] + [["used: back from the air within ten years, low", V["back"][0], "A on D"], ["used, mode", V["back"][1], "A on D"], ["used, high", V["back"][2], "A on D"], ["used if acid is dosed", 0, "D: alkalinity is gone; outside the subject"]])
    T0 = []
    for k, s in SITES.items():
        rel = s["m3"] * 365 * .082 * .8 / 1000; cg = caught(s, MODE); out = cg * liqrec(.65); T0.append([k, sig(s["m3"]), s["units"], sig(rel), sig(rel * .5), sig(cg), sig(out), sig(out * .82), sig(R[k]["c"]["net"])])
    g = 45e6 * .5; rel = g * 365 * .065 * .8 / 1000; T0.append(["all thermal plants on the Gulf, at best", sig(g), "", sig(rel), sig(rel * .5), sig(rel * .4), sig(rel * .4 * liqrec(.65)), sig(rel * .4 * liqrec(.65) * .82), ""])
    write("tonnes.csv", ["place", "distilled_m3_a_day", "distillers", "CO2_released_t_y_at_80pct", "not_already_used", "gathered", "liquefied_and_stored", "returned_from_air", "expected_credited_net_t_y"], T0)
    write("case_b.csv", ["quantity", "value", "tag"], [["oxygen, t a year", sig(O2), "D on X, A"], ["air, million Nm3 a year", sig(AIRB / 1e6), "D"], ["CO2 passing the purifier, t a year", sig(PASSB), "D"], ["peak gas, million Nm3 a year", sig(PEAKN / 1e6), "D on N"], ["nitrogen the ammonia needs, million Nm3 a year", sig(NEEDN / 1e6), "D"], ["peak gas as share of that nitrogen", sig(PEAKN / NEEDN), "D"], ["kWh per t if the nitrogen is compressed from 1 bar anyway", sig(KWHN[0]), "D on A"], ["kWh per t if it would otherwise arrive at 6 bar", sig(KWHN[1]), "D on A"]])
    write("inputs.csv", ["input", "case", "low", "mode", "high", "source_or_tag"], [[k, "A"] + [sig(x) for x in v] + [SRC[k]] for k, v in V.items()] + [[k, n] + [sig(x) for x in s[k]] + [{"sto": "A: no store found" if n == "Jebel Ali" else "N desert_t3", "haul": "A", "cel": "A, N"}.get(k, "A, N asu_s20")] for n, s in SITES.items() for k in PSITE] + [[k, "B"] + [sig(x) for x in v] + [{"peak": "N asu_s20", "kwh": "D ends, A mode; no host pressure is published", "cap": "A, whole change in $"}.get(k, "A, N asu_s20")] for k, v in B.items()] +
          [["chance acid is dosed after all", "A", "", P_ACID, "", "A"], ["chance the host closes at half life", "A", "", P_CLOSE, "", "A: thermal plants are being replaced by membranes"]] + [["chance never: " + k, "all", "", v, "", "A"] for k, v in NEVER.items()])
    write("budget.csv", ["line"] + [f"{k} {x}" for k in R for x in ("works", "expected")], [[NL[j]] + [sig(v) for r in R.values() for v in (r["w"][j], r["c"]["lines"][j])] for j in range(8)] + [["TOTAL"] + [sig(v) for r in R.values() for v in (r["b"], r["c"]["e"])]])
    write("spread.csv", ["place", "steady_expected", "p10", "median", "p90", "share_of_draws_within_20pct"], [[k] + [sig(r["c"][x]) for x in ("e", "p10", "p50", "p90", "share")] for k, r in R.items()])
    T = []; one = (1., 1., 1.)
    for k, s in SITES.items():
        t = lambda lab, **o: T.append([k, lab] + (lambda e: [sig(e), sig(e / s["c0"][0]), "yes" if e <= .2 * s["c0"][0] else "no"])(sim(s, M, **o)["e"]))
        t("base, first 40,000 draws"); t("all vent gas is spare", spare=one); t("every stored tonne counted as air removal", back=one, pacid=0.); t("vents hold 90 % CO2", y=(.9,) * 3); t("vents hold 50 % CO2", y=(.5,) * 3); t("no early closure", pclose=0.); t("gathering free", unit=(0, 0, 0)); t("all equipment free", over=0.); t("host fee $25", fee=(25, 25, 25)); t("transport and storage free", sto=(0, 0, 0), haul=(0, 0, 0))
        o = dict(spare=one); t("stacked: all gas spare", **o); o.update(y=(.9,) * 3, gather=(.95,) * 3); t("stacked: + 90 % CO2, 95 % gathered", **o); o.update(pclose=0., pacid=0., fee=(0, 0, 0), credit=(0, 0, 0)); t("stacked: + no closure, fee, acid or credit loss", **o); o.update(sto=(12, 24, 35), haul=(0, 0, 0)); t("stacked: + store next door at the Ras Laffan price", **o); o.update(unit=(.2e6,) * 3); t("stacked: + gathering at its low price", **o)
    s = SITES["Ras Laffan"]; e = sim(s, M, pearl=True, spare=one)["e"]; T.append(["Ras Laffan with Pearl", "all vent gas is spare", sig(e), sig(e / 549), "no" if e > 109.8 else "yes"])
    e = sim(s, M, pearl=True, over=0.)["e"]; T.append(["Ras Laffan with Pearl", "all equipment free", sig(e), sig(e / 549), "no" if e > 109.8 else "yes"])
    e = sim(s, M, pearl=True, spare=one, back=one, pacid=0.)["e"]; T.append(["Ras Laffan with Pearl", "all vent gas spare and every stored tonne counted", sig(e), sig(e / 549), "no" if e > 109.8 else "yes"])
    for lab, o in (("base, first 40,000 draws", {}), ("if the host nitrogen leaves near 1 bar: 265-900 kWh, mode 400 (A)", dict(kwh=(KWHN[0], 400., 900.))), ("nitrogen compressed from 1 bar anyway", dict(kwh=(KWHN[0],) * 3)), ("nitrogen would arrive at 6 bar", dict(kwh=(KWHN[1],) * 3)), ("change costs $1M", dict(cap=(1e6,) * 3)), ("equipment free", dict(cap=(0, 0, 0))), ("equipment and staff free, low power", dict(cap=(0, 0, 0), heads=(0, 0, 0), kwh=(KWHN[0],) * 3)), ("the same, no fixed monitoring or host fee", dict(cap=(0, 0, 0), heads=(0, 0, 0), kwh=(KWHN[0],) * 3, mfix=(0, 0, 0), fee=(0, 0, 0)))):
        e = sim_b(M, **o)["e"]; T.append(["Louisiana", lab, sig(e), sig(e / C0B[0]), "yes" if e <= .2 * C0B[0] else "no"])
    write("tests.csv", ["place", "case", "steady_expected", "ratio", "within_20pct"], T)
    hdr = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","); rat = []; led = []
    for k, r in R.items():
        c = r["s"]["c0"][0]; e = r["c"]["e"]; yn = lambda x: "yes" if x <= .2 * c else "no"; big = NL[max(range(8), key=lambda j: r["c"]["lines"][j])]
        des = "purifier swept by nitrogen compressed anyway, peak to the ammonia plant's CO2 wash" if k == "Louisiana" else "spare vent gas of flash distillers, liquefied" + (", with the oxygen plants' peak gas" if "Pearl" in k else "")
        rat.append([k, r["s"]["sit"], "A", sig(c), sig(.2 * c), des, f"{STABLE} sites" + (f" and {asu.STABLE} oxygen plants" if "Pearl" in k else ""), sig(r["floor"]), sig(r["b"]), sig(e), sig(r["d"]), sig(PN, 2), sig(r["first"])] + [sig(x / c) for x in (r["floor"], r["b"], e, r["d"])] + [yn(e), yn(r["d"]), sig(r["c"]["net"], 2), big])
        for v, x, lo in (("current cost (T3)", c, r["s"]["c0"][1]), ("floor (T3)", r["floor"], r["floor"]), ("if it works (T3)", r["b"], r["floor"]), ("steady expected (S20)", e, r["c"]["p10"]), ("expected (E20)", r["d"], r["c"]["p10"])):
            led.append(["vented_s20 " + k, v, "sibling baseline" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(x), sig(lo), "A", sig(r["c"]["net"] / 1e6, 2), "capital, upkeep, staff, power, heat, liquefying, transport, storage, monitoring, host fee, share back from the air, net factor", ("PAPER CASE: " if x <= 100 else "") + "host consent, permits, a store that accepts the stream", big, "halle;scale_table;dor;xue;asu_s20", "D"])
    write("ratios.csv", hdr, rat); write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    for f in ("return.csv", "tonnes.csv", "case_b.csv", "budget.csv", "spread.csv", "tests.csv", "ratios.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())
