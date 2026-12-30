#!/usr/bin/env python3
"""Screen of unconventional and hybrid air-removal ideas against US$5 per net tonne.

Standard library only, no network. Writes concepts.csv, ledger.csv, lines.csv,
budgets.csv and prints every number quoted in README.md.
Tags: [S] source opened in this session (see sources.csv), [D] derived here,
[A] assumption, [U] recalled or seen only in a search snippet.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
R, G, YR = 8.314, 9.81, 3.156e7
CRF = 0.075                    # repository baseline, /y
TARGET = 5.0
KWH = 0.05                     # [A] $/kWh, industrial power
M_CO2 = 44.01


def out(name, rows, cols):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- physics
def air_g_m3(ppm=420.0, t=288.15, p=101325.0):
    return ppm * 1e-6 * p / (R * t) * M_CO2


def seawater_k(tc, s=35.0):
    """Lueker 2000 K1,K2; Weiss 1974 K0; Dickson 1990 KB; DOE KW (total scale)."""
    t, l = tc + 273.15, math.log(tc + 273.15)
    k1 = 10 ** -(3633.86 / t - 61.2172 + 9.6777 * l - 0.011555 * s + 0.0001152 * s * s)
    k2 = 10 ** -(471.78 / t + 25.929 - 3.16967 * l - 0.01781 * s + 0.0001122 * s * s)
    k0 = math.exp(-60.2409 + 9345.17 / t + 23.3585 * math.log(t / 100)
                  + s * (0.023517 - 0.00023656 * t + 0.0047036 * (t / 100) ** 2))
    kb = math.exp((-8966.90 - 2890.53 * s ** .5 - 77.942 * s + 1.728 * s ** 1.5
                   - 0.0996 * s * s) / t + 148.0248 + 137.1942 * s ** .5 + 1.62142 * s
                  - (24.4344 + 25.085 * s ** .5 + 0.2474 * s) * l + 0.053105 * s ** .5 * t)
    kw = math.exp(148.9652 - 13847.26 / t - 23.6521 * l
                  + (118.67 / t - 5.977 + 1.0495 * l) * s ** .5 - 0.01615 * s)
    return k0, k1, k2, kb, kw


def dic_at_equilibrium(alk, tc, pco2=420e-6):
    """Dissolved inorganic carbon (mol/kg) of seawater of given alkalinity at air pCO2."""
    k0, k1, k2, kb, kw = seawater_k(tc)
    bt, c = 4.16e-4, k0 * pco2
    lo, hi = 1e-11, 1e-5
    for _ in range(200):
        h = math.sqrt(lo * hi)
        a = c * k1 / h + 2 * c * k1 * k2 / h ** 2 + bt * kb / (kb + h) + kw / h - h
        lo, hi = (h, hi) if a > alk else (lo, h)
    return c + c * k1 / h + c * k1 * k2 / h ** 2


def dic_per_alk(tc):
    d = 1e-6
    return (dic_at_equilibrium(2.3e-3 + d, tc) - dic_at_equilibrium(2.3e-3, tc)) / d


AIR = air_g_m3()
ETA = dic_per_alk(18.0)
k = seawater_k(25.0)
print("== physics [D]")
print(f"air at 420 ppm, 15 C: {AIR:.3f} g CO2/m3")
print("seawater constants check, S=35 25C: lnK0 %.4f pK1 %.4f pK2 %.4f lnKB %.4f lnKW %.3f"
      % (math.log(k[0]), -math.log10(k[1]), -math.log10(k[2]), math.log(k[3]), math.log(k[4])))
print("DIC gained per unit alkalinity at 5/18/25 C: %.3f %.3f %.3f"
      % tuple(dic_per_alk(x) for x in (5, 18, 25)))


def carbonate_salt(alk, dic, mw):
    """t CO2 per t salt dissolved in surface seawater and fully re-equilibrated."""
    return (ETA * alk - dic) * M_CO2 / mw


T_SODA = carbonate_salt(2, 1, 105.99)
T_TRONA = carbonate_salt(3, 2, 226.03)
T_CALCITE = carbonate_salt(2, 1, 100.09)
e11 = dic_per_alk(11.0)
print(f"at 11 C: NaOH {e11:.3f}, Na2CO3 {2*e11-1:.3f}, NaHCO3 {e11-1:.3f}, trona {3*e11-2:.3f} mol CO2/mol")
print("Campbell et al. 2026 Table 1 [S]: 0.870, 0.740, -0.130, trona 0.770; but trona = Na2CO3 + NaHCO3 = "
      f"{0.740-0.130:.3f}, i.e. {(0.740-0.130)*M_CO2/226.03:.3f} t/t, not 0.156; 0.770 itself is {0.770*M_CO2/226.03:.3f} t/t")
print(f"t CO2 per t: Na2CO3 {T_SODA:.3f}, trona {T_TRONA:.3f}, CaCO3 {T_CALCITE:.3f}")
WMIN = -R * 288.15 * (math.log(420e-6)) / M_CO2 * 1e6 / 3.6e6  # to pure CO2 at 1 atm, dilute limit
print(f"minimum separation work to pure CO2 at 1 atm: {WMIN:.0f} kWh/t = ${WMIN*KWH:.2f}/t at $0.05/kWh")

# ---------------------------------------------------------------- the budgets
print("\n== what $5/t buys if every other line were zero [D]")
CAP = 0.5                      # [A] fraction captured from an air stream
VD = 0.005                     # [A] m/s, CO2 deposition velocity of a perfect sink at ground level
ground = VD * AIR * YR / 1e6   # t/m2/y
air_per_t = 1e6 / (AIR * CAP)
dp_max = TARGET / KWH * 3.6e6 * 0.65 / air_per_t
budgets = [
    ("air through a fan", "m3 air per t at 50% capture", f"{air_per_t:.3g}",
     f"{dp_max:.0f} Pa total pressure drop at 65% fan efficiency and $0.05/kWh"),
    ("ground area under a perfect passive sink", "t CO2/m2/y at 5 mm/s", f"{ground:.3f}",
     f"${ground*TARGET:.2f}/m2/y, i.e. ${ground*TARGET/CRF:.1f}/m2 capital"),
    ("air-saturated pure water", "g CO2/m3", "0.6", f"${TARGET*0.6e-6:.7f}/m3"),
    ("seawater DIC fully removed", "g CO2/m3", "100", f"${TARGET*100e-6:.5f}/m3"),
    ("hyperalkaline peridotite water (calculated 400; measured Ca gives 44-110)", "g CO2/m3", "400", f"${TARGET*400e-6:.4f}/m3"),
    ("daily-cycled sorbent, 0.5 mol/kg swing", "kg CO2/kg/y", f"{0.5*M_CO2/1000*350:.1f}",
     f"${TARGET*0.5*M_CO2/1e6*350:.4f}/kg/y for sorbent, structure and handling together"),
    ("rock fines at 20 kg CO2/t", "t rock/t CO2", "50", "$0.10 per t of rock"),
    ("site with $100,000/y fixed cost", "t CO2/y needed", f"{1e5/TARGET:.0f}", "for labor and monitoring alone"),
]
for b in budgets:
    print("  %-44s %-30s %-10s -> %s" % b)
out("budgets.csv", [dict(zip(("resource", "unit", "value", "what_5_usd_per_t_allows"), b)) for b in budgets],
    ("resource", "unit", "value", "what_5_usd_per_t_allows"))

# ---------------------------------------------------------------- triage numbers
print("\n== triage arithmetic")
tower_kg_s = 1.5e9 / 65e3                       # [U] 1500 MWth per 1000 MWe; [A] 65 kJ/kg enthalpy rise
tower_t = tower_kg_s / 1.2 * AIR * YR / 1e6
print(f"cooling tower 1000 MWe: air {tower_kg_s:.0f} kg/s, CO2 passing {tower_t/1e6:.2f} Mt/y")
fan_kwh = 1e6 / (AIR * CAP) * 100 / 0.65 / 3.6e6
print(f"fan work at 100 Pa, 50% capture: {fan_kwh:.0f} kWh/t = ${fan_kwh*KWH:.2f}/t (the most a free air mover saves)")
hvac = 4.7 * AIR * 1.6 * CAP * YR / 1e6 * 0.5
print(f"building exhaust 10,000 cfm: {hvac:.0f} t/y, so ${hvac*TARGET:.0f}/y budget per building")
mine = 500 * AIR * CAP * YR / 1e6
mine_kwh = 1e6 / (AIR * CAP) * 500 / 0.65 / 3.6e6
print(f"mine exhaust 500 m3/s: {mine:.0f} t/y; forcing it through tailings at 500 Pa: ${mine_kwh*KWH:.0f}/t")
rotor = math.pi * 63 ** 2 * 8 * AIR * YR / 1e6
print(f"5 MW rotor disc: {rotor/1e6:.1f} Mt CO2/y crosses it, but free wind crosses any structure")
chim = math.pi * 60 ** 2 * 15 * AIR * CAP * YR * 0.5 / 1e6
print(f"200 MW solar chimney ($1.67bn [S]): {chim/1e6:.2f} Mt/y at 50% capture and 50% time -> ${1.67e9*CRF/chim:.0f}/t for draft alone")
pfrost = 420e-6 * 650e2
tf = 1 / (1 / 194.7 - R / 25200 * math.log(pfrost / 101325))
cool = 1e9 * 1.0 * 60 / (420e-6 * M_CO2 / 28.97 * 0.5) / 1e9 / 1000   # GJ/t at 50% capture, 60 K
print(f"Antarctic plateau frost point {tf:.0f} K ({tf-273.15:.0f} C); sensible cooling by 60 K {cool:.0f} GJ/t; 5% recuperator loss {cool*0.05:.1f} GJ cold/t")
cold_kwh = cool * 0.05 * 1e6 / 3600 / (0.4 * tf / (213 - tf))
print(f"  work for that loss at 40% of Carnot from 213 K: {cold_kwh:.0f} kWh/t")
sep = math.exp((M_CO2 - 28.97) / 1000 * G * 1000 / (R * 288.15))
print(f"gravity enrichment over 1 km static column: factor {sep:.3f}; diffusion time {1e6/1.5e-5/YR:.0f} y")
kwh_c = 394e3 / M_CO2 * 1e6 / 3.6e6
photo = 0.01 * 200 * 8.766 / kwh_c
print(f"photoreduction to carbon: {kwh_c:.0f} kWh/t minimum; 1% solar efficiency gives {photo*1000:.1f} kg/m2/y -> ${photo*TARGET/CRF:.2f}/m2 capital")
print(f"crushed stone at $18.50/t [S]: limestone dissolved to sea ${18.5/T_CALCITE:.0f}/t CO2; olivine at 1.0 t/t ${18.5/1.0:.0f}/t")
naoh = 400 * 39.997 / (M_CO2 * ETA)
print(f"Mg from desalination brine needs 1 mol base per mol alkalinity: NaOH at $400/t [A] = ${naoh:.0f}/t CO2")
lime = 260 / (M_CO2 / 56.08)
print(f"lime plaster: $260/t lime (USGS 2025, via waters note) = ${lime:.0f}/t CO2 and kiln process CO2 equals later uptake, net 0")
print(f"water column at 10 bar: 6 g/m3, {1e6/6:.0f} m3/t")
rech = 0.10 / 100e-6
print(f"managed recharge at $0.10/m3 [A] and 100 g/m3: ${rech:.0f}/t")

# ---------------------------------------------------------------- ledgers
LINES = []


def ledger(name, case, lines, net):
    gross = sum(lines.values())
    for key, v in lines.items():
        LINES.append(dict(variant=name, case=case, line=key, usd_per_gross_t=f"{v:.2f}"))
    LINES.append(dict(variant=name, case=case, line="TOTAL per net t", usd_per_gross_t=f"{gross/net:.2f}"))
    print(f"  {name:36s} {case:13s} gross {gross:8.1f} net factor {net:.2f} -> ${gross/net:8.1f}/net t")
    return gross, gross / net


print("\n== survivor 1: natural soda brine returned to the sea")


def brine(salts_frac, sg, co3_frac):
    """USGS Bull. 580-L tables: all bicarbonate is expressed as carbonate."""
    alk = 2 * salts_frac * sg * 1000 * co3_frac / 60.01         # eq/L
    return alk


alk12 = brine(0.1095, 1.0977, 0.2218)
hco3 = 4790e-6 * 1.0977 * 1000 / 61.02
dic12 = hco3 + (alk12 - hco3) / 2
ratio = dic12 / alk12
alk05 = brine(0.2137, 1.195, 0.2455)
up12 = (ETA * alk12 - dic12) * M_CO2
up05 = (ETA - ratio) * alk05 * M_CO2
na2, nahc = 0.0304 * 1.28 * 1000 / 105.99, 0.0075 * 1.28 * 1000 / 84.01   # [S] % ; [A] sg about 1.28
alkS, dicS = 2 * na2 + nahc, na2 + nahc
upS = (ETA * alkS - dicS) * M_CO2
# As2O3 is 0.05 % of the salts; 0.757 is As in As2O3 (0.652 if the oxide were As2O5)
as05 = 0.0005 * 0.2137 * 1.195 * 1000 * 0.757 * 1000
print(f"Owens Lake Oct 1912: alkalinity {alk12:.2f} eq/L, DIC/alk {ratio:.3f}, uptake {up12:.1f} kg CO2/m3")
print(f"Owens Lake Aug 1905: alkalinity {alk05:.2f} eq/L, uptake {up05:.1f} kg CO2/m3 (same DIC/alk assumed)")
print(f"Searles brine (Ross): alkalinity {alkS:.2f} eq/L without borate, uptake {upS:.1f} kg CO2/m3")
print(f"arsenic in the 1905 Owens brine: {as05:.0f} mg/L = {as05/(up05*0.8):.1f} kg As per t CO2")
E_SEA = 0.8          # [A] share of the NET air-sea exchange (after the brine's own carbon) completed before water sinks;
#                      He & Tyka plateau 0.6-0.8 mol/eq over ETA gives 0.71-0.94. See ../waters/carbonate/README.md
ESC = 2.1            # [A] 1995 -> 2025 US$
PIPE = 0.055 * ESC   # $/m3 per 100 km, or per 100 m lift [S]
eff = up05 * E_SEA / 1000
print(f"transport ${PIPE:.3f}/m3 per 100 km -> ${PIPE/eff:.1f}/t per 100 km at the 1905 strength, ${PIPE/(up12*E_SEA/1000):.1f}/t at the 1912 strength")
print(f"all-in budget at $5/t: ${TARGET*eff*0.95:.3f} per m3 of the strong brine")


def soda(strength, km, lift, collect, water, treat, outfall, mrv, over, net):
    e = strength * E_SEA / 1000
    d = dict(collection=collect / e, lift=PIPE * lift / 100 / e, conveyance=PIPE * km / 100 / e,
             dissolution_water=water / e, arsenic_boron_treatment=treat / e, outfall=outfall / e, MRV=mrv)
    d["overhead_insurance_closure"] = over * sum(d.values())
    return d, net


UPSAT = 215 * T_SODA           # kg CO2/m3 for pure Na2CO3 at its 20 C solubility, 215 g/L [S]
print(f"saturated pure Na2CO3 brine: {UPSAT:.0f} kg CO2/m3")
s1 = {}
for case, a in dict(corner=(up05, 10, 0, .02, 0, 0, .01, 2, .10, .97),
                    best=(up05, 30, 10, .03, .02, 0, .02, 2, .10, .97),
                    best_As=(up05, 30, 10, .03, .02, .50, .02, 2, .10, .97),
                    remote_strong=(UPSAT, 420, 0, .10, .05, 0, .02, 2, .10, .95),
                    remote_lake=(up05, 420, 0, .05, .05, 0, .02, 2, .10, .95),
                    central=(up05, 200, 50, .10, .20, .50, .05, 6, .20, .93),
                    high=(up12, 400, 100, .20, .50, 1.0, .10, 10, .25, .85)).items():
    s1[case] = ledger("soda brine to sea", case, *soda(*a))


def brine_best(up, e_sea):
    scale = up05 * E_SEA / (up * e_sea)
    d, net = soda(up05, 30, 10, .03, .02, 0, .02, 2, .10, .97)
    vol = sum(v for key, v in d.items() if key not in ("MRV", "overhead_insurance_closure"))
    return (vol * scale + 2) * 1.10 / net


for r in (0.57, 0.72):
    up = (ETA - r) * alk05 * M_CO2
    print(f"sensitivity: brine DIC/alk {r} (air-equilibrated range in the waters note): {up:.1f} kg/m3 -> best ${brine_best(up, E_SEA):.0f}/t")
for e_sea in (0.5, 0.6 / ETA, 0.8 / ETA):
    print(f"sensitivity: air-sea share {e_sea:.2f}: best ${brine_best(up05, e_sea):.0f}/t")


def omega_arag(dta, tc=18.0, s=35.0):
    """Aragonite saturation right after adding dta mol/kg of alkalinity as Na2CO3, before gas exchange (Mucci 1983)."""
    k0, k1, k2, kb, kw = seawater_k(tc)
    ta, dic = 2.3e-3 + dta, dic_at_equilibrium(2.3e-3, tc) + dta / 2
    lo, hi = 1e-11, 1e-5
    for _ in range(100):
        h = math.sqrt(lo * hi)
        den = h * h + k1 * h + k1 * k2
        a = dic * (k1 * h + 2 * k1 * k2) / den + 4.16e-4 * kb / (kb + h) + kw / h - h
        lo, hi = (h, hi) if a > ta else (lo, h)
    t = tc + 273.15
    lk = (-171.945 - 0.077993 * t + 2903.293 / t + 71.595 * math.log10(t)
          + (-0.068393 + 0.0017276 * t + 88.135 / t) * s ** .5 - 0.10018 * s + 0.0059415 * s ** 1.5)
    return 0.01028 * dic * k1 * k2 / den / 10 ** lk


lo, hi = 0.0, 5e-3
for _ in range(50):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if omega_arag(mid) < 5 else (lo, mid)
dil = alk05 * 1000 / (lo * 1025)          # eq/m3 brine over eq/m3 allowed rise
pump = dil * 1025 * G * 2 / 0.7 / 3.6e6 * KWH / (up05 * E_SEA / 1000)
print(f"aragonite saturation 5 (limit in the waters note) is reached at +{lo*1e6:.0f} umol/kg: the 1905 brine needs {dil:.0f}-fold dilution")
print(f"if that dilution seawater were pumped 2 m: ${pump:.0f}/t CO2 (not in the ledger; currents must do it)")

mined = 11 / T_SODA / E_SEA
print("  'corner' = strong, low-arsenic brine 10 km from the sea, no lift, no water charge: no such site was identified")
print("  'remote' = a Lake Magadi-like lake, 420 km from the sea [A], gravity fed; strong = purified saturated soda brine")
print(f"solution-mined soda at the US price of salt in brine, $11/t [S]: ${mined:.0f}/t CO2 before transport or MRV (salt price, not a soda cost)")
print(f"solution-mined soda production at ~$50/t (Turkey, Campbell 2026 sect. 3.5) [S]: ${50/T_SODA/E_SEA:.0f}/t CO2; conventional ~$100/t: ${100/T_SODA/E_SEA:.0f}/t")
print(f"refined natural soda ash at $150/t [S]: ${150/T_SODA/E_SEA:.0f}/t CO2")
print(f"Owens+Searles 810 Mt soda ash [S]: at most {810*T_SODA*E_SEA/1000:.2f} Gt CO2 in total; US natural reserves 23 Gt: {23*T_SODA*E_SEA:.1f} Gt; Kenya 7 Mt: {7*T_SODA*E_SEA:.1f} Mt")
s1m = {}
for case, (p, km, mrv, over, net) in dict(best=(50, 100, 2, .1, .95), central=(100, 300, 6, .2, .9)).items():
    e = 0.17 * 1180 * T_SODA * E_SEA / 1000          # [A] 17 wt% Na2CO3 brine
    d = dict(solution_mining=p / T_SODA / E_SEA, conveyance=PIPE * km / 100 / e, MRV=mrv)
    d["overhead_insurance_closure"] = over * (d["conveyance"] + mrv)
    s1m[case] = ledger("solution-mined soda to sea", case, d, net)

print("\n== survivor 2: air-equilibrated water through ultramafic rock")


def thermosyphon(d=0.33, f=0.012, drho=0.010):
    """Loop length = 2 x depth, so depth cancels. Formation resistance ignored (favorable)."""
    v = math.sqrt(drho * G * d / f)
    q = v * math.pi * d * d / 4
    return v, q, q * 100e-6 * YR        # 100 ppm CO2-equivalent seawater [S], t/y


v, q, ts = thermosyphon()
dT = 3.5 ** 2 * 0.012 / (G * 0.33) / 3.0e-4
heat = 2 * 1025 * 3990 * 10 / 1e6
print(f"buoyant loop, 33 cm pipe, 1% density contrast: {v:.2f} m/s, {q:.2f} m3/s, {ts:.0f} t CO2/y")
print(f"Kelemen 2011's 3.5 m/s needs about {dT:.0f} K average contrast; its 2 m3/s maximum carries {heat:.0f} MW per 10 K of warming")
print(f"at $5/t the loop may cost ${ts*TARGET/CRF:,.0f} in total; 2 x 1 km at $850/m [S] is $1,700,000")
CA_LO, CA_HI = 1.0e-3 * M_CO2 * 1000, 2.5e-3 * M_CO2 * 1000   # g/m3, 1 CO2 per Ca; Paukert 2012 [S] Ca 1-2.5 mmol/l
print(f"measured Oman springs, calcite in ponds: {CA_LO:.0f}-{CA_HI:.0f} g CO2/m3 (Kelemen 2019 calculated ~400)")
print(f"pumped: 20 m lift = ${20*G/3600/0.7*KWH/(CA_HI*1e-6):.1f}/t for electricity alone at {CA_HI:.0f} g/m3")
print(f"a 10 L/s artesian hyperalkaline well removes {0.010*YR*CA_LO*1e-6:.0f}-{0.010*YR*CA_HI*1e-6:.0f} t/y")
s2 = {}
for case, (t, capex, om, mrv, net) in dict(best=(ts, 1.7e6, .02, 5, .97), central=(ts, 9.6e6, .03, 25, .93)).items():
    s2[case] = ledger("thermosyphon wells", case, dict(well_capital=capex * CRF / t, OandM=capex * om / t, MRV=mrv), net)
k11 = ((1.7e6 * (CRF + .02) / 1000 + 5) / .97)
print(f"if a loop reached Kelemen 2011's 1,000 t/y at no extra cost: ${k11:.0f}/t; at the 0.3 m/s he says EGS had attained: {1000*0.3/3.5:.0f} t/y")
s2p = {}
for case, (qq, g, cap, lab, mrv, net) in dict(best=(1.0, 100, 2e5, 1e4, 2e4, .97), central=(0.5, 60, 5e5, 5e4, 5e4, .9)).items():
    t = qq * YR * g / 1e6
    print(f"   piggyback {case}: {t:.0f} t/y")
    s2p[case] = ledger("piggyback on geothermal reinjection", case,
                       dict(aeration_capital=cap * CRF / t, aeration_power=1.0 * G / 3600 / .7 * KWH / (g * 1e-6),   # [A] 1 m head
                            labor_scale_control=lab / t, MRV=mrv / t), net)
t06 = 1.0 * YR * 0.6 / 1e6
print(f"   air-saturated ordinary water, 0.6 g/m3: {t06:.0f} t/y -> ${(2e5*CRF+3e4)/t06/.97:.0f}/t before aeration power")
s2a = {}
for case, (lift, g, well, mrv, net) in dict(best=(10, CA_HI, .01, 5, .95), central=(50, CA_LO, .05, 20, .85)).items():
    s2a[case] = ledger("pumped hyperalkaline groundwater", case,
                       dict(electricity=lift * G / 3600 / .7 * KWH / (g * 1e-6), wells_ponds_OandM=well / (g * 1e-6), MRV=mrv), net)

print("\n== survivor 3: demolition-concrete fines spread before reuse")
s3 = {}
for case, (upt, spread, land_m, mrv, add, net) in dict(best=(30, .10, 1.0, .05, .8, .97), central=(15, .60, 1.0, .20, .5, .9)).items():
    # upt kg/t extra uptake in one year; add = share not taken up later anyway
    e = upt * add / 1000
    s3[case] = ledger("concrete fines management", case,
                      dict(extra_handling=spread / e, land=0.05 / (1.6 * land_m) / e, runoff_control=.03 / e, MRV=mrv / e), net)

print("\n== survivor 4: day/night enrichment to about 5 % CO2, then shallow ultramafic storage")
s4 = {}
for case, (swing, cyc, price, life, struct, fan, store, mrv, om, net) in dict(
        best=(1.0, 350, 1.0, 5, .5, 1, 2, 2, .02, .95),
        central=(0.5, 300, 5.0, 3, 2.0, 3, 10, 10, .04, .85)).items():
    y = swing * M_CO2 / 1000 * cyc / 1000            # t/kg/y
    s4[case] = ledger("diurnal enrichment + ultramafic", case,
                      dict(sorbent=price * CRF / (1 - (1 + CRF) ** -life) / y, structure_capital=struct * CRF / y, OandM=struct * om / y,
                           fan_power=fan, shallow_injection=store, MRV=mrv), net)

print("\n== sensitivity to the capital recovery factor (5 %, 12.5 %)")
for c in (0.05, 0.125):
    print(f"  {c:.3f}: thermosyphon best ${(1.7e6*(c+.02)/1000+5)/.97:.0f}; "
          f"enrichment best ${((c/(1-(1+c)**-5)+.5*(c+.02))/(1*M_CO2/1e6*350)+5)/.95:.0f}; passive ground capital allowed ${ground*TARGET/c:.1f}/m2")

rng = lambda d: f"{d['best'][1]:.0f}-{d['high' if 'high' in d else 'central'][1]:.0f}"
grs = lambda d: f"{d['best'][0]:.0f}-{d['high' if 'high' in d else 'central'][0]:.0f}"
low = lambda d: f"{d['best'][1]:.0f}"
cols = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
        "binding_constraint,source_keys,tag").split(",")


def row(v, d, nf, dur, scale, inc, miss, bind, src):
    return dict(zip(cols, ("hybrids", v, "AI calculation", 2025, grs(d), nf, rng(d), low(d), dur, scale, inc, miss, bind, src, "D from S and A")))


led = [
    dict(row("natural soda-lake or playa brine conveyed to the sea", s1, "0.85-0.97", "A", "under 2",
        "collection; lift; conveyance; water; arsenic treatment (zero in best case); outfall; MRV; overhead",
        "ecological loss; permits; carbonate precipitation loss at outfall; best case needs a low-arsenic brine",
        "distance to sea, arsenic and boron, few sites", "usgs580l;usgs_soda;zhou_tol;campbell2026"),
        lowest_credible_usd_per_net_t=f"{s1['best_As'][1]:.0f}"),
    row("solution-mined buried soda conveyed to the sea", s1m, "0.90-0.95", "A", "",
        "solution-mined soda at about $50-100/t; conveyance; MRV; overhead", "outfall; subsidence",
        "mining cost per t of soda times 4 to 5 t soda per t CO2", "usgs_salt;usgs_soda;zhou_tol;campbell2026"),
    dict(row("piggyback aeration on existing geothermal reinjection (conditional: 100 g/m3 uptake not shown)", s2p, "0.90-0.97", "A", "under 0.05",
        "aeration capital and power; labor and scale control; MRV", "injectivity loss from carbonate scaling",
        "no source shows reinjected geothermal water taking up 100 g CO2 per m3", "kelemen2011;kelemen2019"),
        lowest_credible_usd_per_net_t=""),
    row("seawater thermosyphon wells in peridotite", s2, "0.93-0.97", "A", "",
        "wells; O&M; MRV", "fracturing; dry holes; heat depletion",
        "well capital against about 440 t/y per loop at most", "kelemen2008;kelemen2011;forge2026"),
    row("pumped hyperalkaline groundwater to surface ponds", s2a, "0.85-0.95", "A", "under 0.1",
        "pump power; wells, ponds, O&M; MRV", "water rights; recharge",
        "measured springs give only 44-110 g CO2 per t water", "kelemen2019;paukert2012;mervine2014"),
    dict(row("demolition-concrete fines spread for a year before reuse", s3, "0.90-0.97", "A", "5-15",
        "extra handling; land; runoff control; MRV", "dust; delay cost of stock",
        "additional share and ambient uptake are assumed; baseline already counts demolition waste", "aggregate2024;sibling_minerals"),
        lowest_credible_usd_per_net_t="115"),
    dict(row("day/night sorbent enrichment to 5 % then shallow ultramafic storage", s4, "0.85-0.95", "A", "",
        "sorbent; structure; O&M; fan; injection; MRV", "water loss; bed sealing; low-CO2 leakage",
        "one cycle per day spreads sorbent and structure over few tonnes; every cost input assumed", "kelemen2019"),
        lowest_credible_usd_per_net_t=""),
]
out("ledger.csv", led, cols)
out("lines.csv", LINES, ("variant", "case", "line", "usd_per_gross_t"))

# ---------------------------------------------------------------- concepts
C = []


def c(name, group, status, number, why, tag="D"):
    C.append(dict(id=len(C) + 1, concept=name, principle=group, status=status, decisive_number=number, reason=why, tag=tag))


c("Soda-lake or playa brine conveyed to the sea", "geologic alkalinity already dissolved", "survivor (closest)", f"${rng(s1)}/net t",
  f"An idealized corner with no known site reaches ${s1['corner'][1]:.1f}. Dissolved carbonate takes up {up05:.0f} kg CO2 per m3 at the 1905 Owens Lake strength; conveyance, arsenic and few suitable sites bind.")
c("Solution-mined trona or soda to the sea", "geologic alkalinity", "variant of 1", f"${50/T_SODA/E_SEA:.0f}/t before transport", f"Solution-mined soda costs about $50/t (Campbell 2026); even at the US salt-in-brine price the line is ${mined:.0f}/t.")
c("Air-equilibrated seawater thermosyphon through peridotite", "geothermal draft + in situ mineral storage", "survivor", f"${rng(s2)}/net t", f"A buoyant loop moves about {ts:.0f} t CO2/y; $5/t would allow only ${ts*TARGET/CRF:,.0f} per loop.")
c("Pumped or artesian hyperalkaline groundwater", "natural Ca(OH)2 water", "variant of 3", "44-110 g CO2 per t measured", "Measured spring Ca allows 44-110 g (400 is a calculation). Every cent per t of water costs $20-200/t even at 400 g (Kelemen 2019); springs that already flow are baseline.", "S")
c("Piggyback aeration on geothermal reinjection", "prepaid pumping", "variant of 3", f"${rng(s2p)}/net t if uptake exists", "Conditional on 100 g CO2 per m3, which no source shows for reinjected geothermal water; ordinary aerated water takes 0.6 g.")
c("Demolition-concrete fines spread before reuse", "prepaid crushing + passive air contact", "survivor", f"${rng(s3)}/net t", "$5/t allows about $0.10 per t of fines; one loader pass costs more. Additional share is unsupported; the minerals note puts field returned concrete at $115+.")
c("Day/night sorbent enrichment to 5 %, blown into shallow ultramafics", "diurnal heat engine, no compression", "survivor", f"${rng(s4)}/net t", "Energy is nearly free, but one cycle a day spreads sorbent and structure over 8-15 kg CO2 per kg per year.")
c("Power-plant or data-center cooling tower as contactor", "prepaid air mover", "killed", f"saves at most ${fan_kwh*KWH:.2f}/t", f"A 1000 MWe tower passes {tower_t/1e6:.1f} Mt CO2/y, but only the fan line is saved. Alkali or regeneration, drift, water treatment and storage stay unpaid. A free dissolved alkali would not need the tower (see the waters note).")
c("Building HVAC exhaust", "prepaid air mover", "killed", f"${hvac*TARGET:.0f}/y per building", f"A 10,000 cfm exhaust yields {hvac:.0f} t/y; no unit can be serviced for that budget.")
c("Mine ventilation air through ultramafic tailings", "prepaid air mover + rock on site", "killed", f"${mine_kwh*KWH:.0f}/t at 500 Pa", f"Extra pressure drop must stay under {dp_max:.0f} Pa for power alone to cost $5; packed tailings need far more.")
c("Contactors in wind-farm wakes", "ambient wind", "killed", "0 saving", "Wind is free everywhere; the turbine adds nothing and the contactor would cost output.")
c("Solar chimney as contactor", "solar draft", "killed", f"${1.67e9*CRF/chim:.0f}/t for draft", f"Draft from a $1.67bn chimney costs more than 100 Pa of fan power at ${fan_kwh*KWH:.2f}/t.")
c("Lime plasters and renders", "built environment", "killed", "net removal 0", f"Uptake only returns the kiln process CO2. With lime at $260/t the material costs ${lime:.0f}/t CO2 even if the kiln were clean.")
c("Exposed concrete surfaces and road base", "built environment", "killed", "baseline", "Structures carbonate anyway and carbonation corrodes steel; added removal is small and unmeasurable per site.")
c("Evaporating soda-lake water in ponds", "solar evaporation as regenerator", "killed", "sign reversed", "Evaporation creates no alkalinity. Precipitating CaCO3 or Na2CO3 from bicarbonate water releases CO2 to air.")
c("Flooding desert basins with seawater", "evaporite", "killed", "1 mol CO2 released per mol CaCO3", "Seawater alkalinity is only about 2.3 mmol/kg and evaporation precipitates it as CaCO3, a CO2 source.")
c("Magnesium from desalination brine", "evaporite", "killed", f"${naoh:.0f}/t for base", "Brine Mg is balanced by chloride, so it carries no alkalinity; the base must be bought or electrolyzed.")
c("CO2 snow in Antarctica", "polar cold", "killed", f"frost point {tf-273.15:.0f} C", f"Colder than any surface weather. A 95 % recuperator still leaves about {cold_kwh:.0f} kWh/t of refrigeration, plus permanent cold storage.")
c("Night-sky radiative cooling as heat engine", "radiative", "killed", f"saves at most about ${WMIN*KWH:.0f}/t reversible work", "Free energy is not the binding line; collector area, sorbent and storage remain. See the repository sky/ and ambient/ studies.")
c("Photocatalytic reduction to solid carbon", "photochemistry", "killed", f"${photo*TARGET/CRF:.2f}/m2 capital allowed", f"At least {kwh_c:.0f} kWh/t; 1 % solar efficiency yields {photo*1000:.1f} kg/m2/y.")
c("Atmospheric photolysis of CO2", "photochemistry", "killed", "below about 200 nm only", "Those photons do not reach the troposphere, and CO + O recombine to CO2.", "U")
c("Gravity or altitude separation", "pressure gradient", "killed", f"enrichment x{sep:.2f} per km", f"Needs a perfectly still column for about {1e6/1.5e-5/YR:.0f} years; partial pressure falls with altitude.")
c("Deep water shaft or trompe absorbing air at 10 bar", "hydrostatic pressure", "killed", f"{1e6/6:,.0f} m3 water per t", "Even at $0.002/m3 of water this costs hundreds of dollars per t.")
c("Irrigation water and pedogenic carbonate in drylands", "soil", "killed", "sign or baseline", "Forming CaCO3 from Ca-bicarbonate groundwater releases CO2. Only new silicate alkalinity counts, which is rock weathering.")
c("Flood recharge into ultramafic or basaltic aquifers", "gravity head", "killed", f"${rech:.0f}/t", "About 100 g CO2 per m3 against recharge cost near $0.10/m3.")
c("Airborne dispersal of alkaline dust", "aerosol", "killed", "$18.50/t rock at the quarry gate", "Same stoichiometry as spreading or ocean alkalinity, plus fine grinding and lofting. Finer grains dissolve faster but health harm and MRV get worse.")
c("Glacial rock flour shipped to warm soils", "free grinding", "killed", "over $5 for shipping alone", "Nature pays for grinding, but bulk sea freight per t of rock exceeds $5 and uptake is below 0.5 t/t.", "A")
c("Limestone dissolution in cooling-tower or hydropower water", "prepaid water mover", "killed", f"${18.5/T_CALCITE:.0f}/t for stone", "Calcite nets about 0.3 t CO2 per t. This kills bought stone only; the waters note gets $10-67/t for free fines beside a river, still above $5.")
c("Tidal pumping through crushed ultramafic bunds", "tidal energy", "killed", "$18.50/t rock at the quarry gate", "Tide replaces pumping, not quarrying, and coarse rubble reacts over centuries. The price argument covers quarried rock, not free tailings (see the minerals note). Fine rock is an ocean-alkalinity variant.")
c("Bio-mineral hybrid: roots or microbes raising CO2 in tailings", "biology + mineral", "not examined", "", "No note models roots or microbes raising pore-gas CO2 in tailings; no cost test. The catalytic screen treats a different step (enzyme or cyanobacteria speeding CO2 uptake) and records no field increment.", "")
c("Produced water from stimulated geologic hydrogen", "prepaid pumping", "watch", "44-110 g CO2 per m3 measured, ~400 calculated", "Same chemistry as concept 4 with pumping paid by hydrogen. No measured alkalinity flux found.", "A")
c("Alkali dosing in wastewater aeration basins", "prepaid air mover", "killed", f"${naoh:.0f}/t for NaOH", "Aeration and permits are paid for; the alkali is not.")
out("concepts.csv", C, ("id", "concept", "principle", "status", "decisive_number", "reason", "tag"))
print(f"\n{len(C)} concepts written")
