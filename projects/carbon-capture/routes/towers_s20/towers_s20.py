#!/usr/bin/env python3
"""The cooling-tower-exhaust air capture design of ../iceland3_s20 at steam power stations: southwest Wyoming (coal),
River Bend (nuclear, Louisiana) and a hypothetical Korean station. AI desk model; nothing measured. Standard library,
deterministic (random.Random(20261231), 200,000 draws). 2025 USD per net tonne, class A, 7.5 %.
Tags: S source opened, U search summary, N sibling note, D derived, A judged."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.path.abspath(os.environ.get("ROUTES", os.path.join(HERE, "..")))
os.environ["ROUTES"] = ROUTES
def load(note):
    path = os.path.join(ROUTES, note, note + ".py"); ns = {"__name__": "sibling", "__file__": path}
    exec(compile(open(path, encoding="utf-8").read(), note, "exec"), ns); return ns
I3 = load("iceland3_s20"); B = I3["B"]
sig, ANN, N, SEED, IN = B["sig"], B["ANN"], B["N"], B["SEED"], B["IN"]
PN = B["PN"]; CO2_KG, TAKE, YR = B["CO2_KG"], B["TAKE"], B["YR"]
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
with open(os.path.join(ROUTES, "baseline_t3", "common_c0.csv"), newline="") as f: C = {r["situation"]: r for r in csv.DictReader(f)}

STAFF = B["S"]["Iceland"]["staff"]
# place: C0 key, host MWe, heat rejected per MWe, then (low, mode, high) for each input
# checker: as texas_s20, gulf_t3 and cold_wind_t3 do, a mature plant contracts low-carbon power, also for the power lost through steam.
CONTRACT = (.01, .04, .12)                    # t CO2/MWh (N gulf_t3, texas_s20) [A]; Korea takes korea_t3's figure
CLEAN = (86, 107, 120)                        # $/MWh: geothermal contracts Heber 1 (86) and Corsac (107) [S ctvc]; high end [A]
GRID = {"Wyoming": dict(pel=(45, 86, 110), carbon=(.29, .47, .73)), "River Bend": dict(pel=(40, 63, 90), carbon=(.34, .45, .52)),
        "Korea": dict(pel=(75, 128, 150), carbon=(.35, .42, .6))}      # the author's first basis: today's grid carbon and price
P = {
 "Wyoming": dict(c0="wyoming", name="Jim Bridger units 3-4, southwest Wyoming (coal, cooling towers)", mwe=1060, rej=1.3,
    pel=CLEAN, carbon=CONTRACT, sto=(12, 20, 35), host=(.5, .72, .85), life=(8, 13, 25), fossil=(.005, .03, .10)),
 "River Bend": dict(c0="gulf_us", name="River Bend nuclear station, Louisiana (machine cost borrowed from the Gulf coast model)", mwe=967, rej=2.2,
    pel=CLEAN, carbon=CONTRACT, sto=(12, 18, 35), host=(.86, .92, .95), life=(12, 20, 35), fossil=(0., 0., 0.)),
 "Korea": dict(c0="korea", name="hypothetical 1,000 MW Korean coal station with wet towers", mwe=1000, rej=1.3,
    pel=(75, 128, 150), carbon=(.05, .15, .42), sto=(40, 60, 110), host=(.5, .70, .85), life=(8, 14, 25), fossil=(.005, .03, .10)),
}
SHARE = (.13, .15, .20)                       # MWh of power lost per MWh of steam heat at about 120 C (D on N iceland2_s20)
TRAIN = .25                                   # Mt/y nameplate per release train [A]
DUCT_PIPES = (0., 25., 125.)                  # extra ducts and pipes at a large station, $ per t/y [A]
EL_ADD = 45.                                  # extra kWh per t to compress to pipeline pressure instead of 21 bar [A]
DH = 57.                                      # kJ of heat per kg of tower air (N iceland_s20) [A]
for k, v in P.items(): v["C0"] = float(C[v["c0"]]["C0_middle"]); v["C0low"] = float(C[v["c0"]]["C0_low"])

def crf(n, r=.075): return r / (1 - (1 + r) ** -n)
def charge(life): return max(ANN, crf(life) * (1 + B["geo"]["IDC"]))    # host closure limits the capture plant's life
tri = B["tri_arr"]
KEYS = ["price", "lr", "u", "om", "kg", "usdkg", "life", "el", "heat", "mrv", "credit", "site", "hostfee", "clog", "staff",
        "pel", "carbon", "sto", "host", "hlife", "fossil", "share", "fac", "nofac", "pipes", "close", "clogd"]
def draws(n):
    r = random.Random(SEED); a = math.sqrt(.5)
    for _ in range(n):
        q = {k: r.random() for k in KEYS}; z = r.gauss(0, 1)
        for k, s in (("price", 1), ("u", -1), ("kg", 1)): q[k] = B["phi"](a * s * z + a * r.gauss(0, 1))
        yield q
Q = list(draws(N))

def dist(p, over):
    v = p
    d = {k: IN[k] for k in ("price", "lr", "u", "om", "kg", "usdkg", "life", "el", "heat", "mrv", "credit", "site", "hostfee", "clog")}
    d.update(staff=STAFF, pel=v["pel"], carbon=v["carbon"], sto=v["sto"], host=v["host"], hlife=v["life"], fossil=v["fossil"],
             share=SHARE, fac=I3["FAC"], pipes=DUCT_PIPES)
    d["el"] = tuple(x + EL_ADD for x in d["el"])
    d.update(over); return d

def equipment(fac, pipes):
    t = dict(B["TODAY"]); t["compressor"] /= .75                          # full pipeline pressure
    for k in ("release", "compressor", "heat link"): t[k] *= (TRAIN / .1) ** -.35
    for k in I3["GOODS"]: t[k] *= fac
    t["pipes"] = pipes
    return t

def one(d, eq, closed=False, clog=False, n=100):
    f = (1 - d["lr"]) ** math.log2(max(n, 1))
    K = sum(v * (f * d["price"] if k in B["LEARN"] else 1) * (d["site"] if k in ("heat link", "packed cells") else 1) for k, v in eq.items())
    u = d["u"] * d["host"] * (.95 if clog else 1) * (.5 if closed else 1); h = .5 if closed else 1
    staff = d["staff"] * (TRAIN / .1) ** -.7
    lost = d["heat"] * d["share"]                                          # MWh of power per t
    L = [K * charge(d["hlife"]), d["om"] * K * h, staff * h, u * d["kg"] * d["usdkg"] + B["fill"] / d["life"] * h,
         u * d["el"] / 1000 * d["pel"], u * lost * d["pel"], u * (d["sto"] * d["site"] + (d["clog"] if clog else 0)), u * (d["mrv"] + d["hostfee"])]
    net = u * (1 - .05 - (d["el"] / 1000 + lost) * d["carbon"]) * (1 - d["credit"]) * (1 - d["fossil"])
    return L, net

def sim(place, /, draws=N, n=100, pclose=B["P_CLOSE"], pclog=B["P_CLOG"], first=False, factory=True, sto0=False, **over):
    p = P[place]; d0 = dist(p, over); f = {k: tri(v) for k, v in d0.items()}; ov = tri((1., 1.4, 2.5))
    tot = [0.] * 8; nets = 0.; cs = []
    for q in Q[:draws]:
        d = {k: g(q[k]) for k, g in f.items() if k not in ("fac", "pipes")}
        if sto0: d["sto"] = 0.
        fac = 1.
        if factory and q["nofac"] >= I3["P_NOFAC"]: fac = f["fac"](q["fac"])
        eq = equipment(fac, f["pipes"](q["pipes"]))
        if first:
            d["lr"] = 0.; o = ov(q["price"]); eq = {k: v * o for k, v in eq.items()}
        L, net = one(d, eq, q["close"] < pclose, q["clogd"] < pclog, 1 if first else n)
        if first and q["close"] > .51: L = [L[0]] + [0.] * 7; net = 0.          # same first-plant failure share as iceland_s20
        for j in range(8): tot[j] += L[j]
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
    cs.sort(); m = len(cs)
    return dict(e=sum(tot) / nets, lines=[t / nets for t in tot], net=nets / m, p10=cs[m // 10], p90=cs[9 * m // 10],
                share=sum(c <= .2 * p["C0"] for c in cs) / m)

def works(place, sto0=False, **over):
    d = {k: v[1] for k, v in dist(P[place], over).items()}; d.update(u=.90, credit=0., hostfee=4.)
    if sto0: d["sto"] = 0.
    d.update({k: v[1] for k, v in over.items()})
    L, net = one(d, equipment(d["fac"], d["pipes"]))
    return [v / net for v in L], net

def floor(place):
    p = P[place]; u = .94 * p["host"][2]; el = (IN["el"][0] + EL_ADD) / 1000; lost = IN["heat"][0] * SHARE[0]
    cost = 100 * (ANN + .02) + u * (1 * IN["usdkg"][0] + (el + lost) * p["pel"][0] + p["sto"][0] + IN["mrv"][0])
    return cost / (u * (1 - .05 - (el + lost) * p["carbon"][0]))

NL = ("equipment capital", "upkeep", "staff", "sorbent and packing", "electricity", "lost power from steam", "storage", "monitoring and host fee")
def main():
    hdr = ("situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,"
           "steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,"
           "ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit").split(",")
    led_h = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
             "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
    rat, led, bud, sup, tests, spread = [], [], [], [], [], []
    M = 50_000
    for s, p in P.items():
        c0 = p["C0"]; tg = .2 * c0
        w, nw = works(s); c = sim(s); fl = floor(s); first = sim(s, draws=M, first=True, u=(.2, .5, .85), price=(1, 1, 1))
        d = (1 - PN) * c["e"] + PN * max(c0, c["e"])                        # if the stable state never comes, today's machine is bought [A]
        air = p["mwe"] * p["rej"] / DH; gross = p["mwe"] * p["rej"] / DH * 1000 * CO2_KG * TAKE * YR / 1000
        tonnes = int(float(sig(gross * c["net"])))                          # plant sized to full-load tower air; c["net"] is per unit of that size
        yn = lambda v: "yes" if v <= tg else "no"
        rat.append([s, p["name"], "A", sig(c0), sig(tg), "amino-acid cells on tower exhaust, extraction steam, %.2f Mt/y trains" % TRAIN, 100, sig(fl),
                    sig(sum(w)), sig(c["e"]), sig(d), sig(PN, 2), sig(first["e"]), sig(fl / c0, 2), sig(sum(w) / c0, 3), sig(c["e"] / c0, 3), sig(d / c0, 3),
                    yn(c["e"]), yn(d), tonnes, "equipment capital on a host that closes; sorbent loss; lost power"])
        for j in range(8): bud.append([s, NL[j], sig(w[j]), sig(c["lines"][j])])
        bud.append([s, "TOTAL", sig(sum(w)), sig(c["e"])])
        spread.append([s, sig(c["e"]), sig(c["p10"]), sig(c["p90"]), sig(c["share"], 2), sig(c["net"], 3), sig(nw, 3)])
        sup.append([s, p["mwe"], sig(p["mwe"] * p["rej"]), sig(air), sig(air * 1000 * CO2_KG * YR / 1000), sig(gross), tonnes])
        for v, x, lo in (("current cost (T3)", c0, p["C0low"]), ("floor (T3)", fl, fl), ("if it works (T3): after 100 plants", sum(w), fl),
                         ("steady expected (S20)", c["e"], c["p10"]), ("expected (E20)", d, c["p10"]), ("expected (E20): first plant", first["e"], c["e"])):
            led.append(["towers_s20 " + s, v, "sibling baseline (routes/baseline_t3)" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(x), sig(lo), "A",
                        sig(tonnes / 1e6, 2), "capital, upkeep, staff, sorbent, power, lost power, storage, monitoring, carbon of power, chimney CO2",
                        ("PAPER CASE: " if x <= 100 else "") + ("audited cost" if v[:3] == "cur" else "no such plant; host consent, permits, store"),
                        "equipment capital; host life", "iceland3_s20;clean_price;egrid;eia;sager", "D"])
        def t(lab, e): tests.append([s, lab, sig(e), sig(e / c0, 3)])
        k = lambda **a: sim(s, draws=M, **a)["e"]
        t("design (first 50,000 draws)", k())
        t("storage free", k(sto0=True))
        t("storage free, if it works", sum(works(s, sto0=True)[0]))
        t("no closure limit: capital charge as the conventions", k(hlife=(200, 200, 200)))
        t("station always running", k(host=(1, 1, 1)))
        t("no closure limit and station always running", k(hlife=(200,) * 3, host=(1, 1, 1)))
        t("lost power free", k(share=(0, 0, 0)))
        g = GRID[s]
        t("author's first basis: today's grid carbon, local industrial price", k(**g))
        t("author's first basis, if it works", sum(works(s, **g)[0]))
        t("grid carbon at its high end, local price", k(pel=g["pel"], carbon=(g["carbon"][2],) * 3))
        t("contracted low-carbon power at the local industrial price", k(pel=g["pel"]))
        t("same, if it works", sum(works(s, pel=g["pel"])[0]))
        t("carbon of bought power as in today's cost (0.02 / 0.10 / 0.37)", k(carbon=(.02, .10, .37)))
        t("no closure limit, always running, 1 kg of solvent", k(hlife=(200,) * 3, host=(1, 1, 1), kg=(1, 1, 1)))
        t("power at the low price", k(pel=(P[s]["pel"][0],) * 3))
        t("no chimney CO2", k(fossil=(0, 0, 0)))
        t("no factory goods", k(factory=False))
        t("sorbent loss 1 kg", k(kg=(1, 1, 1)))
        t("near an earlier rough sum: no carbon on power, local price, no closure, full hours, no chimney CO2", k(pel=g["pel"], carbon=(0, 0, 0), hlife=(200,) * 3, host=(1, 1, 1), fossil=(0, 0, 0)))
        t("all favorable at once (not a result): no closure, full hours, gates, 1 kg", k(hlife=(200,) * 3, host=(1, 1, 1), kg=(1, 1, 1), heat=(1.5,) * 3, u=(.9,) * 3, credit=(0,) * 3, pclose=0, pclog=0))
    write("ratios.csv", hdr, rat); write("ledger.csv", led_h, led)
    write("budget.csv", ["place", "line", "if_it_works", "steady_expected"], bud)
    write("spread.csv", ["place", "steady_expected", "p10", "p90", "share_of_draws_at_or_below_20pct", "net_t_per_t_of_size_expected", "net_if_works"], spread)
    write("supply.csv", ["place", "host_MWe", "heat_to_towers_MW", "tower_air_t_per_s", "co2_in_air_t_per_y_full_load", "capture_at_45pct_t_per_y_full_load", "net_t_per_y_expected"], sup)
    write("tests.csv", ["place", "case", "cost_usd_per_net_t", "ratio"], tests)
    inp = []
    inp += [[s + " (comparison case)", k, *GRID[s][k], {"pel": "[D] on [S] EIA industrial price, range [A]" if s != "Korea" else "[N] korea_s20", "carbon": "[A] between [S] eGRID2023 total and non-baseload rates" if s != "Korea" else "[A]"}[k]] for s in GRID for k in ("pel", "carbon")]
    for s, p in P.items():
        for k, tag in (("pel", {"Wyoming": "[S] two geothermal contracts at 86 and 107; high end [A]", "River Bend": "[S] two geothermal contracts at 86 and 107, both in the West; high end and transfer to Louisiana [A]", "Korea": "[N] korea_s20 industrial $128, range [A]"}[s]),
                       ("carbon", "[A] (N korea_t3)" if s == "Korea" else "[A] (N gulf_t3, texas_s20)"), ("sto", "[A] on [N] texas_s20, cold_wind_t3, korea_s20"), ("host", "[A] share of time the station's towers run"),
                       ("life", "[A] on [U] closure and licence dates"), ("fossil", "[A] share of captured CO2 that left the station's chimney"), ("mwe", "[U]"), ("rej", "[D] on [S] 3,091 MW of heat licensed" if s == "River Bend" else "[A] MW of heat to towers per MWe")):
            v = p[k]; inp.append([s, k] + ([v[0], v[1], v[2]] if isinstance(v, tuple) else ["", v, ""]) + [tag])
    inp += [["all", "lost power per unit heat", *SHARE, "[D] on [N] iceland2_s20"], ["all", "extra ducts and pipes $ per t/y", *DUCT_PIPES, "[A]"],
            ["all", "extra compression kWh per t", "", EL_ADD, "", "[A]"], ["all", "kJ per kg of tower air", "", DH, "", "[A] (N iceland_s20)"], ["all", "capture share of tower air", "", TAKE, "", "[A] (N iceland_s20)"],
            ["all", "train size Mt/y", "", TRAIN, "", "[A]"], ["all", "factory factor", *I3["FAC"], "[A] (N texas_s20)"]] + [["all", k, *IN[k], "see ../iceland_s20 [A]"] for k in ("price", "lr", "u", "om", "kg", "usdkg", "life", "el", "heat", "mrv", "credit", "site", "hostfee", "clog")] + [["all", "staff $ per t at 0.1 Mt", *STAFF, "[A]"]]
    write("inputs.csv", ["place", "input", "low", "mode", "high", "tag"], inp)
    for f in ("ratios.csv", "budget.csv", "spread.csv", "supply.csv", "tests.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())

if __name__ == "__main__":
    main()
