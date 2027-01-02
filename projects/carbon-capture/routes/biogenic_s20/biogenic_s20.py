#!/usr/bin/env python3
"""What would meet the 20 % target if the subject were widened to plant carbon?

OUTSIDE the study's subject (CO2 captured from ordinary air). Desk model; paper cases except the
running fermentation plants read from ../hub_e20. Run: python3 -I biogenic_s20.py
(an optional argument names the folder that holds hub_e20; default is the parent folder).
Figures per net tonne CO2, 2025 USD: floor; (b) steady if it works (most likely inputs);
(c) steady-state expected (total cost over total net tonnes); (d) (c) counting the chance the
stable state is never reached. Tags: [S] source, [D] derived, [A] assumed.
"""
import csv
import importlib.util
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261231
N = 200000
EURUSD = 1.10            # [A] dollars per euro, as in sibling notes
CO2_PER_C = 44.0 / 12.0  # [D]
GWP_CH4 = 27.0           # [N] replication/biomass (IPCC AR6, recalled there)
CARBON_DRY_WOOD = 0.50   # [S] Science perspective on Zeng et al.: about 50 %
BASELINE_LEFT = (0.0, 0.03, 0.05)  # [N] replication/biomass: share of residue carbon that would remain anyway
CHAR_YIELD = 0.28        # [A] t char per t dry wood, to charge the same baseline to char

# Current machine cost C0 in each place, routes/baseline_t3/common_c0.csv [N]
C0 = {"Texas": 617, "Louisiana": 623, "Korea": 969, "Canada (Alberta)": 873,
      "Norway": 799, "Kenya": 898}


def tri(r, t):
    lo, mode, hi = t
    return mode if hi == lo else r.triangular(lo, hi, mode)


# ---------------------------------------------------------------- wood burial
# per dry tonne of residue. (low, most likely, high)
COLLECT = {  # roadside or yard residue that has NO other use, collection and loading
    "Texas": (12, 44, 64),             # [A on N] replication/biomass collect+owner, about $12-64
    "Canada (Alberta)": (12, 44, 64),  # [A] same
    "Norway": (25, 60, 100),           # [A]
    "Korea": (40, 80, 145),            # [A] steep forests; top = imported pellet price per tonne
    "Kenya": (15, 30, 60),             # [A]
}
HAUL_MINE = (15, 30, 60)    # [A] longer haul to a mine than replication/biomass's 50 miles
HAUL_CLAY = (7, 16, 25)     # [A on N]
PLACE_MINE = (10, 25, 60)   # [A] down the shaft and stacked
SITE_MINE = (3, 10, 30)     # [A] seals, drainage, permit, closure
BURY_CLAY = (15, 33, 70)    # [A on N] replication/biomass burial line (about $18 a gross tonne CO2)
OVERHEAD = (0.08, 0.15, 0.25)  # [A on N]
MRV = (5, 10, 25)           # [A on N] $ a net tonne, monitoring and registry
EMIT = (0.03, 0.06, 0.12)   # [A] t CO2e a dry tonne: diesel, mine power
CLOSE = (1.00, 1.05, 1.15)  # [A] cost multiplier: outages, early closure, stranded capital
# Decay: share of carbon lost in 1,000 years. "holds" = the site behaves like the good evidence.
DECAY = {
    "mine": {"holds": (0.0, 0.03, 0.12), "fails": (0.20, 0.45, 0.90),
             "p_fail_demonstrated": 0.10, "p_fail_today": 0.30,
             "ch4_share": (0.1, 0.3, 0.5), "ox": (0.0, 0.1, 0.36), "p_breach": 0.05},
    "clay": {"holds": (0.01, 0.05, 0.15), "fails": (0.20, 0.50, 1.00),
             "p_fail_demonstrated": 0.10, "p_fail_today": 0.45,
             "ch4_share": (0.3, 0.5, 0.5), "ox": (0.1, 0.36, 0.6), "p_breach": 0.03},
}  # [A] all; anchors: one log at most 5 % in 3,775 years [S]; lab landfill wood 0-29 % [N]


def wood(place, kind, r, mode="draw", p_fail=None):
    """Return (cost, net t CO2) per dry tonne."""
    d = DECAY[kind]
    if mode == "draw":
        g = lambda t: tri(r, t)
    elif mode == "mode":
        g = lambda t: t[1]
    else:
        g = lambda t: t[0]
    collect = g(COLLECT[place])
    if kind == "mine":
        haul, work = g(HAUL_MINE), g(PLACE_MINE) + g(SITE_MINE)
    else:
        haul, work = g(HAUL_CLAY), g(BURY_CLAY)
    oh = g(OVERHEAD)
    gross = CARBON_DRY_WOOD * CO2_PER_C
    if mode == "draw":
        fail = r.random() < p_fail
        loss = tri(r, d["fails"] if fail else d["holds"])
        ch4, ox, emit = tri(r, d["ch4_share"]), tri(r, d["ox"]), tri(r, EMIT)
        base = tri(r, BASELINE_LEFT)
        breach = 0.5 if r.random() < d["p_breach"] else 0.0
        close = tri(r, CLOSE)
        mrv = tri(r, MRV)
    else:
        i = 1 if mode == "mode" else 0
        loss = d["holds"][i]
        ch4, ox, emit = d["ch4_share"][i], d["ox"][2 - i] if mode == "floor" else d["ox"][1], EMIT[i]
        breach, close, mrv = 0.0, 1.0, MRV[i]
        base = BASELINE_LEFT[i]
    # CO2e of a lost unit of carbon relative to CO2: part leaves as methane
    per_c_ch4 = (1 - ox) * (16.0 / 12.0) * GWP_CH4 + ox * CO2_PER_C
    mult = (1 - ch4) + ch4 * per_c_ch4 / CO2_PER_C
    net = gross * (1 - loss * mult) * (1 - breach * (1 - loss)) - emit - gross * base
    cost = (collect + haul + work) * (1 + oh) * close + mrv * max(net, 0.0)
    return cost, net


# ---------------------------------------------------------------- high-reflectance char
# per tonne of char
CHAR_EUR = {  # production cost, EUR a tonne of char, without heat sales
    "Kenya kiln": (113, 198, 290),     # [S] Kern 2025 Table 2, Sub-Saharan min/median, flame kiln
    "Texas": (317, 420, 631),          # [A on S] North America Pyreg min to median (631)
    "Canada (Alberta)": (317, 420, 631),
    "Korea": (206, 260, 375),          # [A on S] East Asia min to median; middle = residue for crops
    "Norway": (300, 360, 498),         # [A on S] Europe min to median; middle = residue for crops
}
CAPITAL_ADJ_EUR = 13        # [D on A] capital about EUR 60 at 5 % -> 7.5 % over 20 years
CHAR_EXTRA = (30, 60, 120)  # [A] $ a tonne: reflectance assays, spreading, registry
CHAR_C = (0.65, 0.77, 0.82)  # [A] carbon in dry char
SHARE = {"kiln": (0.30, 0.75, 0.90), "plant": (0.50, 0.85, 0.95)}  # [A] share counted at Ro >= 2 %
CHAR_EMIT = {"kiln": (0.10, 0.25, 0.70), "plant": (0.10, 0.30, 0.60)}  # [A] t CO2e a t char
WOOLF_1000 = (0.10, 0.17, 0.24)  # [N] replication/biomass: 17 +/- 7 % left at 1,000 years, 25 C soil
P_REJECT = {"demonstrated": 0.0, "today": 0.35}  # [A] chance the reflectance benchmark is wrong


def char(place, r, mode="draw", evidence="demonstrated"):
    kind = "kiln" if place == "Kenya kiln" else "plant"
    adj = 0 if kind == "kiln" else CAPITAL_ADJ_EUR
    if mode == "draw":
        eur, extra, c = tri(r, CHAR_EUR[place]), tri(r, CHAR_EXTRA), tri(r, CHAR_C)
        share, emit = tri(r, SHARE[kind]), tri(r, CHAR_EMIT[kind])
        if r.random() < P_REJECT[evidence]:
            share = tri(r, WOOLF_1000)
        out = tri(r, (0.70, 0.92, 1.0))  # [A] share of planned output
        cost = (eur + adj) * EURUSD * (1.0 if kind == "kiln" else 0.6 + 0.4 / out) + extra
        base = tri(r, BASELINE_LEFT)
    else:
        i = 1 if mode == "mode" else 0
        eur, extra = CHAR_EUR[place][i], CHAR_EXTRA[i]
        c = CHAR_C[1] if mode == "mode" else CHAR_C[2]
        share = SHARE[kind][1 if mode == "mode" else 2]
        emit = CHAR_EMIT[kind][i]
        cost = (eur + adj) * EURUSD + extra
        base = BASELINE_LEFT[i]
    anyway = base * CARBON_DRY_WOOD * CO2_PER_C / CHAR_YIELD
    return cost, c * CO2_PER_C * share - emit - anyway


# ---------------------------------------------------------------- pulp mill CO2 to storage
# $ a tonne captured with compression, 2025 $ [D on S]. EUR of the source year x 1.10 x cost index:
#   IEAGHG 2016/10 Table 17 scenario 1 (no credits), pulp mill, large streams: EUR 62-65 less EUR 10
#   transport and storage = 52-55 (4Q 2015) x 1.10 x 1.38 = 79-83; integrated mill, Table 18:
#   EUR 82-88 per tonne AVOIDED; Table 9 gives tonnes captured and avoided (1.848 / 1.662, 2.433 /
#   1.997), so EUR 73-74 per tonne captured, less 10 = 63-64 -> 95-97. (At the pulp mill the two are equal, Table 8.) Chalmers 2018: EUR 41 / 56 x 1.10 x 1.33 = 60 / 82.
#   Chalmers 2024 (AMP/PZ, mature cost factors): EUR 36 (2020) x 1.10 x 1.33 = 53.
CAPTURE_MARKET = (50, 80, 125)      # ends [A]
CAPTURE_INTEGRATED = (60, 96, 155)  # ends [A]; Korea's only kraft mill also makes paper on site
STORE = {  # transport and storage, $ a stored tonne
    "Louisiana": (12, 25, 50),         # [A on N] saline store near Gulf mills
    "Canada (Alberta)": (20, 35, 70),  # [A]
    "Korea, hub": (30, 60, 100),       # [N] korea_s20: a shared Korean store that does not exist
    "Korea, shipped": (65, 145, 225),  # [N] korea_s20: liquid CO2 shipped abroad, no Korean quote
    "Norway": (50, 65, 110),           # [A on N] Northern Lights without the 80 % capital grant
}
PULP_NET = (0.80, 0.90, 0.97)  # [A] net of energy and chain emissions, per stored tonne


def pulp(place, r, mode="draw"):
    capture = CAPTURE_INTEGRATED if place.startswith("Korea") else CAPTURE_MARKET
    if mode == "draw":
        cap, st, net = tri(r, capture), tri(r, STORE[place]), tri(r, PULP_NET)
        price, out = tri(r, (0.8, 1.0, 1.5)), tri(r, (0.70, 0.92, 1.0))  # [A]
        cost = cap * (0.5 * price + 0.5 / out) + st + 3
    else:
        i = 1 if mode == "mode" else 0
        cap, st = capture[i], STORE[place][i]
        net = PULP_NET[1] if mode == "mode" else PULP_NET[2]
        cost = cap + st + 3
    return cost, net


def expected(fn):
    r = random.Random(SEED)
    cost = net = 0.0
    fail = 0
    for _ in range(N):
        c, n = fn(r)
        cost += c
        net += n
        fail += n <= 0
    return (cost / net if net > 0 else float("inf")), fail / N


def ratio_of(fn_mode):
    c, n = fn_mode
    return c / n


def fmt(x):
    return "" if x is None else ("no net removal" if x == float("inf") else "%.0f" % x)


def rat(x, c0):
    return "" if x is None else ("" if x == float("inf") else "%.3f" % (x / c0))


def hub_values():
    """Running, documented fermentation plants from ../hub_e20 (their expected values).
    Row 6 is the same Nebraska plants as 1e at a lower power price: counting both is double counting."""
    routes = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
    path = os.path.join(routes, "hub_e20", "options.csv")
    with open(path, newline="") as f:
        rows = [x for x in csv.DictReader(f) if x["key"] in ("1a", "1b", "1c", "1e")]
    w = [float(x["mean_net_mt_per_yr"]) for x in rows]
    mean = sum(float(x["expected_usd_per_net_t"]) * a for x, a in zip(rows, w)) / sum(w)
    med = sum(float(x["median"]) * a for x, a in zip(rows, w)) / sum(w)
    return mean, med


MGAL = 3.785  # million litres in a million US gallons


DEEP = 8750 / 7200  # [D on S] Texas tracker: injection interval 8,100-9,400 ft; the model's well is 7,200 ft deep


def own_size(mgal_list, fee=None, depth=0.7):
    """hub_e20's engineering-curve model at a plant's own size, mean inputs, 90 % of CO2 caught.
    fee None: own well. Returns (cost at mean inputs, cost at floor inputs, tonnes a year stored)."""
    routes = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
    spec = importlib.util.spec_from_file_location("hub_e20", os.path.join(routes, "hub_e20", "hub_e20.py"))
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    m = h.mean_world(random.Random(SEED))
    tot = flo = net = q_all = 0.0
    for g in mgal_list:
        q = g * h.T_PER_MMGAL * 0.9
        lines, n = h.generic(m, q, depth=depth, fee=None if fee is None else m["fee"])
        fl, fn = h.generic(m, q, floor=True, price=45, R=1.0, inj=2.0, depth=.6)
        tot += sum(lines)
        flo += sum(fl) / fn * n
        net += n
        q_all += q
    return tot / net, flo / net, q_all


def planned_texas(tonnes=350000, km=115):
    """Two plants, one deep well at Hereford, a 6-inch pipe from Plainview. 350,000 t a year [S, a
    directory]; distance [D, about 95 km straight x 1.2]; pipe upkeep 1.5 % a year [A]."""
    routes = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
    spec = importlib.util.spec_from_file_location("hub_e20", os.path.join(routes, "hub_e20", "hub_e20.py"))
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    m = h.mean_world(random.Random(SEED))
    lines, n = h.generic(m, tonnes, depth=DEEP, plants=2)
    pipe = km / 1.609 * 6 * m["pipe"] * h.cap25(2017) * (h.CHG + 0.015)
    return (sum(lines) + pipe) / n


def main():
    rows, extra = [], []

    def add(route, place, c0place, design, floor, b, c, d, p_never, plants, tonnes, limit,
            c_today=None, fail=None, paper=True):
        rows.append(dict(route=route, place=place, c0=C0[c0place], design=design, floor=floor,
                         b=b, c=c, d=d, p_never=p_never, plants=plants, tonnes=tonnes,
                         limit=limit, c_today=c_today, fail=fail, paper=paper))

    mean, med = hub_values()
    add("1 fermentation CO2 stored", "US plants running today (none in Texas), against a Texas machine", "Texas",
        "tonne-weighted average of Red Trail and Blue Flint (North Dakota), Decatur (Illinois), Nebraska pipeline plants",
        36, med, mean, mean, 0.0, "running (4 plants or groups)",
        "about 2.3 Mt a year at these plants [N, A]; none of it in Texas",
        "two thirds are Nebraska plants whose fee and tonnage are assumed", paper=False)
    v = planned_texas()
    add("1 fermentation CO2, model at the plant's size", "Texas, the one store applied for", "Texas",
        "Hereford and Plainview plants, 350,000 t a year, one well at 8,750 ft, 115 km pipe; mean inputs",
        None, None, v, v, 0.0, "running technology; not built",
        "0.35 Mt a year planned (a directory's figure), permit under review; none stored today", "permit")
    for place, c0place, design, sizes, fee, up, note in (
            ("Texas, three large plants at own size", "Texas", "own well", (120, 130, 130), None, 0,
             "Hereford (two plants) and Plainview"),
            ("Texas, smallest plant at own size", "Texas", "own well", (45,), None, 0, "Levelland"),
            ("Alberta, the one ethanol plant, own well", "Canada (Alberta)", "own well", (45 / MGAL,),
             None, 10, "Red Deer, 45 million litres a year"),
            ("Alberta, the one ethanol plant, shared store", "Canada (Alberta)",
             "pipe and someone else's store at hub_e20's assumed fee ($27), no taker or price found",
             (45 / MGAL,), True, 10, "Red Deer, 45 million litres a year")):
        v, fl, q = own_size(sizes, fee, DEEP if c0place == "Texas" else 0.7)
        add("1 fermentation CO2, model at the plant's size", place, c0place, design + "; mean inputs",
            None if fee else fl + up, None, v + up, v + up, 0.0, "running technology",
            "%.2f Mt a year at 90 %% capture (%s); a ceiling, not a supply" % (q / 1e6, note), "size of the plant; permit")
    for place in ("Louisiana", "Canada (Alberta)", "Korea, hub", "Korea, shipped", "Norway"):
        fn = lambda r, p=place: pulp(p, r)
        c, _ = expected(fn)
        p_never, s = 0.10, 0.2  # [A]
        d = c * (1 + p_never * s / (1 - p_never))
        if place == "Korea, hub":  # [N] korea_s20: no Korean store ever opens, chance 0.5; then it ships
            ship = expected(lambda r: pulp("Korea, shipped", r))[0]
            d = (0.5 * c + 0.5 * ship) * (1 + p_never * s / (1 - p_never))
            p_never = 1 - 0.9 * 0.5
        elif place == "Korea, shipped":  # [N] shipping chain possible with chance 0.9
            p_never = 1 - 0.9 * 0.9
            d = c * (1 + p_never * s / (1 - p_never))
        add("1 pulp-mill CO2 stored", place, place.split(",")[0], "kraft recovery-boiler CO2, amine, to storage",
            ratio_of(pulp(place, None, "floor")), ratio_of(pulp(place, None, "mode")), c,
            d, p_never, "5-10 mill capture plants [A]",
            "one kraft mill, about 1 Mt a year at most [D on A]; the store does not exist" if place.startswith("Korea")
            else "not established (one announced Gulf project, 3.7 Mt sold over its life, excerpt)",
            "capture plant never built at a mill at scale; storage")
    for kind, label, places in (
            ("mine", "2 wood in a salt or dry mine", ("Texas", "Korea", "Canada (Alberta)", "Norway")),
            ("clay", "2 wood in clay burial or vault",
             ("Texas", "Korea", "Canada (Alberta)", "Norway", "Kenya"))):
        d_ = DECAY[kind]
        for place in places:
            c, fail = expected(lambda r, p=place: wood(p, kind, r, "draw", d_["p_fail_demonstrated"]))
            today, _ = expected(lambda r, p=place: wood(p, kind, r, "draw", d_["p_fail_today"]))
            # chance demonstration fails: from the gap between today's and demonstrated fail shares [A]
            p_never = (d_["p_fail_today"] - d_["p_fail_demonstrated"]) / (1 - d_["p_fail_demonstrated"])
            s = 0.3  # [A] share of a year's spending made before the evidence fails
            add(label, place, place, "residue with no other use, %s" %
                ("stacked in mine voids" if kind == "mine" else "buried under clay"),
                ratio_of(wood(place, kind, None, "floor")), ratio_of(wood(place, kind, None, "mode")),
                c, c * (1 + p_never * s / (1 - p_never)), p_never,
                "about 10 sites followed with buried samples [A]",
                "0.05-0.3 Mt a year per hub; surplus residue not measured [A]",
                "1,000-year decay evidence; residue with no other use", today, fail)
    for place in ("Kenya kiln", "Texas", "Korea", "Canada (Alberta)", "Norway"):
        real = "Kenya" if place == "Kenya kiln" else place
        c, fail = expected(lambda r, p=place: char(p, r))
        today, _ = expected(lambda r, p=place: char(p, r, "draw", "today"))
        p_never, s = P_REJECT["today"], 0.3
        add("3 high-reflectance char", real, real,
            "flame-curtain kilns, char to soil" if place == "Kenya kiln"
            else "continuous pyrolyser, residue, char to soil, no heat sales",
            ratio_of(char(place, None, "floor")), ratio_of(char(place, None, "mode")), c,
            c * (1 + p_never * s / (1 - p_never)), p_never,
            "tens of kiln groups" if place == "Kenya kiln" else "running industry; 3-5 plants here [A]",
            "residue supply not established [A]; one 100,000 t char plant gives about 200,000 t CO2",
            "reflectance as proof of 1,000 years; feed cost; half of the wood's carbon lost",
            today, fail)

    cls = "outside subject (plant carbon)"
    out = lambda n: open(os.path.join(HERE, n), "w", newline="")
    with out("ratios.csv") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,"
                   "plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,"
                   "chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,"
                   "ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,"
                   "net_t_per_year,main_limit".split(","))
        for x in rows:
            w.writerow([("alberta" if "Alberta" in x["place"] else x["place"].split(" ")[0].strip(",").lower()), x["place"], cls, x["c0"],
                        "%.0f" % (0.2 * x["c0"]), x["route"] + ": " + x["design"], x["plants"],
                        fmt(x["floor"]), fmt(x["b"]), fmt(x["c"]), fmt(x["d"]),
                        "%.2f" % x["p_never"], "not estimated", rat(x["floor"], x["c0"]),
                        rat(x["b"], x["c0"]), rat(x["c"], x["c0"]), rat(x["d"], x["c0"]),
                        "outside subject", "outside subject", x["tonnes"], x["limit"]])
    with out("results.csv") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("route,place,target_usd,floor,b,c,c_on_todays_evidence,d,b_pct,c_pct,"
                   "c_today_pct,d_pct,c_arithmetic_at_or_below_target,c_today_at_or_below_target,"
                   "share_draws_no_net_removal".split(","))
        for x in rows:
            t = 0.2 * x["c0"]
            pc = lambda v: "" if v is None or v == float("inf") else "%.0f" % (100 * v / x["c0"])
            yn = lambda v: "" if v is None else ("yes" if v <= t else "no")
            w.writerow([x["route"], x["place"], "%.0f" % t, fmt(x["floor"]), fmt(x["b"]), fmt(x["c"]),
                        fmt(x["c_today"]), fmt(x["d"]), pc(x["b"]), pc(x["c"]), pc(x["c_today"]),
                        pc(x["d"]), yn(x["c"]), yn(x["c_today"]),
                        "" if x["fail"] is None else "%.3f" % x["fail"]])

    # sensitivities of the leading cases: one change each
    def sens(name, fn):
        extra.append((name, expected(fn)[0]))

    base_mine = lambda r: wood("Texas", "mine", r, "draw", 0.10)
    sens("mine Texas, base", base_mine)
    for p in (0.0, 0.30, 0.50):
        sens("mine Texas, share of sites that fail %.2f" % p, lambda r, p=p: wood("Texas", "mine", r, "draw", p))
    for place in ("Texas", "Korea"):
        saved = COLLECT[place]
        COLLECT[place] = tuple(2 * v for v in saved)
        sens("mine %s, residue cost doubled" % place, lambda r, p=place: wood(p, "mine", r, "draw", 0.10))
        COLLECT[place] = saved
    d_ = DECAY["mine"]
    saved = d_["ch4_share"]
    d_["ch4_share"] = (0.5, 0.5, 0.5)
    sens("mine Texas, half of lost carbon as methane", base_mine)
    d_["ch4_share"] = saved
    saved = CHAR_EUR["Korea"]
    CHAR_EUR["Korea"] = (260, 375, 450)
    sens("char Korea, East Asia median with energy crops", lambda r: char("Korea", r))
    CHAR_EUR["Korea"] = saved
    global CAPTURE_MARKET, CAPTURE_INTEGRATED
    km, ki = CAPTURE_MARKET, CAPTURE_INTEGRATED
    CAPTURE_MARKET = CAPTURE_INTEGRATED = (45, 68, 110)
    sens("pulp Alberta, capture as first priced", lambda r: pulp("Canada (Alberta)", r))
    sens("pulp Korea hub, capture as first priced", lambda r: pulp("Korea, hub", r))
    CAPTURE_MARKET = CAPTURE_INTEGRATED = km
    sens("pulp Korea hub, as a mill without a paper plant", lambda r: pulp("Korea, hub", r))
    CAPTURE_MARKET = ki
    sens("pulp Alberta, mill short of steam (integrated-mill capture cost)", lambda r: pulp("Canada (Alberta)", r))
    CAPTURE_MARKET = CAPTURE_INTEGRATED = (50, 96, 130)
    sens("pulp Alberta, mill short of steam, narrower range", lambda r: pulp("Canada (Alberta)", r))
    sens("pulp Korea hub, narrower capture range", lambda r: pulp("Korea, hub", r))
    CAPTURE_MARKET, CAPTURE_INTEGRATED = km, ki
    st = STORE["Canada (Alberta)"]
    STORE["Canada (Alberta)"] = tuple(v + 15 for v in st)
    sens("pulp Alberta, transport and storage $15 dearer", lambda r: pulp("Canada (Alberta)", r))
    STORE["Canada (Alberta)"] = st
    for t in (175000, 350000, 669000):
        extra.append(("Texas store applied for, %d t a year" % t, planned_texas(t)))
    with out("sensitivity.csv") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case", "c_usd_per_net_t"])
        for n, v in extra:
            w.writerow([n, fmt(v)])

    with out("ledger.csv") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,"
                   "net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
                   "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,"
                   "source_keys,tag".split(","))
        keys = {"1": "hub_e20;rfa_plants;cfa_map;ieaghg2016;chalmers539347;chalmers544752;korea_s20", "2": "yao_science;isometric_mine;replication_biomass",
                "3": "kern2025;isometric_soil;replication_biomass"}
        for x in rows:
            k = x["route"][0]
            for variant, val in (("if it works (T3)", x["b"]), ("steady expected (S20)", x["c"]),
                                 ("expected (E20)", x["d"])):
                w.writerow(["biogenic_s20: " + x["route"], "%s: %s, %s" % (variant, x["place"], x["design"]),
                            "model" if x["paper"] else "running plants, transferred", 2025, "", "",
                            fmt(val), fmt(x["floor"]),
                            "A" if k == "1" else "B (1,000 years claimed, not demonstrated)",
                            "", "feed, capture or placing, transport, storage, monitoring, overhead",
                            ("PAPER CASE: outside subject (plant carbon); " if x["paper"] else
                             "outside subject (plant carbon); cost transferred between places; ") + x["tonnes"],
                            x["limit"], keys[k], "D,N,A,S"])


if __name__ == "__main__":
    main()
