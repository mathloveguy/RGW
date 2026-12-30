"""Regeneration cost of air-capture sorbents, per gross tonne of CO2.

Standard library only. Run: python3 -B regen.py
Prints every number used in README.md; writes options.csv, ledger.csv, sources.csv.
Tags: S opened source, D derived, A assumed, U unverified, N value taken from a sibling note.
Dollar years are mixed (2008-2025) and not escalated; escalation would raise the totals.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
R, T, M, F = 8.314462618, 298.15, 44.0095, 96485.33
MOL_T = 1e6 / M                        # mol CO2 per tonne
CRF, UP = 0.075, 0.90                  # repository baseline capital charge; uptime [A]
P_EL, P_H = 30.0, 3.0                  # $/MWh, $/GJ, prices set by the task
PV = {"low": 23.8, "doc": 57.5}        # $/MWh, N cycle note: India $525/kW, US $1.2/W
SOLAR_H = 417 * 1.08 * CRF / (600 * .0036)   # $/GJ, N cycle note: IEA SHC flat plates, 600 kWh/m2/yr
EUR = 1.08                             # [A] as in the cycle note


def gj(kj_mol): return kj_mol * MOL_T / 1e6
def kwh(kj_mol): return kj_mol * MOL_T / 3600
def capd(x): return x * CRF / UP       # $/(t/yr) of capacity -> $/t


def rate():                            # interest rate at which 25 y costs 7.5 %/y
    lo, hi = 1e-6, .2
    for _ in range(100):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if m / (1 - (1 + m) ** -25) < CRF else (lo, m)
    return lo


RATE = rate()
def ann(n): return RATE / (1 - (1 + RATE) ** -n)
def head(s): print("\n== " + s)


# ---------------------------------------------------------------- 1 anchors
head("1. Thermodynamic minimum by product (25 C, air at 420 ppm, vanishing recovery)")
q = 420e-6
def wmin(p):
    w = math.log(p / q) + ((1 - p) / p * math.log((1 - p) / (1 - q)) if p < 1 else 0)
    return R * T * w / 1000
MIN = {}
for p in (.01, .05, .10, .95, 1.0):
    MIN[p] = wmin(p)
    print(f"  {p*100:5.1f}% CO2 at 1 bar: {wmin(p):5.2f} kJ/mol = {kwh(wmin(p)):5.1f} kWh/t"
          f" = ${kwh(wmin(p))*P_EL/1000:.2f}/t at $30/MWh")
GF = {"Ca(OH)2": -897.5, "CO2": -394.4, "CaCO3": -1129.1, "H2O": -237.1}   # kJ/mol textbook [A]
DG = GF["CaCO3"] + GF["H2O"] - GF["Ca(OH)2"] - GF["CO2"]
print(f"  calcite from portlandite: {DG:.1f} kJ/mol at 1 bar CO2, {DG - R*T*math.log(q)/1000:.1f} from air:"
      " no work needed, the waste supplies it")
print("  What a budget buys, energy alone:")
for b in (1, 2, 5):
    print(f"    ${b}: {b/P_EL*1000:.0f} kWh/t = {b/P_EL*1000*3600/MOL_T:.0f} kJ/mol electric;"
          f" {b/P_H:.2f} GJ/t = {b/P_H*1e6/MOL_T:.0f} kJ/mol heat")
DH = {"CaCO3 calcination": 178, "2 NaHCO3 decomposition": 136, "MgCO3 calcination": 118,
      "amine, NAS low 3.4 GJ/t": 3.4e6 / MOL_T, "weakest adsorption heat in NETL table": 40}
for k, v in DH.items():
    print(f"  reaction heat {k}: {v:.0f} kJ/mol = {gj(v):.2f} GJ/t = ${gj(v)*P_H:.1f}/t at $3/GJ")
print(f"  Solar heat from bought collectors ${SOLAR_H:.1f}/GJ; own solar power ${PV['low']}-{PV['doc']}/MWh")

rows = []
BASE_EXCL = "air contactor; sorbent; land; staff (unless stated); MRV; storage of gas or solid; decommissioning; net-removal factor"


def excluded(name):
    extra = {"Calcium loop": "limestone and KOH makeup beyond O&M share; CO2 compression",
             "Lime loop": "hydration, spreading, lime makeup",
             "Magnesia loop": "spreading, magnesite makeup",
             "Solid amine": "adsorbent ($70-186/t in the NAS table), blower and fan power",
             "Bipolar": "stack hardware, pumps, rectifier, gas handling",
             "Hydrogen-recycling": "ALL equipment (cells, membranes, catalyst), pumps, hydrogen losses",
             "Proton-coupled": "ALL equipment, chemical losses, oxygen protection",
             "Manganese": "ALL equipment and electrode wear, separation from sweep CO2",
             "Humidity": "resin ($8.9/t or more), concentrating dilute gas",
             "Sodium bicarbonate": "solar collectors (in bought-energy case), sorbent loss, concentrating 3% gas",
             "Cold zeolite": "ALL equipment, feed drying, vacuum, zeolite",
             "steel slag": "tank and filter capital, soda loss, slag purchase",
             "lagoon": "lagoon lining and underdrain, sodium leakage to groundwater, rinsing, lime purchase",
             "Causticizing with acetylene": "lime purchase (assumed free), wash-water handling, agitation and pumping"}
    return "; ".join([v for k, v in extra.items() if k in name] + [BASE_EXCL])


def opt(name, product, heat, el, cap, noncap, ev, src, note, elec_heat=False, incl="", capital=None):
    """heat GJ/t, el kWh/t, cap $/t/y charge already per tonne, noncap other $/t.
    elec_heat: the heat is too hot for flat plates, so own solar power supplies it."""
    ne = cap + noncap
    k0 = cap * UP / CRF if capital is None else capital   # upfront $/(t/yr)
    buy = ne + heat * P_H + el * P_EL / 1000
    if elec_heat:
        f = [ne + (heat / .0036 + el) * PV[k] / 1000 for k in ("low", "doc")]
    else:
        f = [ne + heat * SOLAR_H + el * PV[k] / 1000 for k in ("low", "doc")]
    rows.append(dict(option=name, product=product, heat_gj_per_t=round(heat, 2), power_kwh_per_t=round(el),
        capital_usd_per_t_yr=round(k0, 1) if k0 else "not priced", capital_charge_usd_per_t=round(cap, 2),
        other_non_energy_usd_per_t=round(noncap, 2), non_energy_usd_per_t=round(ne, 2),
        cost_purchased_energy_usd_per_t=round(buy, 2), cost_own_solar_low_usd_per_t=round(f[0], 2),
        cost_own_solar_documented_usd_per_t=round(f[1], 2), evidence_class=ev, included=incl,
        source_keys=src, note=note, excluded=excluded(name)))
    print(f"  {name}: heat {heat:.2f} GJ, power {el:.0f} kWh, capital ${k0:.0f}/(t/yr);"
          f" non-energy {ne:.2f}; bought energy {buy:.1f}; own solar {f[0]:.1f}-{f[1]:.1f}")
    return buy


# ---------------------------------------------------------------- 2 calcium loop
head("2. Keith et al. 2018 calcium loop")
NTH = {"pellet reactor": 94.8, "calciner-slaker": 63.6, "air separation": 46.7, "fines filter": 24.8,
       "steam turbine": 5.8}
TDFC, TPC, CAPY = 510.1, 779.5, 0.98
reg = sum(NTH.values()); mult = TPC / TDFC / CAPY
for k, v in NTH.items():
    print(f"  {k}: ${v}M direct, {v/TDFC*100:.1f}% of plant, ${v*mult:.0f}/(t/yr) with indirects, ${capd(v*mult):.1f}/t")
print(f"  regeneration block {reg:.1f} of {TDFC} direct = {reg/TDFC*100:.0f}%; ${reg*mult:.0f}/(t/yr);"
      f" contactor for comparison ${capd(132.8*mult):.1f}/t")
E_EL = 366 - 132 * 1.30 - 82           # plant C minus compression of 1.30 t and contactor fans+pumps
OM = 26 * reg / TDFC
print(f"  power for a 1 bar product {E_EL:.0f} kWh/t; O&M share ${OM:.1f}/t of $26")
opt("Calcium loop, gas-fired (Keith C, Nth plant)", "pure CO2, 1 bar", 5.25, E_EL, capd(reg * mult), OM,
    "engineering study with pilot data", "keith2018", "Own-solar case swaps gas for solar electricity at equal energy",
    True, "pellet reactor, calciner, slaker, oxygen plant, filter, share of O&M")
reg_e = reg - NTH["air separation"]
opt("Calcium loop, electric calciner", "pure CO2, 1 bar", 0, 5.25 / .0036 + 27, capd(reg_e * mult), 26 * reg_e / TDFC,
    "AI adaptation", "keith2018", "Same calciner cost assumed; oxygen plant removed", True, "as above without oxygen plant")

# ---------------------------------------------------------------- 3 oxide looping
head("3. Oxide looping with ambient carbonation")
LIME = 0.785                           # t CO2 per t CaO
kc = 11 * 1.26 * EUR / LIME            # annualised kiln capital, EUR/t lime -> $/t CO2
print(f"  electric lime kiln: {1151/LIME:.0f} kWh/t CO2; capital EUR {11*1.26:.1f}/t lime a year = ${kc:.1f}/t CO2")
opt("Lime loop, electric kiln only", "pure CO2, 1 bar", 0, 1151 / LIME, kc, kc / CRF * .039,
    "lime-sector model", "mitraki2025; mcqueen2020", "Hydration, spreading and lime makeup excluded; no Heirloom data found", True,
    "kiln; 3.9%/y maintenance and labor")
for n, h, c in (("low", 5.89, (785 + 930) / 64), ("high", 7.97, (2260 + 12202) / 180)):
    opt(f"Magnesia loop, oxy-fired kiln, {n}", "pure CO2, 1 bar", h, 300 / 3.6, c * CRF, c * .039,
        "techno-economic model", "mcqueen2020", "Kiln scaled to 64-180 Mt/y; land spreading excluded", True,
        "calciner, oxygen plant, condenser; 3.9%/y maintenance and labor")

# ---------------------------------------------------------------- 4 amine TVSA
head("4. Solid amine, temperature-vacuum swing")
opt("Solid amine TVSA, low", "pure CO2, about 1 bar", 3.4, 0, 2.6 + .07, .2, "National Academies model quoted by NETL",
    "netl2022", "Vacuum operating cost used as published, power included", False, "vacuum pump, condenser; bed itself is contactor")
opt("Solid amine TVSA, high", "pure CO2, about 1 bar", 4.8, 0, 8.5 + .1, 2.4, "National Academies model quoted by NETL",
    "netl2022", "", False, "vacuum pump, condenser")
opt("Solid amine TVSA, Climeworks projection", "pure CO2, about 1 bar", 1600 * .0036, 0, (2.67 + 8.6) / 2, 1.3,
    "developer projection", "beuttler2019; netl2022", "400 kWh/t of power also projected, fans included, not charged here", False,
    "vacuum pump, condenser (NAS midpoint)")

# ---------------------------------------------------------------- 5 electrochemical
print(f"  NAS's own regeneration lines (vacuum pump, condenser, steam, pump power): ${2.6+.07+2.2+.2:.1f}-{8.5+.1+3+2.4:.1f}/t;"
      " NAS total with contactor and adsorbent $88-228/t")

head("5. Electrochemical regeneration")
SEC_YR = 365.25 * 86400 * UP
def area(j, e, eff): return MOL_T * e * F / eff / SEC_YR / j       # m2 per t/yr
def memb(j, e, eff, price, life):
    a = area(j, e, eff); return a, a * price * ann(life)
a, m = memb(250, 2, .8, 825, 3)
print(f"  measured case: {a:.2f} m2 of membrane pair per t/yr, ${a*825:.0f}/(t/yr), ${m:.0f}/t at a 3-year life")
opt("Bipolar membrane, measured 8.8 GJ/t at 250 A/m2", "pure CO2, 1 bar", 0, 8.8 / .0036, m, 0, "lab stack (4 cells)",
    "vallejo2024; chen2024tea", "Membranes only: no stack hardware, pumps, rectifier. Solution mimics flue-gas loading", False,
    "membranes at $750+75/m2, 3 y [A], 2 charges per CO2, 80% current efficiency [A]", a * 825)
opt("Hydrogen-recycling cell, measured 374 kJ/mol at 50 A/m2", ">95% CO2, 1 bar", 0, kwh(374), 0, 0, "lab, single cell",
    "shu2020", "Energy only; 49% carbon removal; 520 kJ/mol at 150 A/m2; 164 kJ/mol is model only", False, "energy only")
print(f"  Shu 2020 model-only 164 kJ/mol: ${kwh(164)*P_EL/1000:.0f}/t")
for n, k in (("low", 121), ("high", 237)):
    opt(f"Proton-coupled phenazine swing, {n}", "pure CO2, 1 bar", 0, kwh(k), 0, 0, "extrapolated from lab at 10-50% CO2",
        "jin2022", "Energy only; oxygen sensitivity unsolved", False, "energy only")
opt("Manganese oxide electrode, 4.1 GJ/t from air", "CO2 in a pure CO2 sweep", 0, 4.1 / .0036, 0, 0, "lab, small cell",
    "liu2026", "Energy only; 6.6 GJ/t for capture plus 4.8 for release under other conditions", False, "energy only")
a, m = memb(1000, 1, .9, 100, 10)
opt("Bipolar membrane, favorable", "pure CO2, 1 bar", 0, kwh(100), m, 0, "AI scenario", "vallejo2024",
    "Lowest reported energy (about 50 A/m2, bicarbonate) granted at 1,000 A/m2; $100/m2; 10 y [A]", False, "membranes only", a * 100)

# ---------------------------------------------------------------- 6 humidity swing
for what, gjt, j, eff, e, life in (("air liquor, measured max desorption efficiency 0.48", 8.8, 250, .48, 1, 3),
                                   ("air liquor, 10 y membrane life", 8.8, 250, .8, 2, 10),
                                   ("air liquor at 1000 A/m2, energy held at 8.8", 8.8, 1000, .48, 1, 3),
                                   ("pure KHCO3 feed, 250 A/m2", 4.2, 250, .7, 1, 3),
                                   ("pure KHCO3 feed, 1000 A/m2", 6.6, 1000, 1.0, 1, 3)):
    a, m = memb(j, e, eff, 825, life); en = gjt / .0036 * P_EL / 1000
    print(f"  {what}: power ${en:.0f} + membranes ${m:.0f} = ${en+m:.0f}/t")

head("6. Humidity swing (dilute product)")
def blow(y, dp, eff=.6): return MOL_T / y * R * T / 101325 * dp / eff / 3.6e6
ENC = 0.47                             # N cycle note, film enclosure
print(f"  pushing gas: 10% CO2, 5 kPa {blow(.10,5e3):.0f} kWh/t; 5%, 10 kPa {blow(.05,1e4):.0f}; 1%, 10 kPa {blow(.01,1e4):.0f}")
opt("Humidity swing, vapor, favorable", "moist gas, 10% CO2 assumed", 0, blow(.10, 5e3), ENC, 2.57 * .1, "AI scenario",
    "cycle; sorbent_enrich", "Reversible water 2.57 t/t at $0.10/m3", False, "water, film enclosure, blower")
opt("Humidity swing, vapor, realistic water", "moist gas, 5% CO2 assumed", 0, blow(.05, 1e4), ENC, 8.3 * .29,
    "derived from measured isotherms", "sorbent_enrich", "8.3 t/t water at $0.22-0.36/m3", False, "water, film enclosure, blower")
opt("Humidity swing, dipped (no gas product)", "bicarbonate in water", 0, 0, 0, 100 * .29, "cost-model value for a field-tested packet",
    "sorbent_enrich", "100 t/t water", False, "water only")

# ---------------------------------------------------------------- 7 mild heat with sweep
head("7. Mild heat with a sweep of air (dilute product)")
def sweep(x, dt): return 29.2 * dt * (1 - x) / x / 1000            # kJ per mol CO2, no heat recovery
def kp(tc): return .25 * math.exp(-136000 / R * (1 / (tc + 273.15) - 1 / 373.15))   # atm2, anchor 1 atm at 100 C [U]
for tc in (50, 60, 70, 80):
    k = kp(tc); w = .015; x = (-w + math.sqrt(w * w + 4 * k)) / 2   # sweep air holds 1.5% water [A]
    print(f"  sodium bicarbonate at {tc} C: at most {x*100:.1f}% CO2; sweep heat {sweep(x, tc-25):.0f} kJ/mol")
k = kp(60); xb = (-.015 + math.sqrt(.015 ** 2 + 4 * k)) / 2
hb = gj(136 + sweep(xb, 35))
b = opt("Sodium bicarbonate, 60 C air sweep", f"air with {xb*100:.0f}% CO2", hb, blow(xb, 1e3), ENC, 0, "AI scenario",
        "cycle", "Equilibrium anchor recalled [U]; 1 kPa pressure drop [A]", False, "film enclosure, blower")
CHEAP = 7.91 * CRF / (500 * .0036)     # $/GJ: collector as cheap as a minimally lined pond [N], 500 kWh/m2/yr [A]
print(f"  same with a hypothetical $7.91/m2 film collector (${CHEAP:.2f}/GJ): ${ENC + hb*CHEAP + blow(xb,1e3)*PV['low']/1000:.1f}/t")
hz = gj(40 + 1.0 * 60 / 2.83) + 0      # 40 kJ/mol [S range 40-90], 1 kJ/kg/K, 60 K, 2.83 mol/kg [N]
opt("Cold zeolite, mild swing", "pure or dilute CO2", hz, 0, 0, 0, "AI scenario", "netl2022; sorbent_lever",
    "Heat only: feed drying, vessel and vacuum excluded", False, "heat only")

# ---------------------------------------------------------------- 8 causticizing with waste lime
head("8. Causticizing with waste lime")
CH, CC, SODA = 74.093 / M, 100.087 / M, 105.988 / M
print(f"  Na2CO3 + Ca(OH)2 -> 2 NaOH + CaCO3: per t CO2 {CH:.3f} t portlandite (or {56.077/M:.3f} t CaO),"
      f" {CC:.3f} t calcite, {SODA:.3f} t soda ash cycled")
EA = R * math.log(3) / (1 / 353 - 1 / 393)
slow = math.exp(EA / R * (1 / T - 1 / 363.15))
print(f"  activation energy from 'factor 3, 353 to 393 K': {EA/1000:.0f} kJ/mol; 25 C is {slow:.0f} times slower than 90 C;"
      f" a mill's 1.5-3 h becomes {1.5*slow:.0f}-{3*slow:.0f} h")
def solids(ch, util, inert_extra=0):
    dry = CH / ch / util
    return dry, CC + dry * (1 - ch) + CH * (1 / util - 1)
def tank(h, price, swing=.5): return MOL_T / (swing * 1000) / (365.25 * 24 * UP) * h * price  # $/(t/yr); swing mol CO2/L
def soda_loss(na2o_pct, sol): return sol * na2o_pct / 100 * 105.988 / 61.979                  # t soda ash per t CO2
CASES = {}
FILT_CAP = capd(690.4 / (225000 * 365 / 1e6))   # $/t solids, Scola filter capital; used in both cases
for n, ch, util, wet, haul, h, pt, sep, na in (
        ("favorable", .82, .95, .65, .50, 2, 50, 1.06, .1),
        ("central", .82, .90, .65, 1.64, 20, 200, 2.25, .3)):
    dry, sol = solids(ch, util)
    it = {"digging and moving lime": dry / wet * haul, "reaction tank": capd(tank(h, pt)) * 1.4,
          "filtering the solids": sol * (sep + FILT_CAP), "soda lost with solids": soda_loss(na, sol) * 150}
    CASES[n] = sum(it.values())
    print(f"  {n}: {dry:.2f} t dry lime ({dry/wet:.2f} t wet), {sol:.2f} t dry solids out, soda lost {soda_loss(na,sol)*1000:.0f} kg; "
          + ", ".join(f"{k} {v:.2f}" for k, v in it.items()) + f"; total {CASES[n]:.2f}")
    opt(f"Causticizing with acetylene-plant lime, {n}", "solid calcite", 0, 0, it["reaction tank"] + sol * FILT_CAP,
        CASES[n] - it["reaction tank"] - sol * FILT_CAP, "AI scenario on literature chemistry",
        "minerals; hogg2010; scola2007; us10179972; stolaroff2006; us9206140",
        "Filter power inside published filtration cost; storage needs no further step", False,
        "moving lime, tank, filtration and filter capital, soda loss")
dry, sol = solids(.82, .90)
for j in (250, 1000):
    a, m = memb(j, 2, .8, 825, 3); print(f"  (membranes at {j} A/m2, today's price: ${m:.0f}/t)")
soak = sol * .30 / .70 * 106 * .10     # kg soda: drained heap at 70% solids, 90% rinsed out [A], 2 mol Na/L
pad = capd(dry / (10 * .8) * 28.88)    # new lined pad at $28.88/m2 [N], 10 m heap, one filling a year
print(f"  in-place percolation: soda kept in the heap {soak:.0f} kg = ${soak*.15:.2f}/t; a new lined 10 m pad filled once adds"
      f" ${dry/(10*.8)*28.88:.1f}/t (consumed)")
pump = 1000 * 9.81 * 10 / .6 / 3.6e6 * MOL_T / 500
opt("Causticizing in the existing lime lagoon", "solid calcite", 0, pump, 0, soak * .15, "AI idea, untested",
    "cycle; challenge", "No digging, tank or filter; lagoon sealing, flow through fine lime and clogging unproven", False,
    "soda loss, pumping")
for K in (1e-7, 1e-6, 1e-5):
    yrs = 8 / dry * MOL_T / 500 / (K * 365.25 * 86400)
    print(f"    permeability {K:.0e} m/s: {yrs:.1f} years to pass enough liquor through a 10 m lagoon")
for s, what in ((.80, "vacuum-filter cake"), (.55, "thickener underflow")):
    liq = sol * (1 - s) / s
    print(f"  unwashed {what} ({s*100:.0f}% solids) at 2 mol Na/L: {liq*106:.0f} kg soda = ${liq*.106*150:.1f}/t")
print(f"  Keith pellet reactor plus fines filter for the same duty: ${capd((94.8+24.8)*mult):.1f}/t capital alone")
for n, cao, note in (("steel slag, 10% free lime", .10, ""), ("steel slag, 5% free lime", .05, ""), ("steel slag, 1% free lime", .01, "")):
    t = 56.077 / M / cao / .9
    print(f"  {n}: {t:.0f} t slag per t CO2; one load and haul at $1.64/t = ${t*1.64:.0f}/t CO2")
t = 56.077 / M / .05 / .9
opt("Causticizing with steel slag, 5% free lime", "solid calcite in slag", 0, 0, 0, t * 1.64 + (t + CC - CH) * 1.06,
    "AI scenario", "brand2020; minerals; scola2007", "Moving and filtering only; silicate calcium ignored", False, "moving, filtration")
for n, kg in (("kiln dust", (82, 260)), ("concrete fines", (28, 28))):
    print(f"  {n}: {1000/kg[1]:.0f}-{1000/kg[0]:.0f} t per t CO2 = ${1000/kg[1]*1.64:.0f}-{1000/kg[0]*1.64:.0f}/t to move once")
print(f"  limewater carries {20*M/1000:.2f} kg CO2/m3 -> {1000/(20*M/1000):.0f} m3/t; soda loop at 0.5 mol/L {MOL_T/500:.0f} m3/t;"
      f" film speed ratio sqrt(0.04/1) = {math.sqrt(.04):.2f}")
print(f"  limewater film would need {6.75/math.sqrt(.04):.0f} $/t of contactor where the hydroxide film needs 6.75")
print(f"  thin lime layer in still air {6.645:.1f} kg CO2/m2/yr [N sink] against 22 for a hydroxide film in a dense block [N contactor]")

# ---------------------------------------------------------------- 9 sums
head("9. What each leaves for everything else")
SORB_L, CON_L, CON_C, LIQ_L, LIQ_C = 1.2, .57, 6.75, .9, 2.9       # N sorbent and contactor notes
for n, lo, s, c, l in (("causticizing, every value favorable", CASES["favorable"], SORB_L, CON_L, LIQ_L),
                       ("causticizing, central", CASES["central"], SORB_L, CON_C, LIQ_C)):
    print(f"  {n}: regeneration {lo:.1f} + sorbent {s} + contactor {c} + liquid gear {l} = {lo+s+c+l:.1f} $/t before land, power,"
          " staff, monitoring")
# The sum above assumes the free-hanging fabric contactor (contactor note concept A; implausible until wind-tested).
NAOH_DRIFT = 1.07 * 40.0 / 56.11 * 463 / 1000          # $/t: 1.07 kg KOH drift as NaOH at $463/t [N sorbent]
base = CASES["favorable"] + LIQ_L
for n, c in (("free-hanging low", CON_L), ("free-hanging central", 6.85), ("rigid packing low", 2.04),
             ("rigid packing central", 10.9)):
    print(f"  favorable sum, {n} contactor ${c}: {base+SORB_L+c:.1f} $/t; drift counted as NaOH"
          f" (${NAOH_DRIFT:.2f}): {base+NAOH_DRIFT+c:.1f} $/t")
hf = rows[[r["option"] for r in rows].index("Humidity swing, vapor, favorable")]["cost_purchased_energy_usd_per_t"]
print(f"  humidity swing, favorable: regeneration {hf} + resin 8.9 + contactor {CON_L} + tailings storage 1.63 = {hf+8.9+CON_L+1.63:.1f}")
print("  regeneration rows at or under $1 / $2 / $5 with bought energy: "
      + " / ".join(str(sum(r["cost_purchased_energy_usd_per_t"] <= b for r in rows)) for b in (1, 2, 5)))
for r in sorted(rows, key=lambda r: r["cost_purchased_energy_usd_per_t"]):
    print(f"   {r['cost_purchased_energy_usd_per_t']:7.2f}  {r['option']}")

# ---------------------------------------------------------------- files
def write(name, hd, body):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(hd); w.writerows(body)
write("options.csv", list(rows[0]), [list(r.values()) for r in rows])
LH = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
      "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
def bind(r):
    o = r["option"]
    if "Causticizing" in o: return "handling and washing the solids; waste-lime supply"
    if "Humidity" in o: return "resin cost and dilute product"
    return "energy price" if r["non_energy_usd_per_t"] < .5 * r["cost_purchased_energy_usd_per_t"] else "equipment capital"
write("ledger.csv", LH, [["regeneration component", r["option"], r["evidence_class"], "mixed 2008-2025",
    f"{r['cost_purchased_energy_usd_per_t']}", "", "", "", "A" if "calcite" in r["product"] else "",
    ("5.7-8.5 supply ceiling, China" if "acetylene" in r["option"] else ""), r["included"] + "; bought energy at $30/MWh and $3/GJ",
    r["excluded"], bind(r), r["source_keys"], "D"] for r in rows])
d, o, x = "2026-12-31", "opened", "could_not_open"
B = "repository note, "
SRC = [
("keith2018", "https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf", "Tables 1, 2 and 3 (Table 3 read as an image)", o),
("mcqueen2020", "https://doi.org/10.1038/s41467-020-16510-3", "Full text via PubMed Central: Tables 1-5", o),
("mitraki2025", "https://orbi.uliege.be/bitstream/2268/348969/1/Mitraki%20et%20al__manuscript%20lime.pdf", "Manuscript: sections 3.1 and 3.2.1, kiln energy and annualised capital", o),
("netl2022", "https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf", "Exhibits 2-3, 2-4, 2-7 and text; 4.3 GJ/t assumption", o),
("beuttler2019", "https://www.frontiersin.org/articles/10.3389/fclim.2019.00010/full", "Climeworks authors: 400 kWh electrical and 1,600 kWh thermal, projection", o),
("vallejo2024", "https://edepot.wur.nl/656521", "Chem. Eng. J. 488, 150870: 8.8 GJ/t at 250 A/m2; its review of Shu 2020, Eisaman and Bui", o),
("chen2024tea", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11331561/", "Review text quoting Sabatino 2020 (1.49 MWh/t, $773/t) and 2022 ($750 and $75/m2)", o),
("jin2022", "https://www.nature.com/articles/s41467-022-29791-7.pdf", "Abstract and Table 2", o),
("liu2026", "https://light.northwestern.edu/wp-content/uploads/2026/02/Liu_et_al-2026-Nature_Energy.pdf", "Abstract and air-capture section", o),
("stolaroff2006", "https://www.cmu.edu/ceic/assets/docs/publications/phd-dissertations/2006/joshuah-stolaroff-phd-thesis-2006.pdf", "Sections 1.4.2, 2.3.2 (temperature) and Table 2.4; quotes Stolaroff 2005 at $8/t", o),
("us7947239", "https://patents.google.com/patent/US7947239B2/en", "Causticizing kinetics, efficiency, Ca solubility; quotes Dotson and Krishnagopalan 1990", o),
("us9206140", "https://patents.google.com/patent/US9206140", "Example 3: 20 C, two hours, 0.3 mol/L", o),
("lime911", "https://911metallurgist.com/wp-content/uploads/2015/09/Lime-Slaking.pdf", "Recausticizing chapter: 80% typical, equilibrium curve, 90-180 min causticizers", o),
("us10179972", "https://patents.google.com/patent/US10179972B2/en", "Lime-mud soluble alkali limit, 0.3% as Na2O", o),
("hogg2010", "https://papers.acg.uwa.edu.au/d/1008_38_Hogg/38_Hogg.pdf", "Table 4: filtration $2.25/t, thickening $1.5/t operating", o),
("scola2007", "https://papers.acg.uwa.edu.au/d/702_28_Scola/28_Scola.pdf", "Tables 3-5: vacuum filtration $690M and $1.06/t at 225,000 t/d", o),
("brand2020", "https://www.mdpi.com/2076-3417/10/22/8210/html", "Basic oxygen slag 0-10% free CaO (composition paragraph)", o),
("carbide24", "https://www.mdpi.com/1996-1944/17/5/1068", "32.4 Mt/y in China, under 40% used, 82% Ca(OH)2", o),
("cycle", "../../cycle/README.md", B + "solar heat and power prices, water, enclosure, reaction heats", o),
("sorbent_lever", "../sorbent/README.md", B + "hydroxide line, zeolite capacity", o),
("sorbent_enrich", "../../enrich/sorbent/README.md", B + "humidity-swing water, resin cost", o),
("contactor", "../contactor/README.md", B + "contactor and liquid equipment", o),
("sink", "../../enrich/sink/README.md", B + "waste supply, lime uptake in still air", o),
("minerals", "../../minerals/README.md", B + "$1.64/t loading and hauling, waste capacities", o),
("challenge", "../../challenge/README.md", B + "wet lime handled without soda; 30-40% water in pressed lime", o),
("shu2020", "https://edepot.wur.nl/528382", "Environ. Sci. Technol. 54, 8990: abstract and results, 374 kJ/mol at 50 A/m2, 520 at 150 (university repository copy)", o),
("slagsoda2026", "https://pubs.rsc.org/en/content/articlehtml/2026/ee/d5ee07347b", "HTTP 403; search excerpt only [U]: slag with Na2CO3, $252/t for air", x),
("stolaroff2005", "https://scholar.harvard.edu/files/davidkeith/files/68.stolaroff.2005.caoandmgowaststreams.e.pdf", "HTTP 403; $8/t read in stolaroff2006", x),
("sabatino2022", "https://dspace.library.uu.nl/handle/1874/422745", "Ind. Eng. Chem. Res. 61, 12668: results; $757-860/t DAC total, 3-year membrane life, carbonate-only feed, $367/t with 10x cheaper membranes", o),
("vallejo2025", "https://edepot.wur.nl/702989", "J. Mater. Chem. A 13, 37544: 3.65 GJ/t at 100 A/m2 and 6.60 at 1000, pure KHCO3 feed; 8.4 partly saturated at 250", o),
("us4639514", "https://patents.google.com/patent/US4639514", "Examples 1-2: causticizing at about 100 C only, not ambient evidence", o),
("deutz2021", "https://www.nature.com/articles/s41560-020-00771-9", "Abstract page only; no plant energy table readable", x),
("bpmed2025", "https://pubs.rsc.org/en/content/articlepdf/2025/ta/d5ta04909a", "HTTP 403", x),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[k, u, w, d, s] for k, u, w, s in SRC])
print(f"\nwrote options.csv ({len(rows)}), ledger.csv, sources.csv ({len(SRC)})")
