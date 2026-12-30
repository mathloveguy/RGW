#!/usr/bin/env python3
"""Blind replication: capture-only cost of machine direct air capture, about 1 Mt/yr.

2025 USD per net tonne CO2. AI desk arithmetic. Writes lines.csv and results.csv.
Cases: documented, central, best ("best on paper"). Tags: S source, D derived, A assumed.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CRF = 0.075
PRICES = (0.03, 0.01)          # $/kWh
GAS = 3.5                      # $/GJ, Keith 2018 Table 2 footnote [S]
ESC = {"documented": 1.33, "central": 1.33, "best": 1.25}   # 2016$ -> 2025$ [A]
CASES = ("documented", "central", "best")

# Keith 2018 Table 3, $M 2016. TDFC early / Nth [S]
KE = dict(contactor=212.2, pellet=130.7, calciner=77.7, asu=54.3, compressor=19.9, turbine=7.51,
          power=35.03, fines=30.9, other=102.9, buildings=6.7, transformer=19.8)
KN = dict(contactor=132.8, pellet=94.8, calciner=63.6, asu=46.7, compressor=15.5, turbine=5.8,
          power=26.7, fines=24.8, other=77.0, buildings=5.8, transformer=16.7)
TPC_E, TPC_N = 1126.8, 779.5           # total project cost [S]
CAP_MT = 0.98                          # Mt/yr air capture capacity [S]
UTIL = 0.9                             # [S]

# Fan energy: dP * air volume per t CO2 / efficiency [D]
CO2_KG_M3 = 420e-6 * 101325 / (8.314 * 293.15) * 0.044


def fan_kwh(dp_pa, capture_fraction, eff):
    return dp_pa * (1000 / (CO2_KG_M3 * capture_fraction)) / eff / 3.6e6


def keith_cap(table, tpc, items, esc):
    """$/t of CO2 per year actually captured, for a subset of Table 3 lines."""
    ratio = tpc / sum(table.values())
    return sum(table[k] * f for k, f in items.items()) * ratio * esc / (CAP_MT * UTIL)


def heat_price(p, mode):
    """$/GJ. resistive = electricity; pump = heat pump COP 2.5 [A]; kiln = cheaper of gas or electric."""
    resistive = p * 1000 / 3.6
    if mode == "pump":
        return resistive / 2.5
    return min(GAS, resistive)


rows = []      # arch, case, price, line, usd_per_gross_t, tag, basis
results = []


def emit(arch, case, p, lines, net):
    gross = sum(v for _, v, _, _ in lines)
    for name, v, tag, basis in lines:
        rows.append([arch, case, p, name, round(v, 2), tag, basis])
    rows.append([arch, case, p, "net-to-gross correction", round(gross / net - gross, 2), "A",
                 f"net factor {net}"])
    results.append([arch, case, p, round(gross, 1), net, round(gross / net, 1)])


# ---------- A1: KOH contactor + calcium loop (Keith 2018) ----------
def a1(case, p):
    esc = ESC[case]
    all_items = {k: 1 for k in KN}
    if case == "documented":
        all_items["compressor"] = 0
        tab, tpc, om, net = KE, TPC_E, 42, 0.85
        heat_gj, kwh = 8.81, 0.0          # Table 2 row A, all gas
    else:
        for k in ("compressor", "turbine", "power"):
            all_items[k] = 0          # grid power, atmospheric product (rows C/D)
        tab, tpc = KN, TPC_N
        if case == "central":
            om, net, heat_gj = 30, 0.90, 5.25
            kwh = 366 - 110               # row C less compression [D]
        else:
            om, net, heat_gj = 23, 0.95, 5.25
            kwh = 77.0                    # row D: 0.1 MPa output [S]
    # best and price below gas parity: electric calciner, drop ASU, turbine, power island
    electric = case == "best" and p * 1000 / 3.6 < GAS
    if electric:
        all_items["asu"] = 0
        heat_gj = 4.5
    elif case == "best":
        kwh += 100                        # oxygen for the oxy-fired kiln [A]
    cont = keith_cap(tab, tpc, {"contactor": 1}, esc) * CRF
    rest = keith_cap(tab, tpc, {k: v for k, v in all_items.items() if k != "contactor"}, esc) * CRF
    fans = fan_kwh(100, 0.75, 0.7)
    return [
        ("contactor capital", cont, "S", "Keith Table 3 contactor, scaled to TPC, CRF 7.5 %"),
        ("air-side electricity", min(fans, kwh or fans) * p if kwh else 0, "D", "100 Pa, 75 % capture, fan 0.7"),
        ("other capital", rest, "S", "Keith Table 3 other lines less compressor" + (" and oxygen plant" if electric else "")),
        ("sorbent make-up", 0.0, "S", "included in Keith O&M"),
        ("regeneration heat", heat_gj * (heat_price(p, "kiln") if case == "best" else GAS), "S", f"{heat_gj} GJ/t"),
        ("other electricity", max(kwh - fans, 0) * p, "D", f"total {kwh:.0f} kWh/t"),
        ("labour, upkeep, overhead", om * esc, "S", f"Keith O&M ${om}/t x {esc}"),
    ], net


# ---------- A2: KOH contactor + waste-mineral sink (no calciner) ----------
def a2(case, p):
    esc = ESC[case]
    if case == "documented":
        tab, tpc = KE, TPC_E
        items = {"pellet": 1, "fines": 1, "other": 0.5, "buildings": 1, "transformer": 0.5}
        om, make, alk, net, dp, kwh_o = 30, 8, 50, 0.85, 150, 80
    elif case == "central":
        tab, tpc = KN, TPC_N
        items = {"pellet": 1, "fines": 1, "other": 0.5, "buildings": 1, "transformer": 0.5}
        om, make, alk, net, dp, kwh_o = 20, 5, 15, 0.90, 100, 50
    else:
        tab, tpc = KN, TPC_N
        items = {"pellet": 0.5, "fines": 0.5, "other": 0.25, "buildings": 1, "transformer": 0.25}
        om, make, alk, net, dp, kwh_o = 10, 2, 0, 0.95, 70, 25
    return [
        ("contactor capital", keith_cap(tab, tpc, {"contactor": 1}, esc) * CRF, "S", "Keith Table 3 contactor"),
        ("air-side electricity", fan_kwh(dp, 0.75, 0.7) * p, "D", f"{dp} Pa"),
        ("other capital", keith_cap(tab, tpc, items, esc) * CRF, "A", "causticiser/filter share of Keith Table 3; best halves it"),
        ("sorbent make-up", make, "A", "KOH loss and water"),
        ("regeneration: waste alkali", alk, "A", "1.7 t Ca(OH)2-equivalent per t CO2, delivered and handled"),
        ("other electricity", kwh_o * p, "A", "pumps, causticiser, solids"),
        ("labour, upkeep, overhead", om * esc, "A", "scaled down from Keith $30/t"),
    ], net


# ---------- B: solid amine TVSA ----------
def b(case, p):
    if case == "documented":
        # NETL Case 0B, 2019$/net t, COC DACnet, compression share (4.8 % of TPC) removed
        k = 1.25
        return [
            ("all capital (contactor, sorbent bed, NGCC steam and power, BOP)", 349.6 * 0.952 * k, "S", "NETL Exhibit 5-16, 100 kt/yr"),
            ("fixed O&M", 153.4 * 0.952 * k, "S", "NETL Exhibit 5-16"),
            ("variable O&M incl. sorbent", 61.4 * k, "S", "NETL Exhibit 5-16"),
            ("fuel for heat and power", 114.0 * k, "S", "NETL Exhibit 5-16 (gas, not the $/kWh case)"),
        ], 1.0
    if case == "central":
        dw, cyc_h, life, price, capex, gj, kwh, fixed, net = 0.8, 1.0, 1.5, 40, 500, 4.3, 300, 0.03, 0.90
        labour, hp_kw = 10, 700
    else:
        dw, cyc_h, life, price, capex, gj, kwh, fixed, net = 1.2, 0.75, 5.0, 15, 150, 3.4, 170, 0.02, 0.95
        labour, hp_kw = 5, 400
    kg_per_kg_yr = dw * 0.044 * 8000 / cyc_h
    inv = 1000 / kg_per_kg_yr                      # kg sorbent per t/yr
    hp = gj * 1e6 / (8000 * 3600) * hp_kw          # heat-pump $ per t/yr
    fan = min(kwh, 250 if case == "central" else 155)
    return [
        ("contactor capital", capex * CRF, "A", f"${capex}/t-yr contactor, vessels, vacuum, valves"),
        ("air-side electricity", fan * p, "S", "NAS range 0.55-1.12 GJ/t via NETL Exhibit 2-3"),
        ("sorbent make-up", inv * price / life + inv * price * CRF, "D", f"{dw} mol/kg, {cyc_h} h, {life} yr, ${price}/kg"),
        ("regeneration heat", gj * heat_price(p, "pump"), "D", f"{gj} GJ/t by heat pump COP 2.5"),
        ("other electricity", (kwh - fan) * p, "A", "vacuum, pumps"),
        ("other capital (heat pump)", hp * CRF, "D", f"${hp_kw}/kWth"),
        ("labour, upkeep, overhead", labour + fixed * (capex + hp + inv * price), "A", "labour plus share of capital"),
    ], net


# ---------- C: moisture-swing resin to alkaline solution / mineral sink ----------
def c(case, p):
    if case == "documented":
        # Flory et al. preprint: practical $950/net t to 15 MPa, less $280 extraction
        return [("all capture lines (published total to solution)", 670.0, "S", "arXiv 2508.02650 practical case")], 1.0
    if case == "central":
        dw, cyc_h, avail, life, price, capex, kwh, water, labour, fixed, make, net = 0.7, 2.0, 0.6, 3, 20, 300, 160, 8, 15, 0.03, 5, 0.85
    else:
        dw, cyc_h, avail, life, price, capex, kwh, water, labour, fixed, make, net = 1.0, 1.0, 0.75, 10, 7, 100, 10, 1.5, 5, 0.02, 1, 0.94
    inv = 1000 / (dw * 0.044 * 8760 * avail / cyc_h)
    return [
        ("contactor capital", capex * CRF, "A", f"${capex}/t-yr conveyor/frames; Flory aspirational about $100"),
        ("air-side electricity", 0.0, "A", "natural wind"),
        ("sorbent make-up", inv * price / life + inv * price * CRF, "D", f"{dw} mol/kg, {cyc_h} h, {life} yr, ${price}/kg"),
        ("regeneration electricity (conveying, pumping)", kwh * p, "S", "Flory Table S7: 6-38 aspirational, 160-800 practical kWh"),
        ("water and solution make-up", water + make, "D", "5,700 L/t aspirational [S]"),
        ("labour, upkeep, overhead", labour + fixed * (capex + inv * price), "A", "Flory labour $27/t at 100 kt, scaled"),
    ], net


# ---------- D: passive lime looping, electric or gas calciner ----------
def d(case, p):
    cont, calc, gj, om, make, kwh, net = {
        "documented": (1500, 250, 6.5, 60, 15, 150, 0.85),
        "central": (500, 150, 5.25, 30, 6, 80, 0.90),
        "best": (150, 90, 4.5, 15, 2, 30, 0.95),
    }[case]
    hp = heat_price(p, "kiln")
    if hp == GAS:
        kwh_o = kwh + 100                # oxygen
    else:
        kwh_o = kwh
    return [
        ("contactor capital (trays, plot, handling)", cont * CRF, "A", f"${cont}/t-yr"),
        ("air-side energy", 0.0, "A", "natural wind"),
        ("sorbent make-up", make, "A", "lime loss"),
        ("regeneration heat", gj * hp, "D", f"{gj} GJ/t; CaCO3 minimum 4.05"),
        ("other capital (calciner, hydrator)", calc * CRF, "A", "cf. Keith calciner-slaker"),
        ("other electricity", kwh_o * p, "A", "handling; O2 if gas"),
        ("labour, upkeep, overhead", om, "A", ""),
    ], net


ARCH = [("A1 KOH + Ca loop", a1), ("A2 KOH + waste-mineral sink", a2), ("B solid amine TVSA", b),
        ("C moisture swing to solution", c), ("D passive lime looping", d)]

for name, fn in ARCH:
    for case in CASES:
        for p in PRICES:
            lines, net = fn(case, p)
            emit(name, case, p, lines, net)

for fname, header, data in (
    ("lines.csv", ["architecture", "case", "usd_per_kwh", "line", "usd_per_t_gross", "tag", "basis"], rows),
    ("results.csv", ["architecture", "case", "usd_per_kwh", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t"], results),
):
    with open(os.path.join(HERE, fname), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)

if __name__ == "__main__":
    for r in results:
        print(*r, sep=" | ")
    print("fan kWh at 100 Pa:", round(fan_kwh(100, 0.75, 0.7)))
    for r in rows:
        if r[1] != "documented" and r[2] == 0.03:
            print(r[0], "|", r[1], "|", r[3], "|", r[4])
