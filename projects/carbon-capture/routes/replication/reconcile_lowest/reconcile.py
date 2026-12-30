#!/usr/bin/env python3
"""Reconcile the two lowest paper designs (humidity-swing resin; hydroxide film on waste lime).
AI desk arithmetic. Reads sibling CSVs; writes bridge.csv, quote.csv and ledger.csv beside this file.
2025 USD per net tonne CO2, 7.5 %/y capital charge. Stdlib only, no network."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.path.dirname(os.path.dirname(HERE))

def read(*p):
    with open(os.path.join(ROUTES, *p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

CRF, IDC = .075, 1.0556 ** 1.5 - 1
CEPCI, GDP = 1.49, 1.31                    # 2016 -> 2025, basis/README.md
CASES = ("documented", "central", "best")
ANC = ("sink cover and pipes", "sink material placement", "monitoring", "land and decommissioning",
       "storage or sink placement", "monitoring and registry", "owner's costs and contingency", "decommissioning")
FREE = ("sink cover and pipes", "sink material placement", "monitoring", "storage or sink placement",
        "monitoring and registry", "lined pad")   # "burial and monitoring free"
NF = {"c": {"documented": .798, "central": .908, "best": .967},
      "d": {"documented": .85 * .31, "central": .90 * .85, "best": .97 * .95}}

# ---------------- study side: net lines from basis/, scaled to its capture-only headline
BASIS = read("replication", "..", "basis", "lines.csv")
HEAD = read("basis", "headline.csv")
def headline(group, item):
    return float([r for r in HEAD if r["group"] == group and r["item"] == item][0]["new_with_publication_years"])
def study_net(f, case):
    d = []
    for r in BASIS:
        if r["route"].startswith("(%s)" % f) and r["case"] == case:
            d.append((r["line"], r["basis"], r["kind"], float(r["value_2025_with_publication_year"])))
    return d
FULL = {("c", c): headline("machine stack", "(c) humidity-swing resin, " + c) for c in CASES}
FULL.update({("d", c): headline("machine stack", "(d) hydroxide film, waste lime, " + c) for c in CASES})
def scaled(f, case):
    """Lines in $ per GROSS tonne; capture lines rescaled so they sum to the published capture figure."""
    d = study_net(f, case)
    cap = sum(v for n, _, _, v in d if n not in ANC)
    target = headline("capture only, " + case, "(%s)" % f) if case != "documented" else cap * FULL[f, case] / sum(v for *_, v in d)
    return [(n, b, k, v * NF[f][case] * (target / cap if n not in ANC else 1)) for n, b, k, v in d]

# ---------------- replication side
REP = read("replication", "machine", "lines.csv")
RES = read("replication", "machine", "results.csv")
def rep(arch, case):
    lines = {r["line"]: float(r["usd_per_t_gross"]) for r in REP
             if r["architecture"].startswith(arch) and r["case"] == case and r["usd_per_kwh"] == "0.03"}
    lines.pop("net-to-gross correction")
    r = [x for x in RES if x["architecture"].startswith(arch) and x["case"] == case and x["usd_per_kwh"] == "0.03"][0]
    return lines, float(r["net_factor"])

# ---------------- Keith 2018 Table 3, $M 2016 (contactor, causticiser, plant around them)
KN = dict(contactor=132.8, pellet=94.8, fines=24.8, other=77.0, buildings=5.8, transformer=16.7)
KE = dict(contactor=212.2, pellet=130.7, fines=30.9, other=102.9, buildings=6.7, transformer=19.8)
SUM = {"N": 510.2, "E": 778.73}                 # sum of all direct lines of Table 3
TPC = {"N": 779.5, "E": 1126.8}
def keith(tab, items):
    """annual capital charge, $ per gross t, at 2025 prices"""
    t = KE if tab == "E" else KN
    return sum(t[k] * s for k, s in items.items()) * TPC[tab] / SUM[tab] * CEPCI / (.98 * .9) * CRF

ORDER = ["sorbent", "contactor", "other process capital", "plant around the contactor", "power", "water",
         "lime handling and filtration", "lined pad and land", "labour and upkeep", "tax and insurance",
         "construction interest", "price year", "net-to-gross"]

def study_rows(f, case):
    out = dict.fromkeys(ORDER, 0.0)
    for n, basis, kind, v in scaled(f, case):
        if n in ANC: continue
        if f == "c":
            key = {"sorbent": "sorbent", "sorbent forming and change-out": "sorbent",
                   "enclosure, mechanism, mist, controls": "contactor", "ducts and blowers": "other process capital",
                   "power": "power", "water": "water", "labor": "labour and upkeep", "maintenance": "labour and upkeep",
                   "crew at US mine pay": "labour and upkeep", "tax, insurance, overhead": "tax and insurance",
                   "interest during construction": "construction interest"}[n]
        elif n == "regeneration":
            key = "other process capital" if kind == "cap" else "lime handling and filtration"
        else:
            key = {"contactor and air movement": "contactor", "sorbent": "sorbent", "water": "water",
                   "O&M, labor, tax, insurance": "labour and upkeep", "crew at US mine pay": "labour and upkeep",
                   "land": "lined pad and land", "lined pad": "lined pad and land",
                   "interest during construction": "construction interest"}[n]
            if n == "contactor and air movement" and kind == "now": key = "power"
        out[key] += v
    out["net-to-gross"] = sum(out.values()) * (1 / NF[f][case] - 1)
    return out

def rep_rows(f, case):
    out = dict.fromkeys(ORDER, 0.0)
    L, nf = rep("C " if f == "c" else "A2", case)
    if f == "c":
        out["sorbent"] = L["sorbent make-up"]
        out["contactor"] = L["contactor capital"]
        out["power"] = L["regeneration electricity (conveying, pumping)"]
        out["water"] = L["water and solution make-up"]
        out["labour and upkeep"] = L["labour, upkeep, overhead"]
    else:
        esc = {"central": 1.33, "best": 1.25}[case]
        cont, other, om = L["contactor capital"], L["other capital"], L["labour, upkeep, overhead"]
        half = 1 if case == "central" else .5
        cp = keith("N", {"pellet": half, "fines": half})
        around = keith("N", {"other": .5 * half, "buildings": 1, "transformer": .5 * half})
        out["contactor"] = cont * CEPCI / esc
        out["other process capital"] = cp
        out["plant around the contactor"] = around
        out["power"] = L["air-side electricity"] + L["other electricity"]
        out["sorbent"] = L["sorbent make-up"]
        out["lime handling and filtration"] = L["regeneration: waste alkali"]
        out["labour and upkeep"] = om * GDP / esc
        out["price year"] = (cont + other + om) - (cont * CEPCI / esc + cp + around + om * GDP / esc)
    out["net-to-gross"] = sum(out.values()) * (1 / nf - 1)
    return out

# ---------------- independent check, 31 Dec 2026: values corrected or added
HAUL = 1.31                                # $/t slag loaded and hauled, ruling in challenge/README.md [N]
SINK = {"documented": 8.0, "central": 38.0, "best": 94.0}      # kg CO2 per t of sink solid, enrich/plant [N]
def wet_sheet(q): return .87 / (q * .04401)    # t water per t CO2: ion-exchange sheet holds about 0.87 g/g after
                                           # draining (preprint Fig. S4B, read off the plot) [S]; q mol/kg [N]
SHEET = {"documented": wet_sheet(.50), "central": wet_sheet(.50), "best": wet_sheet(.47)}
PACKET = 3 / (.675 * .04401)               # dipped bead packets, preprint Table S1 inputs -> about 100 [D]
# solids per t CO2 with central waste lime (levers/regeneration): 82 % Ca(OH)2, 90 % used
_dry = 74.09 / 44.01 / .82 / .90; _cal = 100.09 / 44.01
_other = _dry * .18 + 74.09 / 44.01 * (1 / .90 - 1)
FILT_SHARE = (.10 * _cal + _other) / (_cal + _other)   # pellet reactor: 10 % of calcium leaves as fines [S], plus residue
SFF = .0556 / (1.0556 ** 25 - 1)

# ---------------- ruled stacks
def S(f, case, *names):
    return sum(v for n, _, _, v in scaled(f, case) if n in names)

def backend(f, case):
    out = {}
    for n, _, _, v in scaled(f, case):
        if n in ANC: out[n] = out.get(n, 0.0) + v
    return out

def ruled_c(case):
    """returns capture rows ($/gross t), back-end lines, net factor, why"""
    o = dict.fromkeys(ORDER, 0.0)
    back = backend("c", case)
    back["sink material placement"] = HAUL * 1000 / SINK[case]     # check: was 1.00 / 0.50 / 0 per t of solid
    if case == "documented":
        for n, _, _, v in scaled("c", case):
            if n not in ANC:
                k = {"sorbent": "sorbent", "sorbent forming and change-out": "sorbent", "enclosure, mechanism, mist, controls": "contactor",
                     "ducts and blowers": "other process capital", "power": "power", "water": "water", "labor": "labour and upkeep",
                     "maintenance": "labour and upkeep", "tax, insurance, overhead": "tax and insurance",
                     "interest during construction": "construction interest"}[n]
                o[k] += v
        o["water"] = SHEET[case] * 4.78               # check: soaked sheet, was 100 t (dipped bead packets)
        return o, back, NF["c"]["documented"]
    if case == "central":
        r = .0556; crf3 = r / (1 - (1 + r) ** -3)
        o["sorbent"] = 15.0 * 20 * crf3 + S("c", case, "sorbent forming and change-out")
        o["contactor"] = 300 * CRF
        o["other process capital"] = S("c", case, "ducts and blowers")
        o["power"] = rep("C ", case)[0]["regeneration electricity (conveying, pumping)"]
        o["water"] = S("c", case, "water")
        o["labour and upkeep"] = 15 + .02 * 300
        capk = 300 + o["other process capital"] / CRF
        o["tax and insurance"] = .02 * capk
        o["construction interest"] = IDC * capk * CRF
        # check: owner's costs and decommissioning as in reconcile_machine (20 %, 10 %); study lines carry them inside 1.38-1.72
        back["owner's costs and contingency"] = .20 * 300 * CRF * (1 + IDC)
        back["decommissioning"] = .10 * 1.2 * 300 * SFF
        return o, back, .85
    s = study_rows("c", case); s["net-to-gross"] = 0
    return s, back, .94

def ruled_d(case):
    o = dict.fromkeys(ORDER, 0.0)
    s = study_rows("d", case); s["net-to-gross"] = 0
    back = backend("d", case)
    tab = "E" if case == "documented" else "N"
    half = .5 if case == "best" else 1
    around = keith(tab, {"other": .5 * half, "buildings": 1, "transformer": .5 * half})
    for k in ("sorbent", "water", "lined pad and land"): o[k] = s[k]
    o["plant around the contactor"] = around
    study_capital = (s["contactor"] + s["other process capital"])
    if case == "best":
        o["contactor"], o["other process capital"], o["power"] = s["contactor"], s["other process capital"], s["power"]
        o["lime handling and filtration"], o["labour and upkeep"] = s["lime handling and filtration"], s["labour and upkeep"]
        keith_cap, own_cap, tax = around, study_capital, .005
    else:
        o["contactor"] = keith(tab, {"contactor": 1})
        o["other process capital"] = keith(tab, {"pellet": 1, "fines": 1})
        o["power"] = 82 * (.06 if case == "documented" else .03)
        o["lime handling and filtration"] = s["lime handling and filtration"]
        o["labour and upkeep"] = s["labour and upkeep"] if case == "documented" else 20 * GDP
        keith_cap, own_cap, tax = o["contactor"] + o["other process capital"] + around, 0.0, .02
        # check: the pellet reactor drains its own pellets, so only fines and residue pay for bulk filtering
        filt = sum(v for n, b, k, v in scaled("d", case) if n == "regeneration" and k != "cap" and "filtration" in b)
        o["lime handling and filtration"] -= filt * (1 - FILT_SHARE)
    cap = keith_cap + own_cap
    o["tax and insurance"] = tax * cap / CRF
    o["construction interest"] = IDC * cap
    mult = {"documented": 1.72, "central": 1.55, "best": 1.38}[case]
    study_all = study_capital + 0.0
    owner = .20 * keith_cap + (mult - 1) * own_cap
    back["decommissioning"] *= cap / study_all
    back["owner's costs and contingency"] = owner * (1 + IDC)
    return o, back, NF["d"][case]

RULE = {"c": ruled_c, "d": ruled_d}
NAME = {"c": "humidity-swing resin", "d": "hydroxide film, waste lime"}
WHY = {
 ("c", "sorbent"): "study inventory (measured isotherm and outdoor rate); central price 20 $/kg not 7; best keeps study",
 ("c", "contactor"): "central 300 $/t-yr (replication, assumed; nothing built); best keeps the unbuilt curtain design",
 ("c", "other process capital"): "gas loop ducts and blower, study only",
 ("c", "plant around the contactor"): "neither itemises buildings or substation; assumed inside the 300 $/t-yr in central",
 ("c", "power"): "Flory low end of practical conveying, 160 kWh/t; best keeps study",
 ("c", "water"): "about 9 t/t at 4.78 central, 0.50 best: vapour floor; a soaked sheet needs about 40, dipped bead packets about 100",
 ("c", "labour and upkeep"): "central 15 crew plus 2 % upkeep; best keeps study",
 ("c", "tax and insurance"): "2 % of plant cost central; best keeps study",
 ("c", "construction interest"): "8.45 % of capital",
 ("c", "net-to-gross"): "central 0.85, best 0.94 (Flory life-cycle range is wide)",
 ("d", "sorbent"): "study: caustic soda for drift and soda left in solids",
 ("d", "contactor"): "central: built-type fan contactor (Keith, vendor SPX); best: unbuilt wind cassettes",
 ("d", "other process capital"): "central: pellet reactor and fines filter; best: study tank and filter",
 ("d", "plant around the contactor"): "buildings, transformer, other equipment: study left them out",
 ("d", "power"): "central: paper's 82 kWh/t fans and pumps",
 ("d", "water"): "4.7 t/t evaporated, 1 $/t central, 0.50 best",
 ("d", "lime handling and filtration"): "study's moving cost; central filters only fines and residue after a pellet reactor; best filters all",
 ("d", "lined pad and land"): "needed for soda-bearing calcite; study's assumed pad",
 ("d", "labour and upkeep"): "central 20 $ (2016) escalated; best keeps study",
 ("d", "tax and insurance"): "2 % of plant cost central, 0.5 % best",
 ("d", "construction interest"): "8.45 % of capital",
 ("d", "net-to-gross"): "study net factor including additional share (required by the test)",
 ("d", "price year"): "replication used 1.33/1.25, index is 1.49",
}

def finish(rows, nf):
    r = dict(rows); r["net-to-gross"] = 0
    r["net-to-gross"] = sum(r.values()) * (1 / nf - 1)
    return r

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

bridge, quote = [], []
for f in "cd":
    for case in ("central", "best"):
        a, b = study_rows(f, case), rep_rows(f, case)
        o, _, nf = RULE[f](case); o = finish(o, nf)
        for k in ORDER:
            if a[k] or b[k] or o[k]:
                bridge.append([NAME[f], case, k, "%.1f" % a[k], "%.1f" % b[k], "%.1f" % (b[k] - a[k]), "%.1f" % o[k], WHY.get((f, k), "")])
        bridge.append([NAME[f], case, "TOTAL capture only", "%.1f" % sum(a.values()), "%.1f" % sum(b.values()),
                       "%.1f" % (sum(b.values()) - sum(a.values())), "%.1f" % sum(o.values()), ""])
    for case in CASES:
        o, back, nf = RULE[f](case)
        cap = sum(finish(o, nf).values())
        rest = {n: v / nf for n, v in back.items()}
        allin = cap + sum(rest.values())
        free = allin - sum(v for n, v in rest.items() if n in FREE) - (o["lined pad and land"] / nf if f == "d" else 0)
        study_cap = sum(study_rows(f, case).values())
        quote.append([NAME[f], case, "%.0f" % study_cap, "%.0f" % FULL[f, case], "%.0f" % cap, "%.0f" % allin,
                      "%.0f" % free, "%.1f" % (free / 5)])

def variant(label, f, case, key, gross):
    o, back, nf = RULE[f](case); o[key] = gross
    v = sum(finish(o, nf).values()) + sum(back.values()) / nf
    quote.append([NAME[f], case + ": " + label, "", "", "", "%.0f" % v, "", ""])

W = ruled_c("best")[0]["water"]; WC = ruled_c("central")[0]["water"]
Q9B, Q9C = W / .5, WC / 4.78                # t per gross t in the study's lines
variant("water at 1 $/m3", "c", "best", "water", Q9B)
variant("water at 4.78 $/m3", "c", "best", "water", Q9B * 4.78)
variant("soaked sheet, water at 0.50 $/m3", "c", "best", "water", SHEET["best"] * .5)
variant("soaked sheet, water at 4.78 $/m3", "c", "best", "water", SHEET["best"] * 4.78)
variant("resin at 7 $/kg", "c", "central", "sorbent", ruled_c("central")[0]["sorbent"] - 15 * 13 * .0556 / (1 - 1.0556 ** -3))
variant("soaked sheet", "c", "central", "water", SHEET["central"] * 4.78)
variant("dipped bead packets, 100 t/t", "c", "central", "water", PACKET * 4.78)
variant("no lined pad", "d", "best", "lined pad and land", .15)
variant("no lined pad", "d", "central", "lined pad and land", .15)
def total_back(f, case, change):
    o, back, nf = RULE[f](case); back.update(change)
    return sum(finish(o, nf).values()) + sum(back.values()) / nf
def add(name, f, case, v): quote.append([NAME[f], case + ": " + name, "", "", "", "%.0f" % v, "", ""])
add("slag placement free", "c", "best", total_back("c", "best", {"sink material placement": 0}))
o, back, nf = ruled_d("best")
extra = (HAUL / .5 - 1) * (sum(v for n, b, k, v in scaled("d", "best") if n == "regeneration" and "lime moving" in b) + back["storage or sink placement"])
film = sum(finish(o, nf).values()) + sum(back.values()) / nf
add("lime and cake hauled at 1.31 $/t", "d", "best", film + extra / nf)
oc, bc, nc = ruled_c("best")
resin = sum(finish(oc, nc).values()) + sum(bc.values()) / nc
quote.append([NAME["c"], "best: water price at which it equals the film, $/m3", "", "", "", "%.1f" % (.5 + (film - resin) * nc / Q9B), "", ""])
quote.append([NAME["c"], "best: burial and monitoring free, water at 4.78 $/m3", "", "", "", "",
              "%.0f" % (float([q for q in quote if q[0] == NAME["c"] and q[1] == "best"][0][6]) + Q9B * 4.28 / nc), ""])
print("water t/t: sheet %.0f-%.0f, packet %.0f, study %.1f; filter share %.2f" % (SHEET["central"], SHEET["best"], PACKET, Q9B, FILT_SHARE))
# preprint 2508.02650 Table S9 (100,000 t/yr) against its own Table S7 x minimum prices, aspirational case
print("aspirational resin $/t: S9 %.2f, S7 x 7 $/kg %.2f, x 53.5 %.0f; power S9 %.3f, S7 minimum %.2f" % (78000/1e5, .79*7, .79*53.5, 6600/1e5, 6.2*.04))
print("structure $/kg resin held: central %.0f, best %.1f; preprint direct: practical %.0f, aspirational %.0f" % (300/15, oc["contactor"]/CRF/12.3, 1240/(2.1*5), 62.6/(.79*10)))

# ---------------- "all levers at once" for the waste-lime film, on the reconciled best case (checked by a second session, 31 Dec 2026)
from math import log
LEV = [r for r in read("levers", "waterfall.csv") if any("ALL of the above at once" in str(v) for v in r.values())][0]
OLD_STACK = [float(v) for v in LEV.values() if v and v.replace(".", "", 1).isdigit()][1]     # net figure in the levers note
SITE = .15                                       # Mt/yr one site
def at_site(v100, v1000): return v100 * (SITE / .1) ** (log(v1000 / v100) / log(10))
MON_FEE = at_site(8.3, 2.4)                      # replication/ancillary, low ends at 0.1 and 1 Mt/yr, published registry fee [N, D]
# same rebuild with the Verra levy: fixed program 0.3 M$/yr at 0.1 Mt and 0.5 at 1 Mt; 0.53 sampling, 0.27 levy per tonne [N, D]
MON_LEVY = .3 * (SITE / .1) ** (log(.5 / .3) / log(10)) / SITE + .53 + .27
def film_stack(lagoon=0, contactor=0, water=0, staff=0, levy=0, additional=0, pad=None, drop=None, site=1):
    """lines in $ per gross t. Each switch pulls one lever of levers/README.md; everything else stays as ruled for best."""
    o, back, nf0 = ruled_d("best"); o.pop("net-to-gross"); g = NF["d"]["best"]
    own_c, own_p = o["contactor"], o["other process capital"]; around = o["plant around the contactor"]
    if contactor: own_c = .36 + .90 * 1.016; renew = .17      # levers FILM "low": sheets, liquid gear, renewal
    else: renew = 0
    L = {}
    if lagoon:
        own_p = 0
        L["soda"] = o["sorbent"] + (1.96 - .71)                    # soda left in an unrinsed heap [N]
        L["lime moved once"] = sum(v for n, b, k, v in scaled("d", "best") if n == "regeneration" and "lime moving" in b)
        back["storage or sink placement"] = 0
    else:
        L["soda"] = o["sorbent"]; L["lime moved once"] = o["lime handling and filtration"]
    land = .15
    L["lined pad"] = o["lined pad and land"] - land if (not lagoon if pad is None else pad) else 0
    L["contactor"] = own_c + renew; L["causticizer"] = own_p
    L["buildings, transformer, other equipment"] = around; L["land"] = land
    L["power and pumping"] = o["power"] + (.06 if lagoon else 0)
    L["water"] = 0 if water else o["water"]
    upkeep = sum(v for n, b, k, v in scaled("d", "best") if n == "O&M, labor, tax, insurance" and "overnight" in b)
    crew = o["labour and upkeep"] - upkeep
    own = own_c + own_p; own0 = o["contactor"] + o["other process capital"]
    L["crew"] = .67 if staff else crew                             # 5 people per 1 Mt/yr, already at US pay
    L["upkeep"] = upkeep * own / own0
    cap = own + around
    L["tax and insurance"] = .005 * cap / CRF; L["construction interest"] = IDC * cap
    L["owner's costs"] = (.20 * around + .38 * own) * (1 + IDC)
    L["decommissioning"] = back["decommissioning"] * cap / (own0 + around)
    L["placement of spent solids"] = back["storage or sink placement"]
    L["monitoring and registry"] = back["monitoring and registry"] if not site else MON_LEVY if levy else MON_FEE
    if drop:
        for k in drop: L[k] = 0
    nf = .97 if additional else g
    return L, sum(L.values()) / nf, nf
ALL = dict(lagoon=1, contactor=1, water=1, staff=1, levy=1, additional=1)
base0 = film_stack(site=0)[1]
assert abs(base0 - film) < .05, (base0, film)       # with no lever the stack is the reconciled best case
SL, STACK, SNF = film_stack(**ALL)
BOP = ("buildings, transformer, other equipment",)
def nobop():
    """drop the added plant and the tax, interest, owner's costs and decommissioning that ride on it"""
    a = SL[BOP[0]]; own_c = .36 + .90 * 1.016; f = own_c / (own_c + a)
    ride = SL["tax and insurance"] * (1 - f) + SL["construction interest"] * (1 - f) + .20 * a * (1 + IDC) + SL["decommissioning"] * (1 - f)
    return (a + ride) / SNF
def stk(label, v, note=""): quote.append([NAME["d"], "stack: " + label, "", "", "", "%.1f" % v, note, "%.1f" % (v / 5)])
stk("levers note, before reconciliation", OLD_STACK)
stk("reconciled best, monitoring for one 0.15 Mt/yr site at a published fee", film_stack()[1])
stk("only the registry levy (published price)", film_stack(levy=1)[1])
stk("registry levy and low contactor (published prices of parts, never built)", film_stack(levy=1, contactor=1)[1])
for k in ALL: stk("one lever: " + k, film_stack(**{"levy": 0, k: 1})[1])
stk("ALL levers on reconciled lines", STACK)
stk("ALL levers, lagoon lined", film_stack(pad=True, **ALL)[1])
stk("ALL levers, natural-carbonation debit kept", film_stack(**dict(ALL, additional=0))[1])
stk("ALL levers, lagoon lined, natural-carbonation debit kept", film_stack(pad=True, **dict(ALL, additional=0))[1])
stk("ALL levers, published registry fee", film_stack(**dict(ALL, levy=0))[1])
stk("ALL levers, lime not moved at all", film_stack(drop=("lime moved once",), **ALL)[1])
stk("ALL levers, monitoring free", film_stack(drop=("monitoring and registry",), **ALL)[1])
stk("ALL levers, added plant and its tax, interest and owner's costs left out", STACK - nobop())
stk("ALL levers, added plant and monitoring both left out", STACK - nobop() - SL["monitoring and registry"] / SNF)
stk("part of ALL levers due to the added plant alone", nobop())
for k, v in SL.items(): stk("line of ALL levers, per net t: " + k, v / SNF)

write("bridge.csv", ["machine", "case", "row", "study", "replication", "gap_rep_minus_study", "ruled", "ruling"], bridge)
write("quote.csv", ["machine", "case", "study_capture", "study_all_in", "ruled_capture", "ruled_all_in",
                    "ruled_all_in_burial_and_monitoring_free", "times_5_usd"], quote)

# ---------------- ledger rows for the study's merged ledger; costs are read back from quote
def cost(f, label, col=5): return float([q for q in quote if q[0] == NAME[f] and q[1] == label][0][col])
RV, FV = "humidity-swing resin into mineral waste, reconciled, ", "hydroxide film contactor fed with waste lime, reconciled, "
FREEV = ", burial and monitoring free"
LROWS = [("c", "documented", RV + "documented, soaked sheet, water at $4.78 per m3", cost("c", "documented"), 0),
         ("c", "central", RV + "central, 9 t water per t CO2 at $4.78 per m3", cost("c", "central"), 0),
         ("c", "best", RV + "best, water at $0.50 per m3", cost("c", "best"), 0),
         ("c", "best", RV + "best, water at delivered desalinated price of $4.78 per m3", cost("c", "best: water at 4.78 $/m3"), 0),
         ("c", "central", RV + "central, soaked sheet needing about 40 t water per t CO2 at $4.78 per m3", cost("c", "central: soaked sheet"), 0),
         ("c", "best", RV + "best, water at $0.50 per m3" + FREEV, cost("c", "best", 6), 1),
         ("c", "best", RV + "best, water at $4.78 per m3" + FREEV, cost("c", "best: burial and monitoring free, water at 4.78 $/m3", 6), 1),
         ("d", "documented", FV + "documented", cost("d", "documented"), 0),
         ("d", "central", FV + "central", cost("d", "central"), 0),
         ("d", "best", FV + "best", cost("d", "best"), 0),
         ("d", "best", FV + "best" + FREEV, cost("d", "best", 6), 1)]
CAPT = {"c": "resin and forming; sheets and enclosure; ducts; power; water; labor; upkeep; tax and insurance; construction interest; owner's costs; land; decommissioning",
        "d": "contactor; causticizer; buildings and transformer; power; soda; water; moving and filtering lime; labor; upkeep; tax and insurance; construction interest; owner's costs; land; decommissioning"}
SINKL = {"c": "slag cover and pipes; slag haul and placement; monitoring", "d": "lined pad; placement of spent solids; monitoring and registry"}
OPEN = {"c": "slag purchase; taxes, interest and owner's costs on the first resin fill",
        "d": "waste lime purchase (priced at zero); wash water"}
BIND = {"c": "water use never shown below a soaked sheet (about 40 t per t CO2); resin capacity, life and price never shown together; uptake of 2-5% CO2 by mineral waste untested; waste supply unknown",
        "d": "no outdoor run of the film; waste lime supply unknown; natural carbonation of the lime unmeasured; contactor and causticizer untested with waste lime"}
KEYS = {"c": "basis;replication;method;flory_cost;flory_outdoor;plant;sorbent;sink;challenge",
        "d": "basis;replication;method;keith2018;wastelime;carbide_sites;challenge"}
ledger = [["replication/reconcile_lowest", v, "AI reconciliation of two AI desk estimates", 2025, "%.0f" % (c * NF_R[f][case]),
           "%.3f" % NF_R[f][case], "%.0f" % c, "%.0f" % c, "A", "0.15 per site (assumed)",
           CAPT[f] + ("" if free else "; " + SINKL[f]), ("left out: " + SINKL[f] + "; also " if free else "") + OPEN[f],
           BIND[f], KEYS[f], "D on S, N and A"]
          for f, case, v, c, free in LROWS for NF_R in [{g: {k: RULE[g](k)[2] for k in CASES} for g in "cd"}]]
ledger.append(["replication/reconcile_lowest", FV + "stacked best case, every lever at once (unlined lagoon, lowest contactor, free water, 5 staff per Mt, low levy, no natural carbonation)",
               "AI reconciliation of two AI desk estimates", 2025, "%.1f" % (STACK * SNF), "%.3f" % SNF, "%.1f" % STACK, "%.1f" % STACK, "A", "0.15 per site (assumed)",
               "sheets and liquid gear; buildings, transformer and other equipment; soda; power; moving lime once; 5 staff per Mt/yr; upkeep; tax and insurance; construction interest; owner's costs; decommissioning; land; monitoring for one site",
               "water; lagoon liner; underdrain and rinsing; waste lime purchase; natural carbonation", "lagoon never tested; contactor never built; levy has no usable method; staff shared across 1 Mt/yr; waste lime supply unknown",
               KEYS["d"] + ";levers;ancillary", "D on N and A"])
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
                     "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included",
                     "items_missing", "binding_constraint", "source_keys", "tag"], ledger)
for r in bridge: print(" | ".join(r[:7]))
for r in quote: print(" | ".join(r))
