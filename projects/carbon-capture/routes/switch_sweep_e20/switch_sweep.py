#!/usr/bin/env python3
"""Systematic sweep of cheap management switches: matrix, floors, and five prices under E20 (CLASS C, decades only).

DESIGNS, stated before the first computation. The five are the lowest floors in the matrix among unpriced switches that
have a published cost AND a published gain and are at least partly removal:
 island    take introduced browsing animals off a dry or Mediterranean-climate island of about 25,000 ha; plant nothing.
 legume    sow Desmanthus into tropical pasture in Queensland, herd kept at its old size.
 budworm   spray young infestations of spruce budworm outside today's programmes; only growth kept counts, not trees saved.
 phosph    one dressing of phosphorus at planting on phosphorus-poor pine land in the US South.
 nofire    pay for fire prevention and fire fighting in Cerrado savanna so that it thickens.
Accounting as in ../switch_south_e20 and ../classc_e20 (restated, because those scripts write files when imported): costs and
tonnes discounted at 7.5 %, 30 years, only carbon still standing at year 30 counts, levy 0.23 USD per discounted tonne. 2025 USD.
Standard library only, deterministic.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
# The matrix: 12 systems x 10 levers, one best switch per cell. Written BEFORE the five prices were computed.
# Each system lists its cells in the order of LEVERS: (status, switch, kind, note, sources)
# status: P priced by an earlier note; F floor computed here from published cost and gain; N a switch, but no published cost or gain read; 0 none found
# kind: removal | avoided | mixed | unclear | -
LEVERS = ["fire timing or exclusion", "grazing or browsing", "water level", "nutrients", "pests and diseases", "competing plants",
          "harvest timing", "species or genotype mix", "predators and other animals", "sediment or flow"]
O = ("0", "none", "-", "", "")
def P(sw, kind, note, src): return ("P", sw, kind, note, src)
def F(sw, kind, note, src): return ("F", sw, kind, note, src)
def N(sw, kind, note, src=""): return ("N", sw, kind, note, src)
MATRIX = {
"savanna": [
  P("burn early in the dry season, cooler", "removal", "expected 38, floor 2.0", "fire_e20"),
  P("planned grazing on communal rangeland", "removal", "expected 54, gain never measured", "classc_e20"),
  N("hold run-off in small earth banks", "removal", "no cost and gain read together"),
  N("phosphorus on poor sown pasture", "removal", "no gain read apart from the legume it feeds"),
  N("control of leaf-cutting ants or termites", "unclear", "no source found"),
  N("remove invasive tall grasses that carry hot fires", "mixed", "mostly keeps trees from burning"),
  N("rest woodland longer between fuelwood cuts", "removal", "wood demand moves elsewhere; no source read"),
  F("sow a deep-rooted legume (Desmanthus) into tropical pasture", "removal", "measured at 12 paired sites", "desmanthus2026;faecal"),
  N("fewer or more elephants and large browsers", "unclear", "sign depends on the place"),
  O],
"tropical moist forest": [
  P("fire breaks so idle grassland returns to forest", "removal", "expected 147", "classc_e20"),
  N("keep cattle out of young regrowth", "removal", "part of paid regrowth (58), not priced alone", "standing_e20"),
  N("block drainage of swamp forest", "avoided", "peat loss avoided; methane"),
  N("nitrogen on forest under 10 years old", "removal", "growth 95% faster on new fallow; no dose, cost or t/ha read; authors advise against fertiliser", "panama_n"),
  O,
  P("cut lianas in logged forest", "removal", "expected 48-59, floor 1.8-2.5", "switch_south_e20"),
  N("longer cutting cycle, lower-impact logging", "avoided", "mostly avoided loss; logging moves", "coverage_e20"),
  N("sow nitrogen-fixing trees among regrowth", "removal", "no gain read for sown legumes; planting 520 or more a hectare", "panama_n"),
  N("bring back large seed-dispersing animals", "removal", "models only; no cost", "defaunation"),
  O],
"dry forest and shrubland": [
  N("keep fire out of regrowing dry forest", "mixed", "no source read for cost and gain together"),
  P("close degraded slopes to livestock (Tigray)", "removal", "expected 59", "forest_design"),
  N("half-moons and bunds that hold rain", "removal", "no carbon rate read"),
  O, O,
  P("cut lianas in dry forest", "removal", "no effect found in dry forest", "switch_south_e20"),
  N("rest coppice longer", "removal", "fuel demand moves elsewhere"),
  P("let stumps regrow on farm land (Sahel)", "removal", "expected 90", "classc_e20"),
  F("take introduced browsers off an island", "removal", "Santa Cruz Island: woody cover up 23 to 51 points", "beltran2014;carrion2011"),
  O],
"temperate and boreal forest": [
  N("stop or delay wildfire", "avoided", "avoided emission"),
  P("cull deer so woodland seeds itself", "removal", "expected 2,180", "switch_north_e20"),
  N("stop clearing drainage ditches", "unclear", "growth falls, peat loss falls, methane rises"),
  F("phosphorus once, at planting, on phosphorus-poor pine land", "removal", "a second switch, nitrogen on conifers, has a bound of 47", "fox2007;scott2012;aces2024;coverage_e20"),
  F("spray early against spruce budworm", "mixed", "only kept growth is removal; most of the benefit is trees not dying", "johns2019;liu2020"),
  N("vine and brush control", "mixed", "loses the brush; no net figure read"),
  P("pay owners not to cut", "removal", "expected 579", "switch_north_e20"),
  N("more productive seed sources when replanting", "removal", "baseline practice; no cost read"),
  N("return of wolves", "unclear", "no rate read"),
  O],
"grassland and rangeland": [
  O,
  P("paid grazing ban, Inner Mongolia", "removal", "expected 139 (arid Australia 232)", "switch_north_e20;switch_south_e20"),
  N("water ponding on scalds, contour furrows", "removal", "no cost and gain read together"),
  N("one dressing of compost or phosphorus", "removal", "compost carbon is moved, not gained; no price"),
  N("locust control", "unclear", "no carbon source found"),
  N("remove inedible invaders", "unclear", "sign depends on rainfall"),
  N("cut hay later or less often", "removal", "small; no rate read"),
  N("drill falcata alfalfa into prairie", "removal", "soil carbon up 4-17% at one ranch; cost and rate not read", "mortenson"),
  N("control plateau pika", "unclear", "sources disagree on the sign", "pika"),
  O],
"tundra": [
  N("put out tundra fires", "avoided", "avoided emission"),
  N("fewer reindeer so shrubs spread", "unclear", "soil may lose what shrubs gain"),
  O, O, O, O, O, O,
  P("fenced herds of horse and bison", "unclear", "expected 2,590; mostly avoided thaw", "cells_e20"),
  O],
"peat and other wetlands": [
  N("keep fire off drained peat", "avoided", "avoided emission"),
  N("take stock off blanket bog", "unclear", "no rate read"),
  P("raise the water table", "avoided", "mostly avoided loss; methane offsets early uptake", "coverage_e20"),
  N("sulfate to hold methane down", "avoided", "methane is not removal"),
  O,
  N("clear trees from bog", "unclear", "loses the trees"),
  O,
  P("farm bog moss and bury it", "removal", "bound 130", "coverage_e20"),
  O,
  N("river water led back into drained marsh", "mixed", "carried-in carbon is not all removal")],
"mangrove and marsh": [
  O,
  N("take stock off salt marsh", "unclear", "no cost and gain read together"),
  P("reopen diked marsh to the tide", "removal", "best 690 (alkalinity route)", "coverage_e20"),
  N("cut sewage nitrogen so roots grow", "unclear", "no rate read"),
  O,
  N("clear invasive grass that blocks mangrove", "removal", "done with channel repair in Benin; not separable", "benin2025"),
  N("rest mangrove from pole cutting", "mixed", "demand moves elsewhere"),
  O,
  N("more predators of marsh crabs", "avoided", "no removal rate read"),
  F("dig out blocked channels in dying mangrove", "removal", "ponds already priced at 298", "benin2025;switch_south_e20")],
"lakes and rivers": [
  O, O,
  N("refill drained shallow lakes", "unclear", "about 10 t CO2/ha/y buried; methane and carried-in carbon not taken off; no cost", "lakes2022"),
  N("fewer nutrients, or more", "unclear", "paired lakes disagree on burial"),
  O,
  P("lift floating plants and bury them", "removal", "bound 65", "coverage_e20"),
  O, O,
  N("bring back beavers", "unclear", "98 t C a year at one Swiss wetland, mostly dissolved carbon held underground; not shown to come from air; no cost per site read", "beaver2026;wdfw2022"),
  N("let rivers flood their plains", "unclear", "moves carbon; no net figure")],
"coastal and open ocean": [
  O,
  N("less grazing of kelp by urchins", "unclear", "no storage shown"),
  O,
  P("iron where it is short", "removal", "expected 168, class B", "iron_design_e20"),
  O, O,
  N("stop trawling the sea bed", "avoided", "avoided emission"),
  F("sow eelgrass seed (Virginia)", "removal", "0.42 t CO2e/ha/y net", "oreska2020"),
  P("more whales, fish, otters", "unclear", "no removal cost; tiny or unmeasured", "coverage_e20"),
  P("clay on plankton blooms", "unclear", "expected 13,300", "cells_e20")],
"cropland margins": [
  N("stop burning field edges", "avoided", "small; mostly avoided"),
  N("fence stock out of stream banks", "removal", "no cost and gain read together"),
  N("wet field corners", "avoided", "peat only"),
  O, O, O,
  F("cut hedges less often so they grow taller (England)", "removal", "one-time gain of 3 t C/km", "axe;chrw2"),
  P("trees among crops or in pasture", "removal", "expected 79-97", "classc_e20"),
  O, O],
"urban": [
  O, O, O,
  N("stop feeding lawns", "avoided", "avoided emission"),
  N("protect street trees from pests", "avoided", "avoided loss"),
  O,
  N("mow verges less", "unclear", "no measured soil gain read", "verges"),
  N("larger-growing street trees at replacement", "removal", "no cost difference read"),
  O, O],
}
exp, log, INF = math.exp, math.log, math.inf
N, SEED, R, LEVY, LIFE, CO2 = 200_000, 20261231, 0.075, 0.23, 0.02, 44 / 12
V = 1 / (1 + R); ANN = lambda n: sum(V ** y for y in range(1, n + 1))

def sig(x, n=3):
    if x == INF: return "no removal"
    if isinstance(x, str): return x
    return "0" if x == 0 else format(float(f"{x:.{n}g}"), "g")
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---- matrix floors: one-off cost, yearly cost (USD/ha), gain (t CO2/ha/y), years of gain; nothing else charged but the levy
PINE = .47 * 1.5 * .5 * CO2      # t CO2 per m3 of stem: density, crown and roots, carbon share [A]
FIR = .40 * 1.6 * .5 * CO2
FL = {  # key (system, lever): (one-off, yearly, gain, years, arithmetic and tags)
 ("dry forest and shrubland", 8): (9 * 1.5, 0, .515 * (154 - 63.53) * CO2 / 20, 20, "USD 9/ha on northern Isabela, 2009 [S; 4.1 million over 458,812 ha] x 1.5 [A]; map shows 51.5 points more woody cover in 20 y [S] x 90 t C/ha between scrub and grass, as the paper uses [S]"),
 ("savanna", 7): (100 * .65, 0, .47 * CO2, 16, "A$100/ha, seed through cattle [S; it established poorly] x 0.65 [A]; 0.47 t C/ha/y over 16 y [S]"),
 ("temperate and boreal forest", 3): (118.6 * 2.471, 0, 50 * .0283168 * 2.471 * PINE, 27, "USD 118.60/acre [S]; 50 cubic feet/acre/y on severely short soils [U, search extract] x 1.29 t CO2/m3 [A]"),
 ("mangrove and marsh", 9): (1394.3, 0, 30.6 * CO2 / 15, 30, "USD 1,394/ha [U, search extract]; 30.6 t C/ha of wood at 15 y [U, switch_south_e20]; owner unpaid"),
 ("coastal and open ocean", 7): (870_000 / 700, 0, .42, 30, "restoration cost about ten times USD 87,000 on 700 ha [D on U, abstract]; 0.42 t CO2e/ha/y [U, abstract]"),
 ("cropland margins", 6): (0, 260 * 1.3, 3.3 * CO2 / 6, 6, "per km: GBP 13 per 100 m per side a year [U] x 1.3; 3.3 t C/km in 6 y [U]; savings on cutting not credited"),
}
def simple_floor(c0, c1, g, n): return (c0 * V + c1 * ANN(30)) / (g * ANN(n)) + LEVY
_sprays = [1, 3, 5, 7]           # every second year, eight-year outbreak
BUD = 40 * .75 * sum(V ** y for y in _sprays) / (.6 * 4.5 * FIR * ANN(8)) + LEVY
rows, counts, floors = [], {}, []
rows_matrix = rows              # kept under this name: "rows" is reused below
def add(cell, system, lever, st, sw, kind, note, src, fl="", how=""):
    rows.append([cell, system, lever, sw, {"P": "already priced", "F": "floor here", "N": "switch named, no published cost or gain read", "0": "none found"}[st], kind, fl, how, note, src])
i = 0
for system, cells in MATRIX.items():
    assert len(cells) == len(LEVERS), system
    for j, (st, sw, kind, note, src) in enumerate(cells):
        i += 1; counts[st] = counts.get(st, 0) + 1; fl = how = ""
        if st == "F":
            if (system, j) == ("temperate and boreal forest", 4):
                f, how = BUD, "C$40 a spray [S] x 0.75, every second year for 8 y; keeps 60% [U] of 4.5 m3/ha/y [A] x 1.17 t CO2/m3 [A]"
            else:
                a, b, g, n, how = FL[(system, j)]; f = simple_floor(a, b, g, n)
            fl = sig(f, 2); floors.append((f, sw))
        add(i, system, LEVERS[j], st, sw, kind, note, src, fl, how)
f = simple_floor(0, 5.32, .18 * 1.19 * CO2, 30)
floors.append((f, "keep fire out of savanna (second switch in cell 1)"))
add("1b", "savanna", LEVERS[0], "F", "keep fire out so the savanna thickens", "removal", "second switch in cell 1; harms savanna species", "abreu2017;zhou2022;oliveira2021", sig(f, 2),
    "USD 5.32/ha/y buys about 18% less burning [S]; 1.19 t C/ha/y where fire stays out [U, search extract; 1.2 in the opened release, S]")
write("matrix.csv", ["cell", "system", "lever", "best_switch", "status", "removal_or_avoided", "floor_usd_per_t_co2", "floor_arithmetic", "note", "sources"], rows)
filled = sum(v for k, v in counts.items() if k != "0"); total = sum(counts.values())
kinds = {}
for r in rows:
    if r[0] != "1b" and r[4] != "none found": kinds[r[5]] = kinds.get(r[5], 0) + 1
write("matrix_counts.csv", ["item", "count"], [["cells", total], ["filled", filled], ["none found", counts["0"]], ["already priced", counts["P"]], ["floor computed here", counts["F"]],
      ["named but no published cost or gain read", counts["N"]]] + [["filled cells: " + k, kinds[k]] for k in sorted(kinds)] + [["extra switch in an already priced cell (1b)", 1]])
floors.sort()
write("floors.csv", ["rank", "switch", "floor_usd_per_t_co2"], [[k + 1, s, sig(f, 2)] for k, (f, s) in enumerate(floors)])

# ---- the five prices. ("t", low, mode, high) triangular; ("l", median, 95th/5th ratio, cap) lognormal; last-but-one: +1 if high is favourable
T = lambda a, b, c, g=-1, tag="A": ("t", a, b, c, g, tag)
L = lambda med, ratio, cap, g=1, tag="A": ("l", med, ratio, cap, g, tag)
COMMON = dict(ovh=T(.10, .20, .45), leak=T(0, .05, .2), h=L(.015, 9, .2, -1))
def route(**k): d = dict(COMMON); d.update(k); return d
ROUTES = {
 "island": dict(name="browsers taken off a dry island", zero=.20, refuse=.35, collapse=.10, sunk=10,
   p=route(cost=T(14, 165, 400, tag="D on S: 9 and 110 USD/ha in 2009 x 1.5; top A (pigs on Santa Cruz about 5 million USD)"), pay=T(0, 20, 150, tag="A: hunters and stock owners"),
     upkeep=T(.2, 1, 4, tag="A: keeping animals out"), mrv=T(.2, .8, 3), cover=T(.05, .30, .52, 1, "S: 23 points on transects, 51.5 on maps; low end A"),
     diff=L(24, 5, 90, 1, "S: sage scrub holds 24 t C/ha more than grassland, recovering scrub 22, soil surface included (Wheeler); 90 used by the island paper (S)"),
     s=T(.2, .5, .9, tag="A: conservation bodies already fund these"), leak=T(0, .02, .1))),
 "legume": dict(name="Desmanthus sown into tropical pasture", zero=.20, refuse=.05, collapse=.10, sunk=5,
   p=route(cost=T(65, 200, 390, tag="D on S: A$100, A$210 in 2011 money, A$593 for stylo with fertiliser; x 0.65, 2011 figure x 1.45"), upkeep=T(0, 2, 8), mrv=T(1, 3, 8),
     rate=L(.35, 4, .72, 1, "S: 0.47, or 0.28 on equal soil mass; 0.14-0.72 in an earlier review"), dur=T(10, 16, 30, 1, "A on S: most gain in the first decade"),
     success=T(.3, .6, .9, 1, "A on S: over half of earlier sites kept no stand"), gas=T(0, .15, .9, tag="A on S 1.73 t CO2e per animal unit a year: herd creep and nitrous oxide"),
     s=T(.1, .3, .6, tag="A: it pays farmers, yet few sow it"))),
 "budworm": dict(name="early spraying against spruce budworm, kept growth only", zero=.15, refuse=.10, collapse=.05, sunk=2,
   p=route(cost=T(28, 37, 75, tag="D on S: C$40 a spray, x 0.75 x 1.25; top two sprays"), sprays=T(2, 4, 8), mrv=T(.5, 1.5, 4),
     vol=T(.3, 1.0, 2.7, 1, "A on U: growth loss 15-30% of a landscape, 60% in heavily eaten stands"), need=T(.3, .6, .9, 1, "A: share of sprayed stands that would have been eaten"),
     keep=T(.4, .7, 1.0, 1), s=T(.3, .6, .9, tag="A on S: governments already pay"))),
 "phosph": dict(name="phosphorus at planting on phosphorus-poor pine land", zero=.10, refuse=.02, collapse=.05, sunk=1,
   p=route(cost=T(150, 293, 400, tag="S: 118.60 USD/acre, all products"), mrv=T(1, 3, 8), vol=L(2.5, 4, 5, 1, "A on U: 3.5 m3/ha/y on severely short soils; U +39% biomass at 27 y in Louisiana"),
     keep=T(.3, .5, .8, 1, "A: stands are felled at about 25 y; mean stock counts"), make=T(.1, .2, .5), s=T(.4, .75, .95, tag="A on U: common practice; 80,000 ha a year"))),
 "nofire": dict(name="fire kept out of Cerrado savanna", zero=.10, refuse=.40, collapse=.20, sunk=2,
   p=route(run=T(2.5, 7, 21, tag="D on S: 5.32 public, 16.08 private x 1.3"), eff=T(.6, 1, 1.4, 1), mrv=T(.3, .8, 2),
     rate=L(.5, 5, 1.2, 1, "S 0.35 measured over six decades in Kruger; U 1.19 Cerrado; S 0.14 synthesis"), s=T(.1, .3, .6))),
}
def hectare(k, p):
    """(present cost, discounted net t CO2 standing at year 30, same undiscounted) per hectare."""
    o = 1 + p["ovh"]
    if p["refused"]: return ROUTES[k]["sunk"] * o, 0.0, 0.0
    alive, ann = 1.0, 0.0
    for y in range(1, 31):
        ann += alive * V ** y
        alive *= 1 - (min(.5, p["h"] + .10) if p["col"] and y >= p["col"] else p["h"])
    live = 0.0 if p["zero"] else 1.0
    cost = (p["mrv"] + (p.get("upkeep", 0) + p.get("run", 0)) * o) * ann
    q = [0.0] * 30
    if k == "island":
        cost += (p["cost"] + p["pay"]) * o * V
        for y in range(3, 31): q[y - 1] = live * p["cover"] * p["diff"] * CO2 / 28
    elif k == "legume":
        cost += p["cost"] * o * V
        for y in range(2, 31):
            q[y - 1] = p["success"] * (live * CO2 * p["rate"] * max(0.0, min(1.0, p["dur"] + 2 - y)) - p["gas"])
    elif k == "budworm":
        n = p["sprays"]; cost += p["cost"] * o * n / 8 * ANN(8)
        for y in range(1, 11): q[y - 1] = live * p["vol"] * FIR * p["need"] * p["keep"]
    elif k == "phosph":
        cost += p["cost"] * o * V
        for y in range(3, 31): q[y - 1] = live * p["vol"] * PINE * p["keep"]
        q[0] -= p["make"]
    else:
        cut = min(.6, (.06 + .021 * p["run"]) * p["eff"])       # line through the public (12-18%) and private (50%) results
        for y in range(2, 31): q[y - 1] = live * CO2 * p["rate"] * cut
    nf = (1 - p["s"]) * (1 - p["leak"]) * (1 - LIFE) * alive
    pvt = sum(x * V ** y for y, x in enumerate(q, 1)) * nf
    return cost + LEVY * max(pvt, 0.0), pvt, sum(q) * nf

def draw(spec, rng):
    if spec[0] == "t": return rng.triangular(spec[1], spec[3], spec[2])
    return min(spec[3], spec[1] * exp(rng.gauss(0, 1) * log(spec[2]) / 3.29))
def fixed(k, kind):
    out = dict(refused=False, col=0, zero=False)
    for n, s in ROUTES[k]["p"].items():
        if kind == "central": out[n] = s[2] if s[0] == "t" else s[1]
        else:
            fav = s[4] > 0
            out[n] = (s[3] if fav else s[1]) if s[0] == "t" else min(s[3], s[1] * s[2] ** (.5 if fav else -.5))
    return out
def price(k, p):
    c, t, _ = hectare(k, p); return c / t if t > 1e-9 else INF
def simulate(k, hold=None, n=N, zero=None, refuse=None, collapse=None):
    r = ROUTES[k]; rng = random.Random(SEED); C = Tn = U = 0.0; cs = []
    z, rf, cl = (r[a] if b is None else b for a, b in (("zero", zero), ("refuse", refuse), ("collapse", collapse)))
    for _ in range(n):
        p = {m: draw(s, rng) for m, s in r["p"].items()}
        p["zero"] = rng.random() < z; p["refused"] = rng.random() < rf
        y = rng.randint(3, 30); p["col"] = y if rng.random() < cl else 0
        if hold: p.update(hold)
        c, t, u = hectare(k, p); C += c; Tn += t; U += u
        cs.append(c / t if t > 1e-9 else INF)
    cs.sort(); le = lambda x: sum(v <= x for v in cs) / n
    return dict(e=C / Tn if Tn > 0 else INF, p10=cs[n // 10], med=cs[n // 2], p90=cs[9 * n // 10],
                none=sum(v == INF for v in cs) / n, le20=le(20), le50=le(50), le100=le(100), t=U / n, pvc=C / n)
RES = {k: simulate(k) for k in ROUTES}
WORKS = {k: simulate(k, zero=0.0, refuse=0.0, collapse=0.0) for k in ROUTES}
write("results.csv", ["route", "name", "floor", "central", "works_and_allowed_over_input_ranges", "expected_E20", "p10", "median", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100",
                      "net_t_co2_per_ha_y", "cost_usd_per_ha_y_levelled"],
      [[k, ROUTES[k]["name"], sig(price(k, fixed(k, "floor"))), sig(price(k, fixed(k, "central"))), sig(WORKS[k]["e"]), sig(x["e"]), sig(x["p10"]), sig(x["med"]), sig(x["p90"]), sig(x["none"], 2),
        sig(x["le20"], 2), sig(x["le50"], 2), sig(x["le100"], 2), sig(x["t"] / 30, 2), sig(x["pvc"] / ANN(30))] for k, x in RES.items()])
rows = []
for k, r in ROUTES.items():
    for n, s in r["p"].items(): rows.append([k, n, "triangular low/mode/high" if s[0] == "t" else "lognormal median / 95th:5th / cap", s[1], s[2], s[3], s[5]])
    rows += [[k, a, "weight", r[b], "", "", "A"] for a, b in (("chance of no gain", "zero"), ("chance refused", "refuse"), ("chance of collapse", "collapse"))]
write("inputs.csv", ["route", "input", "form", "a", "b", "c", "tag"], rows)

SENS = []
def case(k, label, **kw):
    x = simulate(k, n=40_000, **kw); SENS.append([k, label, sig(x["e"]), sig(x["le20"], 2)])
for k in ROUTES: case(k, "as modeled (40,000 draws)")
case("island", "no one else would pay (share happening anyway 0)", hold=dict(s=0))
case("island", "carbon difference as the paper uses it (90 t C/ha)", hold=dict(diff=90))
case("island", "cost as on northern Isabela (14)", hold=dict(cost=14))
case("island", "Isabela cost and no one else would pay", hold=dict(cost=14, s=0))
case("island", "Santa Cruz result as published (0.515 x 90)", hold=dict(cover=.515, diff=90))
case("island", "Santa Cruz result as published, no one else would pay", hold=dict(cover=.515, diff=90, s=0))
case("island", "Santa Cruz cover change (0.515) with measured sage scrub carbon (24)", hold=dict(cover=.515, diff=24))
case("island", "the same, Isabela cost, no one else would pay", hold=dict(cover=.515, diff=24, cost=14, s=0))
case("island", "consent certain", refuse=0.0)
case("island", "carbon difference 9 t C/ha (surface soil only)", hold=dict(diff=9))
case("legume", "gain 0.47 as reported, never zero", hold=dict(rate=.47), zero=0.0)
case("legume", "gain 0.28 (equal soil mass)", hold=dict(rate=.28))
case("legume", "stand always establishes", hold=dict(success=1.0))
case("legume", "no herd creep or nitrous oxide", hold=dict(gas=0))
case("legume", "cost 65 a hectare with full establishment (not shown anywhere)", hold=dict(cost=65, success=1.0))
case("budworm", "all sprayed stands would have been eaten, none sprayed anyway", hold=dict(need=1.0, s=0))
case("budworm", "each sprayed hectare protects three", hold=dict(cost=37 / 3))
case("phosph", "nobody else would fertilise", hold=dict(s=0))
case("phosph", "carbon never felled and nobody else would fertilise", hold=dict(s=0, keep=1.0))
case("nofire", "gain 1.19 (Cerrado)", hold=dict(rate=1.19))
case("nofire", "gain 0.35 (Kruger)", hold=dict(rate=.35))
case("nofire", "consent certain", refuse=0.0)
case("nofire", "gain 1.19, consent certain, never zero", hold=dict(rate=1.19), refuse=0.0, zero=0.0)
case("phosph", "check: only 5 of 28 years' growth still standing at year 30 (felled at 25; keep 5/28, rough)", hold=dict(keep=5 / 28))
case("nofire", "check: fire prevention does half as much (effect multiplier 0.5)", hold=dict(eff=.5))
_new = ROUTES["island"]["p"]["diff"]
ROUTES["island"]["p"]["diff"] = L(18, 6, 90, 1, "first run")
SENS.append(["island", "first run, before the sage scrub measurements were read (median 18, ratio 6), 200,000 draws", sig(simulate("island")["e"]), ""])
SENS.append(["island", "first run, central", sig(price("island", fixed("island", "central"))), ""])
SENS.append(["island", "first run, floor", sig(price("island", fixed("island", "floor"))), ""])
ROUTES["island"]["p"]["diff"] = _new
write("sensitivity.csv", ["route", "case", "expected_usd_per_net_t", "share_le_20"], SENS)

# ---- overlap with the blind list (../switch_list_e20/list.csv), added by the checker. Matching is the checker's judgement.
# same: the matrix holds that action; related: same ground, a different action; anything not listed here: absent.
SAME = dict(wolves="39", peat_trop="63 13", beaver="89", legume="8 48", liana="16", fire_excl="1b", early_burn_seq="1", fmnr="28", watertable="63",
    china_ban="42", savanna_kenya="2", tidal="73", ethio="22", mangrove="80", reduced_impact="17", rewild_pest="32", ifm="37", imperata="11",
    trawl="97", early_burn_avoid="1", nfert="34", restock_peat="63", phos="4 44", halfmoon="23", seagrass="98", otter="99", urchin="92",
    boreal_fire="31 51", fishban="99", iron="94", pleist="59", whale="99")
RELATED = dict(graze_balance="42", elephant="19", vfence="2", amp="2", native_moor="61", rxfire="31", cheatgrass="6", passive="11")
PRICED_HERE = {"29", "8", "35", "34", "1b"}
CELL = {str(r[0]): r for r in rows_matrix}
def state(c):
    if c in PRICED_HERE: return "priced in this sweep"
    return {"already priced": "priced earlier", "floor here": "floor only"}.get(CELL[c][4], "named, not priced")
with open(os.path.join(HERE, "..", "switch_list_e20", "list.csv")) as fh: BLIND = list(csv.DictReader(fh))
assert set(SAME) | set(RELATED) <= {b["key"] for b in BLIND}
OV = []
for b in BLIND:
    k = b["key"]; m = "same" if k in SAME else "related" if k in RELATED else "absent"
    cells = SAME.get(k) or RELATED.get(k) or ""
    st = state(cells.split()[0]) if cells else "missed"
    if k == "nfert": st = "older bound only (47)"
    low = b["type"] == "removal" and b["floor_usd_per_t"] != "" and float(b["floor_usd_per_t"]) < 5
    OV.append([k, b["switch"], b["type"], b["floor_usd_per_t"], m, cells, st, "yes" if low else "no"])
write("overlap.csv", ["list_key", "list_switch", "type", "list_floor_usd_per_t", "match", "matrix_cells", "matrix_state", "removal_floor_under_5"], OV)
hit = {c for v in SAME.values() for c in v.split() if not (c == "34")}          # cell 34 holds nitrogen only as a note
filled_rows = [c for c, r in CELL.items() if r[4] != "none found"]
def n(**kw): return sum(all((o[4] == v) if a == "match" else (o[7] == v) for a, v in kw.items()) for o in OV)
write("overlap_counts.csv", ["item", "count"], [["list switches", len(OV)], ["same action in the matrix", n(match="same")], ["related action only", n(match="related")],
      ["absent from the matrix", n(match="absent")], ["absent and removal", sum(o[4] == "absent" and o[2] == "removal" for o in OV)],
      ["matrix switches (filled cells and 1b)", len(filled_rows)], ["matrix switches also in the list (same action)", len(hit & set(filled_rows))],
      ["list removal switches with floor under 5", sum(o[7] == "yes" for o in OV)]]
      + [["of those, " + s, sum(o[7] == "yes" and (o[6] if o[4] != "related" else "related only") == s for o in OV)]
         for s in ("priced in this sweep", "priced earlier", "floor only", "named, not priced", "related only", "missed")])

HEAD = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
INC = "work and overhead; monitoring; registry levy; owner or hunter payment where it applies; additionality; leakage; yearly loss; collapse; refusal; chance of no gain"
BIND = dict(island="whether others would pay anyway; carbon between grass and scrub; consent", legume="establishment; size of the soil gain; herd creep", budworm="others already spray; only kept growth counts",
            phosph="already common practice; stands are felled", nofire="fire spending stops little fire; consent; loss of savanna species")
KEYS = dict(island="beltran2014;carrion2011;wheeler2016;catalina", legume="desmanthus2026;faecal;goshen", budworm="johns2019;liu2020;sbw_growth", phosph="fox2007;scott2012;aces2024", nofire="abreu2017;zhou2022;oliveira2021")
LG = []
for k, r in ROUTES.items():
    x = RES[k]
    for lab, v, lo in (("expected (E20)", x["e"], sig(x["p10"])), ("central", price(k, fixed(k, "central")), ""), ("best-defensible", price(k, fixed(k, "floor")), "")):
        LG.append([r["name"] + " (class C, decades only)", lab, "AI calculation on published inputs", 2025, "", "", sig(v), lo, "C", "", INC,
                   "PAPER CASE: no such carbon project read; supply not established; effects after year 30; other species; albedo", BIND[k], KEYS[k], "D on S, U and A"])
write("ledger.csv", HEAD, LG)
for f in ("matrix_counts", "floors", "results", "sensitivity", "overlap_counts"):
    with open(os.path.join(HERE, f + ".csv")) as fh: print(fh.read())
