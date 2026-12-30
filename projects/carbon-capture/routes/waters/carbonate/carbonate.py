#!/usr/bin/env python3
"""CO2 uptake from air when alkalinity that already carries carbon is added to seawater.

Standard library only, no network, a few seconds. Writes uptake.csv and prints every number in README.md.
Main set: Mehrbach K1,K2 refitted by Dickson and Millero 1987 (seawater scale), boron from Lee 2010.
Check set: Lueker 2000 K1,K2 (total scale), boron from Uppstrom 1974 (as in waters.py and hybrids.py).
Both: Weiss 1974 K0, Dickson 1990 KB, DOE 1994 KW. S = 35, pCO2 = 420 uatm, TA = 2300 umol/kg.
The pH-scale mismatch between K1,K2 and KB,KW in the main set (about 0.01) is ignored.
"""
import csv
import math
import os

S, PCO2, TA0, M = 35.0, 420e-6, 2.3e-3, 44.01
HERE = os.path.dirname(os.path.abspath(__file__))


def constants(tc, form="DM87"):
    t, l, r = tc + 273.15, math.log(tc + 273.15), math.sqrt(S)
    if form == "DM87":
        k1 = 10 ** -(3670.7 / t - 62.008 + 9.7944 * l - 0.0118 * S + 0.000116 * S * S)
        k2 = 10 ** -(1394.7 / t + 4.777 - 0.0184 * S + 0.000118 * S * S)
        bt = 0.0004326 * S / 35
    else:
        k1 = 10 ** -(3633.86 / t - 61.2172 + 9.6777 * l - 0.011555 * S + 0.0001152 * S * S)
        k2 = 10 ** -(471.78 / t + 25.929 - 3.16967 * l - 0.01781 * S + 0.0001122 * S * S)
        bt = 0.000416 * S / 35
    k0 = math.exp(-60.2409 + 9345.17 / t + 23.3585 * math.log(t / 100)
                  + S * (0.023517 - 0.00023656 * t + 0.0047036 * (t / 100) ** 2))
    kb = math.exp((-8966.90 - 2890.53 * r - 77.942 * S + 1.728 * S * r - 0.0996 * S * S) / t
                  + 148.0248 + 137.1942 * r + 1.62142 * S
                  - (24.4344 + 25.085 * r + 0.2474 * S) * l + 0.053105 * r * t)
    kw = math.exp(148.9652 - 13847.26 / t - 23.6521 * l + (118.67 / t - 5.977 + 1.0495 * l) * r - 0.01615 * S)
    return k0, k1, k2, kb, kw, bt


def root(f):
    """Bisect log10 h for f decreasing in h."""
    lo, hi = -11.0, -5.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(10 ** mid) > 0 else (lo, mid)
    return 10 ** ((lo + hi) / 2)


def dic_eq(ta, k):
    """DIC (mol/kg) at alkalinity ta in equilibrium with PCO2."""
    k0, k1, k2, kb, kw, bt = k
    c = k0 * PCO2
    h = root(lambda h: c * k1 / h + 2 * c * k1 * k2 / h / h + bt * kb / (kb + h) + kw / h - h - ta)
    return c * (1 + k1 / h + k1 * k2 / h / h)


def pco2(ta, dic, k):
    k0, k1, k2, kb, kw, bt = k

    def f(h):
        d = h * h + k1 * h + k1 * k2
        return dic * (k1 * h + 2 * k1 * k2) / d + bt * kb / (kb + h) + kw / h - h - ta
    h = root(f)
    return dic * h * h / (h * h + k1 * h + k1 * k2) / k0


def eta(tc, form="DM87", d=1e-6):
    k = constants(tc, form)
    return (dic_eq(TA0 + d, k) - dic_eq(TA0 - d, k)) / (2 * d)


# name: (mol alkalinity, mol DIC carried in, g/mol)
MAT = {"NaOH": (1, 0, 40.00), "Ca(OH)2": (2, 0, 74.09), "Mg(OH)2": (2, 0, 58.32), "CaO": (2, 0, 56.08),
       "Na2CO3": (2, 1, 105.99), "NaHCO3": (1, 1, 84.01), "trona Na2CO3.NaHCO3.2H2O": (3, 2, 226.03),
       "CaCO3, dissolved": (2, 1, 100.09), "Ca(HCO3)2, limestone already dissolved with CO2": (2, 2, 162.11),
       "olivine Mg2SiO4": (4, 0, 140.69)}

print("== eta = dDIC/dTA at constant pCO2")
TS = (5, 11, 18, 25)
E = {(t, f): eta(t, f) for t in TS for f in ("DM87", "L00")}
for t in TS:
    print(f"  {t:2d} C: {E[t,'DM87']:.3f} (main set), {E[t,'L00']:.3f} (check set)")
E18 = E[18, "L00"]
k18 = constants(18)
for d in (100e-6, 425e-6):
    print(f"  finite addition of +{d*1e6:.0f} umol/kg at 18 C: {(dic_eq(TA0+d,k18)-dic_eq(TA0,k18))/d:.3f}")

print("\n== equilibrium net uptake, mol CO2 per mol: n_TA*eta - n_DIC")
rows = []
for n, (a, c, mw) in MAT.items():
    v = {t: a * E[t, "DM87"] - c for t in TS}
    chk = a * E18 - c
    rows.append([n, a, c] + [f"{v[t]:.3f}" for t in TS] + [f"{chk:.3f}", f"{chk*M/mw:.3f}"])
    print(f"  {n:48s} " + "  ".join(f"{t}C {v[t]:+.3f}" for t in TS) + f" | check 18C {chk:+.3f} = {chk*M/mw:+.3f} t/t")
with open(os.path.join(HERE, "uptake.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["material", "mol_TA", "mol_DIC"] + [f"mol_CO2_per_mol_{t}C_DM87" for t in TS]
               + ["mol_CO2_per_mol_18C_Lueker", "t_CO2_per_t_18C_Lueker"])
    w.writerows(rows)

print("\n== Campbell et al. 2026 Table 1 (11 C) against this script")
for n, s in (("NaOH", .870), ("Na2CO3", .740), ("NaHCO3", -.130), ("trona Na2CO3.NaHCO3.2H2O", .770)):
    a, c, mw = MAT[n]
    print(f"  {n:26s} theirs {s:+.3f}  ours {a*E[11,'DM87']-c:+.3f}")
print(f"  trona: 0.740 - 0.130 = 0.610 mol = {0.610*M/226.03:.3f} t/t; 0.770 mol = {0.770*M/226.03:.3f} t/t; printed 0.156")

print("\n== mixed-layer model: does the realized share depend on the carbon carried in? (18 C, 50 m, 3.61 m/d)")
K_D = 3.61 / 50           # 1/d, piston velocity over depth, as in waters.py
D0 = dic_eq(TA0, k18)


def realized(a, c, sub, dose=20e-6, days=7300):
    """Excess air-sea uptake per mol added. Excess TA and DIC leave the surface at rate sub (1/d) for good."""
    xa, xc, up = a * dose, c * dose, 0.0
    for _ in range(days):
        flux = K_D * k18[0] * (PCO2 - pco2(TA0 + xa, D0 + xc, k18))   # reference run is at equilibrium
        up += flux
        xa -= sub * xa
        xc += flux - sub * xc
        if xa < 1e-9:
            break
    return up / dose


def tune(target):
    lo, hi = 0.0, 0.05
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if realized(1, 0, mid) > target else (lo, mid)
    return (lo + hi) / 2


for target in (0.65, 0.42):
    s = tune(target)
    print(f"  removal rate {s*1e3:.2f} per 1000 d, chosen so that pure alkalinity realizes {target}")
    for n in ("NaOH", "Na2CO3", "NaHCO3", "trona Na2CO3.NaHCO3.2H2O"):
        a, c, _ = MAT[n]
        eq, u = a * E[18, "DM87"] - c, realized(a, c, s)
        print(f"    {n:26s} equilibrium {eq:+.3f}, realized {u:+.3f}, share {u/eq:.3f};"
              f" 'efficiency on alkalinity only' would say {a*target-c:+.3f}")

print("\n== equilibrated share f = realized efficiency / eta at 18 C (0.847)")
for x in (0.8, 0.65, 0.6, 0.42):
    print(f"  {x}: f = {x/E18:.2f} (with 0.80 as the maximum: {x/0.8:.2f})")

print("\n== effect on the soda-brine best case (hybrids.py cost lines)")
R, ALK = 0.548, 2.09        # DIC/TA and eq/L of the 1905 Owens brine, from hybrids.py
VOL = 0.055 * 2.1 * (0.10 + 0.30) + 0.03 + 0.02 + 0.02     # $/m3: lift, 30 km, collection, water, outfall


def brine(kg, vol=VOL):
    return (vol / (kg / 1000) + 2) * 1.10 / 0.97


full = (E18 - R) * ALK * M
for lab, kg in (("hybrids treatment, f = 0.80", 0.8 * full), ("f = 0.94 (plateau 0.8)", 0.8 / E18 * full),
                ("f = 0.77 (plateau 0.65)", 0.65 / E18 * full), ("f = 0.71 (plateau 0.6)", 0.6 / E18 * full),
                ("f = 0.80, eta at 25 C", 0.8 * (E[25, 'L00'] - R) * ALK * M),
                ("wrong rule: 0.65 x alkalinity - carbon", (0.65 - R) * ALK * M)):
    print(f"  {lab:40s} {kg:5.1f} kg CO2/m3 -> ${brine(kg):.1f}/t best, ${brine(kg, VOL + 0.5):.0f}/t with arsenic treatment")

print("\n== Na2CO3, cost multiplier relative to full equilibration at a plateau of 0.65")
print(f"  right: x{E18/0.65:.2f} (same for every material); wrong rule: x{(2*E18-1)/(2*0.65-1):.2f}")

print("\n== limestone dissolved in a river, CO2 taken there, bicarbonate then reaches the sea")
for f in (0, 0.8, 1):
    print(f"  ocean share f = {f}: net {1 + f*(2*E18-2):.3f} mol CO2 per mol CaCO3")
