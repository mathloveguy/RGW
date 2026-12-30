#!/usr/bin/env python3
"""Humidity-swing enrichment plant feeding covered alkaline tailings or slag.
Standard library only. Prints every README number and writes the CSV files.
Tags: S source opened, D derived, A assumed, U seen only in a search snippet."""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
M = 44.01e-3                      # kg/mol
VM = 0.02447                      # m3/mol at 25 C, 1 atm
YEAR = 365.25 * 24 * 3600
FT2 = 0.092903


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def crf(r, n):
    return 1 / n if r < 1e-9 else r / (1 - (1 + r) ** -n)


def rate(c, n=25):                # real rate that gives charge c over 25 y
    lo, hi = 0.0, 0.5
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if crf(m, n) < c else (lo, m)
    return lo


# ------------------------------------------------------------------ inputs
ARR = ("a", "b", "c")
# "doc" = documented-worst, "central" = middle documented values (design choices optimized),
# "best" = best defensible. Updated by the independent check to the checked sibling notes:
# vapor-release working capacity from the isotherm (0.50 mol/kg at 2 % CO2, 0.47 at 5 %),
# measured outdoor rate 4.6 mol/kg/day, water 8.3 t/t at 0.52 mol/kg, published registry fees.
P = {
    "doc": dict(q=0.50, cyc=9.2, up=0.90, price=54.0, life=2, form=3.0,
                water=8.3 * 0.52 / 0.50, wprice=4.78, mist_bar=70, kwh=0.08,
                y=0.02, use=0.85, dp_duct=300, eff=0.5, fan=1500,
                leak=0.10, mult=1.72, maint=0.03, over=0.02, labor=27.0,
                mrv=21.25, cover=0.55 / FT2, pipe=5.0, depth=5.0, rho=1.6,
                cap=8.0, k=1e-12, path=2.5, bedlife=5, base=0.95,
                ef_kwh=0.4, wkwh=10.0, ef_resin=4.0, cover_kg=1.4, handle=1.0),
    "central": dict(q=0.50, cyc=9.2, up=0.90, price=7.0, life=3, form=2.0,
                water=8.3 * 0.52 / 0.50, wprice=4.78, mist_bar=40, kwh=0.06,
                y=0.02, use=0.85, dp_duct=200, eff=0.52, fan=1000,
                leak=0.07, mult=1.55, maint=0.02, over=0.02, labor=10.0,
                mrv=9.0, cover=0.55 / FT2, pipe=3.0, depth=5.0, rho=1.7,
                cap=38.0, k=1e-12, path=2.5, bedlife=5, base=0.965,
                ef_kwh=0.2, wkwh=4.0, ef_resin=4.0, cover_kg=1.4, handle=0.5),
    "best": dict(q=0.47, cyc=12, up=0.90, price=4.6, life=5, form=1.0,
                 water=8.3 * 0.52 / 0.47, wprice=0.50, mist_bar=10, kwh=0.045,
                 y=0.05, use=0.85, dp_duct=150, eff=0.55, fan=500,
                 leak=0.04, mult=1.38, maint=0.015, over=0.02, labor=3.2,
                 mrv=2.4, cover=1.0, pipe=1.5, depth=10.0, rho=1.8,
                 cap=94.0, k=1e-11, path=5.0, bedlife=5, base=0.98,
                 ef_kwh=0.05, wkwh=4.0, ef_resin=4.0, cover_kg=0.15, handle=0.0),
}
# Enclosure and mechanism, $ per m2 of frontal (wind-facing) area.
# item: (documented, best, life y, tag, basis)
EQ = {
 "a": {
  "frame and foundations": (24, 24, 25, "S", "heliostat steel and foundations about $24/m2, OSTI 2005683"),
  "two motorized curtain walls": (2 * 4 / FT2, 2 * 1.25 / FT2, 10, "S", "$4/ft2 (Wisconsin upper) or $1.25/ft2 (1-acre range, Greenhouse Grower)"),
  "gas-tight roof, floor, ends": (0.7 * 0.55 / FT2, 0.7 * 0.55 / FT2, 20, "S/A", "0.7 m2 per m2 frontal at WSU $0.55/ft2 installed 40-mil HDPE"),
  "edge seals": (25, 3, 10, "A", "curtains are not sold as gas barriers"),
  "misting and drains": (10, 5, 10, "A", "no quote"),
  "controls and sensors": (20, 5, 10, "A", "one controller of about $1,600 [U] per 100 or 1,000 m2, plus sensors"),
  "grading and wiring": (8, 4, 25, "S/A", "ACES site preparation $2,150 per 268 m2; half at scale"),
 },
 "b": {
  "frame and foundations": (24, 24, 25, "S", "as (a)"),
  "wet chamber, one quarter of the sheet": (0.25 * 60, 0.25 * 40, 20, "A", "rigid tunnel with slot seals"),
  "track, chain, drives": (None, None, 15, "S/D", "Flory Table S8 Area 100 less first resin fill"),
  "slot seals": (25, 5, 5, "A", "wear part"),
  "misting and drains": (10, 5, 10, "A", "no quote"),
  "controls and sensors": (20, 5, 10, "A", "as (a)"),
  "grading and wiring": (8, 4, 25, "S/A", "as (a)"),
 },
 "c": {
  "mast, guides and foundations": (48, 36, 25, "A", "1.5 to 2 times (a); must carry panels raised and lowered"),
  "winch": (1491.92 / 10, 1491.92 / 40, 10, "S/A", "poultry curtain machine $1,492 (5,000 lb) per 10 or 40 m2 of panel"),
  "sunken chamber with lid": (60, 30, 25, "A", "about 1.5 m2 of wall per m2 of panel at $20-40/m2"),
  "lid seal": (10, 3, 5, "A", "single compression seal"),
  "misting and drains": (10, 5, 10, "A", "no quote"),
  "controls and sensors": (20, 5, 10, "A", "as (a)"),
  "grading and wiring": (8, 4, 25, "S/A", "as (a)"),
 }}
NAME = {"a": "fixed sheets behind curtains", "b": "moving curtain", "c": "panels lowered into a chamber"}
PACK, BED = 100.0, 0.5            # kg resin per m3 filter [S Lackner], m deep [S/A]
SPEC = 4.0                        # m2/kg, 1 mm fiber [S Lackner]
MU = 1.8e-5
CP = 1.2                          # kJ/m3/K
LAT = 2.45                        # GJ per t water


def inventory(p):
    return 1000 / (p["q"] * M * p["cyc"] * 365 * p["up"])


def gas(p):                       # m3 of gas per t delivered to the sink
    return 1000 / M * VM / (p["y"] * p["use"])


def bed_dp(p):
    kgm2 = p["depth"] * p["rho"] * p["cap"]
    v = gas(p) * kgm2 / 1000 / p["bedlife"] / YEAR
    return MU * v * p["path"] / p["k"], kgm2, v


def mrv_site(kt, stations=2):
    # EPA wet-scrubber monitoring example $26,650/y per station, times 1.6 to update [A];
    # 200 cores at $150 and $50k verification [A]; registry fee $0.23 [S ancillary]
    fixed = stations * 26650 * 1.6 + 200 * 150 + 50000
    return fixed / (kt * 1000) + 0.23


def conveyor(case):
    # Flory S8 Area 100 per t/y at 100 kt/y, less first resin fill = replacement x life
    d, b = (124.029e6 - 11.879e6 * 5) / 1e5, (6.255e6 - 0.078e6 * 10) / 1e5
    return {"doc": d, "central": (d + b) / 2, "best": b}[case]


def run(case, arr="a", c=0.075, **ch):
    p = dict(P[case]); eqx = ch.pop("eqx", 1.0); p.update(ch)
    r = rate(c)
    inv = inventory(p)
    front = inv / PACK / BED
    g = 1 / (1 - p["leak"])       # t released from air capture per t mineralized
    L = {}
    L["sorbent"] = inv * p["price"] * crf(r, p["life"]) * g
    L["sorbent forming and change-out"] = inv * p["form"] * crf(r, p["life"]) * g
    cap = capann = 0.0
    for n, (d, b, life, tag, why) in EQ[arr].items():
        v = conveyor(case) if d is None else {"doc": d, "central": (d + b) / 2, "best": b}[case] * front
        v *= eqx * p["mult"]
        cap += v; capann += v * crf(r, life)
    L["enclosure, mechanism, mist, controls"] = capann * g
    V = gas(p)
    q10 = V * 1e4 / (YEAR * p["up"])          # m3/s for 10 kt/y
    dia = math.sqrt(4 * q10 / 8 / math.pi)
    duct = 2 * 500 * math.pi * dia * 0.55 / FT2 / 1e4 * p["mult"]
    fan = p["fan"] * q10 / 1e4 * p["mult"]
    L["ducts and blowers"] = (duct * crf(r, 15) + fan * crf(r, 10)) * g
    dp, kgm2, vel = bed_dp(p)
    ekwh = V * (p["dp_duct"] + dp) / p["eff"] / 3.6e6
    mist = p["water"] * p["mist_bar"] * 1e5 / 0.7 / 3.6e6
    L["power"] = (ekwh + mist) * p["kwh"] * g
    L["water"] = p["water"] * p["wprice"] * g
    L["sink cover and pipes"] = (p["cover"] + p["pipe"]) / (kgm2 / 1000)
    captot = cap + duct + fan
    L["maintenance"] = captot * p["maint"] * g
    L["tax, insurance, overhead"] = captot * p["over"] * g
    # placing the sink material over pipes and keeping it moist, $ per t of material [A, no quote]
    L["sink material placement"] = p["handle"] * 1000 / p["cap"]
    L["labor"] = p["labor"]
    L["monitoring"] = p["mrv"]
    L["land and decommissioning"] = 0.11 + 0.05 * captot * 0.03 * g
    em = (inv / p["life"] * p["ef_resin"] + (ekwh + mist + p["water"] * p["wkwh"]) * p["ef_kwh"]
          + captot * 0.3 / 20 + p["cover_kg"] * 2.5 / (kgm2 / 1000)) * g
    net = p["base"] - em / 1000
    gross = sum(L.values())
    info = dict(inv=inv, front=front, V=V, q10=q10, dia=dia, dp=dp, kgm2=kgm2, vel=vel, ekwh=ekwh,
                mist=mist, cap=captot, em=em, net=net, gross=gross, total=gross / net, g=g)
    return L, info


print("== 0 capital charge ==")
for c in (0.05, 0.075, 0.125):
    print(f"charge {c:.3f}: real rate {rate(c)*100:.2f} %, 5-y factor {crf(rate(c),5):.4f}")

print("\n== 1 mass balance per tonne ==")
for case in P:
    p = P[case]; L, i = run(case)
    cycle_h = 24 / p["cyc"]
    flux = 1000 / M / (i["inv"] * SPEC) / (YEAR * p["up"]) * 1e6
    print(f"{case}: resin {i['inv']:.1f} kg per t/y, sheet {i['inv']*SPEC:.0f} m2, frontal {i['front']:.3f} m2, "
          f"cycle {cycle_h:.0f} h, kg CO2/kg resin per cycle {p['q']*M*1000/1000:.4f}, mean flux {flux:.0f} umol/m2/s, "
          f"resin pass {1000/(p['q']*M*1000)*1000/1000:.1f} t/t, frontal yield {1/i['front']:.1f} t/m2/y")
    void = (1.5 / BED - 0.1) / PACK          # m3 void per kg, 1.5 m deep enclosure
    co2 = p["q"] * VM
    print(f"   trapped air {void*1000:.0f} L/kg vs CO2 released {co2*1000:.1f} L/kg: ceiling {co2/(co2+void)*100:.0f} % without equilibrium limit;"
          f" loss on opening at 1 % CO2 {void*0.01/co2*100:.1f} %, at 5 % {void*0.05/co2*100:.1f} %")
    print(f"   water {p['water']:.1f} t/t; heat to dry {p['water']*LAT:.1f} GJ/t; air at 5 K cooling {p['water']*LAT*1e6/CP/5/1e6:.1f} Mm3/t")
w = P["best"]["water"]
need = w * LAT * 1e6
for dT in (3.7, 15):
    f = need / CP / dT
    psat = lambda t: math.exp(17.62 * t / (243.12 + t))
    print(f"vapor-only wetting from a tailings-water pad: sheet {dT} K warmer than pad, RH at sheet "
          f"{psat(25)/psat(25+dT)*100:.0f} %, recirculation {f/1e6:.1f} Mm3/t, {f*30/0.5/3.6e6:.0f} kWh/t at 30 Pa")

print("\nclimate: cycles per year scale the hardware")
clim = [["climate", "usable_fraction_A", "best_total_usd_per_net_t"]]
for n, u in (("hot dry, windy", 0.90), ("semi-arid", 0.60), ("humid temperate", 0.25)):
    t = run("best", up=u)[1]["total"]; clim.append([n, u, f"{t:.1f}"]); print("  ", n, u, f"{t:.1f}")

print("\n== 2 anions ==")
an = [["water", "chloride_mg_per_L", "years_to_fill_all_sites", "tag"]]
LperkgY = w * 1000 / (inventory(P["best"]))      # litres per kg resin per year
for n, cl in (("tailings water, example", 1000), ("drinking water, example", 50), ("second-pass RO, example", 2)):
    y = 1.7 / (cl / 35.45 / 1000 * LperkgY); an.append([n, cl, f"{y:.2f}", "D, all chloride kept"])
    print(f"  {n}: {cl} mg/L Cl fills 1.7 mol/kg in {y:.2f} y ({y*365:.0f} d)")
print(f"  water through resin {LperkgY:.0f} L/kg/y; Cl limit for 20 % site loss in 5 y {0.2*1.7/(LperkgY*5)*35.45*1000:.1f} mg/L")

print("\n== 3 gas delivery ==")
gd = [["co2_percent", "gas_m3_per_t", "duct_100Pa_kWh_per_t", "bed_k1e-13_kWh", "bed_k1e-12_kWh",
       "bed_k1e-11_kWh", "slurry_45kPa_kWh_per_t", "slurry_usd_per_t_at_0.045"]]
for y in (0.01, 0.02, 0.05, 0.10):
    V = 1000 / M * VM / (y * 0.85)
    row = [f"{y*100:.0f}", f"{V:.0f}", f"{V*100/0.55/3.6e6:.1f}"]
    for k in (1e-13, 1e-12, 1e-11):
        v = V * 0.122 / 5 / YEAR            # 122 kg/m2 taken up over 5 y
        row.append(f"{V*(MU*v*2.5/k)/0.55/3.6e6:.1f}")
    s = V * 45e3 / 0.6 / 3.6e6
    row += [f"{s:.0f}", f"{s*0.045:.1f}"]
    gd.append(row); print("  ", row)
write("gas_delivery.csv", gd)
print("mode (i) diffusion under a cover, 5 % CO2, D 1.6e-6 m2/s [A, minerals range]:")
for n, N, yrs in (("brucite tailings", 1.6 * 15.2, 1), ("slag", 1.7 * 95, 1), ("slag", 1.7 * 95, 5)):
    u = math.sqrt(2 * 1.6e-6 * 0.05 * M / VM * N * yrs * YEAR)
    print(f"   {n}, {yrs} y: {u:.0f} kg/m2, front {u/N:.2f} m; cover $1/m2 = ${1000/u:.0f}/t, $5.92/m2 = ${5920/u:.0f}/t")
print("material and sink cost at documented cover+pipe and at best:")
sk = [["material", "kg_CO2_per_t", "Mt_material_per_Mt_CO2", "sink_usd_per_t_doc_cover_5m", "sink_usd_per_t_best_cover_10m"]]
for n, cp in (("kimberlite pad, measured", 1.4), ("brucite tailings, 14-day lab test", 8.0),
              ("brucite 7.5 wt%, 80 % reacted", 45.6), ("steel slag 2-5 mm, lab, 20 % CO2", 15),
              ("steel slag fines, lab, 20 % CO2", 94), ("carbide lime, derived", 290)):
    lime = "lime" in n              # drained lime mud taken as 1.0 t/m3 [A]
    a = (0.55 / FT2 + 5) / (5 * (1.0 if lime else 1.6) * cp) * 1000
    b = 2.5 / (10 * (1.0 if lime else 1.8) * cp) * 1000
    sk.append([n, cp, f"{1000/cp:.0f}", f"{a:.1f}", f"{b:.1f}"]); print("  ", sk[-1])
write("sink_capacity.csv", sk)

print("\n== 5 monitoring ==")
for kt, st in ((10, 2), (150, 2), (1000, 8)):
    print(f"  {kt} kt/y, {st} stations: ${mrv_site(kt, st):.2f}/t")

print("\n== 4 ledgers ==")
LAB = {"doc": "documented-worst", "central": "central", "best": "best defensible"}
lines = [["line"] + [f"{LAB[c]}_{x}%" for c in P for x in ("5", "7.5", "12.5")] + ["share_of_best_7.5%", "removable"]]
REM = {"sorbent": "no", "sorbent forming and change-out": "no", "enclosure, mechanism, mist, controls": "no",
       "ducts and blowers": "no, only shorter", "power": "small, not zero", "water": "no; evaporation is the driving force",
       "sink cover and pipes": "only with a sink the mine already encloses", "sink material placement": "zero only if dumped over pipes anyway", "maintenance": "no", "tax, insurance, overhead": "no",
       "labor": "shareable with a mine crew, not zero", "monitoring": "no", "land and decommissioning": "no"}
res = {(c, x): run(c, "a", x) for c in P for x in (0.05, 0.075, 0.125)}
for n in REM:
    v = [res[c, x][0][n] / res[c, x][1]["net"] for c in P for x in (0.05, 0.075, 0.125)]
    lines.append([n] + [f"{z:.2f}" for z in v] + [f"{res['best',0.075][0][n]/res['best',0.075][1]['net']/res['best',0.075][1]['total']*100:.0f}%", REM[n]])
tot = [res[c, x][1]["total"] for c in P for x in (0.05, 0.075, 0.125)]
lines.append(["TOTAL per net tonne"] + [f"{z:.2f}" for z in tot] + ["100%", ""])
lines.append(["net factor"] + [f"{res[c, x][1]['net']:.3f}" for c in P for x in (0.05, 0.075, 0.125)] + ["", ""])
for l in lines: print("  ", l)
write("ledger_lines.csv", lines)
for c in P:
    i = res[c, 0.075][1]
    print(c, {k: round(v, 4) if v < 1 else round(v, 1) for k, v in i.items()})

print("\n== 2b arrangements ==")
eq = [["arrangement", "item", "documented_usd_per_m2_frontal", "best_usd_per_m2_frontal",
       "documented_usd_per_t_y", "best_usd_per_t_y", "life_y", "tag", "basis"]]
fr = {c: res[c, 0.075][1]["front"] for c in P}
arrtot = {}
for a in ARR:
    s = [0, 0]
    for n, (d, b, life, tag, why) in EQ[a].items():
        vals = [conveyor("doc"), conveyor("best")] if d is None else [d * fr["doc"], b * fr["best"]]
        s = [s[0] + vals[0], s[1] + vals[1]]
        eq.append([f"({a}) {NAME[a]}", n, "" if d is None else f"{d:.1f}", "" if b is None else f"{b:.1f}",
                   f"{vals[0]:.2f}", f"{vals[1]:.2f}", life, tag, why])
    eq.append([f"({a}) {NAME[a]}", "SUBTOTAL before indirects", "", "", f"{s[0]:.1f}", f"{s[1]:.1f}", "", "D", ""])
    arrtot[a] = [run(c, a)[1]["total"] for c in ("doc", "central", "best")]
    print(f"  ({a}) direct $ per t/y doc {s[0]:.0f} best {s[1]:.1f}; total doc {arrtot[a][0]:.0f} central {arrtot[a][1]:.0f} best {arrtot[a][2]:.1f}")
for c in P:
    i = res[c, 0.075][1]
    eq.append(["common", f"loop ducts and blower, 10 kt/y block ({LAB[c]})", "", "", "", "", "10-15", "S/A",
               f"{i['q10']:.1f} m3/s, {i['dia']:.2f} m duct, 500 m out and back, blower ${P[c]['fan']}/(m3/s)"])
    eq.append(["common", f"sink cover and perforated pipe ({LAB[c]})", "", "", "", "", "single use", "S/A",
               f"${P[c]['cover']:.2f} + ${P[c]['pipe']:.2f} per m2 over {P[c]['depth']:.0f} m of bed, {i['kgm2']:.0f} kg CO2/m2"])
eq.append(["common", "clean-water plant or supply, tank, pumps", "", "", "", "", "", "S/U", "bought as water, see ledger"])
eq.append(["common", "two CO2 and flow stations, core sampling", "", "", "", "", "", "S/A", "in monitoring line"])
write("equipment.csv", eq)

# slot leakage of a moving curtain, 10 kt/y block, one chamber per 50 m of 5 m high curtain [A]
_len = fr["best"] * 1e4 / 5
_area = _len / 50 * 2 * 5 * 0.04
_loss = _area * 0.05 * 0.05 * M / VM * YEAR / 1000
print(f"  (b) slots {_area:.1f} m2 at 0.05 m/s exchange lose {_loss:.0f} t/y of 5 % gas = {_loss/100:.1f} % of 10 kt/y")
print(f"  Mount Keith: 11 Mt/y tailings x 3.8 to 15.2 kg/t = {11*3.8:.0f} to {11*15.2:.0f} kt CO2/y")

print("\n== sensitivity (best defensible, 7.5 %) ==")
B = P["best"]; b0 = res["best", 0.075][1]["total"]
T = [("sorbent speed (cycles per day)", dict(cyc=B["cyc"] / 2), dict(cyc=B["cyc"] * 2)),
     ("sorbent price", dict(price=B["price"] * 2), dict(price=B["price"] / 2)),
     ("sorbent life", dict(life=2.5), dict(life=10)),
     ("water price", dict(wprice=1.0), dict(wprice=0.25)),
     ("water per tonne", dict(water=B["water"] * 2), dict(water=B["water"] / 2)),
     ("CO2 taken up per tonne of sink material", dict(cap=47), dict(cap=188)),
     ("labor", dict(labor=6.4), dict(labor=1.6)),
     ("enclosure cost", dict(eqx=2), dict(eqx=0.5)),
     ("monitoring", dict(mrv=2 * P["best"]["mrv"]), dict(mrv=0.5 * P["best"]["mrv"])),
     ("CO2 fraction of gas", dict(y=0.025), dict(y=0.10)),
     ("bed permeability", dict(k=5e-12), dict(k=2e-11)),
     ("usable fraction of the year", dict(up=0.45), dict(up=1.0)),
     ("leakage", dict(leak=0.08), dict(leak=0.02))]
sens = []
for n, bad, good in T:
    x, z = run("best", **bad)[1]["total"], run("best", **good)[1]["total"]
    sens.append([n, z, x, x - z])
sens.sort(key=lambda s: -s[3])
write("sensitivity.csv", [["input (halved or doubled; usable fraction 0.45 to 1.0)", "total_favorable", "total_unfavorable", "span"]]
      + [[s[0]] + [f"{v:.2f}" for v in s[1:]] for s in sens])
for s in sens: print(f"   {s[0]:42s}{s[1]:7.1f}{s[2]:7.1f}{s[3]:7.1f}")

print("\n== combinations ==")
no = b0 - (res["best", .075][0]["sorbent"] + res["best", .075][0]["sorbent forming and change-out"]) / res["best", .075][1]["net"]
print(f"  best with free sorbent: {no:.1f}")
for n, ch in (("cycle-note sorbent grant: $1/kg", dict(price=1.0, form=0)),
              ("sorbent 20 cycles/day, 10 y", dict(cyc=20, life=10)),
              ("sorbent 20/day, 10 y, $2/kg formed", dict(cyc=20, life=10, price=2, form=0)),
              ("that + free clean water", dict(cyc=20, life=10, price=2, form=0, wprice=0)),
              ("that + mine crew does all labor", dict(cyc=20, life=10, price=2, form=0, wprice=0, labor=0)),
              ("documented sorbent at authors' 5-y life", None)):
    t = run("doc", life=5)[1]["total"] if ch is None else run("best", **ch)[1]["total"]
    print(f"  {n}: {t:.1f}")
for n, ch in (("documented with 100 t/t water (immersion)", dict(water=100)),
              ("documented on the measured kimberlite capacity", dict(cap=1.4)),
              ("documented on slag fines at 94 kg/t", dict(cap=94, k=1e-11))):
    print(f"  {n}: {run('doc', **ch)[1]['total']:.0f}")
print(f"  best on brucite tailings at 8 kg/t instead of slag fines: {run('best', cap=8)[1]['total']:.1f}")
print("  documented, one group at a time set to best:")
G = {"sorbent": ("q", "cyc", "price", "life", "form"), "sink": ("cover", "pipe", "depth", "rho", "cap", "k", "path", "cover_kg"),
     "water": ("water", "wprice", "mist_bar", "wkwh"), "labor": ("labor",), "monitoring": ("mrv",)}
d0 = res["doc", 0.075][1]["total"]
for n, ks in G.items():
    print(f"    {n}: {run('doc', **{k: B[k] for k in ks})[1]['total']:.0f} (saves {d0-run('doc', **{k: B[k] for k in ks})[1]['total']:.0f})")

print("\n== independent check ==")
def t(case, **ch): return run(case, **ch)[1]["total"]
for n, v in (("documented-worst", t("doc")), ("documented-worst with $7 sorbent", t("doc", price=7)),
             ("documented-worst, no placement line", t("doc", handle=0)),
             ("central", t("central")), ("central, no placement line", t("central", handle=0)),
             ("central, 5 % product (q 0.47)", t("central", y=0.05, q=0.47)),
             ("central, 10 m bed", t("central", depth=10, path=5)),
             ("central, $1/m3 water", t("central", wprice=1.0)),
             ("central, 60 % usable year", t("central", up=0.6)),
             ("central, $27 labor", t("central", labor=27)),
             ("central, $4.4 monitoring (1 Mt/y program)", t("central", mrv=4.4)),
             ("central on slag fines (94 kg/t, 1e-11 m2)", t("central", cap=94, k=1e-11)),
             ("central, free sorbent", t("central", price=0, form=0)),
             ("best on brucite tailings at 19 kg/t", t("best", cap=19)),
             ("documented-worst on brucite at 19 kg/t", t("doc", cap=19)),
             ("best", t("best")), ("best, 2 % product (q 0.50)", t("best", y=0.02, q=0.50)),
             ("best, previous q 0.70 and water 5.6", t("best", q=0.70, water=5.571)),
             ("best, previous monitoring 1.37", t("best", mrv=1.37)),
             ("best, $0.5/t placement", t("best", handle=0.5))):
    print(f"  {n}: {v:.1f}")
for c in P:
    L, i = run(c)
    rest = sum(L[k] for k in ("sorbent", "sorbent forming and change-out", "water", "labor", "monitoring")) / i["net"]
    print(f"  {c}: resin {i['inv']:.1f} kg per t/y; sorbent {L['sorbent']/i['net']:.1f}; forming {L['sorbent forming and change-out']/i['net']:.1f}; "
          f"even with free sink and free enclosure, sorbent+water+labor+monitoring = {rest:.1f}; without sorbent {rest - (L['sorbent']+L['sorbent forming and change-out'])/i['net']:.1f}")

# ------------------------------------------------------------------ ledger.csv (shared columns)
cols = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
        "binding_constraint,source_keys,tag").split(",")
inc = "sorbent; enclosure; ducts; power; water; sink cover; maintenance; tax and insurance; labor; monitoring; land; decommissioning allowance"
mis = "dust and asbestos control; freeze protection; roads and power line; dam-safety work; dollar-year escalation; interest during construction"
rows = [cols]
for c in P:
    for a in ARR:
        for x in ((0.075, 0.05, 0.125) if a == "a" else (0.075,)):
            i = run(c, a, x)[1]
            rows.append(["enrich/plant", f"({a}) {NAME[a]}, {LAB[c]} values, capital charge {x*100:g}%", "AI calculation",
                         "mixed 2009-2026", f"{i['gross']:.1f}", f"{i['net']:.3f}", f"{i['total']:.1f}",
                         f"{i['total']:.1f}" if c == "best" else "", "A", {"doc": "0.1 (100 kt/y labor basis)", "central": "0.15 (one site)", "best": "0.15 (one site; monitoring pooled to 1)"}[c],
                         inc, mis, {"doc": "sorbent; sink capacity; water; labor", "central": "sorbent; water; sink; labor; monitoring", "best": "sorbent; water; labor; monitoring"}[c],
                         "sorbent_note;sink_note;mrv_note;flory2025;cyano2025;lackner2009;osti2005683;wsu;curtain_wi;curtain_gg;plus2026;ancillary", "D"])
write("ledger.csv", rows)

O, N = "opened", "could_not_open"
src = [["key", "url", "what_was_read", "date_opened", "status"],
 ["sorbent_note", "../sorbent/README.md", "checked bracket $9/$39/$443, outdoor 4.6 mol/kg/day, isotherm working capacity, water 8.3 t/t; sibling AI note", "2026-12-31", O],
 ["sink_note", "../sink/README.md", "brucite 8-19 kg/t (7.3-8.4 measured at 10 % CO2); slag fines 94 and 2-5 mm 15 kg/t at 20 % CO2; carbide lime 290-440; slip; permeability range; sibling AI note", "2026-12-31", O],
 ["mrv_note", "../../mrv/README.md", "Isometric and Puro fee schedules; per-tonne monitoring at 0.1-10 Mt/y; sibling AI note, checked", "2026-12-31", O],
 ["cycle_note", "../../cycle/README.md", "variant B', greenhouse film $0.51/m2, land $0.11/t", "2026-12-31", O],
 ["minerals", "../../minerals/README.md", "brucite 19-57 kg/t, slag 296-337 kg/t, Mount Keith brucite, diffusivity range", "2026-12-31", O],
 ["ancillary", "../../ancillary/README.md", "mineralization monitoring $21/t, registry $0.23, owner's cost multipliers 1.38-1.72, tax and insurance 2 %", "2026-12-31", O],
 ["flory2025", "https://arxiv.org/pdf/2508.02650", "Tables S1, S6, S8, S9; Figs 5-6; practical and aspirational cost", "2026-12-31", O],
 ["cyano2025", "https://arxiv.org/pdf/2508.04547", "outdoor sorbent ageing, 35 and 302 days; mesh damage", "2026-12-31", O],
 ["lackner2009", "https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf", "sections 3-5: 10 % packing, 4 m2/kg, release at 5-10 kPa, vapor and brine, chamber train, climate limits", "2026-12-31", O],
 ["water_patent", "https://patents.google.com/patent/US12084370B2/en", "chloride and sulfate deactivate the resin; vapor avoids this; make-up water treatment", "2026-12-31", O],
 ["mdpi_ira900", "https://www.mdpi.com/2071-1050/16/9/3601", "12 to 37 mol water per mol CO2, citing earlier work", "2026-12-31", O],
 ["goldschmidt2022", "https://goldschmidtabstracts.info/2022/10411.pdf", "550 kg kimberlite pad, 1.4 kt CO2 per Mt; 2.1 at bench", "2026-12-31", O],
 ["goldschmidt2020", "https://goldschmidtabstracts.info/2020/2911.pdf", "six-meter pipe, 44 h without CO2 breakthrough", "2026-12-31", O],
 ["cmj2021", "https://canadianminingjournal.com/featured-article/using-tailings-to-get-to-net-zero", "250 kg, 10 % CO2, about 1 L/min, 44 h", "2026-12-31", O],
 ["harrison2013imwa", "https://www.imwa.info/docs/imwa_2013/IMWA2013_Harrison_464.pdf", "brucite rate rises linearly with CO2; supply must match reaction; Mount Keith 11 Mt/y tailings", "2026-12-31", O],
 ["osti2005683", "https://www.osti.gov/servlets/purl/2005683", "heliostat steel and foundations about $24/m2", "2026-12-31", O],
 ["curtain_wi", "https://fyi.extension.wisc.edu/energy/files/2016/09/ThermalCurtains_narrative.pdf", "greenhouse curtains $2-4/ft2 installed (2010)", "2026-12-31", O],
 ["curtain_gg", "https://www.greenhousegrower.com/management/finance-operations/calculating-energy-savings/", "$1.25-1.50/ft2 on a one-acre range", "2026-12-31", O],
 ["aces2018", "https://www.aces.edu/wp-content/uploads/2019/10/Greenhouse-Construction-Budget.pdf", "30x96 ft greenhouse budget, fans, pads, site preparation", "2026-12-31", O],
 ["wsu", "https://wpcdn.web.wsu.edu/wp-puyallup/uploads/sites/346/2017/06/Lagoon-Liner-case-study.pdf", "40-mil HDPE $0.55/ft2 supplied and installed", "2026-12-31", O],
 ["hogslat", "https://www.hogslat.com/hired-hand-powertrak-curtain-machine", "curtain machine $1,491.92, 5,000 lb", "2026-12-31", O],
 ["plus2026", "https://plusmining.com/wp-content/uploads/2026/05/202605-Cost-of-Desalinated-Water-in-Chile-Plusmining-ACADES-1.pdf", "Fig. 3: mining supply at 1,500 m, base $4.78/m3", "2026-12-31", O],
 ["epa_mon", "https://19january2021snapshot.epa.gov/sites/static/files/2020-11/documents/cs2ch4.pdf", "Table 4.6: monitoring station $26,650/y", "2026-12-31", O],
 ["usgr", "https://www.usgr.com/?p=4525", "vendor claim: shade structure from $0.40/ft2; not used", "2026-12-31", O],
 ["swro_low", "https://sustainableatlas.org/post/cost-breakdown-desalination-advanced-water-treatment-economics-capex-opex-and-pa-3639", "search snippet only: Sorek B $0.41/m3; best-case $0.50 is a rounded-up value", "2026-12-31", "snippet_only"],
 ["bnamericas", "https://bnamericas.com/en/reportajes/how-brine-mining-could-reduce-water-desalination-costs-in-chile", "page body empty; snippet: treatment about $0.5/m3", "2026-12-31", N],
 ["nrel80482", "https://www.nrel.gov/docs/fy22osti/80482.pdf", "host did not resolve; snippet: heliostat $127/m2", "2026-12-31", N],
 ["harrison2013est", "https://boris.unibe.ch/176928/2/Harrison_et_al__2013__-accepted_version.pdf", "bot check", "2026-12-31", N],
 ["ubc_thesis", "https://open.library.ubc.ca/media/download/json/24/1.0402341/0.json", "bot check", "2026-12-31", N],
 ["wang2011", "https://pure.kfupm.edu.sa/en/publications/moisture-swing-sorbent-for-carbon-dioxide-capture-from-ambient-ai/", "blocked", "2026-12-31", N],
 ["enr2022", "https://www.enr.com/articles/54508-efficient-tree-pulls-carbon-from-thin-air", "blocked", "2026-12-31", N]]
write("sources.csv", src)

# vapor-only wetting from a brine pad: fan capital at the air recirculation flow, against liquid water
for c in ("central", "best"):
    p = P[c]; f = p["water"] * LAT * 1e6 / CP / 3.7
    fan = f / (YEAR * p["up"]) * p["fan"] * p["mult"] * crf(rate(0.075), 10)
    pw = f * 30 / 0.5 / 3.6e6 * p["kwh"]
    print(f"{c}: vapor recirculation fan capital ${fan:.0f}/t + power ${pw:.0f}/t, against liquid water ${p['water']*p['wprice']:.0f}/t")
for c in P:
    d = sum({"doc": d, "central": (d + b) / 2, "best": b}[c] * run(c)[1]["front"] for d, b, *_ in EQ["a"].values())
    print(f"{c}: arrangement (a) direct hardware ${d:.1f} per t/y")
