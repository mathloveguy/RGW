#!/usr/bin/env python3
"""Reconcile two AI desk estimates of a solid-amine air-capture plant with underground storage.
Stdlib only, no network. Reads ../../basis and ../machine CSVs; writes bridge.csv and quote.csv here.
2025 USD. "Gross" = per tonne captured; "net" = per tonne after the plant's own emissions.
Tags: S source opened, D derived, A assumed, N sibling note."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
def read(*p):
    with open(os.path.join(HERE, *p), newline="") as f: return list(csv.DictReader(f))
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

IX = {int(r["year"]): r for r in read("..", "..", "basis", "indices.csv")}
CAP = float(IX[2025]["cepci_capital"]) / float(IX[2019]["cepci_capital"])                      # 2019 -> 2025, plant [N]
OP = float(IX[2025]["gdp_deflator_2017_100"]) / float(IX[2019]["gdp_deflator_2017_100"])      # 2019 -> 2025, other [N]
CRF, U, HOURS, M = 0.075, 0.90, 8000, 0.0440095
IDC = 1.0556 ** 1.5 - 1                       # three-year build, roadmap [A]
SFF = .0556 / (1.0556 ** 25 - 1)              # sinking fund, levers [N]
KWH, HEAT = .03, 3.0                          # $/kWh and $/GJ, the study's prices [A]
NF_S = dict(documented=.85, central=.90, best=.97)
NF = dict(documented=.85, central=.90, best=.95)
MULT = dict(central=1.55, best=1.38)          # contingency and owner's costs on installed cost, study [N]

# ---- US laboratory study, Case 0B-EB, Exhibit 6-8: (bare erected + engineering), $1,000 of 2019, 0.1 Mt/y [S]
ACC = {"sorbent handling": 553 + 111, "sorbent feed": 290 + 58, "feedwater, water treatment": 3148 + 630, "cooling water": 3220 + 644,
       "spent sorbent": 1082 + 216, "instruments and control": 10091 + 2018, "site": 5838 + 1168, "buildings": 1943 + 389,
       "steam distribution (15.7)": 1734 + 347, "capture controls (15.8)": 601 + 120}
ELEC = 8796 + 1759                            # accessory electric plant
NETL_KWH = 50000 * 8760 * .85 / 1e5           # Exhibit 6-3: 50 MW for 100,000 t/y at 85% [S/D]
def bop(exp, kwh):
    """$ per gross t for the plant blocks both models left out, scaled from 0.1 to 1 Mt/y; electric plant scaled on load."""
    k = sum(ACC.values()) * 1000 / 1e5 * 10 ** (exp - 1) + ELEC * 1000 / 1e5 * (10 * kwh / NETL_KWH) ** exp / 10
    return k * CAP * CRF
# National Academies equipment lines quoted in Exhibit 2-4, $ per tonne, taken as 2019 [S]
NAS = dict(blower=(2.1, 6.7), vacuum=(2.6, 8.5), condenser=(.07, .1), contactor=(1.3, 4.1))
def nas(k, c): lo, hi = NAS[k]; return (lo if c == "best" else (lo + hi) / 2) * CAP
def sorbent(mol, cyc_h, price, kg=None, life=None):
    """price in 2019 USD per kg; use rate kg/t given, or from life in years. Returns purchase, interest on inventory."""
    inv = 1000 / (mol * M * HOURS / cyc_h)
    kg = inv / life if kg is None else kg
    return kg * price * OP, inv * price * OP * CRF

# ---- two sides
def study(case):
    d = []
    for r in read("..", "..", "basis", "lines.csv"):
        if r["route"].startswith("(b)") and r["case"] == case:
            d.append((r["line"], r["kind"], float(r["value_2025_with_publication_year"]), r["basis"]))
    return d
def s(d, line, kind=None): return sum(v for l, k, v, _ in d if l == line and kind in (None, k))
ANC = ("compression", "transport", "storage or sink placement", "monitoring and registry", "owner's costs and contingency", "decommissioning")
def total(d, capture=True): return sum(v for l, _, v, _ in d if not (capture and l in ANC))
def rep(case):
    return {r["line"]: float(r["usd_per_t_gross"]) for r in read("..", "machine", "lines.csv")
            if r["architecture"].startswith("B") and r["case"] == case and r["usd_per_kwh"] == "0.03"}
def rep_net(case):
    return [float(z["net_cost_usd_per_net_t"]) for z in read("..", "machine", "results.csv")
            if z["architecture"].startswith("B") and z["case"] == case and z["usd_per_kwh"] == "0.03"][0]

# ---- reconciled model, $ per GROSS tonne
PRICE_C = (15 * 50) ** .5                      # middle of the $15-50 used by Rosen et al. [D on S]
SORB = {"central": sorbent(1.2, 1.0, PRICE_C, kg=3.0), "best": sorbent(1.2, .75, 15, kg=3.0)}
FAN = dict(central=400, best=300)              # developer projection incl. vacuum [N]; preprint design, fans only [N]
CASEMENT = "contactor and air movement"
def ruled(case, sorb=None, with_bop=True, crf=CRF, exp=None, contactor=None, fan=None, lab=True):
    d, f, q = study(case), NF_S[case], crf / CRF
    con = s(d, CASEMENT, "cap") * f if contactor is None else contactor
    gear = nas("blower", case) + nas("vacuum", case) + nas("condenser", case)
    fan = FAN[case] if fan is None else fan
    if case == "central":
        kwh_heat = 4.3 / 3.6 / 2.5 * 1000; heat = kwh_heat * KWH; hp = rep("central")["other capital (heat pump)"]; vac = 0
    else:
        kwh_heat, heat, hp, vac = 0, 3.4 * HEAT, 0, .2
    b = bop(exp or (.6 if case == "central" else .4), fan + kwh_heat) if with_bop else 0
    buy, inv = SORB[case] if sorb is None else sorb
    k = con + gear + hp + b                    # installed, no contingency, at 7.5%
    if case == "central":                      # US laboratory rates: 4.1% of plant cost a year, plus twice its crew at ten times the size [A]
        rate = (1.068 * 1.25 + 1.602 + 2.811) / 140.567
        om = rate * (k / CRF) * MULT[case] / 1.2 + 2 * 3.5075 * 1.25 * OP
    else: om = .032 * (k / CRF) * MULT[case]   # study's wind-farm rate, all-in
    land = s(d, "land") * f
    x = {"contactor and chamber": con * q, "fans, vacuum pump, condenser (equipment)": gear * q, "power for fans and vacuum": fan * KWH + vac,
         "heat, with heat pump in central": heat + hp * q, "balance of plant": b * q, "sorbent purchase": buy, "interest on sorbent inventory": inv * q,
         "labor, upkeep, tax, insurance": om, "water and land": s(d, "water") * f + land * q, "interest during construction": IDC * (k + land) * q}
    return x, k
def allin(case, **kw):
    x, k = ruled(case, **kw); d, f, n = study(case), NF_S[case], NF[case]; q = kw.get("crf", CRF) / CRF
    own = k * (MULT[case] - 1)
    ccap = {"central": 13.95 - 83 * .03, "best": 11.6 - 83 * .03}[case] * .7           # levers split [N]
    y = {"compression": s(d, "compression") * f + ccap * (q - 1), "transport": s(d, "transport") * f, "storage": s(d, "storage or sink placement") * f,
         "monitoring and registry": s(d, "monitoring and registry") * f, "contingency and owner's costs": own * q,
         "interest on compressor and owner's costs": IDC * (ccap + own) * q, "decommissioning": {"central": .10, "best": .05}[case] * (k + own) / CRF * SFF}
    return {a: v / n for a, v in x.items()}, {a: v / n for a, v in y.items()}
def T(case, **kw):
    x, y = allin(case, **kw); return sum(x.values()), sum(x.values()) + sum(y.values())

# ---- bridge
rows = []
def bridge(case):
    d, r, f = study(case), rep(case), NF_S[case]; nr = .9 if case == "central" else .95
    x, _ = ruled(case); R = lambda *k: sum(x[i] for i in k) / f
    now = s(d, "regeneration", "now"); vac = s(d, "regeneration", "op") if case == "central" else .2 / f
    heat = now - (0 if case == "central" else vac)
    capcap = s(d, CASEMENT, "cap") + s(d, "regeneration", "cap") + s(d, "land")
    idc = s(d, "interest during construction"); inside = min(idc, IDC * capcap)
    L = [("contactor, chamber, fans and vacuum equipment", s(d, CASEMENT, "cap") + s(d, "regeneration", "cap"), r["contactor capital"] / f,
          R("contactor and chamber", "fans, vacuum pump, condenser (equipment)"), "study: cassettes plus a lidded pit, about $360 / 170 per t/yr, no fans bought; replication: $500 / 150 assumed for everything",
          "study, plus the Academies' fan equipment; neither priced a vacuum-tight chamber", "levers/waterfall.py; netl_sorbent Exh. 2-4"),
         ("power for fans and vacuum", s(d, CASEMENT, "now") + s(d, "fans, sorbent contactor") + vac, (r["air-side electricity"] + r["other electricity"]) / f, R("power for fans and vacuum"),
          "study 400 / 300 kWh/t; replication 300 / 170", "study: 300 Pa at 60% capture already needs about 260 kWh/t", "netl_sorbent Exh. 2-2, 2-3"),
         ("heat and heat pump", heat, (r["regeneration heat"] + r["other capital (heat pump)"]) / f, R("heat, with heat pump in central"),
          "study buys 4.1 / 3.4 GJ/t at $3/GJ and prices no source; replication makes 4.3 / 3.4 GJ/t with a heat pump", "replication for central; study's cheap nearby heat only in best", "netl_sorbent Exh. 2-7, 2-11; young2023"),
         ("sorbent, with interest on inventory", s(d, "sorbent"), r["sorbent make-up"] / f, R("sorbent purchase", "interest on sorbent inventory"),
          "study 4.7 kg/t at $15 (2019) / 3 kg/t at $4.8 raw material, no inventory; replication 2.4 kg/t at $40 / 0.36 kg/t at $15", "neither: 3 kg/t at $27 central, 3 kg/t at $15 best (2019 USD), plus inventory", "levers/sorbent; rosen2024 Table 2; netl_sorbent Exh. 2-8"),
         ("balance of plant: electrical, controls, water, cooling, site, buildings", 0, 0, R("balance of plant"), "left out by both", "include: published accounts, scaled to 1 Mt/y", "netl_sorbent Exh. 6-8"),
         ("labor, upkeep, tax, insurance", s(d, "O&M, labor, tax, insurance"), r["labour, upkeep, overhead"] / f, R("labor, upkeep, tax, insurance"),
          "study 5.8% / 3.2% of overnight cost; replication $10 / 5 plus 3% / 2% of capital, no tax", "study's approach, on the fuller plant", "netl_sorbent Exh. 6-10"),
         ("water and land", s(d, "water") + s(d, "land"), 0, R("water and land"), "replication omits", "study", "basis/lines.csv"),
         ("interest during construction, capture plant", inside, 0, R("interest during construction"), "replication omits", "study: a real cost", "roadmap"),
         ("interest on compressor and owner's costs", idc - inside, 0, 0, "study left it inside a capture-only figure", "belongs in the all-in figure", "basis/lines.csv")]
    sub = [sum(z[i] for z in L) for i in (1, 2, 3)]
    L.append(("net tonnes per gross tonne", 0, sub[1] * (f / nr - 1), sub[2] * (f / NF[case] - 1), f"study {f}, replication {nr}",
              "same" if case == "central" else "replication: the better of two published plant life-cycle results is 0.93", "deutz2021 abstract; netl_climeworks"))
    out = [sum(z[i] for z in L) for i in (1, 2, 3)]
    for n, a, b, c, why, who, src in L: rows.append([case, n, f"{a:.2f}", f"{b:.2f}", f"{b-a:+.2f}", f"{c:.2f}", why, who, src])
    rows.append([case, "TOTAL capture only", f"{out[0]:.2f}", f"{out[1]:.2f}", f"{out[1]-out[0]:+.2f}", f"{out[2]:.2f}", "", "", ""])
    assert abs(out[0] - total(d)) < .02 and abs(out[1] - rep_net(case)) < .1 and abs(out[2] - T(case)[0]) < .01, (out, total(d), rep_net(case), T(case))
for c in ("central", "best"): bridge(c)
write("bridge.csv", ["case", "line", "study", "replication", "replication_minus_study", "reconciled", "difference", "ruling", "source"], rows)

# ---- quote
Q = []
def q(item, case, v, tag, note=""): Q.append([item, case, f"{v:.1f}", tag, note])
for c in ("documented", "central", "best"):
    d = study(c); q("study, capture only", c, total(d), "N"); q("study, all-in", c, total(d, False), "N"); q("replication, capture only", c, rep_net(c), "N")
d = study("documented"); moved = s(d, CASEMENT, "cap") * (1 - (140567 - 4347 - 152) / 174686)
q("RECONCILED capture only", "documented", total(d) - moved * (1 + IDC), "D on S and A", "study's figure less compressor and owner's costs, Exh. 6-8 and 6-9; contingency stays in")
q("RECONCILED all-in, class A", "documented", total(d, False), "N", "unchanged: this column already used the published total")
for c in ("central", "best"):
    x, y = allin(c); a, b = T(c)
    q("RECONCILED capture only", c, a, "D on S and A", "before contingency, as in both models"); q("RECONCILED all-in, class A", c, b, "D on S and A")
    for k, v in {**x, **y}.items(): q("  line: " + k, c, v, "D")
def sens(label, case, note="", tag="D", **kw):
    a, b = T(case, **kw); q("sensitivity, capture only: " + label, case, a, tag, note); q("sensitivity, all-in: " + label, case, b, tag, note)
sens("5% capital charge", "central", crf=.05); sens("12.5% capital charge", "central", crf=.125)
sens("5% capital charge", "best", crf=.05); sens("12.5% capital charge", "best", crf=.125)
sens("balance of plant left out", "best", "what both models did", with_bop=False)
sens("balance of plant, size exponent 0.6", "best", "central's exponent", exp=.6); sens("balance of plant, size exponent 0.8", "central", exp=.8)
raw = (14.4, 0)
sens("sorbent at raw-material cost", "best", "the study's sorbent line; nobody sells it at this price", sorb=raw)
sens("raw-material sorbent and no balance of plant", "best", "closest to the study's $90 case, with fan equipment added", sorb=raw, with_bop=False)
sens("sorbent free", "best", sorb=(0, 0))
poly = sorbent(.91, 1.0, 16, life=3)
sens("3-year amino-polymer at $16/kg", "best", f"one model's assumption quoted in Exh. 2-8; {1000/(.91*M*8000)/3:.1f} kg/t at an assumed 1 h cycle (about 24,000 cycles; at the laboratory's 3.3 h cycle it is about 3.4 kg/t)", sorb=poly)
five = sorbent(1.2, .75, 15, life=5)
sens("5-year sorbent at $15/kg", "best", "the replication's sorbent; about 53,000 cycles", sorb=five)
nasc = nas("contactor", "best")
sens("Academies low contactor and fan power with a 5-year sorbent", "best", "contactor $1.3/t, 153 kWh/t, and the replication's sorbent in place of the Academies' own $70-186/t line", sorb=five, contactor=nasc, fan=153)
sens("early-plant use, 7.5 kg/t", "best", sorb=(7.5 * 15 * OP, SORB["best"][1])); sens("early-plant use, 7.5 kg/t", "central", sorb=(7.5 * PRICE_C * OP, SORB["central"][1]))
sens("sorbent at $15/kg", "central", sorb=sorbent(1.2, 1, 15, kg=3)); sens("sorbent at $50/kg", "central", sorb=sorbent(1.2, 1, 50, kg=3))
# ---- added by the independent check
nas_sorb = (70 * OP, 0)                        # Exh. 2-4 adsorbent $70-186/t CO2, low end; a capital line, so no separate stock interest [S]
sens("Academies' own low sorbent line, $70/t", "best", "Exh. 2-4", sorb=nas_sorb)
sens("Academies' own lows for sorbent, contactor and fan power", "best", "Exh. 2-4 and 2-3", sorb=nas_sorb, contactor=nasc, fan=153)
sens("3 years at $15/kg, 1 h cycle", "best", "needs about 24,000 cycles", sorb=sorbent(1.2, 1.0, 15, life=3))
sens("5,000 cycles to replacement at $15/kg", "best", "several thousand cycles, as the developer states", sorb=sorbent(1.2, .75, 15, kg=1000 / (1.2 * M * 5000)))
sens("2.3 kg/t at $15/kg", "best", "low end of the wider published range", sorb=(2.3 * 15 * OP, SORB["best"][1] * 2.3 / 3))
sens("sorbent free and no balance of plant", "best", sorb=(0, 0), with_bop=False)
cen = T("central")[1]; bst = T("best")[1]; kwh_c = FAN["central"] + 4.3 / 3.6 / 2.5 * 1000
q("sensitivity, all-in: heat pump COP 2 instead of 2.5", "central", cen + (4.3 / 3.6 / 2 - 4.3 / 3.6 / 2.5) * 1000 * KWH / NF["central"], "D on A", "running cost only; Young 2023 uses COP 2")
q("sensitivity, all-in: power at 300 kg CO2/MWh", "central", cen * NF["central"] / (.95 - kwh_c * .3 / 1000), "D on A", "materials and construction taken as 0.05 t/t")
q("sensitivity, all-in: heat from a gas boiler", "best", bst * NF["best"] / (NF["best"] - 3.4 / .9 * 56.1 / 1000), "D on A", "56.1 kg CO2/GJ of gas, 90% boiler")
# published figures restated in 2025 dollars
D22 = float(IX[2025]["gdp_deflator_2017_100"]) / float(IX[2022]["gdp_deflator_2017_100"])
for lab, v in (("2035, low", 170), ("2035, high", 230), ("long-term", 110)):
    q("CHECK: developer projection per net tonne, " + lab, "", v * D22, "D on S", "DOE compendium Table 2, taken as 2022 USD [A]")
q("CHECK: Academies low realistic capture cost per net tonne", "", 89 * OP, "D on S", "Exh. 2-5, solar power and heat; capture only; financing not stated")
free = T("best", sorb=(0, 0))[1]
q("sorbent line that would bring best to $100 all-in", "best", (100 - free) * NF["best"], "D", "per gross tonne; negative means impossible on the other lines")
# plant cost, $ per t/yr of actual output, installed, 2025 USD
for c in ("central", "best"): q("CHECK: installed plant cost used, $ per actual t/yr", c, ruled(c)[1] / CRF, "D", "before contingency and owner's costs; not $/t")
q("CHECK: US laboratory plant, installed, 0.1 Mt/y", "documented", (96223 + 19245 - 2908 - 582 - 110 - 22) / 100 * CAP, "D on S", "Exh. 6-8 less compressor; not $/t")
q("CHECK: Hinwil as built, low", "documented", 3e6 / 900, "D on S", "$3-4m for 900 t/y, 2017 dollars, press report; not $/t")
q("CHECK: Hinwil as built, high", "documented", 4e6 / 900, "D on S", "same")
q("CHECK: fan power at 300 Pa, 60% capture, 70% fan, kWh/t", "", 300 * 1000 / (420e-6 * 101325 / (8.314 * 293.15) * .044 * .6) / .7 / 3.6e6, "D", "not $/t")
q("CHECK: cycles to use 3 kg/t at 1.2 mol/kg", "", 1000 / (3 * 1.2 * M), "D", "not $/t")
q("CHECK: forecast range, solid sorbent with storage at 1 Gt/y, low", "", 170 * OP, "D on S", "Young 2023, $170-730 in 2019 USD")
q("CHECK: forecast range, high", "", 730 * OP, "D on S", "Young 2023")
write("quote.csv", ["item", "case", "value_2025_usd_per_net_t_unless_noted", "tag", "note"], Q)
# ---- rows for the study's merged ledger
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
        "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
OPEN = "sorbent capacity, life and price never shown together; no plant has shown the capital cost; vacuum-tight chamber not priced; balance-of-plant scaling exponents assumed; low-carbon power needed"
FULL = "capture capital, balance of plant, sorbent, energy, labour, upkeep, tax, insurance, water, land, construction interest, compression, transport, storage, monitoring, contingency, owner's costs, decommissioning"
CAPT = "capture capital, balance of plant, sorbent, energy, labour, upkeep, tax, insurance, water, land, construction interest"
NO_CHAIN = "compression, transport, storage, monitoring, contingency, owner's costs, decommissioning; "
SRC = "netl_sorbent;rosen2024;basis_note;replication_note;levers_note"
LED = []
def led(variant, v, nf, inc=FULL, miss="", tag="D on S and A", src=SRC):
    LED.append(["replication/reconcile_amine", variant, "AI reconciliation of two AI desk estimates", 2025, f"{v*nf:.0f}", f"{nf:.3f}", f"{v:.0f}", f"{v:.0f}",
                "A", 1, inc, miss + OPEN, OPEN, src, tag])
# documented: the US laboratory's own 0.1 Mt/y plant, not the 1 Mt/y of the other cases
led("solid amine, reconciled, documented, all-in (US laboratory plant)", total(study("documented"), False), NF["documented"],
    "US laboratory plant total (contingency inside) plus the study's storage chain, owner's costs and decommissioning", tag="N")
LED[-1][9] = 0.1
for c in ("central", "best"): led(f"solid amine, reconciled, {c}, all-in", T(c)[1], NF[c])
gas_nf = NF["best"] - 3.4 / .9 * 56.1 / 1000
led("solid amine, reconciled, best with heat from a gas boiler, all-in", bst * NF["best"] / gas_nf, gas_nf, tag="D on A")
led("solid amine, reconciled, documented, capture only", total(study("documented")) - moved * (1 + IDC), NF["documented"],
    "US laboratory plant less compressor and owner's costs; contingency stays in", "compression, transport, storage, monitoring, owner's costs, decommissioning; ")
LED[-1][9] = 0.1
for c in ("central", "best"): led(f"solid amine, reconciled, {c}, capture only", T(c)[0], NF[c], CAPT, NO_CHAIN)
for label, kw in (("Academies' own lows for sorbent ($70/t), contactor and fan power", dict(sorb=nas_sorb, contactor=nasc, fan=153)),
                  ("sorbent at raw-material price and no balance of plant", dict(sorb=raw, with_bop=False)),
                  ("sorbent free and no balance of plant", dict(sorb=(0, 0), with_bop=False)),
                  ("5-year sorbent with Academies' low contactor and fan power", dict(sorb=five, contactor=nasc, fan=153))):
    miss = "balance of plant left out; " if kw.get("with_bop") is False else ""
    led("solid amine, EXTREME COMBINATION, not defended: " + label + ", all-in", T("best", **kw)[1], NF["best"],
        FULL.replace("balance of plant, ", "") if miss else FULL, miss, "D on A")
write("ledger.csv", HEAD, LED)
if __name__ == "__main__":
    for z in rows: print(" | ".join(z[:6]))
    for z in Q: print(" | ".join(z[:3]))
