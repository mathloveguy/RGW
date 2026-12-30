#!/usr/bin/env python3
"""Stack, waterfall, targets and learning for four engineered air-capture families.
Stdlib only, no network. Inputs are the CHECKED values of the sibling notes (named per line).
Writes waterfall.csv, targets.csv, ledger.csv next to this file; prints the README numbers."""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
UP, CRF, CRFS = 0.90, 0.075, (0.05, 0.075, 0.125)
RATE, LIFE, BUDGET = 0.0556, 25, 5.0
CASES = ("documented", "central", "best")
LINES = ("contactor and air movement", "sorbent", "regeneration", "water", "O&M, labor, tax, insurance", "land",
         "compression", "transport", "storage or sink placement", "monitoring and registry",
         "owner's costs and contingency", "decommissioning")
SFF = RATE / ((1 + RATE) ** LIFE - 1)          # sinking fund for an end-of-life payment

def ch(k): return CRF * k / UP                 # $/(t/yr) -> $/gross t at 7.5 %
def k_of(c): return c * UP / CRF

class L:
    """One line, $/gross t: cap = part scaling with the capital charge (value at 7.5 %), oth = rest."""
    def __init__(s, cap, oth, src, tag, cls, table=None):
        s.cap, s.oth, s.src, s.tag, s.cls, s.table = cap, oth, src, tag, cls, table
    def v(s, crf=CRF): return s.table[crf] if s.table else s.cap * crf / CRF + s.oth

MODEL, QUOTE, ASSUME, AI = "engineering model", "published price or fee", "assumption", "AI calculation on published prices"
class Fam:
    def __init__(s, name, case, lines, nf, base=1.0):
        s.name, s.case, s.l, s.lca, s.base, s.nf = name, case, lines, nf, base, nf * base
    def gross(s, crf=CRF): return sum(x.v(crf) for x in s.l.values())
    def net(s, crf=CRF): return s.gross(crf) / s.nf

def finish(d, om, om_src, om_tag, install, mult, mult_src, decom, crew=0):
    """Add O&M, owner's costs and decommissioning. install = $/(t/yr) without contingency."""
    k = sum(k_of(x.cap) for n, x in d.items() if n in ("contactor and air movement", "regeneration"))
    knight = k + install * (mult - 1)
    d["O&M, labor, tax, insurance"] = L(0, (om(k) if callable(om) else om * knight / UP) + crew, om_src, om_tag, MODEL)
    d["owner's costs and contingency"] = L(ch(install * (mult - 1)), 0, mult_src, "A on S", ASSUME)
    d["decommissioning"] = L(0, decom * knight * SFF / UP, f"{decom:.0%} of plant cost, sinking fund; no note covers it", "A", ASSUME)
    return {n: d[n] for n in LINES if n in d}

def zero(why): return L(0, 0, why, "A", ASSUME)
def land(m2): return L(ch(m2 * 3000 / 4046.86), 0, f"{m2} m2 per t/yr (contactor note) at $3,000/acre (ancillary note)", "D", ASSUME)

# ------------------------------------------------------------------ shared back end, $/t of gas handled
def compress(case, f):
    tot, p = {"documented": (16.43, .06), "central": (13.95, .03), "best": (11.6, .03)}[case]
    e = 83 * p; c = (tot - e) * .7                       # 70 % of non-energy cost is capital [A]
    return L(c * f, (tot - c) * f, "ancillary: complete plant with dehydration, 1 Mt/y at $60 and $30/MWh; about 2 Mt/y for best", "D", MODEL)
def transport(case, f):
    return L(0, {"documented": 4.38, "central": 1.7, "best": 0}[case] * f, "ancillary: 100 km at 1 and 4.3 Mt/y; none if on the storage site", "S/A", MODEL)
def store(case, f):
    return L(0, {"documented": 10.17, "central": 6.29, "best": 2.06}[case] * f, "ancillary: NETL Mt Simon 1.4 Mt/y; NETL best site; GCCSI open aquifer", "S", MODEL)
def mrv_geo(case):
    return L(0, {"documented": 4.0, "central": 2.42, "best": 1.77}[case],
             "mrv: Isometric $3 + $1 capture metering; metered plant with Puro fee; single 1 Mt/y site with Puro fee. Reservoir monitoring sits in storage", "D/A", QUOTE)
MULT = {"documented": 1.72, "central": 1.55, "best": 1.38}
MSRC = "ancillary sec. 4: overnight cost 1.38-1.72 x installed cost"
DEC = {"documented": .10, "central": .10, "best": .05}
NF = {"documented": .85, "central": .90, "best": .97}

# hydroxide film contactor: (capital, sheet renewal, liquid gear capital, kWh/t). Contactor maintenance is left to O&M.
FILM = {"documented": (17.3, 0, 0, 82), "central": (8.56, 0, 2.5, 19), "best": (8.56, 0, .9, 19), "curtain": (2.65, 3.50, .9, 19), "low": (.36, .17, .9, 19)}
FSRC = {"documented": "Keith mature-plant contactor (cycle, regeneration notes) with 82 kWh/t for fans and pumps",
        "central": "contactor: rigid cassettes, wind-driven, plus central liquid gear", "best": "contactor: rigid cassettes, central values (hung curtains are implausible until tested: contactor check), plus low liquid gear",
        "curtain": "contactor: hung curtains, central values, buildability unproven",
        "low": "contactor: every low value at once"}
def film(case, usd_kwh):
    c, r, g, e = FILM[case]
    return L(c + g, r + e * usd_kwh, FSRC[case], "D", MODEL if case == "documented" else AI)

# ------------------------------------------------------------------ (a) hydroxide, calcium loop
def fam_a(case):
    p, g = (.06, 3.5) if case == "documented" else (.03, 3.0)
    f = 1.30                                              # t handled per t from air: kiln fuel CO2 is stored too
    d = {"contactor and air movement": film(case, p),
         "sorbent": L(0, {"documented": 1.49, "central": 1.49, "best": 1.2}[case], "sorbent: measured drift plus design purge", "D", "pilot measurement plus design"),
         "regeneration": L(30.63, 5.25 * g + 112 * p, "regeneration: Keith C mature plant; its O&M share moved to the O&M line", "D", MODEL),
         "water": zero("inside Keith's O&M") if case == "documented" else L(0, 4.7 * (1.0 if case == "central" else .5), "4.7 t/t (Keith 2018, 20 C and 64% RH); $1 and $0.50/m3 assumed", "S/A", ASSUME),
         "land": land(9.0 if case == "documented" else 2.1), "compression": compress(case, f), "transport": transport(case, f),
         "storage or sink placement": store(case, f), "monitoring and registry": mrv_geo(case)}
    k_reg = k_of(30.63); k_con = k_of(d["contactor and air movement"].cap)
    if case == "documented":
        om, s = (lambda k: 26 + .02 * k / UP), "Keith C O&M $26/t plus 2 %/y tax and insurance (regeneration, ancillary)"
    else:
        r, t = (.03, .02) if case == "central" else (.02, .005)
        om, s = (lambda k: 12.01 + t * k_reg / UP + r * k_con / UP), f"Keith share for the loop $12.0 + {t:.1%}/y tax etc.; contactor at {r:.0%}/y (operations, moving fluid)"
    # Keith's capital already holds contingency: only owner's costs (20 %) are added to it
    kk = k_con + k_reg
    mult = 1.20 if case == "documented" else (1.20 * k_reg + MULT[case] * k_con) / kk
    return Fam("a", case, finish(d, om, s, "D", kk, mult, MSRC + "; 20 % owner's costs only on Keith capital", DEC[case]), NF[case])

# ------------------------------------------------------------------ (b) solid amine, temperature-vacuum swing
def fam_b(case):
    p = .06 if case == "documented" else .03
    if case == "documented":
        con = L(CRF * 174.686e6 / 1e5, 2156 * p, "NETL 2022 Case 0B-EB (purchased power), Exh. 6-3 and 6-9: total overnight cost $174.7M at 0.1 Mt/y, includes contactor, regeneration and compressor gear; fans and auxiliaries 2,156 kWh/t", "S/D", MODEL)
        reg = L(0, 1453 * p, "NETL 2022 Case 0B-EB: electric boiler 1,453 kWh/t; equipment is inside the contactor line", "S/D", MODEL)
    else:
        c, ch_k, e = (16.10, 92, 82) if case == "central" else (8.56, 29.5, 0)
        con = L(c + ch(ch_k), e * p, "contactor: cassettes at amine-like uptake (central) or film-like uptake (best) + sealed chamber hardware at $92 or $29.5 per t/yr (plant note, arrangement c, documented and best); fans 82 kWh/t or wind", "A on D", AI)
        reg = L(5.63, 4.1 * 3 + 1.3, "regeneration: midpoint of the Academies model range", "D", MODEL) if case == "central" else \
              L(2.67, 10.40, "regeneration: Academies model, low end, repriced", "D", MODEL)
    d = {"contactor and air movement": con,
         "sorbent": L(0, {"documented": 246.7, "central": 71.0, "best": 14.4}[case],
                      "sorbent: NETL generic $/kg and half-year life; $15/kg at 4.7 kg/t; $4.8/kg raw-material floor at 3 kg/t", "D", "second-hand plant use rate at an assumed price"),
         "regeneration": reg, "water": zero("inside NETL O&M") if case == "documented" else L(0, {"central": 1.6, "best": 0}[case], "steam loss 1.6 t/t at $1/m3, zero if condensate is recovered; no note covers it", "A", ASSUME),
         "land": land(9.0 if case == "documented" else 2.1),
         "compression": L(0, 111 * p, "NETL Case 0B-EB compression power; compressor capital is inside the contactor line", "S/D", MODEL) if case == "documented" else compress(case, 1), "transport": transport(case, 1),
         "storage or sink placement": store(case, 1), "monitoring and registry": mrv_geo(case)}
    k = k_of(con.cap) + k_of(reg.cap)
    if case == "documented": return Fam("b", case, finish(d, lambda _: 101, "NETL Case 0B-EB Exh. 6-10: fixed $85 + maintenance material $16", "D", k, 1.0, "inside NETL total overnight cost", .10), NF[case])
    return Fam("b", case, finish(d, .058 if case == "central" else .032, "NETL Case 0B-EB 5.8 %/y of overnight cost; wind-turbine 3.2 %/y as the only rotating analog", "D/A", k, MULT[case], MSRC, DEC[case]), NF[case])

# ------------------------------------------------------------------ (c) humidity swing into a mineral sink: enrich/plant/ledger_lines.csv, $/net t at 5, 7.5, 12.5 %
PLANT = {"documented": (.798, {"contactor and air movement": [(12.53, 15.50, 21.05), (.92, 1.15, 1.60)], "sorbent": [(580.63, 612.95, 666.55), (32.26, 34.05, 37.03)],
          "regeneration": [(4.49,) * 3], "water": [(57.46,) * 3], "O&M, labor, tax, insurance": [(4.14,) * 3, (2.76,) * 3, (33.84,) * 3], "land": [(.34,) * 3],
          "storage or sink placement": [(213.84,) * 3, (156.66,) * 3], "monitoring and registry": [(26.63,) * 3]}),
    "central": (.908, {"contactor and air movement": [(6.47, 8.08, 11.11), (.59, .74, 1.04)], "sorbent": [(43.04, 46.24, 51.63), (12.30, 13.21, 14.75)],
          "regeneration": [(4.96,) * 3], "water": [(48.84,) * 3], "O&M, labor, tax, insurance": [(1.51,) * 3, (1.51,) * 3, (11.01,) * 3], "land": [(.23,) * 3],
          "storage or sink placement": [(30.40,) * 3, (14.49,) * 3], "monitoring and registry": [(9.91,) * 3]}),
    "best": (.967, {"contactor and air movement": [(2.20, 2.83, 4.02), (.22, .28, .40)], "sorbent": [(12.82, 14.26, 16.75), (2.79, 3.10, 3.64)],
          "regeneration": [(.63,) * 3], "water": [(4.95,) * 3], "O&M, labor, tax, insurance": [(.43,) * 3, (.58,) * 3, (3.31,) * 3], "land": [(.16,) * 3],
          "storage or sink placement": [(1.53,) * 3, (0.0,) * 3], "monitoring and registry": [(2.48,) * 3]})}
PSRC = {"contactor and air movement": "enrich/plant: enclosure, mist, controls, ducts, blowers (the sheet itself is the sorbent)", "sorbent": "enrich/plant: resin plus forming",
        "regeneration": "enrich/plant: blower and pump power (evaporating water does the work)", "water": "enrich/plant", "O&M, labor, tax, insurance": "enrich/plant: maintenance, tax, labor",
        "land": "enrich/plant: land AND decommissioning", "storage or sink placement": "enrich/plant: cover, pipes, placement", "monitoring and registry": "enrich/plant, mrv"}
def fam_c(case):
    nf, d = PLANT[case]; out = {}
    for n in LINES:
        if n in d:
            t = {c: sum(x[i] for x in d[n]) * nf for i, c in enumerate(CRFS)}
            out[n] = L(0, 0, PSRC[n], "D/A", AI if n != "sorbent" else "trade price and assumed life", t)
        elif n == "owner's costs and contingency": out[n] = zero("inside the lines above (multiplier 1.38-1.72)")
    return Fam("c", case, out, nf)

# ------------------------------------------------------------------ (d) hydroxide film, waste lime, calcite left in place
NAOH = 1.07 * 40.0 / 56.11 * .463              # drift only, bought as caustic soda (sorbent note prices)
def fam_d(case, con=None, lagoon=False, lcrew=None, lmrv=None, base=None, water=None, mult=None):
    # moving lime, tank, filtration (opex, capital), soda with solids: recomputed components of regen.py
    p = .06 if case == "documented" else .03
    mv, tank, fcap, fop, soda = {"documented": (5.76, 2.69, 2.01, 6.46, 11.4), "central": (5.76, 2.69, 2.01, 6.46, 2.21), "best": (1.66, .07, 1.93, 2.91, .71)}[case]
    cake = {"documented": 2.87 / .8 * 1.64, "central": 2.87 / .8 * 1.64, "best": 2.75 / .8 * .50}[case]
    if lagoon: mv = tank = fcap = fop = cake = 0; soda = 1.96
    pm3, w = {"documented": 4.78, "central": 1.0, "best": .5}[case], 4.7
    crew = {"documented": 27, "central": 10, "best": 3.2}[case] if lcrew is None else lcrew
    d = {"contactor and air movement": film(con or case, p),
         "sorbent": L(0, (NAOH if case != "documented" else 1.49) + soda, "sorbent: drift loss as caustic soda; regeneration: soda left in the solids (unwashed cake in documented)", "D", "pilot measurement plus mill limit"),
         "regeneration": L(tank + fcap, mv + fop + (.06 if lagoon else 0), "regeneration: waste-lime causticizing, moving lime + tank + filter; waste lime priced at zero", "D/A", "AI scenario on literature chemistry"),
         "water": L(0, w * pm3 if water is None else water, "4.7 t/t (Keith 2018, fan contactor at 20 C and 64% RH); $4.78, $1, $0.50/m3; wash water not costed", "S/A", ASSUME),
         "land": land(9.0 if case == "documented" else 2.1),
         "storage or sink placement": L(0, cake, "one load-and-dump of filter cake at $1.64 or $0.50/t; regeneration note omits it", "A", ASSUME),
         "monitoring and registry": L(0, {"documented": 11.74, "central": 9.0, "best": 2.42}[case] if lmrv is None else lmrv,
             "mrv: metered reactor, 100 kt/y Isometric; one 150 kt/y site; pooled 1 Mt/y with Puro fee", "D", QUOTE)}
    k = k_of(d["contactor and air movement"].cap) + k_of(d["regeneration"].cap)
    b = {"documented": .31, "central": .85, "best": .95}[case] if base is None else base
    r = {"documented": .058, "central": .03, "best": .02}[case]
    return Fam("d", case, finish(d, r, f"operations: {r:.1%}/y of overnight cost{' (NETL Case 0B-EB)' if case == 'documented' else ''}, plus a site crew (plant note $27, 10, 3.2/t)", "D/A", k, mult or MULT[case], MSRC, DEC[case], crew), NF[case], b)

NAMES = {"a": "(a) hydroxide, calcium loop, saline storage", "b": "(b) solid amine, heat and vacuum, saline storage",
         "c": "(c) humidity-swing resin, mineral sink", "d": "(d) hydroxide film, waste lime, calcite in place"}
MAKE = {"a": fam_a, "b": fam_b, "c": fam_c, "d": fam_d}
F = {(f, c): MAKE[f](c) for f in "abcd" for c in CASES}

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows)
R = lambda x, n=2: f"{x:.{n}f}"

# ================================================================== 1-2 stacks
rows = []
print("1. STACKS, $/net t")
for f in "abcd":
    for c in CASES:
        x = F[f, c]
        print(f"  {NAMES[f]} {c}: " + " / ".join(R(x.net(q), 1) for q in CRFS) + f" at 5/7.5/12.5 %; gross {x.gross():.1f}, net factor {x.nf:.3f}")
    for n in LINES:
        if n in F[f, "best"].l:
            v = [F[f, c].l[n].v() / F[f, c].nf for c in CASES]
            print(f"      {n:32s}" + "".join(f"{y:9.2f}" for y in v) + f"   {v[2]/F[f,'best'].net()*100:4.0f} % of best")
    for c in CASES:
        x = F[f, c]
        for n, l in x.l.items():
            rows.append(["line", NAMES[f], c, n, R(l.v()), R(l.v(.05) / x.nf), R(l.v() / x.nf), R(l.v(.125) / x.nf), R(l.v() / x.gross() * 100, 1), l.src, l.tag, l.cls, "gross in note, divided by net factor" if f != "c" else "net in note"])
        rows.append(["total", NAMES[f], c, "TOTAL", R(x.gross()), R(x.net(.05)), R(x.net()), R(x.net(.125)), "100.0", f"net factor {x.lca} x additional share {x.base}", "D", "", ""])

# ================================================================== 3 waterfall
PRICE = 516.0
print("\n2. WATERFALL from the $516 average disclosed price, documented -> best, at the documented net factor, net factor last")
for f in "abcd":
    a, b = F[f, "documented"], F[f, "best"]; lvl = a.net()
    rows.append(["waterfall", NAMES[f], "0", "price paid today", "", "", R(PRICE), "", "", "claims: CDR.fyi average disclosed DACCS price, not a cost", "S", "price", "level"])
    rows.append(["waterfall", NAMES[f], "1", "price to documented stack (unexplained: margin, risk, first-plant cost, model gap)", "", "", R(lvl - PRICE), "", "", "difference", "D", "not attributable", "step"])
    out = [f"price->documented {lvl-PRICE:+.0f}"]
    for i, n in enumerate(LINES, 2):
        if n not in a.l and n not in b.l: continue
        s = (b.l[n].v() - a.l[n].v()) / a.nf; lvl += s
        m = (F[f, "central"].l[n].v() - a.l[n].v()) / a.nf
        rows.append(["waterfall", NAMES[f], str(i), n, "", "", R(s), "", "", f"of which documented to central {m:+.2f}; best value: {b.l[n].src}", b.l[n].tag, b.l[n].cls, "step"])
        out.append(f"{n} {s:+.1f}")
    s = b.net() - lvl; lvl += s
    rows.append(["waterfall", NAMES[f], "14", "net factor and additional share", "", "", R(s), "", "", f"{a.nf:.3f} to {b.nf:.3f}", "A", ASSUME, "step"])
    rows.append(["waterfall", NAMES[f], "15", "best-defensible stack", "", "", R(lvl), "", "", "end level", "D", "", "level"])
    assert abs(lvl - b.net()) < 1e-9
    print(f"  {f}: " + "; ".join(out) + f"; net factor {s:+.1f} = {lvl:.1f}; gap to $5 {lvl-5:.1f}")

# ================================================================== 4 targets
# lowest value that rests on a published plant design, model, price or measurement, $/gross t; None = nothing published
DOC = {"a": {"contactor and air movement": (17.3 + 2.46, "Keith mature design, $30/MWh"), "sorbent": (1.2, "measured drift plus design purge"), "regeneration": (49.74, "Keith mature design"),
             "O&M, labor, tax, insurance": (26, "Keith C, without tax and insurance"), "compression": (13.95 * 1.3, "NETL complete plant, 1 Mt/y"), "transport": (.68 * 1.3, "IPCC, 100 km at 40 Mt/y"),
             "storage or sink placement": (2.06 * 1.3, "GCCSI range low end"), "monitoring and registry": (1.02, "Puro list fee only")},
       "b": {"contactor and air movement": (131.0, "NETL Case 0B-EB plant capital, includes regeneration gear; no power"), "sorbent": (45, "$15/kg at 3 kg/t"), "regeneration": (13.07, "Academies model, low"),
             "O&M, labor, tax, insurance": (101, "NETL Case 0B-EB"), "compression": (13.95, "NETL complete plant, 1 Mt/y"), "transport": (.68, "IPCC, 100 km at 40 Mt/y"),
             "storage or sink placement": (2.06, "GCCSI range low end"), "monitoring and registry": (1.02, "Puro list fee only")},
       "c": {"contactor and air movement": ((8.08 + .74) * .908, "curtain and steel prices, assumed seals"), "sorbent": (57, "floor price, outdoor rate, 2 y"),
             "water": (8.6 * 4.78, "delivered mine water, Chile"), "O&M, labor, tax, insurance": (27, "published cost model, labor only"),
             "storage or sink placement": (30.40 * .908, "installed liner price on lab uptake"), "monitoring and registry": (8.3, "Puro fee, one 150 kt/y site")},
       "d": {"contactor and air movement": (17.3 + 2.46, "Keith mature design, $30/MWh"), "sorbent": (NAOH + 2.21, "drift plus kraft-mill washing limit"),
             "regeneration": (16.92, "published tailings and tank costs; process never built"), "O&M, labor, tax, insurance": (27, "published cost model, labor only"),
             "monitoring and registry": (8.3, "Puro fee, one 150 kt/y site")}}
trow = []
print("\n3. TARGETS for $5, $/net t (rule 1 proportional to best stack; rule 2 equal shares)")
for f in "abcd":
    b = F[f, "best"]; live = [n for n in LINES if n in b.l and b.l[n].v() > 0]; k = BUDGET / b.net()
    for n in live:
        best = b.l[n].v() / b.nf; t1, t2 = best * k, BUDGET / len(live); dv = DOC[f].get(n)
        d = dv[0] / b.nf if dv else None
        trow.append(["line", NAMES[f], n, R(best), R(d) if d else "none", R(t1, 3), R(t2, 3), R(best / t1, 1), R(best / t2, 1), R(d / t1, 1) if d else "", R(d / t2, 1) if d else "", dv[1] if dv else "nothing published in the notes"])
        print(f"  {f} {n:32s} best {best:7.2f} documented {('%.1f' % d) if d else 'none':>7} target {t1:6.2f} / {t2:5.2f}  gap {('%.0f' % (d/t1)) if d else '-':>5}x / {('%.0f' % (d/t2)) if d else '-':>4}x   best/target {best/t1:.1f}x / {best/t2:.1f}x")
M = 44.0095
def wmin(yout):                                   # kWh/t, 420 ppm -> yout at 25 C, small-capture limit
    y = 420e-6; g = lambda a: math.log(a)
    w = 8.314462 * 298.15 * (math.log(yout / y) + ((1 - yout) / yout) * math.log((1 - yout) / (1 - y)))
    return w * 1e6 / M / 3.6e6
air = 1e6 / M / (420e-6 * 101325 / (8.314462 * 298.15))
lim = [("minimum separation work, pure CO2", 118, "kWh/t", 118 * .03, "at $30/MWh; $2.36 at $20/MWh"),
       ("minimum separation work, 10% CO2", 71, "kWh/t", 71 * .03, "at $30/MWh"), ("minimum separation work, 1% CO2", 35, "kWh/t", 35 * .03, "at $30/MWh"),
       ("minimum work, 1 bar to 15 MPa", 78, "kWh/t", 78 * .03, "at $30/MWh; learning note"),
       ("air containing 1 t CO2 at 420 ppm", air, "m3/t", 5.0, f"$5 allows ${5/air*1e6:.2f} per million m3 with 100% capture"),
       ("same air at 75% capture through 100 Pa, 60% fan", air / .75, "m3/t", air / .75 * 100 / .6 / 3.6e6 * .03, "a design value, not a limit: wind can supply it"),
       ("heat to decompose CaCO3, 178 kJ/mol", 178 / M * 1, "GJ/t", 178 / M * 3, "at $3/GJ"),
       ("heat to release CO2 from bicarbonate or amine, 118-150 kJ/mol", 118 / M, "GJ/t, low end", 118 / M * 3, f"at $3/GJ; ${150/M*3:.1f} at 150 kJ/mol"),
       ("water, reversible humidity swing at 30% humidity", 2.6, "t/t", 1.3, "at $0.50/m3; $12.4 at $4.78/m3"),
       ("portlandite consumed, stoichiometric", 74.093 / M, "t/t", 74.093 / M / .82 / .65 * .50, "waste lime free, moved wet at $0.50/t"),
       ("quicklime if bought instead of found", 56.077 / M, "t/t", 56.077 / M * 260, "at $260/t; buying the base is excluded"),
       ("calcite produced", 100.087 / M, "t/t", 100.087 / M * .5, "at $0.50/t to move once")]
print("  physical limits:")
for n, v, u, usd, nt in lim:
    print(f"    {n}: {v:,.4g} {u} = ${usd:.2f}/t ({nt})")
    trow.append(["limit", "all", n, R(usd), "", "", "", "", "", "", "", f"{v:.4g} {u}; {nt}"])
print(f"    check of minimum work: pure {wmin(.999999):.0f}, 10 % {wmin(.10):.0f}, 1 % {wmin(.01):.0f} kWh/t (slip limit, no depletion)")

# ================================================================== 5 learning
def curve(c0, fl, tgt, lr, q0=1e4, above=BUDGET):
    if tgt <= fl: return None
    b = -math.log2(1 - lr); x = ((c0 - fl) / (tgt - fl)) ** (1 / b); q = q0 * x
    tot = fl * (q - q0) + (c0 - fl) * q0 * (x ** (1 - b) - 1) / (1 - b)
    return math.log2(x), q, tot - above * (q - q0)
chk = curve(PRICE, 0, 5, .20); assert abs(chk[0] - 20.8) < .05 and abs(chk[2] / 43e9 - 1) < .03   # learning note's row
print("\n4. LEARNING from $516 at 10,000 t: doublings, cumulative t, spending above $5/t")
S = lambda r: "never" if r is None else f"{r[0]:.1f} dbl, {r[1]:.2g} t, ${r[2]:.2g}"
def lrow(f, goal, lr, r): trow.append(["learning", f, f"{goal}, {lr:.0%} per doubling", "", "", "", "", "", "", "", "", S(r) + " (doublings, cumulative tonnes, spending above $5/t)" if r else "never"])
for f in "abcd":
    s = F[f, "best"].net()
    for lr in (.10, .15, .20):
        for goal, fl, tg in (("best stack, no floor", 0, s), ("within 10 % of best stack, floor = stack", s, 1.1 * s), ("$5, no floor", 0, 5), ("$5, floor = stack", s, 5)):
            lrow(NAMES[f], goal, lr, curve(PRICE, fl, tg, lr))
        print(f"  {f} {lr:.0%}: to stack {s:.0f}, no floor: {S(curve(PRICE,0,s,lr))} | within 10 % of stack, floor = stack: {S(curve(PRICE,s,1.1*s,lr))} | to $5, floor = stack: {S(curve(PRICE,s,5,lr))}")
for lr in (.10, .15, .20): print(f"  any family, {lr:.0%}, to $5 with no floor: {S(curve(PRICE,0,5,lr))}")

# ================================================================== 6 research levers and sensitivities on (d)
D0 = F["d", "best"].net()
print(f"\n5. LEVERS on the lowest stack, (d) best = {D0:.1f}")
def show(n, x):
    print(f"  {n}: {x.net():.1f} ({x.net()-D0:+.1f})")
    rows.append(["sensitivity", NAMES["d"], "best", n, R(x.gross()), "", R(x.net()), "", "", f"change {x.net()-D0:+.2f}", "A", "AI scenario", "one change to the best stack"])
lv = lambda **k: fam_d("best", **k)
show("lagoon percolation (no digging, tank, filter, cake)", lv(lagoon=True))
show("contactor at every low value", lv(con="low")); show("hung curtains instead of rigid cassettes (unproven)", lv(con="curtain"))
show("crew 5 people per 1 Mt/y ($0.67)", lv(lcrew=.67)); show("water free", lv(water=0)); show("monitoring $0.98 (Verra-type levy)", lv(lmrv=.98))
show("additional share 1.00", lv(base=1)); show("additional share 0.85", lv(base=.85)); show("additional share 0.31 (69 % natural)", lv(base=.31))
show("no contingency or owner's costs", lv(mult=1.0001)); show("no separate site crew (if the % rate already holds labor)", lv(lcrew=0))
allx = lv(lagoon=True, con="low", lcrew=.67, lmrv=.98, water=0, base=1); show("ALL of the above at once (not a result)", allx)
print(f"    its lines: " + ", ".join(f"{n} {l.v()/allx.nf:.2f}" for n, l in allx.l.items()))
show("lagoon plus low contactor", lv(lagoon=True, con="low"))
c_ = F["c", "best"]; w_ = c_.l["water"].v() / c_.nf
for price in (1.0, 4.78):
    v_ = c_.net() + w_ * (price / .5 - 1)
    print(f"  (c) best with water at ${price}/m3 instead of $0.50: {v_:.1f}")
    rows.append(["sensitivity", NAMES["c"], "best", f"water at ${price}/m3", "", "", R(v_), "", "", f"change {v_-c_.net():+.2f}", "D/A", "AI scenario", "one change to the best stack"])
b = F["b", "best"]; q = 3.4 / .85 * .0562
print(f"  (b) best if its 3.4 GJ comes from a gas boiler without capture: {q:.2f} t CO2/t, net factor {b.nf-q:.2f}, ${b.gross()/(b.nf-q):.0f}")
for f in "ab":
    x = F[f, "best"]; e = sum(x.l[n].v() for n in ("compression", "transport", "storage or sink placement")) / x.nf
    print(f"  ({f}) best back end alone (compression, transport, storage): ${e:.1f}")
print(f"  (d) with purchased quicklime: + ${56.077/M/.95*260/F['d','best'].nf:.0f}/t; supply 5.7-8.5 Mt CO2/y (sink note)")

# ================================================================== ledger
lr = []
SCALE = {"a": "1 (model)", "b": "0.1 documented; 1 otherwise (model)", "c": "0.15 (one site)", "d": "0.15 (one site); 5.7-8.5 supply ceiling"}
BIND = {"a": "calcium-loop equipment and heat", "b": "sorbent, contactor capital, compression", "c": "resin price and life; clean water", "d": "contactor; solids handling; waste-lime supply and additionality"}
MISS = {"a": "limestone beyond purge; interest during construction; dollar-year escalation", "b": "fouling; a vacuum-tight chamber for central and best (only a lidded pit is priced); interest during construction; dollar-year escalation",
        "c": "dust, freeze and asbestos control; interest during construction; dollar-year escalation", "d": "a verified unused lime deposit; wash water and dilute soda disposal; alkaline leachate; agitation; loss of cement use of the lime; interest during construction; dollar-year escalation"}
for f in "abcd":
    for c in CASES:
        x = F[f, c]
        lr.append(["levers synthesis", f"{NAMES[f]}, {c}", "AI synthesis of AI calculations", "mixed 2009-2026", R(x.gross(), 1), R(x.nf, 3), R(x.net(), 1), R(F[f, "best"].net(), 1) if c == "best" else "", "A", SCALE[f],
                   "; ".join(x.l), MISS[f], BIND[f], "contactor; sorbent; regeneration; operations; ancillary; mrv; enrich/plant", "D on A"])
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), lr)
write("waterfall.csv", ["kind", "family", "case_or_step", "line", "gross_usd_per_t_7.5pct", "net_usd_per_t_5pct", "net_usd_per_t_7.5pct", "net_usd_per_t_12.5pct", "share_pct", "source", "tag", "evidence_class", "basis"], rows)
write("targets.csv", ["kind", "family", "line", "best_defensible_usd_per_net_t", "best_documented_usd_per_net_t", "target_proportional", "target_equal_share", "best_over_target_prop", "best_over_target_equal",
                      "documented_over_target_prop", "documented_over_target_equal", "note"], trow)
