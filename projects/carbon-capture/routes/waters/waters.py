#!/usr/bin/env python3
"""Water routes for air CO2 removal: chemistry, floors and cost law.

Standard library only, deterministic, no network. Prints every derived number
used in README.md and writes ledger.csv and sources.csv beside this file.
Tags: [S] read in source, [D] derived here, [A] assumed.
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
M = 44.01            # g CO2/mol
KMOL = 1e6 / M / 1e3  # kmol CO2 per tonne = 22.72
PCO2 = 420e-6        # atm
CRF = 0.075          # repository baseline capital recovery factor


def head(t):
    print("\n== " + t)


# ---------------------------------------------------------------- chemistry
def constants(T_c=18.0, S=35.0):
    """Lueker 2000 K1,K2 (total scale); Weiss 1974 K0; Dickson 1990 KB;
    Millero 1995 KW; Uppstrom boron. Mol/kg."""
    T = T_c + 273.15
    k1 = 10 ** -(3633.86 / T - 61.2172 + 9.67770 * math.log(T) - 0.011555 * S + 0.0001152 * S * S)
    k2 = 10 ** -(471.78 / T + 25.9290 - 3.16967 * math.log(T) - 0.01781 * S + 0.0001122 * S * S)
    k0 = math.exp(93.4517 * 100 / T - 60.2409 + 23.3585 * math.log(T / 100)
                  + S * (0.023517 - 0.023656 * T / 100 + 0.0047036 * (T / 100) ** 2))
    kb = math.exp((-8966.90 - 2890.53 * S ** .5 - 77.942 * S + 1.728 * S ** 1.5 - 0.0996 * S * S) / T
                  + 148.0248 + 137.1942 * S ** .5 + 1.62142 * S
                  - (24.4344 + 25.085 * S ** .5 + 0.2474 * S) * math.log(T) + 0.053105 * S ** .5 * T)
    kw = math.exp(148.9652 - 13847.26 / T - 23.6521 * math.log(T)
                  + (118.67 / T - 5.977 + 1.0495 * math.log(T)) * S ** .5 - 0.01615 * S)
    return k0, k1, k2, kb, kw, 0.000416 * S / 35


def dic_at(ta, pco2=PCO2, boron=True, T_c=18.0):
    """DIC in equilibrium with the air at a given total alkalinity (mol/kg)."""
    k0, k1, k2, kb, kw, bt = constants(T_c)
    if not boron:
        bt = 0.0
    c = k0 * pco2
    lo, hi = 1e-13, 1e-4
    for _ in range(200):
        h = math.sqrt(lo * hi)
        f = c * k1 / h + 2 * c * k1 * k2 / h / h + bt * kb / (kb + h) + kw / h - h - ta
        if f > 0:
            lo = h
        else:
            hi = h
    return c * (1 + k1 / h + k1 * k2 / h / h), -math.log10(h)


def eta(ta=2.3e-3, T_c=18.0):
    d = 1e-6
    return (dic_at(ta + d, T_c=T_c)[0] - dic_at(ta - d, T_c=T_c)[0]) / (2 * d)


head("1. Uptake per mole of alkalinity, air-equilibrated seawater [D]")
for t in (5, 18, 28):
    print(f"  T={t:2d} C  dDIC/dTA = {eta(T_c=t):.3f}")
ETA = eta()
print(f"  used: {ETA:.3f}. Read in sources: ~0.8 maximum; plateau 0.6-0.8 after 3-4 y (He & Tyka)")

head("2. Tonnes CO2 per tonne of material: maximum, all dissolved, equilibrated [D]")
mats = {  # name: (g/mol formula, equivalents, carbon already inside)
    "CaO quicklime": (56.08, 2, 0), "Ca(OH)2": (74.09, 2, 0), "Mg(OH)2": (58.32, 2, 0),
    "NaOH": (40.00, 1, 0), "Mg2SiO4 forsterite": (140.69, 4, 0),
    "CaCO3 limestone": (100.09, 2, 1), "Na2CO3 soda ash": (105.99, 2, 1),
    "trona": (226.03, 3, 2)}
Y = {}
for n, (mw, eq, c) in mats.items():
    Y[n] = (eq * ETA - c) * M / mw
    print(f"  {n:20s} {Y[n]:.3f} t/t  -> $5/t CO2 allows ${5*Y[n]:.2f} per t material, everything included")

head("3. Soda lakes: natural brine already holds most of its CO2 [D, seawater constants, no boron]")
for ta in (0.03, 0.155, 0.5):
    d, ph = dic_at(ta, boron=False)
    r = d / ta
    print(f"  TA={ta*1e3:5.0f} meq/kg pH {ph:.2f} DIC/TA={r:.3f}; extra uptake if drained to sea "
          f"{ETA-r:+.3f} mol/eq = {(ETA-r)*ta*M:.2f} kg CO2 per t brine")

head("4. Gas exchange: ocean as contactor [D]")
u2 = 60.0        # m2/s2, mean square wind  [A] (U about 7.3 m/s incl. variance)
k_cmh = 0.251 * u2   # Wanninkhof 2014 form, Sc=660 (coefficient from search snippet [U])
k_md = k_cmh * 24 / 100
k0 = constants()[0]
d, _ = dic_at(2.3e-3)
dp = 1e-6
ddic = (dic_at(2.3e-3, PCO2 + dp)[0] - dic_at(2.3e-3, PCO2 - dp)[0]) / (2 * dp * k0)
for h in (25, 50, 100):
    print(f"  mixed layer {h:3d} m: e-folding time = {h/k_md*ddic:.0f} days")
flux = k_md * k0 * 1025 * 1e-6 * 365 * M  # g/m2/y per uatm
print(f"  k={k_cmh:.1f} cm/h = {k_md:.2f} m/d; dDIC/dCO2aq={ddic:.1f}; flux={flux:.2f} g CO2/m2/y per uatm")
print(f"  1 Mt CO2/y at a mean 1 uatm deficit is spread over {1e12/flux/1e6:,.0f} km2")

head("5. Energy floors for manufactured alkalinity [D]")
eq_per_t = KMOL / ETA  # keq per t CO2
print(f"  alkalinity needed: {eq_per_t:.1f} keq per gross t CO2 at eta={ETA:.2f}")
for name, dph in (("1 M acid + 1 M base", 14.0), ("pH 10 base + pH 4 acid", 6.0)):
    kwh = eq_per_t * 1e3 * 96485 * 0.05777 * dph / 3.6e6
    print(f"  reversible water splitting, {name}: {kwh:.0f} kWh/t; at $30/MWh ${kwh*.03:.1f}/t")
for kwh, tag in ((536, "U"), (660, "S"), (2000, "U")):
    print(f"  reported {kwh} kWh/t [{tag}]: $5/t needs power below ${5/kwh*1e3:.1f}/MWh with free plant")
q = eq_per_t / 2 * 178.3 / 1e3  # GJ/t, CaCO3 -> CaO heat 178.3 kJ/mol
print(f"  ideal calcination heat {q:.2f} GJ per gross t CO2; at $4/GJ ${q*4:.1f}/t")

head("6. Bought alkalinity at market prices, no distribution or MRV [D from S prices]")


def bought(name, price, yld, emis):
    net = yld - emis
    g = price / yld
    s = f"${price/net:,.0f} per net t" if net > 0 else "NET EMITTER, no finite cost"
    print(f"  {name:38s} ${price}/t, uptake {yld:.2f}, emits {emis:.2f} t/t: ${g:,.0f} per gross t; {s}"
          f" (net factor {net/yld:.2f})")
    return g


bought("quicklime, fuel CO2 0.22 (gas, ideal)", 260, Y["CaO quicklime"], 0.785 + 0.22)
bought("quicklime, fuel CO2 0.44 (ICSOBA)", 260, Y["CaO quicklime"], 0.785 + 0.44)
bought("quicklime, all kiln CO2 captured free", 260, Y["CaO quicklime"], 0.0)
bought("NaOH, delivered, 1.25 t CO2/t", 275, Y["NaOH"], 1.25)
bought("NaOH, zero-carbon power", 275, Y["NaOH"], 0.0)
for e_soda in (0.08, 0.12):  # t CO2/t soda ash made  [A], no source
    bought(f"natural soda ash, {e_soda} t CO2/t [A]", 150, Y["Na2CO3 soda ash"], e_soda)
bought("crushed stone (limestone) at quarry", 18.5, Y["CaCO3 limestone"], 0.01)
bought("dunite at crushed-stone price, 90 % Fo", 18.5, 0.9 * Y["Mg2SiO4 forsterite"], 0.05)

head("7. Zero-price solids: what $5/t allows [D]")
YS = {"steel slag BOFS/EAFS (Moras 2024)": 0.40, "lime kiln dust (Flipkens 2026)": 0.297,
      "cement kiln dust (Flipkens 2026)": 0.088, "limestone fines": Y["CaCO3 limestone"]}
TRUCK = 0.336  # $/t-km, Vienne preprint [S]
for n, y in YS.items():
    print(f"  {n:36s} {1/y:5.1f} t/t CO2; budget ${5*y:.2f}/t; truck range if all else free {5*y/TRUCK:.1f} km")

head("8. Coastal steel slag, free, no transport [D from A]")
for lab, grind, hand, y, fixed in (("low", 15, 1.0, 0.40, 1.5), ("high", 40, 4.0, 0.30, 5.0)):
    e = grind * 0.08
    net = 1 - grind / 1e3 * 0.4 / y - 0.02
    print(f"  {lab}: grind {grind} kWh/t (${e:.2f}) + handling ${hand}/t at {y} t/t + fixed ${fixed}"
          f" -> ${((e+hand)/y+fixed)/net:.1f} per net t (net factor {net:.2f})")

head("9. Fixed-cost law for free dissolved alkalinity (no solids, no haul) [D from A]")


def fixed_cost(capex, om, labor, mrv, oh=0.10, crf=CRF):
    return (capex * (crf + om) + labor + mrv) * (1 + oh)


CASES = {"low": (1.0e6, 0.04, 50e3, 100e3), "high": (5.0e6, 0.04, 150e3, 300e3)}
NF = 0.95
for lab, a in CASES.items():
    for crf in (0.05, CRF, 0.125):
        F = fixed_cost(*a, crf=crf)
        print(f"  {lab:4s} CRF {crf:.3f}: fixed ${F/1e3:,.0f}k/y; <=$5 needs {F/5/1e3:,.0f} kt net/y"
              f" ({F/5/NF/1e3:,.0f} kt gross)")
for kt in (1, 5, 20, 48, 100):
    lo, hi = (fixed_cost(*CASES[c]) / (kt * 1e3 * NF) for c in ("low", "high"))
    print(f"  site {kt:3d} kt gross/y: ${lo:,.1f}-{hi:,.0f} per net t")

head("10. Alkaline effluent now neutralized with mineral acid")
for c in (0.01, 0.1):
    print(f"  {c} eq/L: {eq_per_t/c:,.0f} m3 effluent per gross t CO2")
print(f"  acid no longer used: {eq_per_t*98.08/2/1e3:.2f} t H2SO4 per t; at $100/t [A] saves "
      f"${eq_per_t*98.08/2/1e3*100:.0f}/t (separate column, not in headline)")
print(f"  if that acid is a by-product and is then neutralized with limestone it releases 0.5 mol CO2/eq:"
      f" net factor falls to {(ETA-0.5)/ETA:.2f}")
print(f"  caustic value lost if the stream could be reused: ${eq_per_t*40/1e3*275:.0f}/t CO2")
dT = 300e-6  # eq/kg allowed alkalinity rise [A]
for kt in (50,):
    q_sw = kt * 1e3 * eq_per_t * 1e3 / (dT * 1025) / 3.156e7
    print(f"  seawater to dilute {kt} kt/y to +300 umol/kg: {q_sw:.0f} m3/s")
# passive air pond alternative
D_CO2, k2_oh, kg = 1.9e-9, 8.5, 3e-3   # m2/s; m3/mol/s; gas-side m/s [A]
for oh in (100.0, 10.0, 1.0):
    kl = math.sqrt(D_CO2 * k2_oh * oh)
    hcc = 34.0 * 0.08206e-3 * 298  # mol/m3/atm * RT(m3 atm/mol) -> dimensionless c_l/c_g
    cg = PCO2 / (0.08206e-3 * 298)
    fl = cg / (1 / kg + 1 / (kl * hcc))
    a = fl * M / 1e3 * 3.156e7
    print(f"  air pond at [OH]={oh/1e3:.3f} M: {a:.1f} kg CO2/m2/y; $10/m2 liner+earthworks [A] -> "
          f"${10*(CRF+0.02)/a*1e3:,.0f}/t")

head("11. Alumina refinery liquor: dissolved part of flue-gas carbonation; NOT a qualifying effluent")
br = 142e6 * 1.23
print(f"  world residue {br/1e6:.0f} Mt/y (142 Mt alumina x 1.23 t/t)")
liq = 12.2
print(f"  liquor binds {liq} kg CO2/t residue as bicarbonate [S]: world {br*liq/1e9:.1f} Mt/y gross;"
      f" with eta {ETA:.2f}: {br*liq*ETA/1e9:.1f} Mt/y")
g = 4e6 * 1.23 * liq * ETA / 1e6
lo, hi = (fixed_cost(*CASES[c]) / (g * 1e3 * NF) for c in ("low", "high"))
print(f"  one 4 Mt/y refinery: {g:.0f} kt/y -> ${lo:.1f}-{hi:.0f} per net t, excluding metals treatment")

head("12. Limestone fines in a river")
t_rock = 1 / Y["CaCO3 limestone"]
for lab, hand, haul_km, diss, a in (("co-located low", 1.0, 0, 0.9, CASES["low"]),
                                   ("20 km truck, high", 2.0, 20, 0.7, CASES["high"])):
    kt = 50
    var = (hand + haul_km * TRUCK) * t_rock / diss
    fx = fixed_cost(*a) / (kt * 1e3)
    print(f"  {lab}: {t_rock/diss:.1f} t rock/t; handling+haul ${var:.1f} + fixed ${fx:.1f} at {kt} kt/y"
          f" = ${(var+fx)/0.95:.0f} per net t; river flow needed {kt*1e3*44000/3.156e7:.0f} m3/s")

head("12b. Added by independent check: contact water, pumping, realized uptake [D on A]")
wh_m3_m = 1025 * 9.81 / 0.8 / 3600  # Wh per m3 per m head, pump efficiency 0.8 [A]
for dta in (300e-6, 500e-6):
    vol = eq_per_t * 1e3 / dta / 1025  # m3 per gross t CO2
    for head_m in (2, 5):  # [A]
        kwh = vol * head_m * wh_m3_m / 1e3
        print(f"  +{dta*1e6:.0f} umol/kg: {vol:,.0f} m3/t CO2; pump {head_m} m = {kwh:,.0f} kWh/t = ${kwh*.065:.0f}/t at $65/MWh")
print(f"  slag at the largest BOFS dose tested by Moras (38.44 mg/kg): {2.5/38.44e-6/1.025:,.0f} m3/t CO2; pumping it 2 m ${2.5/38.44e-6/1.025*2*wh_m3_m/1e3*.065:.0f}/t")
F_low = fixed_cost(*CASES["low"])
for e in (0.85, 0.65):
    print(f"  realized eta {e}: low-case <=$5 needs {F_low/5/NF/1e3*ETA/e:.0f} kt/y of alkalinity (counted at eta 0.85)")
print(f"  acid displaced at that size: {F_low/5/NF*eq_per_t*98.08/2/1e6:.0f} kt H2SO4/y")
print(f"  MRV $800/y (Vienne: sensor hardware only) instead of $100k: needs {(1e6*(CRF+0.04)+50e3+800)*1.1/5/NF/1e3:.0f} kt/y")
print(f"  limestone fines at $18.5/t instead of free adds ${18.5/Y['CaCO3 limestone']/0.9/0.95:.0f} per net t (low case)")

head("12c. Realized uptake: 80 % of the NET air-sea exchange, as in ../hybrids (see carbonate/README.md) [D on A]")
F_EQ = 0.8  # [A] share of the CO2 deficit that re-equilibrates before the water sinks
print(f"  He & Tyka plateau 0.6-0.8 mol/eq is {0.6/ETA:.2f}-{0.8/ETA:.2f} of equilibrium; 0.65 is {0.65/ETA:.2f}, so gross cost x{ETA/0.65:.2f} for every material")
for lab, grind, hand, y, fixed in (("low", 15, 1.0, 0.40, 1.5), ("high", 40, 4.0, 0.30, 5.0)):
    print(f"  slag {lab}: ${((grind*0.08+hand)/y+fixed)/F_EQ/(1-grind/1e3*0.4/(y*F_EQ)-0.02):.1f} per net t")
for lab, a in CASES.items():
    print(f"  effluent, 48 kt/y at full equilibrium, {lab}: ${fixed_cost(*a)/(48e3*F_EQ*NF):.1f} per net t; <=$5 needs {fixed_cost(*a)/5/NF/F_EQ/1e3:.0f} kt/y counted at full equilibrium")
for e_soda in (0.08, 0.12):
    y = Y["Na2CO3 soda ash"] * F_EQ
    print(f"  soda ash $150/t: ${150/y:.0f} per gross t; emissions {e_soda} t/t: ${150/(y-e_soda):,.0f} per net t")

head("13. Developer prices (contract value / tonnes) [S -> D]")
print(f"  CarbonRun ${25.4e6/55442:.0f}/t; Planetary ${31.3e6/115211:.0f}/t; CREW ${32.2e6/71877:.0f}/t")

# ---------------------------------------------------------------- CSV output
COL = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
       "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
       "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
       "source_keys", "tag"]
R = [
 ["waters", "Ocean liming, new kilns with CO2 capture (Renforth 2013)", "model", "2025 (2013 x 1.38 CPI, A)", "", "", "99-219", "99", "A", "",
  "extraction, calcination, CO2 storage, ship, 4 % discount", "MRV", "calcination energy and fixed cost", "renforth13", "S for $72-159 in 2013 USD; A for escalation"],
 ["waters", "Bought quicklime, kiln CO2 vented", "AI calculation", "2025", "196", "0.08-0.24", "800-2477", "800", "A", "",
  "lime price only", "distribution, MRV, overhead", "kiln CO2 cancels most uptake", "usgs_lime26;icsoba25", "D"],
 ["waters", "Bought NaOH, average grid power", "AI calculation", "2024-2025", "295", "<0", "", "", "A", "",
  "NaOH price delivered", "all else", "net emitter at 1.25 t CO2/t NaOH", "icsoba25", "D"],
 ["waters", "Planetary, lime/Mg alkalinity at cooling-water outfall", "contract price", "2025", "", "", "272", "<100", "A", "0.023",
  "price paid for delivered net tonnes", "true cost not disclosed", "feedstock price and transport", "frontier_planetary", "S (price); low = buyer statement on the whole OAE field"],
 ["waters", "CarbonRun, limestone to rivers", "contract price", "2024", "", "", "458", "69", "A", "0.011",
  "price paid", "true cost not disclosed", "small sites, haulage", "frontier_carbonrun;scotiabank", "S (price); developer claim (low)"],
 ["waters", "River alkalinity, direct dosing, 149 rivers (Vienne preprint)", "model", "2025", "", "", "123-208", "72", "A", "",
  "rock, haul, energy, silo, sensors", "labor, full MRV", "truck haul", "vienne26", "S"],
 ["waters", "Limestone fines, free, dosed beside a river", "AI calculation", "2025", "", "0.95", "10-67", "10", "A", "",
  "handling, dosing, labor, MRV, overhead", "turbidity control, permits", "3.4 t solids per t CO2; particle dissolution; discharge limits", "vienne26;usgs_stone;cfr436", "D on A"],
 ["waters", "Steel slag at a coastal mill, free, no haul", "AI calculation", "2025", "", "0.93-0.97", "7-31", "7", "A", "",
  "grinding, handling, fixed cost", "slag purchase, mill capital, contact-water pumping, metals control, baseline carbonation, permit; realized-uptake loss (row assumes full equilibration; at 80 % $9-40)", "about $1-2/t slag budget", "moras24;usgs_slag", "D on A"],
 ["waters", "Lime kiln dust, free, 20 km truck", "AI calculation", "2025", "23", "0.95", "24", "24", "A", "8.7 (all LKD, chemical maximum)",
  "haul only", "handling, MRV, turbidity", "$1.5/t budget cannot pay one short truck trip", "flipkens26;vienne26", "D"],
 ["waters", "Coastal olivine, crushed-stone price, no extra grinding", "AI calculation", "2025", "19", "0.95", "20", "20", "A", "",
  "quarry-gate stone only", "grinding to 10 um, shipping, MRV", "coarse grains take years to decades", "usgs_stone26;foteinis23", "D"],
 ["waters", "Electrochemical base or acid (direct ocean capture, OAE)", "lab/developer", "2024-2025", "", "", "", "100", "A", "",
  "developer target only", "disclosed plant cost", "about 0.5-2 MWh/t; acid disposal", "chemworld;pnnl_h2loop", "developer claim"],
 ["waters", "Natural trona or soda ash to the ocean", "AI calculation", "2025", "520", "0.58-0.72", "720-890", "720", "A", "",
  "soda ash price", "distribution, MRV; realized-uptake loss (row assumes full equilibration; at 80 % $995-1354)", "mineral already carries carbon", "campbell26;usgs_soda26", "D on A (emissions)"],
 ["waters", "Alkaline effluent, stop acid neutralization, 48 kt/y hypothetical site", "AI calculation", "2025", "", "0.95", "6-25", "6", "A", "",
  "tie-in, diffuser, O&M, labor, MRV, overhead", "metals treatment, permit, dilution-water pumping; realized-uptake loss (row assumes full equilibration; at 80 % $8-31)", "no real site found; pH 6-9 at the outfall", "wap26;icsoba25;cfr133", "D on A"],
 ["waters", "Alkaline effluent, >=61 kt/y at one site, low fixed cost", "AI calculation", "2025", "", "0.95", "<=5", "<=5", "A", "",
  "as above", "as above; at 80 % realized uptake the threshold is 77 kt/y", "no such site identified", "wap26;icsoba25", "D on A, conditional"],
 ["waters", "CREW, limestone into wastewater treatment tanks (biogenic CO2)", "contract price", "2024", "", "", "448", "<100", "A", "0.012",
  "price paid", "true cost not disclosed; CO2 is from treatment microbes, not ambient air", "dosing sites", "frontier_crew", "S (price); buyer statement (low)"],
 ["waters", "Accelerated weathering of limestone on flue gas", "model", "2006", "", "", "", "3-4 (point source)", "A", "",
  "retrofit at ideal coastal power plant", "", "NOT air removal: needs concentrated CO2", "rau06", "S"],
]
SRC = [
 ["hetyka23", "https://bg.copernicus.org/articles/20/27/2023/bg-20-27-2023.pdf", "abstract; section 1 Eq. 1 (definition of efficiency); section 3.2; Fig 5", "opened"],
 ["tyka26", "https://bg.copernicus.org/articles/23/4943/2026/bg-23-4943-2026.pdf", "abstract; Eqs. 7-11: alkalinity additions behave as DIC removals; deficit decays first-order", "opened"],
 ["moras22", "https://bg.copernicus.org/articles/19/3537/2022/bg-19-3537-2022.pdf", "abstract", "opened"],
 ["renforth13", "https://ora.ox.ac.uk/objects/uuid:ffe2032e-0339-473c-9949-1254a31f005a/files/m447d4a9a18ac8a293168ccd65043dd70", "accepted manuscript; Tables 2 and 4, section 6.2", "opened"],
 ["renforth19", "https://www.nature.com/articles/s41467-019-09475-5.pdf", "Table 1; discussion", "opened"],
 ["moras24", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1396487/pdf", "methods; discussion; conclusion", "opened"],
 ["flipkens26", "https://bg.copernicus.org/articles/23/399/2026/bg-23-399-2026.pdf", "abstract; discussion; conclusion", "opened"],
 ["bach24", "https://bg.copernicus.org/articles/21/261/2024/bg-21-261-2024.pdf", "abstract", "opened"],
 ["milde26", "https://bg.copernicus.org/articles/23/8421/2026/bg-23-8421-2026.pdf", "abstract and introduction", "opened"],
 ["foteinis23", "https://doi.org/10.1021/acs.est.2c08633", "abstract only, via PubMed", "opened"],
 ["varliero26", "https://doi.org/10.1021/acsestwater.6c00342", "abstract only, via PubMed", "opened"],
 ["vienne26", "https://janeway.cdrxiv.org/repository/object/539/download/642/", "preprint; sections 2.3, 3.3, 4.6; Table S1", "opened"],
 ["wap26", "https://groups.google.com/g/CarbonDioxideRemoval/c/aVs5Ig1jMe0", "abstract of doi 10.1021/acs.estlett.6c00081, reposted; paper itself 403", "opened"],
 ["icsoba25", "https://icsoba.org/assets/files/publications/2025/Papers/BR01%20-%20Bauxite%20Residue%20CO2%20Mineral%20Sequestration%20Assessment.pdf", "abstract; Table 1; price and emission assumptions", "opened"],
 ["gault15", "https://icsoba.org/assets/files/publications/2015/Papers/AA19%20-%20Drivers%20for%20seawater%20neutralisation%20of%20bauxite%20residue.pdf", "sections 1-2", "opened"],
 ["campbell26", "https://eartharxiv.org/repository/view/12053/", "preprint PDF; section 3.3 and Table 1 (abstract first read at sciety.org)", "opened"],
 ["rau06", "https://groups.google.com/group/CarbonDioxideRemoval/attach/917545cf41f48/Rau_et%20al%202006%20copy.pdf?part=0.1", "whole paper", "opened"],
 ["usgs_lime", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-lime.pdf", "price table", "opened"],
 ["usgs_stone", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-stone-crushed.pdf", "price table", "opened"],
 ["usgs_slag", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-iron-steel-slag.pdf", "price text; world production", "opened"],
 ["usgs_soda", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-soda-ash.pdf", "price table", "opened"],
 ["usgs_bauxite", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-bauxite-alumina.pdf", "world alumina production", "opened"],
 ["frontier_planetary", "https://frontierclimate.com/writing/planetary", "offtake announcement", "opened"],
 ["frontier_carbonrun", "https://frontierclimate.com/portfolio/carbonrun", "contract terms", "opened"],
 ["scotiabank", "https://www.scotiabank.com/ca/en/about/perspectives.articles.impact.2025-04-dalhousie-carbonrun-river-rocks-carbon-dioxide.html", "company cost statement", "opened"],
 ["chemworld", "https://chemistryworld.com/news/the-start-ups-taking-on-climate-change-by-extracting-carbon-dioxide-from-the-sea/4019062.article", "news story (partly gated); sub-$100/t aims", "opened"],
 ["pnnl_h2loop", "https://www.pnnl.gov/publications/electrochemical-hydrogen-looping-system-low-cost-co2-capture-seawater", "abstract; 660 kWh/t", "opened"],
 ["lp_text", "https://www.epa.gov/sites/default/files/2015-10/documents/lpamended2006.pdf", "Article 1 definition of dumping; Annex 1", "opened"],
 ["opiniojuris26", "https://opiniojuris.org/2026/11/19/what-the-london-convention-and-protocols-new-assessment-frameworks-mean-for-marine-geoengineering-governance/", "status of 2013 amendment and OAE framework", "opened"],
 ["cfr133", "https://www.law.cornell.edu/cfr/text/40/133.102", "pH limit", "opened"],
 ["cfr436", "https://www.law.cornell.edu/cfr/text/40/436.22", "pH limit for crushed stone", "opened"],
 ["carbonplan25", "https://carbonplan.org/blog/counterfactual-accounting-update", "whole post", "opened"],
 ["wanninkhof14", "https://doi.org/10.4319/lom.2014.12.351", "coefficient 0.251 from search summary only", "could_not_open"],
 ["kowalczyk24", "https://oceanrep.geomar.de/60524/1/Kowalczyk_2024_Environ._Res._Lett._19_074033.pdf", "timed out", "could_not_open"],
 ["nasem22", "https://www.nationalacademies.org/read/26278/chapter/10", "403; nap.nationalacademies.org chapter 9 returned a bot-check page", "could_not_open"],
 ["tyka22", "https://pubs.rsc.org/en/content/articlehtml/2022/ee/d1ee01532j", "403", "could_not_open"],
 ["usgs_lime26", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lime.pdf", "price table (quicklime 2024 $261.4, 2025e $260)", "opened"],
 ["usgs_stone26", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-stone-crushed.pdf", "price table (2025e $18.50)", "opened"],
 ["usgs_slag26", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-iron-steel-slag.pdf", "price table (2025e $40)", "opened"],
 ["usgs_soda26", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-soda-ash.pdf", "price table (2025e $150)", "opened"],
 ["frontier_crew", "https://frontierclimate.com/portfolio/crew", "contract terms", "opened"],
 ["hartmann23", "https://bg.copernicus.org/articles/20/781/2023/bg-20-781-2023.pdf", "abstract and keyword search; lab precipitation, no cost estimate", "opened"],
 ["hereon26", "https://renewable-carbon.eu/news/neutralizing-co2-at-a-grand-scale/", "press release on the alkaline-wastewater paper; names no plant", "opened"],
 ["ornl26", "https://www.ornl.gov/publications/mining-waste-driven-carbon-capture-via-ocean-alkalinity-enhancement/", "abstract ($266/t processing cost)", "opened"],
 ["whoi26", "https://www.whoi.edu/press-room/news-release/oae-prelim", "preliminary field results, no efficiency number", "opened"],
 ["renforth17", "https://orca.cardiff.ac.uk/102182/1/2016RG000533.pdf", "403; $20-100/t seen in a search summary only", "could_not_open"],
 ["vesta", "https://vesta.earth/duck", "search summary only", "could_not_open"],
]
SRC[-1][3] = "not_opened"
with open(os.path.join(HERE, "ledger.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(COL); w.writerows(R)
with open(os.path.join(HERE, "sources.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["key", "url", "what_was_read", "date_opened", "status"])
    w.writerows([s[0], s[1], s[2], "2026-12-31", s[3]] for s in SRC)
assert all(len(r) == len(COL) for r in R)
print(f"\nwrote ledger.csv ({len(R)} rows) and sources.csv ({len(SRC)} rows)")
