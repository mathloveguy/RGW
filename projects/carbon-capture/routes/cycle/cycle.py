"""Minimum ledger for a cyclic air-capture plant whose energy has no purchase price.

Standard library only. Run: python3 -B cycle.py
Prints every number used in README.md and writes ledger.csv, items.csv,
gaps.csv, levers.csv, swap.csv and sources.csv. Tags: S source opened, D derived,
A assumed, U unverified. Dollar years are mixed (2013-2024) and are NOT
escalated to 2025; escalation would raise the totals.
Revised after an independent AI check (31 Dec 2026): favorable resin now carries
the capital charge, dilute-CO2 variants carry blower power, one variant added.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
R, T, M, YR = 8.314462618, 298.15, 44.0095, 365.25 * 86400
CRFS = (0.05, 0.075, 0.125)
BASE = 0.075
PPM = 420e-6
C_MOL = PPM * 101325 / (R * T)          # mol/m3
C = C_MOL * M * 1e-6                    # t/m3
MOL_T = 1e6 / M                         # mol CO2 per tonne
ACRE = 4046.86
EUR = 1.08                              # [A] USD per EUR, recent
EUR2011 = 1.39                          # [A] USD per EUR, 2011


def kwh(j_per_mol):
    return j_per_mol * MOL_T / 3.6e6


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerows(rows)


def head(s):
    print("\n== " + s)


# ------------------------------------------------------------------ 1 air side
head("1. Air side")
print(f"CO2 in air {C*1e6:.3f} g/m3; frontal throughput {C*YR:.2f} t/yr per m2 per (m/s);"
      f" at 3 m/s {3*C*YR:.1f}")
D0 = 1.39e-5                            # [S] Lackner 2009
D25 = D0 * (T / 273.15) ** 1.81         # [A] exponent, and that D0 is for 0 C
NU, RHO = 1.56e-5, 1.18                 # [A] textbook air at 25 C
SC = NU / D25
LAM = 12 / 7.54 * SC                    # dP = LAM * NTU * rho u^2 (parallel plates)
print(f"D(25C) {D25:.3e} m2/s, Sc {SC:.3f}, laminar plate drag/transfer penalty {LAM:.3f}"
      " (Reynolds analogy = 1)")


def frontal(pen):
    """Porous plate in open flow: u/U = 1/(1+k/4), k = 2*pen*NTU."""
    best = max(((lambda x: (x * (1 - math.exp(-k / (2 * pen))), k, x))(1 / (1 + k / 4))
                for k in [i / 500 for i in range(1, 6000)]))
    return best


for name, pen in (("Reynolds analogy", 1.0), ("laminar plates", LAM)):
    e, k, x = frontal(pen)
    print(f"{name}: best capture {e:.3f} of CO2 in the free-wind area, loss coefficient"
          f" {k:.2f}, u/U {x:.2f}; {e*C*YR:.2f} t/m2/yr per m/s of mean wind")
EFF = frontal(LAM)[0]
U80, Z80, Z = 11.0, 60.0, 5.0           # [S] 11 m/s EIB; [A] 60 m mid-mast, 5 m device
U = U80 * (Z / Z80) ** (1 / 7)
print(f"Site mean wind at 5 m {U:.2f} m/s; share of time below 2 m/s (Rayleigh)"
      f" {1-math.exp(-math.pi/4*(2/U)**2):.3f}; gas-side frontal ceiling {EFF*C*YR*U:.0f} t/m2/yr")
print(f"Frontal $/m2 allowed by $5/t at that ceiling, CRF 7.5%: {5*EFF*C*YR*U/BASE:.0f}")

FILL_A, K_L = 210.0, 1.3e-3             # [S] Keith Table 1
print("Wind through cooling-tower fill, K 1.3 mm/s, dP 4.95 Pa/m per (m/s)^2")
for L in (0.1, 0.25, 0.5, 1, 2, 7):
    k = 2 * 9.7 / 1.4 ** 2 / RHO * L
    u = U / (1 + k / 4)
    ntu = FILL_A * K_L * L / u
    f = 1 - math.exp(-ntu)
    print(f"  depth {L:4} m: u {u:.2f} m/s, capture {f:.3f},"
          f" {u*f*C*YR/(FILL_A*L)*1e3:.1f} kg/yr per m2 film,"
          f" {u*f*C*YR:.1f} t/yr per m2 front")

head("1b. Film side and the $/m2 law")
F_KOH = K_L * C * YR                    # t/m2/yr
F_LO, F_RES, F_HI = [q * 1e-6 * M * 1e-6 * YR for q in (10, 25, 100)]  # [S] Lackner
print(f"KOH film {F_KOH*1e3:.1f} kg/m2/yr in fresh air; resin 10/25/100 umol/m2/s ="
      f" {F_LO*1e3:.0f}/{F_RES*1e3:.0f}/{F_HI*1e3:.0f} kg/m2/yr")
for nm, fl in (("KOH", F_KOH), ("resin 25", F_RES), ("resin 100", F_HI)):
    print(f"  {nm}: $/m2 surface giving $5/t at CRF 5/7.5/12.5%, 90% use: "
          + "/".join(f"{5*fl*0.9/c:.2f}" for c in CRFS))
print("  total capital allowed per (t/yr) at 100% use: "
      + "/".join(f"{5/c:.0f}" for c in CRFS))
FT2 = 0.092903
FILL = 250 / FILL_A                     # $/m2 surface
SPUN = 0.16 / (83 / 12) / FT2           # $/m2 sheet, 0.55 oz row cover, freight extra
GEO = 0.57 / 0.836127                   # $/m2 sheet
FILM = 0.94 / 10 / FT2                  # $/m2 sheet 4 mil film
POND = 32000 / ACRE
STRUCT = {  # price per m2 of exposed surface
    "cooling-tower fill, material": FILL,
    "row-cover fabric, material, 2 faces": SPUN / 2,
    "geotextile, bid price, 2 faces": GEO / 2,
    "4 mil greenhouse film, material, 2 faces": FILM / 2,
    "10-acre algae pond, installed, 1 face": POND,
    "US lined leach pad, installed, 1 face": 28.88,
}
for n, p in STRUCT.items():
    print(f"  {n}: {p:.3f} $/m2 -> KOH film "
          + "/".join(f"{c*p/(F_KOH*0.9):.2f}" for c in CRFS) + " $/t")
TPC = 779.5 / 510.1
CON_N = 132.8 / 0.98
print(f"Keith contactor: Nth direct {CON_N:.1f}, early direct {212.2/0.98:.1f} $/(t/yr);"
      f" Nth with indirects x{TPC:.3f} = {CON_N*TPC:.0f}; $/t at 90% use "
      + "/".join(f"{CON_N*TPC*c/0.9:.1f}" for c in CRFS)
      + f"; direct only at 7.5% {CON_N*BASE/0.9:.1f}")
FILLCAP = 7 * 250 / 22
INST = 212.2 / 0.98 / FILLCAP
print(f"Fill share: {FILLCAP:.1f} $/(t/yr); direct installed / fill = {CON_N/FILLCAP:.2f} (Nth)")

# --------------------------------------------------------------- 2 inventory
head("2. Sorbent inventory")
r_disc = None
lo, hi = 1e-6, 0.2
for _ in range(100):                    # rate for which CRF(25 y) = 7.5 %
    mid = (lo + hi) / 2
    if mid / (1 - (1 + mid) ** -25) < BASE:
        lo = mid
    else:
        hi = mid
RATE = lo


def ann(n):
    return RATE / (1 - (1 + RATE) ** -n)


print(f"7.5% over 25 y implies {RATE*100:.2f}% real; 5-y factor {ann(5):.3f}")
for q in (0.25, 1.2, 3.0):
    for cy in (1, 8, 24):
        inv = 1000 / (q * M / 1000 * cy * 365.25 * 0.9)
        print(f"  {q} mol/kg, {cy}/day: {inv:.2f} kg per t/yr; $5/t price at 0.5/2/5/10 y: "
              + "/".join(f"{5/(inv*(ann(n) if n >= 1 else 1/n)):.2f}" for n in (0.5, 2, 5, 10)))
n_netl = 0.5 * 8766 * 0.9 / 3.3
print(f"NETL case 1.2 mol/kg, 3.3 h, 0.5 y: {n_netl:.0f} cycles; $5/t price"
      f" {0.005*1.2*M/1000*n_netl:.3f} $/kg; at $10/kg cycles needed"
      f" {10/(0.005*1.2*M/1000):.0f}; at $15/kg cost {15/(1.2*M/1e6*n_netl)/1:.0f} $/t")
CAO = 56.077 / M
print(f"Lime: {CAO:.3f} t CaO per t, ${CAO*260:.0f} per fresh pass; $5/t allows"
      f" {5/(CAO*260)*100:.2f}% makeup per cycle. Soda ash {105.99/M:.3f} t/t,"
      f" $5/t allows {5/(105.99/M*150)*100:.2f}%")

# ------------------------------------------------------------- 3 regeneration
head("3. Regeneration with free energy")
W_SEP = 118.387                         # repository, 95 % dry, vanishing recovery
print(f"Reversible separation {W_SEP} kWh/t = {W_SEP*3.6e6/MOL_T/1000:.2f} kJ/mol")


def power(capex, yld, om, crf):
    """$/MWh from a private PV field, no storage."""
    return (capex * crf + om) / yld * 1000


PV = {"low": (525, 2000, 11 / 1.34), "doc": (1200, 2000, 25)}
for n, (cx, y, om) in PV.items():
    print(f"  PV {n}: " + "/".join(f"{power(cx,y,om,c):.1f}" for c in CRFS) + " $/MWh; "
          f"reversible separation {W_SEP/1000*power(cx,y,om,BASE):.2f} $/t,"
          f" 50% efficient {W_SEP/500*power(cx,y,om,BASE):.2f}")
HEAT = {"solid amine, NETL": 4.3, "CaCO3 calcination (178 kJ/mol)": 178.0 * MOL_T / 1e6,
        "2 NaHCO3 solid (136 kJ/mol)": 136.0 * MOL_T / 1e6}
SDH = (5 + 9 + 16 + 380 + 7) * EUR
for n, gj in HEAT.items():
    k = gj / 0.0036
    print(f"  {n}: {gj:.2f} GJ/t; European flat plate 600 kWh/m2/yr: {k/600:.2f} m2, "
          + "/".join(f"{k/600*SDH*c:.0f}" for c in CRFS)
          + f" $/t; collector price for $5/t at 1,000 kWh/m2/yr"
          f" {5/(BASE*k/1000):.0f} $/m2; EUR 24 factory-cost polymer {k/1000*24*EUR*BASE:.2f} $/t")
for rh in (0.15, 0.3, 0.5):
    w = W_SEP * 3.6e6 / MOL_T / (R * T * math.log(1 / rh))
    t = w * 18.015 / M
    print(f"  humidity swing at RH {rh}: {w:.1f} mol/mol, {t:.2f} t water/t;"
          f" at $0.1 and $1/m3: {0.1*t:.2f}, {t:.2f} $/t")
W_MIN = W_SEP * 3.6e6 / MOL_T / (R * T * math.log(1 / 0.3)) * 18.015 / M
print(f"  measured/modeled water: 1.4-3.5 t/t (VMS preprint)")

# ----------------------------------------------------------------- 4 product
head("4. Product handling")
UP = kwh(R * T * math.log(20))
print(f"5 kPa to 1 bar ideal {UP:.1f} kWh/t; 1 to 25 bar ideal {kwh(R*T*math.log(25)):.1f} kWh/t")
COMP = 15.5 / 1.48
PVU = 2000 / 8766
print(f"Compressor direct {COMP:.2f} $/(t/yr); 90% use {COMP*BASE/0.9:.2f} $/t direct,"
      f" {COMP*TPC*BASE/0.9:.2f} full; PV hours only ({PVU:.3f}) {COMP*BASE/PVU:.2f} direct,"
      f" {COMP*TPC*BASE/PVU:.2f} full")
for n, (cx, y, om) in PV.items():
    p = power(cx, y, om, BASE)
    print(f"  PV {n}: 62 kWh ideal {0.06199*p:.2f}, 132 kWh Keith {0.132*p:.2f} $/t")
for bar, tc in ((1, 25), (1, 10), (25, 25), (25, 10)):
    kh = 0.034 * math.exp(2400 * (1 / (tc + 273.15) - 1 / 298.15))
    print(f"  water to dissolve at {bar} bar, {tc} C: {MOL_T/(kh*bar)/1000:.0f} t/t")
print(f"  lifting 27 t water 100 m at 75%: {27*9.81*100/0.75/3600:.1f} kWh/t;"
      f" Carbfix break-even EUR 9.3 = ${9.3*EUR2011:.1f} (2011)")

# ----------------------------------------------------------------- 5 O&M
head("5. Field-plant floors")
print(f"PV O&M / capital: {11/1600*100:.2f}% (FERC scope) to {25/1200*100:.2f}% (all opex) per year")
print("Mardie salt, US$/t at 0.70: ponds+crystallisers "
      f"{7.3*0.7:.1f}, ex-works {14.0*0.7:.1f}, AISC FOB {21.5*0.7:.1f};"
      f" capital ${912.7*0.7/5.49:.0f}/(t/yr) of salt+SOP, {912.7*0.7/125.7:.1f} $/m2 of ponds"
      f" and crystallisers; {5.49e6/220/1000:.0f} kt/yr per job")
LANDM2 = 1 / (0.01 * C * YR)            # [A] 1 cm/s farm-scale supply from above
LAND = LANDM2 * 1390 / ACRE
print(f"Land {LANDM2:.1f} m2 per t/yr -> ${LAND:.2f} capital, {LAND*BASE:.2f} $/t")

# --------------------------------------------------------------- 6 ledgers
head("6. Ledgers")
DUTY = 0.5 * 0.9                        # [A] half the units regenerate; 90% uptime
SURF = 1 / (F_RES * DUTY)
RESKG = 1000 / (100e-6 * M / 1000 * YR * DUTY)
print(f"Resin design: {SURF:.0f} m2 surface and {RESKG:.1f} kg resin per t/yr")


BLOW = {"low": (0.10, 5e3), "doc": (0.05, 10e3)}  # [A] CO2 mole fraction, Pa drop


def blower_kwh(y, dp, eff=0.6):
    """kWh per t CO2 to push the CO2-bearing gas through tailings. [A] inputs."""
    return MOL_T / y * R * T / 101325 * dp / eff / 3.6e6


def ledger(kind, crf=BASE, **ch):
    """kind in A_low A_doc B_low B_doc D_low E_doc. ch overrides multiply line items."""
    route, lvl = kind.split("_")
    low = lvl == "low"
    s = crf / BASE
    pv = power(*PV[lvl], crf) / 1000
    it = {}                             # name: (annual $/t, capital $/(t/yr), tag)
    cap = SURF * (GEO / 2 if low else FILL * CON_N / FILLCAP * TPC)
    it["contactor support"] = [cap * crf, cap]
    # passive study: $1.80/t at $1/kg, 5 y, price/output with no financing; charge it here
    it["sorbent"] = [1.80 * 5 * ann(5), 0] if low else [RESKG * 10 * ann(5), RESKG * 10]
    it["regeneration water"] = [W_MIN * 0.1, 0] if low else [3.5 * 1.0, 0]
    if route in ("D", "E"):             # dilute moist CO2, film enclosure only
        kw = blower_kwh(*BLOW[lvl])
        it["gas blower power"] = [kw * pv, kw / PV[lvl][1] * PV[lvl][0]]
        cap = SURF / 100 * FILM * 2 + 5  # [A] 1 m2 bag per 50 m2 resin surface + $5 ducts
        it["regeneration enclosure"] = [cap * crf, cap]
    else:
        v = 2.6 if low else 8.5
        it["vacuum equipment"] = [v * s, v / BASE]
        e = UP if low else 278.0
        it["vacuum and vapor power"] = [e * pv, e / PV[lvl][1] * PV[lvl][0]]
    if route == "A":
        cap = COMP / PVU * (1 if low else TPC)
        it["compressor on solar hours"] = [cap * crf, cap]
        e = 61.99 if low else 132.0
        it["compression power"] = [e * pv, e / PV[lvl][1] * PV[lvl][0]]
        it["storage"] = [5.64 if low else 10.0, 0]
    else:
        # existing fine tailings, 10 t per t CO2, 16 t/m2, film cover, $1 MRV [A]
        # E has no documented tailings cost, so the assumed value is kept
        it["storage"] = [10 / 16 * FILM + 1.0, 0] if (low or route == "E") else [9.3 * EUR2011, 0]
    it["land"] = [LAND * crf, LAND]
    base_cap = sum(v[1] for n, v in it.items() if "power" not in n)
    it["O&M, insurance, overhead"] = [base_cap * (0.012 if low else 0.031), 0]
    if not low:
        it["capture-side MRV"] = [1.0, 0]
    net = 0.98 if low else 0.90
    for k, m in ch.items():
        if k == "net":
            net = m
        else:
            for n in it:
                if n.startswith(k.replace("_", " ")):
                    it[n] = [x * m for x in it[n]]
    gross = sum(v[0] for v in it.values())
    return it, gross, net, gross / net


NAMES = {"A_low": "A compressed to geologic storage, favorable value on every line",
         "A_doc": "A compressed to geologic storage, documented values",
         "B_low": "B 1 bar mineralized on site, favorable value on every line",
         "B_doc": "B 1 bar, dissolved into basalt, documented values",
         "D_low": "B' dilute moist CO2 into existing tailings, no vacuum, favorable",
         "E_doc": "B' dilute moist CO2 into tailings, documented values where they exist"}
items = [["variant", "line_item", "usd_per_gross_t_crf7.5"]]
tot = {}
for k, n in NAMES.items():
    it, g, net, tn = ledger(k)
    tot[k] = (g, net, tn, [ledger(k, c)[3] for c in CRFS])
    print(f"\n{n}: gross {g:.2f}, net factor {net}, net {tn:.2f};"
          " CRF 5/7.5/12.5%: " + "/".join(f"{x:.1f}" for x in tot[k][3]))
    for a, v in it.items():
        print(f"    {a:28s}{v[0]:7.2f}")
        items.append([n, a, f"{v[0]:.2f}"])
phys = {"sheet at gas-limited 100 umol/m2/s": SPUN / 2 / F_HI * BASE,
        "reversible humidity work, water": W_MIN * 0.1, "land": LAND * BASE}
pf = sum(phys.values())
pc = 0.06199 * power(*PV["low"], BASE)
print(f"\nC physics-only: {pf:.2f} at 1 bar, no storage; +{pc:.2f} ideal compression"
      f" = {pf+pc:.2f}; +5.64 storage = {pf+pc+5.64:.2f}")
for a, v in phys.items():
    items.append(["C physics-only, unattainable", a, f"{v:.2f}"])
write("items.csv", items)

print(f"Blower energy favorable {blower_kwh(*BLOW['low']):.0f}, documented case"
      f" {blower_kwh(*BLOW['doc']):.0f} kWh/t; harsh (1% CO2, 30 kPa) {blower_kwh(0.01, 3e4):.0f}")
e_it, e_g = ledger("E_doc")[:2]
half = (e_g - e_it["sorbent"][0] + RESKG * 10 / 0.5) / 0.9
print(f"E documented with NETL 0.5-y resin life (no financing): {half:.0f} $/net t")
print(f"$10 per (t/yr) of moving/sealing hardware adds {10*(BASE+0.012):.2f} $/t")
print(f"Enclosure film replaced every 3 y adds {SURF/100*FILM*2*(ann(3)-BASE):.2f} $/t")
print(f"Reversible humidity water for a 5 kPa product at RH 0.3:"
      f" {math.log(0.05/PPM)/math.log(1/0.3)*18.015/M:.1f} t/t")

# ----------------------------------------------------------------- 7 levers
head("7. Levers")
levers = [["lever", "A_documented", "A_favorable", "Bprime_favorable"]]
tests = [("base", {}), ("sorbent cost -50% (price, life or rate)", {"sorbent": .5}),
         ("contactor $/m2 -50% (or uptake x2)", {"contactor": .5}),
         ("vacuum equipment and power -50%", {"vacuum": .5}),
         ("compression power and machine -50%", {"compress": .5}),
         ("storage -50%", {"storage": .5}), ("water -50%", {"regeneration_water": .5}),
         ("O&M -50%", {"O&M": .5})]
for n, ch in tests:
    row = [n] + [f"{ledger(k, **ch)[3]:.2f}" for k in ("A_doc", "A_low", "D_low")]
    levers.append(row)
levers.append(["CRF 5%"] + [f"{ledger(k, 0.05)[3]:.2f}" for k in ("A_doc", "A_low", "D_low")])
levers.append(["CRF 12.5%"] + [f"{ledger(k, 0.125)[3]:.2f}" for k in ("A_doc", "A_low", "D_low")])
for r_ in levers:
    print("  " + " | ".join(r_))
write("levers.csv", levers)
print("B' with sorbent and contactor both halved:",
      f"{ledger('D_low', sorbent=.5, contactor=.5)[3]:.2f}")
doc, flo = ledger("A_doc")[0], ledger("A_low")[0]
swap = [["documented_A_line_replaced_by_favorable_value", "new_total_net", "fall"]]
for n in doc:
    if n in flo:
        g = tot["A_doc"][0] - doc[n][0] + flo[n][0]
        if n.startswith(("contactor", "vacuum eq", "compressor", "sorbent")):
            g -= 0.031 * (doc[n][1] - flo[n][1])   # O&M follows capital
        swap.append([n, f"{g/0.9:.1f}", f"{tot['A_doc'][2]-g/0.9:.1f}"])
for r_ in swap:
    print("  " + " | ".join(r_))
write("swap.csv", swap)
print("B' favorable with resin at $2.5/kg instead of $1/kg:",
      f"{ledger('D_low', sorbent=2.5)[3]:.2f}")

# ------------------------------------------------------------- 8 gap table
# Budget: $4.90 gross at net 0.98, split across lines [A]
head("8. What must be true")
bud = {"contactor": 0.8, "sorbent": 1.2, "regen": 0.8, "storage": 1.3, "om": 0.8}
print("Budget split", bud, "sum", round(sum(bud.values()), 2))
gaps = [["parameter", "required", "best_documented", "gap_factor", "tag_of_documented"]]
req = bud["contactor"] / BASE / SURF
docv = FILL * CON_N / FILLCAP * TPC
gaps.append(["installed contactor, $/m2 surface at 25 umol/m2/s", f"{req:.2f}", f"{docv:.2f}",
             f"{docv/req:.1f}", "S+D Keith 2018 per m2 of fill"])
req = bud["sorbent"] / (RESKG * ann(5))
gaps.append(["sorbent price, $/kg, 5-year life", f"{req:.2f}", "10", f"{10/req:.0f}",
             "S NETL 2024 poster"])
req = 10 / (bud["sorbent"] / 1000 * 1.2 * M / 1000)
gaps.append(["or cycles of life at $10/kg and 1.2 mol/kg", f"{req:.0f}", f"{n_netl:.0f}",
             f"{req/n_netl:.0f}", "S+D NETL 2022 assumption"])
gaps.append(["concentration step, $/t, equipment and power", f"{bud['regen']:.2f}",
             "2.8", f"{2.8/bud['regen']:.1f}", "S NAS low ends in NETL Exh. 2-4 (vacuum pump 2.6 capital + 0.2 operation; model)"])
gaps.append(["storage and MRV, $/t", f"{bud['storage']:.2f}", "5.64", f"{5.64/bud['storage']:.1f}",
             "S NETL 2024 low-cost case"])
p2 = 0.132 * power(*PV["low"], BASE) + COMP * TPC * BASE / PVU
gaps.append(["compression to 15 MPa, $/t", "0", f"{p2:.2f}", "none", "S+D must be avoided"])
gaps.append(["O&M, insurance, overhead, $/t", f"{bud['om']:.2f}", "23", f"{23/bud['om']:.0f}",
             "S Keith 2018 case D"])
capd = sum(v[1] for n, v in ledger("B_doc")[0].items())
gaps.append(["total capital, $ per t/yr", "40", "609", f"{609/40:.0f}", "S Keith 2018 case D"])
for g in gaps:
    print("  " + " | ".join(g))
write("gaps.csv", gaps)

# ------------------------------------------------------------- ledger, sources
cols = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,"
        "net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
        "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,"
        "source_keys,tag").split(",")
inc = "contactor; sorbent; water; concentration; storage; land; O&M"
mis = ("decommissioning; controls; roads and grid; dollar-year escalation; financing during construction;"
       " sorbent moving and sealing mechanism; water treatment")
bind = {"A_low": "storage, then compressor on solar hours", "A_doc": "sorbent, contactor, vacuum",
        "B_low": "vacuum equipment", "B_doc": "sorbent, contactor, vacuum",
        "D_low": "sorbent, contactor, unproven tailings uptake",
        "E_doc": "sorbent, contactor, unproven tailings uptake"}
rows = [cols]
for k, n in NAMES.items():
    g, net, tn, cr = tot[k]
    lowq = k.endswith("low")
    rows.append(["cycle", n, "AI calculation", "mixed 2013-2024", f"{g:.1f}", net, f"{tn:.1f}",
                 "" if lowq else f"{tn:.0f}", "A", "", inc, mis, bind[k],
                 "keith2018;lackner2009;netl2022;netl_ts2024;irena2024full;lbl2025", "D"])
rows.append(["cycle", "C physics-only, unattainable", "AI calculation", "mixed", f"{pf:.2f}", "",
             "", "", "", "", "sheet; water; land", "everything else including storage",
             "not a design", "lackner2009", "D"])
write("ledger.csv", rows)
O, X = "opened", "could_not_open"
src = [["key", "url", "what_was_read", "date_opened", "status"]]
for a in [
 ("keith2018", "https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf", "Tables 1-3; packing < 250 $/m3; O&M; compressor", O),
 ("lackner2009", "https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf", "Section 3: momentum and CO2 transport, stagnation pressure, uptake 10-100 umol/m2/s, resin mass", O),
 ("netl2022", "https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf", "Exhibits 2-2, 2-4, 2-8; cycle time, capacity, 0.5 y life", O),
 ("netl2024poster", "https://netl.doe.gov/sites/default/files/netl-file/24CM/24CM_Posters_KPatel.pdf", "~$10/kg sorbent price, 2023 dollars", O),
 ("netl_ts2024", "https://netl.doe.gov/projects/files/QualityGuidelinesforEnergySystemStudiesCarbonDioxideTransportandStorageCostsinNETLStudies_073124.pdf", "Exhibits ES-0-1, 3-4, 3-5", O),
 ("irena2024", "https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_Summary_2025.pdf", "Solar PV 691 USD/kW, capacity factor 17%", O),
 ("irena2024full", "https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf", "Solar PV total installed cost table: India 2024 weighted average 525 USD/kW (5th-95th 415-831)", O),
 ("lbl2025", "https://emp.lbl.gov/sites/default/files/2025-10/Utility%20Scale%20Solar%202025%20Edition%20Slides.pdf", "$1.2/Wdc, $1.6/Wac; O&M $11/kWac-yr; opex $25/kWdc-yr (first session; HTTP 403 in the independent check)", O),
 ("task68", "https://iea-shc.org/Data/Sites/1/publications/IEA-SHC-Task68--Report-RC3.pdf", "Table 3 cost phases; Table 4 yields; LCoH EUR 51/MWh south", O),
 ("exkoll", "https://solarthermalworld.org/news/germany-polymer-collector-design-eur-25-production/", "Polymer collector EUR 24/m2 production cost, calculated, 2015", O),
 ("nrel_algae", "https://www.energy.gov/sites/prod/files/2017/05/f34/algae_davis_131200.pdf", "~$32k/acre 10-acre pond; $114k/acre fully lined", O),
 ("leachpad2014", "https://911metallurgist.com/wp-content/uploads/2016/06/Leach-Pad-Cost-Benchmarking-for-Heap-Leach-Solutions.pdf", "Table 1: US average $28.88/m2, all 44.90", O),
 ("uky_lowtunnel", "https://ccd.uky.edu/sites/default/files/2024-11/ccd-fs-13_lowtunneleconomics.pdf", "Film $0.94/ft by 10 ft; row cover $0.16/ft by 83 in", O),
 ("steuben2025", "https://steubencountyny.gov/Archive.aspx?ADID=2459", "Geotextile stabilization bids $0.57-0.70/sq yd", O),
 ("bci2021", "https://clients3.weblink.com.au/pdf/BCI/02365378.pdf", "Mardie salt Tables 2-4", O),
 ("usgs_lime2026", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lime.pdf", "Quicklime $260/t", O),
 ("usgs_soda2026", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-soda-ash.pdf", "Soda ash $150/t", O),
 ("ieaghg2017", "https://publications.ieaghg.org/technicalreports/2017-TR2%20Review%20of%20CO2%20Storage%20in%20Basalts.pdf", "27 t water/t; break-even EUR 9.3/t at maximum exploitation, 22.5 full scale, 344 pilot", O),
 ("nist_henry", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=10", "0.034 mol/(kg bar), 2400 K", O),
 ("vms_preprint", "https://arxiv.org/pdf/2606.26438", "1.4-3.5 kg water/kg; 1-15 MJ/kg including compression to 0.1 MPa", O),
 ("mcqueen2020", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7335196/", "Land $1390/acre; 0.61 Mha per Gt/yr", O),
 ("ltwp_esia", "https://www.eib.org/attachments/registers/53222536.pdf", "Mean wind 11 m/s, masts 43-83 m; rainfall < 300 mm/yr", O),
 ("holmes2012", "https://typeset.io/papers/an-air-liquid-contactor-for-large-scale-capture-of-co2-from-3pajo26rds", "Contacting ~$60/t; search snippet only; not used", "snippet_only"),
 ("holmes2024si", "https://rsc.org/suppdata/d4/ee/d4ee00616j/d4ee00616j1.pdf", "sorbent and contactor cost inputs", X),
 ("gunnarsson2018", "https://eprints.soton.ac.uk/425577/1/Gunnarsson_et_al._IJGGC_manuscript_revised.pdf", "Hellisheidi US$25/t of gas mixture; snippet only", X),
 ("netting", "https://www.farmprogress.com/fruit/weighing-benefits-cost-of-fruit-netting", "~$9,000/acre installed orchard net; snippet only", X),
 ("nrel_algae_report", "https://www.nrel.gov/docs/fy16osti/64772.pdf", "pond design report", X)]:
    src.append([a[0], a[1], a[2], "2026-12-31", a[3]])
write("sources.csv", src)
