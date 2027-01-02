#!/usr/bin/env python3
"""Third design for air capture beside geothermal stations on basalt (Iceland; Kenyan Rift): iceland_s20 with one unit per
steam field and part of the equipment bought as Chinese-made goods. AI desk model; nothing measured. Standard library,
deterministic (random.Random(20261231), 200,000 draws). 2025 USD per net tonne, class A, 7.5 %.
Physics, prices, risks and the capture plant are imported from ../iceland_s20 (its output goes to a temporary directory).
Tags: S source opened, U search summary, N sibling note, D derived, A judged."""
import csv, math, os, random, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.path.abspath(os.environ.get("ROUTES", os.path.join(HERE, "..")))
os.environ["ROUTES"] = ROUTES
def load_base():
    src = open(os.path.join(ROUTES, "iceland_s20", "iceland_s20.py"), encoding="utf-8").read()
    src = src[:src.index("\nR = {}\n")]
    tmp = tempfile.mkdtemp(); ns = {"__name__": "sibling", "__file__": os.path.join(tmp, "iceland_s20.py")}
    exec(compile(src, "iceland_s20", "exec"), ns); shutil.rmtree(tmp); return ns
B = load_base()
sig, ANN, Q, KEYS, C0, PN, FALL, N = B["sig"], B["ANN"], B["Q"], B["KEYS"], B["C0"], B["PN"], B["FALL"], B["N"]
SITES = ("Iceland", "Kenya"); STABLE = 100
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ---------------- the three changes
SIZE = {"Iceland": .17, "Kenya": .22}                      # Mt/y nameplate, set by tower air (iceland_s20 supply.csv) [D on N]
FAC = (.648, .825, 1.02)                                   # installed-cost factor, factory goods (N texas_s20, from combo_t3) [A]
P_NOFAC = .30                                              # saving does not appear (N texas_s20) [A]
GOODS = ("release", "compressor", "heat link", "packed cells")
PIPES = (0., 25., 75.)                                     # extra field ducts and pipes, $ per t/y, does not learn [A]
OUT = (0., .02, .08)                                       # output lost to having one train instead of several [A]
rng = random.Random(B["SEED"]); X = [(rng.random(), rng.random(), rng.random()) for _ in range(N)]
inv = {k: B["tri_arr"](v) for k, v in (("fac", FAC), ("pipes", PIPES), ("out", OUT))}

def today(site, size, fac, pipes, cells=None, base=None):
    t = dict(base or B["TODAY"]); x = size / .1
    if cells is not None: t["packed cells"] = cells
    for k in ("release", "compressor", "heat link"): t[k] *= x ** -.35
    for k in GOODS: t[k] *= fac
    t["pipes"] = pipes
    return t

def sim(site, /, size=None, draws=N, factory=True, facfix=None, cells=None, pipes=None, outage=True, n=STABLE,
        pclose=None, pclog=None, first=False, base=None, **o):
    size = SIZE[site] if size is None else size
    pclose = B["P_CLOSE"] if pclose is None else pclose; pclog = B["P_CLOG"] if pclog is None else pclog
    fs = [(k, B["tri_arr"](B["spec"](site, **o)[k])) for k in KEYS]
    sx = (size / .1) ** -.7; ov = B["tri_arr"]((1., 1.4, 2.5))
    tot = [0.] * 8; nets = 0.; cs = []
    for q, x in zip(Q[:draws], X):
        d = {k: f(q[i]) for i, (k, f) in enumerate(fs)}
        d["staff"] *= sx
        fac = 1.
        if facfix is not None: fac = facfix
        elif factory and x[0] >= P_NOFAC: fac = inv["fac"]((x[0] - P_NOFAC) / (1 - P_NOFAC))
        pp = inv["pipes"](x[1]) if pipes is None else pipes
        if outage: d["u"] = d["u"] - inv["out"](x[2])
        over = 1.
        if first: d["lr"] = 0.; over = ov(q[KEYS.index("price")])
        L, net = B["plant"](site, d, 1 if first else n, today(site, size, fac, pp, cells, base), q[-1] < pclose, q[-2] < pclog, over)
        if first and q[-3] < 1 - (1 - .40) * (1 - .15): L = [L[0]] + [0.] * 7; net = 0.
        for j in range(8): tot[j] += L[j]
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
    cs.sort(); m = len(cs)
    return dict(net=nets / m, e=sum(tot) / nets, lines=[t / nets for t in tot], p10=cs[m // 10], p50=cs[m // 2],
                p90=cs[9 * m // 10], share=sum(c <= .2 * C0[site] for c in cs) / m)

def works(site, size=None, fac=FAC[1], cells=None, pipes=PIPES[1], **o):
    size = SIZE[site] if size is None else size
    d = {k: v[1] for k, v in B["spec"](site).items()}; d.update(u=.90, credit=0., hostfee=4.); d.update(o)
    d["staff"] *= (size / .1) ** -.7
    L, net = B["plant"](site, d, STABLE, today(site, size, fac, pipes, cells))
    return [v / net for v in L], net

# checker: tags of the inherited inputs (meaning of each name: ../iceland_s20/inputs.csv); none is measured at an air-capture plant
TAG = {k: "[A]" for k in ("price", "lr", "om", "kg", "usdkg", "life", "heat", "mrv", "credit", "site", "hostfee", "clog", "pheat", "sto", "carbon", "staff")}
TAG.update(u="[A], set near two flue-gas plants", el="[D] on [A]", pel="[A] on search summaries")

def main():
    NL = B["NL"]; R = {}
    first_n = 50_000
    for s in SITES:
        w, net_w = works(s); c = sim(s)
        f = sum(B["geo"]["commodity_floor"](s))
        first = sim(s, draws=first_n, first=True, factory=True, u=(.2, .5, .85), price=(1, 1, 1))
        base = B["sim"](s)
        tyr = int(float(sig(SIZE[s] * 1e6 * c["net"])))      # checker: one unit per field times its own mean net output (was the tower-air limit, 130,000 and 177,000)
        R[s] = dict(floor=f, w=w, b=sum(w), c=c, d=(1 - PN) * c["e"] + PN * FALL[s], first=first, base=base, t=tyr)
    share = (.30, .10, .09, .14, .08, .12, .13, .04)
    rows = []
    for j in range(8):
        a = share[j] * .2 * C0["Iceland"]
        rows.append([NL[j], sig(a), sig(R["Iceland"]["base"]["lines"][j]), sig(R["Iceland"]["w"][j]), sig(R["Iceland"]["c"]["lines"][j]),
                     sig(R["Iceland"]["c"]["lines"][j] - a), sig(R["Kenya"]["base"]["lines"][j]), sig(R["Kenya"]["w"][j]), sig(R["Kenya"]["c"]["lines"][j])])
    rows.append(["TOTAL", sig(.2 * C0["Iceland"]), sig(R["Iceland"]["base"]["e"]), sig(R["Iceland"]["b"]), sig(R["Iceland"]["c"]["e"]),
                 sig(R["Iceland"]["c"]["e"] - .2 * C0["Iceland"]), sig(R["Kenya"]["base"]["e"]), sig(R["Kenya"]["b"]), sig(R["Kenya"]["c"]["e"])])
    write("budget.csv", ["line", "allowed_Iceland", "iceland_s20_expected_Iceland", "works_Iceland", "expected_Iceland", "gap_Iceland",
                         "iceland_s20_expected_Kenya", "works_Kenya", "expected_Kenya"], rows)
    hdr = ("situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,"
           "steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,"
           "ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit").split(",")
    rat, led, spread = [], [], []
    led_h = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
             "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
    C = {r["situation"]: r for r in csv.DictReader(open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline=""))}
    for s in SITES:
        r = R[s]; c0 = C0[s]; yn = lambda v: "yes" if v <= .2 * c0 else "no"
        rat.append([s + ": geothermal heat beside basalt", B["PLACE"][s], "A", sig(c0), sig(.2 * c0),
                    "one %.2f Mt/y plume-fed amino-acid unit per field, part bought as Chinese goods" % SIZE[s], STABLE, sig(r["floor"]), sig(r["b"]),
                    sig(r["c"]["e"]), sig(r["d"]), sig(PN, 2), sig(r["first"]["e"]), sig(r["floor"] / c0, 2), sig(r["b"] / c0, 3),
                    sig(r["c"]["e"] / c0, 3), sig(r["d"] / c0, 3), yn(r["c"]["e"]), yn(r["d"]), r["t"],
                    "equipment capital with upkeep; then sorbent loss (tonnes: one unit per field; needs turbine steam and new permits)"])
        for v, x, lo in (("current cost (T3)", c0, float(C[s.lower()]["C0_low"])), ("floor (T3)", r["floor"], r["floor"]),
                         ("if it works (T3): after 100 plants", r["b"], r["floor"]), ("steady expected (S20)", r["c"]["e"], r["c"]["p10"]),
                         ("expected (E20)", r["d"], r["c"]["p10"]), ("expected (E20): first plant", r["first"]["e"], r["first"]["p10"])):
            led.append(["iceland3_s20 " + s, v, "sibling baseline (routes/baseline_t3)" if v[:3] == "cur" else "AI calculation", 2025, "", "",
                        sig(x), sig(lo), "A", sig(r["t"] / 1e6, 2), "capital, upkeep, staff, sorbent, packing, power, heat, storage, wells, monitoring, host fee, pipes, net factor",
                        ("PAPER CASE: " if x <= 100 else "") + ("audited cost" if v[:3] == "cur" else "no such plant; permits, land, grid link"),
                        "equipment capital; sorbent loss", "iceland_s20;texas_s20;longdong", "D"])
        spread.append([s, sig(r["c"]["e"]), sig(r["c"]["p10"]), sig(r["c"]["p50"]), sig(r["c"]["p90"]), sig(r["c"]["share"], 2)])
    write("ratios.csv", hdr, rat); write("ledger.csv", led_h, led)
    write("spread.csv", ["place", "steady_expected", "p10", "median", "p90", "share_of_draws_at_or_below_20pct"], spread)
    # ---------------- tests
    M = 50_000; tests = []; DR = []
    G = dict(price=(.9, 1., 1.15), u=(.75, .87, .93), kg=(1, 4, 7), heat=(2., 2.8, 3.5), credit=(0., .03, .07), site=(.9, 1., 1.2), lr=(.079, .08, .081))   # iceland_s20 GATE
    st = dict(pclose=.03, pclog=.15, **G)
    for s in SITES:
        def t(lab, e): tests.append([s, lab, sig(e), sig(e / C0[s], 3)])
        k = lambda **a: sim(s, draws=M, **a)["e"]
        t("design as stated (first 50,000 draws)", k())
        t("step 1: larger unit only", k(factory=False, pipes=0., outage=False))
        t("no factory goods (larger unit with pipes and single-train outage)", k(factory=False))
        t("factory saving certain at the central factor", k(facfix=FAC[1]))
        t("factor from Longdong-type price: half the goods, China at 0.65 of the price, 12 % freight", k(facfix=.5 + .5 * .65 * 1.12))
        t("0.1 Mt unit with factory goods", k(size=.1, pipes=0., outage=False))
        t("no extra pipes", k(pipes=0.))
        t("pipes at $150 per t/y", k(pipes=150.))
        t("packed cells bought as catalogue goods, $150 per t/y before factor", k(cells=150.))
        t("packed cells at $100 per t/y before factor", k(cells=100.))
        t("packed cells at $400 per t/y (slower uptake)", k(cells=400.))
        t("sorbent loss 4 kg, never more (not claimed)", k(kg=(4, 4, 4)))
        t("sorbent loss 2 kg (no measured source: not claimed)", k(kg=(2, 2, 2)))
        t("sorbent loss 1 kg", k(kg=(1, 1, 1)))
        t("heat 4.2 MWh at its mode", k(heat=(2., 4.2, 6.)))
        t("capital falls 5 % a doubling", k(lr=(.02, .05, .08)))
        t("all iceland_s20 demonstration gates met", k(**st))
        st2 = dict(st, kg=(1, 1, 1)); t("gates + sorbent 1 kg", k(**st2))
        st3 = dict(st2, heat=(1.5, 1.5, 1.5)); t("gates + sorbent 1 kg + heat 1.5 MWh", k(**st3))
        t("lowest: gates + 1 kg + 1.5 MWh + cells $100 + no pipes + factory certain", k(cells=100., pipes=0., facfix=FAC[0], **st3))
        # checker, 2 January 2027: design changes, not kinder inputs; none is the headline
        gly = dict(usdkg=(1.6, 2.1, 3.2), base=dict(B["TODAY"], **{"sorbent fill": 42.}))      # potassium glycinate: glycine 12,500-15,100 CNY/t [U page], KOH $1/kg [A], freight
        spare = {k: v * (1.15 if k in ("release", "compressor", "heat link") else 1) for k, v in B["TODAY"].items()}
        two = dict(u=(.70, .88, .94), outage=False); pre = dict(kg=(1, 4, 7), heat=(2., 2.8, 3.5), site=(.9, 1., 1.2))
        t("check A: potassium glycinate at $2.1 per kg, same loss, uptake and heat", k(**gly))
        t("check B: two half-size release trains with solvent buffer (+15 % release equipment; output 70 / 88 / 94 %)", k(base=spare, **two))
        t("check C: build only where a pilot showed loss under 7 kg, heat under 3.5 MWh, site factor under 1.2", k(**pre))
        t("check A + B", k(usdkg=gly["usdkg"], base=dict(spare, **{"sorbent fill": 42.}), **two))
        t("check A + B + C", k(usdkg=gly["usdkg"], base=dict(spare, **{"sorbent fill": 42.}), **two, **pre))
        drivers = (("equipment price and learning", dict(price=(1, 1, 1), lr=(.08, .08, .08)), {}), ("output and single train", dict(u=(.9, .9, .9)), dict(outage=False)), ("closures, clogging", {}, dict(pclose=0., pclog=0.)),
                   ("solvent loss, price, packing life", dict(kg=(4, 4, 4), usdkg=(4, 4, 4), life=(12, 12, 12)), {}), ("heat use and price", dict(heat=(2.8,) * 3, pheat=(B["S"][s]["pheat"][1],) * 3), {}),
                   ("power, storage, site", dict(el=(B["IN"]["el"][1],) * 3, pel=(B["S"][s]["pel"][1],) * 3, carbon=(B["S"][s]["carbon"][1],) * 3, sto=(B["S"][s]["sto"][1],) * 3, site=(1, 1, 1)), {}), ("credit shortfall", dict(credit=(0, 0, 0)), {}))
        O, K, prev = {}, {}, k()
        for lab, o, kk in drivers:
            O.update(o); K.update(kk); e = k(**O, **K); DR.append([s, lab, sig(prev - e), sig(e)]); prev = e
        DR.append([s, "rest: upkeep, staff, fees, factory saving, pipes", sig(prev - R[s]["b"]), sig(R[s]["b"])])
        if s == "Iceland":
            mf = P_NOFAC + (1 - P_NOFAC) * sum(FAC) / 3; cc = C0[s] - 612 * (1 - mf)      # today's capital 414 and upkeep 198 [N]
            tests.append([s, "today's plant also buys factory goods: C0, and (c) as a share of it", sig(cc), sig(R[s]["c"]["e"] / cc, 3)])
    write("drivers.csv", ["place", "set_to_its_if_it_works_value_in_turn", "removes_usd", "left_usd"], DR)
    write("tests.csv", ["place", "case", "steady_expected", "ratio"], tests)
    write("inputs.csv", ["input", "low", "mode", "high", "tag"], [
        ["installed-cost factor, factory goods", *FAC, "N texas_s20 [A]"], ["chance the saving does not appear", "", P_NOFAC, "", "N texas_s20 [A]"],
        ["extra field pipes, $ per t/y", *PIPES, "A"], ["single-train outage, share of output", *OUT, "A"],
        ["unit size Iceland, Mt/y", "", SIZE["Iceland"], "", "D on N: tower air"], ["unit size Kenya, Mt/y", "", SIZE["Kenya"], "", "D on N: tower air"],
        ] + [[k, *[sig(x) for x in v], TAG[k]] for k, v in B["IN"].items()] + [[k + " " + s, *[sig(x) for x in B["S"][s][k]], TAG[k]] for s in SITES for k in ("pel", "pheat", "sto", "carbon", "staff")] +
        [["equipment today, $ per t/y: " + k, "", sig(v), "", "[D] on [S] IEAGHG, half judged [A]" if k in ("release", "compressor") else "[A]"] for k, v in B["TODAY"].items()] +
        [["chance of early closure", "", B["P_CLOSE"], "", "[A]"], ["chance of clogging", "", B["P_CLOG"], "", "[A]"], ["chance the stable state never comes", "", sig(PN, 2), "", "[D] on [A]"]])
    # ---------------- contactor per unit of air, and the Texas variant (context)
    air_t = 1 / (B["CO2_KG"] * B["TAKE"]) * 1.0 / 1.2 * 1000 / B["YR"] * 1.0      # m3/s of air per t/y captured
    fan = 1625 + 771; per = 23214 * .000472 / 2 * B["YR"] * .9 / (1000 / (B["CO2_KG"] * 1.2) ) * .5
    keith = 132.8 * 779.5 / 510.1 / .98 * 1.34
    rows = [["air moved per t/y captured (45 % taken), m3/s", sig(air_t), "D"],
            ["farm fan with shutter, $", fan, "S"], ["t/y captured per farm fan (half of free air, 90 % of hours, 50 % taken)", sig(per), "D on A"],
            ["farm fan and shutter, $ per t/y", sig(fan / per), "D"],
            ["cooling-tower air contactor, Keith 2018 nth plant, $ per t/y in 2025 money", sig(keith), "D on S, A"],
            ["kraft paper pad, $ per m3", sig(39 / (60 * 12 * 6 * .0254 ** 3)), "D on S"]]
    barn = (90., 130., 170.); sav = (keith * FAC[1] - barn[1]) * (ANN + .0365) / .9
    rows += [["Texas contactor with barn fans and plastic fill, installed $ per t/y (central)", barn[1], "A"],
             ["Texas saving against the design's contactor, $ per net t", sig(sav), "D on A"],
             ["Texas if it works with that saving (texas_s20 186)", sig(186 - sav), "D on A"],
             ["Texas expected with that saving (texas_s20 258)", sig(258 - sav), "D on A"]]
    ieaghg = (110.1 + 15.7) * 1.5 ** .65 * 1.19                          # capture plus compressor at 1.5 Mt/y, M$ 2025 [D on S]
    rows += [["Longdong reported capital, 1.5 Mt/y, M$ (low end)", 120, "S"], ["Longdong reported capital, M$ (high end)", 160, "S"],
             ["IEAGHG capture and compressor at 1.5 Mt/y, M$ before owner costs", sig(ieaghg), "D on S"],
             ["Longdong / IEAGHG, low (against IEAGHG with owner costs)", sig(120 / ieaghg / 1.43), "D on S"],
             ["Longdong / IEAGHG, high (against IEAGHG equipment only)", sig(160 / ieaghg), "D on S"]]
    write("contactor.csv", ["quantity", "value", "tag"], rows)
    for f in ("budget.csv", "ratios.csv", "spread.csv", "tests.csv", "contactor.csv"):
        print("==", f); print(open(os.path.join(HERE, f)).read())

if __name__ == "__main__":
    main()
