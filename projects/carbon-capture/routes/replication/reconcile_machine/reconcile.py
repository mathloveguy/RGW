#!/usr/bin/env python3
"""Reconcile two AI desk estimates of the hydroxide / calcium-loop air-capture plant.
Stdlib only, no network. Reads ../../basis and ../machine CSVs; writes bridge.csv and quote.csv here.
2025 USD per net tonne unless a name says gross or 2016. Tags: S source, D derived, A assumed, N sibling note."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
def read(*p):
    with open(os.path.join(HERE, *p), newline="") as f: return list(csv.DictReader(f))
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ---- price indices, from the dollar-year audit [N]
IX = {int(r["year"]): r for r in read("..", "..", "basis", "indices.csv")}
def cepci(y): return float(IX[2025]["cepci_capital"]) / float(IX[y]["cepci_capital"])
def defl(y): return float(IX[2025]["gdp_deflator_2017_100"]) / float(IX[y]["gdp_deflator_2017_100"])
CAP, OP = cepci(2016), defl(2016)

# ---- Keith et al. 2018, opened for this note [S]
NTH = dict(contactor=132.8, pellet=94.8, calciner=63.6, asu=46.7, compressor=15.5, turbine=5.8, power=26.7,
           fines=24.8, other=77.0, buildings=5.8, transformer=16.7)     # Table 3, Nth TDFC, $M 2016
TDFC_N, TPC_N, CAPY, U, CRF = 510.1, 779.5, 0.98, 0.90, 0.075
UNIT = TPC_N / TDFC_N / CAPY                      # $M direct -> $ per t/yr with indirects and contingency
CI_A, CI_C, OM_A, OM_C, GAS_A, GAS_C, KWH_C = 1146, 694, 42, 26, 8.81, 5.25, 366     # Table 2
KWH_COMP = 132 * 1.30                             # Table 1 compressor power x 1.30 t handled
KWH = KWH_C - KWH_COMP                            # plant C, product at 0.1 MPa
def ch(k, crf=CRF): return k * crf / U            # $ per t/yr -> $ per gross t
FAN_K = NTH["contactor"] * UNIT
NONCON_K = CI_C - FAN_K - NTH["compressor"] * UNIT  # rest of plant C, less compressor
OM_NOCOMP = OM_C * (1 - NTH["compressor"] / TDFC_N)

# ---- the two sides
def study(fam, case):
    d = {}
    for r in read("..", "..", "basis", "lines.csv"):
        if r["route"].startswith(f"({fam})") and r["case"] == case:
            d.setdefault((r["line"], r["kind"]), []).append((float(r["value_2025_with_publication_year"]), r["basis"], float(r["value"])))
    return d
def rep(arch, case):
    return {r["line"]: float(r["usd_per_t_gross"]) for r in read("..", "machine", "lines.csv")
            if r["architecture"].startswith(arch) and r["case"] == case and r["usd_per_kwh"] == "0.03"}
ANC = ("compression", "transport", "storage or sink placement", "monitoring and registry", "owner's costs and contingency", "decommissioning")
def s(d, line, kind=None, word=""):
    return sum(v for (l, k), x in d.items() if l == line and kind in (None, k) for v, b, _ in x if word in b)
def total(d, capture=True): return sum(v for (l, k), x in d.items() if not (capture and l in ANC) for v, b, _ in x)

NF_S = dict(documented=.85, central=.90, best=.97)
NF_R = dict(documented=.90, central=.90, best=.94)  # ruled: Keith LCA 0.9; best [D] below (independent check: was .95)
IDC = 1.0556 ** 1.5 - 1                             # three-year build, roadmap note [A/N]
SFF = .0556 / (1.0556 ** 25 - 1)                    # sinking fund, levers note [N]

# ---- reconciled model, 2025 USD per GROSS tonne, capture plant only
def ruled(case, contactor=None, tax=None, capidx=CAP, crf=CRF, capk=None):
    """contactor 'fan' or 'wind'; tax = share of plant cost a year; capk = override of total capital, $ per t/yr in 2025 money."""
    contactor = contactor or ("wind" if case == "best" else "fan")
    q = crf / CRF
    if case == "documented":                        # published baseline A, early plant, gas supplies all power
        con, rest = ch(212.2 * 1126.8 / 697.7 / CAPY) * capidx, 0
        rest = ch(CI_A - 19.9 * 1126.8 / 697.7 / CAPY) * capidx - con
        gas, kwh, om, tax, water = GAS_A * 3.5, 0, OM_A, .02 if tax is None else tax, 0
    else:
        b, bn = study("a", case), NF_S[case]
        con = ch(FAN_K) * capidx if contactor == "fan" else s(b, "contactor and air movement", "cap") * bn
        rest = ch(NONCON_K) * capidx
        gas = GAS_C * (3.5 if case == "central" else 3.0)
        kwh = KWH if contactor == "fan" else KWH - 82 + 19
        om = OM_NOCOMP
        tax = (.02 if case == "central" else .005) if tax is None else tax
        water = 4.7 * (.5 - .1) if case == "central" else 0
    if capk: rest = ch(capk) - con
    cap = (con + rest)
    land = {"documented": .74 * .85, "central": .16 * .9, "best": .15 * .97}[case]
    x = {"contactor capital": con * q, "other plant capital": rest * q, "gas": gas,
         "power, air side": (0 if case == "documented" else 82 if contactor == "fan" else 19) * .03,
         "power, rest": 0 if case == "documented" else (KWH - 82) * .03, "O&M, sorbent, water": om * OP + water,
         "tax and insurance": tax * cap / CRF, "land": land * q, "interest during construction": IDC * (cap + land) * q}
    return x, cap

def allin(case, **kw):
    x, cap = ruled(case, **kw); nf = NF_R[case]; d = study("a", case); q = kw.get("crf", CRF) / CRF
    g = NF_S[case]                                  # sibling lines are net; back to gross
    fco2 = 1.48 / 1.30 if case == "documented" else 1.0
    comp = s(d, "compression") * g
    if case == "documented": comp -= 83 * .06 * 1.30  # plant A's gas already powers the compressor
    ccap = {"documented": (16.43 - 83 * .06), "central": (13.95 - 83 * .03), "best": (11.6 - 83 * .03)}[case] * .7 * 1.30
    con = x["contactor capital"] / q
    wind = kw.get("contactor", "wind" if case == "best" else "fan") == "wind"
    own = .20 * (cap - con) + (.38 if wind else .20) * con
    dec = {"documented": .10, "central": .10, "best": .05}[case] * (cap + own) / CRF * SFF
    y = {"compression": (comp + ccap * (q - 1)) * fco2, "transport": s(d, "transport") * g * fco2, "storage": s(d, "storage or sink placement") * g * fco2,
         "monitoring and registry": s(d, "monitoring and registry") * g, "owner's costs": own * q, "decommissioning": dec,
         "interest on compressor and owner's costs": IDC * (ccap * fco2 + own) * q}
    return {k: v / nf for k, v in x.items()}, {k: v / nf for k, v in y.items()}

# ---- bridge
rows, chk = [], {}
def bridge(case):
    d, r = study("a", case), rep("A1", case); f = NF_S[case]
    esc = 1.33 if case == "central" else 1.25
    x, _ = ruled(case); R = lambda *k: sum(x[i] for i in k) / f
    gas_s = 5.25 * 3.0 / f
    om_s = [s(d, "O&M, labor, tax, insurance", "op"), s(d, "O&M, labor, tax, insurance", "cap", "tax on"), s(d, "O&M, labor, tax, insurance", "cap", "upkeep")]
    # interest: split what belongs to the capture plant from compressor and owner's costs
    idc = s(d, "interest during construction"); v = lambda l: sum(q[2] for (a, k), z in d.items() if a == l and k == "cap" for q in z)
    capcap = v("contactor and air movement") + v("regeneration") + v("land")
    idc_total = sum(q[2] for q in d[("interest during construction", "plant")])
    inside = idc * capcap / (idc_total / IDC)
    con16, oth16, om16 = r["contactor capital"] / esc, r["other capital"] / esc, r["labour, upkeep, overhead"] / esc
    turb = ch(NTH["turbine"] * UNIT)
    bop16 = ch((NTH["other"] + NTH["buildings"] + NTH["transformer"]) * UNIT)
    core_s = s(d, "regeneration", "cap") - turb * CAP / f
    core_r = (oth16 - bop16) * CAP / f
    bop_r = bop16 * CAP / f
    rest_ruled = R("other plant capital")
    L = [
     ("contactor capital", s(d, "contactor and air movement", "cap"), con16 * CAP / f, R("contactor capital"),
      "study: wind-driven cassettes, $2.31 per m2 of surface before escalation; replication: published fan contactor (vendor estimate)",
      "replication for central (built type, SPX estimate); study's wind design only in best (nobody has built one)", "keith2018 Table 3, p. 16"),
     ("air-side power", s(d, "contactor and air movement", "now"), r["air-side electricity"] / f, R("power, air side"),
      "study 19 kWh/t (pumps); replication 69 kWh/t (fans, no pumps)", "neither: published 61 fan + 21 pump = 82 kWh/t; 19 in best with wind", "keith2018 Table 1"),
     ("kiln, pellet reactor, oxygen, filter", core_s, core_r, core_s,
      "both use the same published Nth-plant lines", "agree", "keith2018 Table 3"),
     ("other equipment, buildings, transformer, steam turbine", turb * CAP / f, bop_r, rest_ruled - core_s,
      "study keeps the turbine but omits $99.5M of direct cost in three lines; replication includes them, drops turbine", "replication; ruled value is what plant C's printed $694 per t/yr leaves", "keith2018 Tables 2 and 3"),
     ("gas", gas_s, r["regeneration heat"] / f, R("gas"), "5.25 GJ/t both; $3.0 against $3.5 per GJ",
      "replication for central (published price; the US laboratory study used $4.42 per MMBtu); study's $3.0 for best", "keith2018 Table 2; netl_solvent Exh. 5-11"),
     ("other power", s(d, "regeneration", "now") - gas_s, r["other electricity"] / f, R("power, rest"),
      "study 112 kWh/t; replication 187 central, 108 best", "study: the replication took off 110 kWh for the compressor, the paper implies 132 x 1.30 = 172", "keith2018 Tables 1 and 2"),
     ("labour, upkeep, sorbent, water", om_s[0] + om_s[2] + s(d, "sorbent") + s(d, "water"), om16 * OP / f, R("O&M, sorbent, water"),
      "study: 46% of the published $26, plus its own contactor upkeep, sorbent and water; replication: $30 central, $23 best",
      "neither: $26 is the row for this plant and already holds water and make-up; $23 is for a plant given free oxygen", "keith2018 Table 2, p. 18"),
     ("property tax and insurance", om_s[1], 0, R("tax and insurance"),
      "study 2% (best 0.5%) a year on the loop only; replication none", "study on principle, but on the whole plant", "netl_solvent Exh. 5-11 ($27 of $45 fixed); keith2018 names labour as dominant"),
     ("land", s(d, "land"), 0, R("land"), "", "study", "sibling note"),
     ("interest during construction, capture plant", inside, 0, R("interest during construction"), "study 8.45% of capital; replication none",
      "study: a real cost, not in the overnight figure", "netl_solvent Exh. 5-10 (9.3% uplift)"),
     ("interest on compressor and owner's costs", idc - inside, 0, 0, "study left it inside a capture-only figure", "replication: it belongs in the all-in figure", "basis/lines.csv")]
    sub = [sum(z[i] for z in L) for i in (1, 2, 3)]
    cap16, op16 = con16 + oth16, om16
    e = (cap16 * esc + op16 * esc - cap16 * CAP - op16 * OP) / f
    L.append(("price year", 0, e, 0, f"study {CAP:.2f} on capital, {OP:.2f} on upkeep; replication {esc} on both", "study: an index read from its publisher; the replication's factor is assumed", "basis/indices.csv"))
    nr = NF_R[case]
    L.append(("net tonnes per gross tonne", 0, (sub[1] + e) * (f / dict(central=.90, best=.95)[case] - 1), sub[2] * (f / nr - 1), f"study {f}, replication {dict(central=.90, best=.95)[case]}",
              "same" if case == "central" else "replication: upstream gas losses alone give about 0.94", "keith2018 p. 20 (0.9 at 8.81 GJ/t)"))
    out = [sum(z[i] for z in L) for i in (1, 2, 3)]
    for n, a, b, c, why, who, src in L:
        rows.append([case, n, f"{a:.2f}", f"{b:.2f}", f"{b-a:+.2f}", f"{c:.2f}", why, who, src])
    rows.append([case, "TOTAL capture only", f"{out[0]:.2f}", f"{out[1]:.2f}", f"{out[1]-out[0]:+.2f}", f"{out[2]:.2f}", "", "", ""])
    pub = [float(z["net_cost_usd_per_net_t"]) for z in read("..", "machine", "results.csv") if z["architecture"].startswith("A1") and z["case"] == case and z["usd_per_kwh"] == "0.03"][0]
    assert abs(out[0] - total(d)) < .02 and abs(out[1] - pub) < .1, (case, out, total(d), pub)
    assert abs(out[2] - sum(allin(case)[0].values())) < .01, (out, sum(allin(case)[0].values()))
    return L, out
B = {c: bridge(c) for c in ("central", "best")}
write("bridge.csv", ["case", "line", "study", "replication", "replication_minus_study", "reconciled", "difference", "better_supported", "source"], rows)

# ---- quote
Q = []
def q(item, case, v, tag, note): Q.append([item, case, f"{v:.1f}", tag, note])
for c in ("documented", "central", "best"):
    d = study("a", c); x, y = allin(c)
    q("study, capture only", c, total(d), "N", "sum of basis/lines.csv; the basis note prints 142.6 and 115.4 because it scales rounded totals")
    q("study, all-in", c, total(d, False), "N", "basis/lines.csv")
    q("replication, capture only", c, [float(z["net_cost_usd_per_net_t"]) for z in read("..", "machine", "results.csv") if z["architecture"].startswith("A1") and z["case"] == c][0], "N", "machine/results.csv")
    q("RECONCILED capture only", c, sum(x.values()), "D on S and A", "baseline A early plant" if c == "documented" else "plant C, mature" + (", fan contactor" if c == "central" else ", untested wind contactor"))
    q("RECONCILED all-in, class A", c, sum(x.values()) + sum(y.values()), "D on S and A", "")
    for k, v in {**x, **y}.items(): q("  line: " + k, c, v, "D", "")
def both(label, case, note, **kw):
    x, y = allin(case, **kw); q("sensitivity, capture only: " + label, case, sum(x.values()), "D", note); q("sensitivity, all-in: " + label, case, sum(x.values()) + sum(y.values()), "D", note)
both("fan contactor", "best", "no untested contactor", contactor="fan")
both("wind contactor", "central", "the study's design choice", contactor="wind")
both("no property tax or insurance", "central", "as in the replication and Keith 2018", tax=0)
both("general deflator on capital", "central", "1.31 instead of 1.49", capidx=OP)
both("5% capital charge", "central", "", crf=.05); both("12.5% capital charge", "central", "", crf=.125)
q("sensitivity, capture only: added if the contactor costs $285 per t/yr", "central", ch(285 - FAN_K) * CAP / .9, "D on S", "Keith 2018 p. 19 text; Table 3 gives $207 mature, $350 early; the text does not explain which")
# US laboratory solvent study [S], Case 1, March 2020 dollars
N = dict(tpc=1345, comp=45, fixed=44.5, var=59.3, fuel=46.2); c20, o20 = cepci(2020), defl(2020)
# its capital per net tonne a year is already per tonne delivered at 85% use, so no division by use
ncap = (N["tpc"] - N["comp"]) * CRF * c20
q("cross-check: US laboratory solvent plant, capture only", "documented", ncap * (1 + IDC) + (N["fixed"] + N["var"]) * o20 + N["fuel"], "D on S", "NETL 2022 Case 1, 0.9 Mt/yr net; 7.5% charge, compressor capital removed, owner's costs removed; compressor fuel and upkeep remain")
q("cross-check: same as published, 2020 USD, without transport and storage", "documented", 276.9, "S", "Exhibit 5-13; includes compression and owner's costs")
both("US laboratory capital on the mature plant", "central", "same process, other estimator; includes its gas power plant, so somewhat high", capk=(N["tpc"] - N["comp"]) * NF_R["central"] * U * c20)
# ---- independent check, second AI session, 31 Dec 2026
# Keith Table 2 at 7.5 % and 90 % use [S], restated: capital x CEPCI, O&M, gas and power x deflator, over net factor 0.90
for name, case, ci, om, gj, kwh in (("A", "documented", CI_A, OM_A, GAS_A, 0), ("C", "central", CI_C, OM_C, GAS_C, KWH_C)):
    pub2016 = ch(ci) + om + gj * 3.5 + kwh * .03
    q(f"check: paper plant {name} as published, 2016 USD per captured t, with 15 MPa compression", case, pub2016, "D on S", "")
    q(f"check: paper plant {name} restated, 2025 USD per net t, with compression", case, (ch(ci) * CAP + (om + gj * 3.5 + kwh * .03) * OP) / .9, "D on S and N", "no tax, insurance or construction interest")
    x, y = allin(case)
    q(f"check: reconciled capture plus compression, less tax, insurance and construction interest (plant {name})", case,
      sum(x.values()) + y["compression"] - x["tax and insurance"] - x["interest during construction"], "D", "compare with the line above")
x, _ = allin("central")
q("sensitivity, capture only: no property tax, insurance or construction interest", "central", sum(x.values()) - x["tax and insurance"] - x["interest during construction"], "D", "the paper's own scope")
q("check: US laboratory solvent plant with gas at $3.5/GJ", "documented", ncap * (1 + IDC) + (N["fixed"] + N["var"]) * o20 + N["fuel"] * 3.5 / 4.19, "D on S", "its own gas price is $4.19/GJ")
# power carbon: central uses 0.366 MWh/t (paper plant C) and a 0.90 factor borrowed from the all-gas plant
gasonly = 1 - .1 * GAS_C / GAS_A
for g in (100, 300):
    nf = gasonly - KWH_C / 1000 * g / 1000
    q(f"sensitivity, all-in: power at {g} kg CO2/MWh", "central", sum(sum(z.values()) for z in allin("central")) * NF_R["central"] / nf, "D on S", f"net factor {nf:.3f} = {gasonly:.3f} less grid emissions")
# solid amine
for c in ("documented", "central", "best"):
    d = study("b", c); q("solid amine, study capture only", c, total(d), "N", ""); q("solid amine, study all-in", c, total(d, False), "N", "")
    q("solid amine, replication capture only", c, [float(z["net_cost_usd_per_net_t"]) for z in read("..", "machine", "results.csv") if z["architecture"].startswith("B") and z["case"] == c][0], "N", "")
    if c != "documented":
        r = rep("B", c); nr = {"central": .9, "best": .95}[c]  # sibling solid-amine figure, unchanged
        q("  solid amine sorbent, study", c, s(d, "sorbent"), "N", ""); q("  solid amine sorbent, replication", c, r["sorbent make-up"] / nr, "N", "")
d = study("b", "best"); new = 3 * 15 * defl(2019) / .97
q("solid amine, 3 kg/t at $15/kg: capture only", "best", total(d) - s(d, "sorbent") + new, "D on N", "low sorbent use at lowest published price, 2019 dollars escalated; one-line sensitivity, superseded by ../reconcile_amine")
q("solid amine, 3 kg/t at $15/kg: all-in", "best", total(d, False) - s(d, "sorbent") + new, "D on N", "still no vacuum-tight chamber priced")
write("quote.csv", ["item", "case", "usd_2025_per_net_t", "tag", "note"], Q)
# ---- rows for the study's merged ledger (header as routes/challenge/ledger.csv)
LH = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
      "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
INC_CAP = "capture plant capital; gas; purchased power; labor, upkeep, sorbent, water; property tax and insurance; land; construction interest on the plant"
INC_ALL = INC_CAP + "; compression; transport; storage; monitoring and registry; owner's costs and their interest; decommissioning"
UNSETTLED = ("vendor quote for contactor and pellet reactor; make-up chemicals (US laboratory far above the paper); "
             "tax and insurance assumed outside the paper's upkeep (central capture 166 without); running hours; ")
NOT_ALL = "compression, transport, storage, monitoring, owner's costs and decommissioning are not included; "
BIND = {"documented": "plant capital (early plant); gas price", 
        "central": "plant capital (US laboratory's higher figure gives about 313 all-in); power at $30/MWh and at most about 100 kg CO2/MWh (270 all-in at 300); tax and insurance",
        "best": "untested wind-driven wet contactor; power price and carbon intensity; plant capital; tax and insurance"}
LG = []
def led(case, scope, **kw):
    x, y = allin(case, **kw); v = sum(x.values()) + (sum(y.values()) if scope == "all-in" else 0)
    fans = kw.get("contactor") == "fan"
    name = f"hydroxide and calcium loop, reconciled, {'best on paper' if case == 'best' else case}{' with fans' if fans else ''}, {'all-in' if scope == 'all-in' else 'capture only'}"
    miss = (NOT_ALL if scope != "all-in" else "") + UNSETTLED + ("power carbon not in net factor (gas-fired plant)" if case == "documented" else "power price and carbon intensity")
    bind = BIND["central" if fans else case]
    LG.append(["replication/reconcile_machine", name, "AI reconciliation of two AI desk estimates", 2025, f"{v*NF_R[case]:.1f}", f"{NF_R[case]:.2f}",
               f"{v:.1f}", f"{v:.1f}", "A", 1, INC_ALL if scope == "all-in" else INC_CAP, miss, bind,
               "keith2018;netl_solvent;basis_note;replication_note;levers_note", "D on S and A"])
for c in ("documented", "central", "best"): led(c, "all-in")
led("best", "all-in", contactor="fan")
for c in ("documented", "central", "best"): led(c, "capture")
write("ledger.csv", LH, LG)
assert ",".join(LH) == open(os.path.join(HERE, "..", "..", "challenge", "ledger.csv")).readline().strip()
if __name__ == "__main__":
    print(f"kWh/t at 0.1 MPa {KWH:.0f}; fan contactor ${FAN_K:.0f} and rest ${NONCON_K:.0f} per t/yr (2016); best net factor check {1-.1*GAS_C/GAS_A:.3f}")
    for z in rows: print(" | ".join(z[:6]))
    for z in Q: print(" | ".join(z[:3]))
