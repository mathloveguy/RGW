#!/usr/bin/env python3
"""Microbially accelerated weathering of native soil silicates: statistics, mass balance,
kinetics, monitoring and cost. Standard library only, deterministic, no network.
Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified. See README."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
def head(t): print("\n== " + t)
def w(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        csv.writer(f).writerows(rows)

CO2, CACO3 = 44.01, 100.09
ACRE = 0.40469
SOIL = 0.305*1.33*1e4               # t/ha: 30.5 cm x 1.33 g/cm3 [S Timmermann 2025]
def cce_to_co2(pct): return pct/100*SOIL*CO2/CACO3   # t CO2/ha from % CaCO3 equivalent

# ------------------------------------------------------------------ 1. field statistics
head("1. Field trial: what the reported numbers support")
mT, sT, nT, fT = 0.57, 0.17, 23, 8  # dCCE %, standard error, points, fields [S]
mC, sC, nC, fC = 0.15, 0.10, 24, 6
d = mT-mC; se = math.hypot(sT, sC); t = d/se
df = se**4/(sT**4/(nT-1)+sC**4/(nC-1))
D_FIELD = cce_to_co2(d)
lo, hi = d-2.03*se, d+2.03*se       # t(0.975, 36) = 2.03
print(f"soil {SOIL:.0f} t/ha; difference {d:.2f} +/- {se:.3f} % CCE, t={t:.2f}, df={df:.0f}")
print(f"= {D_FIELD:.2f} t CO2/ha; 95% interval {cce_to_co2(lo):.1f} to {cce_to_co2(hi):.1f} (points treated as independent)")
print(f"untreated fields alone 'gained' {cce_to_co2(mC):.1f} t CO2/ha in one season")
fieldt = {}
for icc in (0, .1, .2, .3, .5):     # intraclass correlation of points within a field [A]
    s = math.hypot(sT*math.sqrt(1+(nT/fT-1)*icc), sC*math.sqrt(1+(nC/fC-1)*icc))
    fieldt[icc] = d/s
    print(f"  ICC {icc:.1f}: t={d/s:.2f} vs 2.18 needed with 12 df; interval {cce_to_co2(d-2.179*s):.1f} to {cce_to_co2(d+2.179*s):.1f} t CO2/ha")
sdT, sdC = cce_to_co2(sT)*math.sqrt(nT), cce_to_co2(sC)*math.sqrt(nC)
print(f"implied point SD of the seasonal change: treated {sdT:.1f}, control {sdC:.1f} t CO2/ha")
print("depth error that creates the whole effect:", ", ".join(
    f"subsoil {b}% CCE -> {d/((b-2)/30.5):.1f} cm" for b in (5, 10, 15, 20)), "(topsoil mean 2% [A])")

head("1b. Mesocosm totals (Lawrence 2026 Table S3), six columns per arm")
Ca, sCa = (13680-12874)/20.04, math.hypot(320, 338)/20.04      # meq/column [S -> D]
Mg, sMg = (5792-5638)/12.15, math.hypot(46, 45)/12.15
tot, stot = Ca+Mg, math.hypot(sCa, sMg)
print(f"Ca +{Ca:.1f}+/-{sCa:.1f} (t={Ca/sCa:.2f}); Mg +{Mg:.1f}+/-{sMg:.1f} (t={Mg/sMg:.2f}); sum +{tot:.1f}+/-{stot:.1f} meq (t={tot/stot:.2f}; 2.23 needed)")
dcarb, scarb = 2474-2196, math.hypot(129, 142)
print(f"Ca in carbonate step +{dcarb} +/- {scarb:.0f} mg (t={dcarb/scarb:.2f})")
MESO = [x*SOIL/1000 for x in (0.20, 0.36)]                       # g CO2/kg soil [S]
MESO_MID = sum(MESO)/2
print(f"mesocosm removal {MESO[0]:.2f}-{MESO[1]:.2f} t CO2/ha per 63 days if it held over the whole 30.5 cm; middle {MESO_MID:.2f}")

# ------------------------------------------------------------------ 2. mass balance
head("2. Minerals that must dissolve")
# name: (g/mol, mol Ca+Mg, mol Na+K, kg SiO2-equivalents mol Si)
MIN = {"anorthite": (278.2, 1, 0), "labradorite An60": (0.6*278.2+0.4*262.2, .6, .4),
       "oligoclase An20": (0.2*278.2+0.8*262.2, .2, .8), "albite": (262.2, 0, 1),
       "K-feldspar": (278.3, 0, 1), "amphibole (tremolite formula)": (812.4, 7, 0)}
RATES = (0.1, 0.5, 2.0, 2.47, D_FIELD)
rows = [["mineral", "t_mineral_per_t_CO2_as_solid_carbonate", "t_mineral_per_t_CO2_as_dissolved_bicarbonate"]
        + [f"t_mineral_per_ha_per_y_at_{r:.2f}_tCO2_solid" for r in RATES]]
for k, (mw, div, mono) in MIN.items():
    solid = mw/(div*CO2) if div else None
    diss = mw/((2*div+mono)*CO2)
    rows.append([k, f"{solid:.1f}" if solid else "not possible", f"{diss:.1f}"] + [f"{solid*r:.1f}" if solid else "" for r in RATES])
    print(f"{k:32s} {'solid '+format(solid,'.1f') if solid else 'no solid carbonate':>20s}  bicarbonate {diss:.1f} t/t")
FELD = (SOIL*.177, SOIL*.275)        # total feldspar in regional A horizon [S]
kmol = D_FIELD/CO2*1e3
print(f"feldspar stock {FELD[0]:.0f}-{FELD[1]:.0f} t/ha; claimed rate needs {kmol:.0f} kmol Ca+Mg/ha/y = {kmol*56.08/1e3:.1f} t CaO")
clay = kmol*258.2/1e3
print(f"clay made (one kaolinite per Ca from anorthite) {clay:.0f} t/ha/y = {clay/SOIL*100:.1f}% of soil mass a year")
# silicate-bound Ca and Mg of the Stutsman County mesocosm soil: XRF total minus all extracted pools
col = 2.18                            # kg dry soil per column [S]
xCaO, xMgO = 1.3, 1.6                 # wt% [S Table S2]
eCaO = 12874e-6/col*56.08/40.08*100   # control columns, all measured pools
eMgO = 5638e-6/col*40.30/24.305*100
rCaO, rMgO = xCaO-eCaO, xMgO-eMgO
pCa = rCaO/100*SOIL/56.08*CO2; pMg = rMgO/100*SOIL/40.30*CO2
print(f"extractable CaO {eCaO:.2f}% of {xCaO}% -> silicate CaO {rCaO:.2f}% = {pCa:.0f} t CO2/ha as carbonate; MgO {rMgO:.2f}% (mostly clay) = {pMg:.0f}")
print(f"lifetime at claimed rate: Ca {pCa/D_FIELD:.1f} y, Ca+Mg {(pCa+pMg)/D_FIELD:.0f} y; at 0.5 t/ha/y: {pCa/.5:.0f} and {(pCa+pMg)/.5:.0f} y")
frac = (806/col)/(rCaO/100*40.08/56.08*1e6)
print(f"mesocosm Ca gain = {806/col:.0f} mg/kg = {frac*100:.0f}% of all silicate Ca in 63 days")
w_budget = [["quantity", "value", "unit", "tag"]]
for r in rows[1:]:
    w_budget += [[f"{r[0]}: needed per t CO2 as solid carbonate", r[1], "t/t", "D"],
                 [f"{r[0]}: needed per t CO2 as dissolved bicarbonate", r[2], "t/t", "D"]]
    w_budget += [[f"{r[0]}: needed at {x:.2f} t CO2/ha/y, solid carbonate", v, "t/ha/y", "D"] for x, v in zip(RATES, r[3:]) if v]
w_budget += [
    ["soil mass sampled", f"{SOIL:.0f}", "t/ha", "D"], ["feldspar stock", f"{FELD[0]:.0f}-{FELD[1]:.0f}", "t/ha", "D on S"],
    ["Ca+Mg needed at field claim", f"{kmol:.0f}", "kmol/ha/y", "D"], ["new clay at field claim", f"{clay:.0f}", "t/ha/y", "D"],
    ["silicate CaO, Stutsman mesocosm soil", f"{rCaO:.2f}", "wt%", "D on S"],
    ["silicate MgO, Stutsman mesocosm soil", f"{rMgO:.2f}", "wt%", "D on S"],
    ["CO2 capacity of silicate Ca", f"{pCa:.0f}", "t CO2/ha", "D"], ["CO2 capacity of silicate Mg", f"{pMg:.0f}", "t CO2/ha", "D"],
    ["years to exhaust silicate Ca at field claim", f"{pCa/D_FIELD:.1f}", "y", "D"],
    ["years to exhaust silicate Ca+Mg at field claim", f"{(pCa+pMg)/D_FIELD:.1f}", "y", "D"],
    ["share of silicate Ca dissolved in 63-day mesocosm", f"{frac*100:.0f}", "%", "D"]]
w("budget.csv", w_budget)

# ------------------------------------------------------------------ 3. kinetics
head("3. Kinetics (Palandri & Kharaka 2004, Tables 13, 15, 27; far from equilibrium)")
KIN = {"anorthite": (-3.50, 16.6, 1.411, -9.12, 17.8), "labradorite": (-7.87, 42.1, .626, -10.91, 45.2),
       "andesine": (-8.88, 53.5, .541, -11.47, 57.4), "oligoclase": (-9.67, 65., .457, -11.84, 69.8),
       "albite": (-10.16, 65., .457, -12.56, 69.8), "K-feldspar": (-10.06, 51.7, .5, -12.41, 38.),
       "hornblende": (-7.00, 75.5, .6, -10.30, 94.4)}
def rate(m, pH, Tc):
    a, Ea, n, b, Eb = KIN[m]; x = 1/(Tc+273.15)-1/298.15
    return 10**a*math.exp(-Ea*1e3/8.314*x)*10**(-n*pH) + 10**b*math.exp(-Eb*1e3/8.314*x)
SEASON = 160*86400                    # May to mid-October [S]
for m in KIN: print(f"  {m:12s} log rate pH 7, 15 C {math.log10(rate(m,7,15)):.2f}; pH 6 {math.log10(rate(m,6,15)):.2f} mol/m2/s")
F = .226                              # middle feldspar share
need = {}
for ssa in (0.1, 1.13):               # m2/g; 0.1 [A coarse silt/sand], 1.13 [S, authors' assumption]
    area = SOIL*1e6*F*ssa
    need[ssa] = kmol*1e3/area/SEASON
    # carbonate-forming Ca released by labradorite (0.6 Ca) if every feldspar grain were labradorite
    lab = rate("labradorite", 7, 15)*area*SEASON*.6*CO2/1e6
    oli = rate("oligoclase", 7, 15)*area*SEASON*.2*CO2/1e6
    print(f"SSA {ssa}: needed {need[ssa]:.1e} mol/m2/s (log {math.log10(need[ssa]):.1f}); all-labradorite ceiling {lab:.2f}, all-oligoclase {oli:.3f} t CO2/ha/season")
    print(f"   acceleration over fresh-mineral laboratory rate: labradorite x{D_FIELD/lab:.1f}, oligoclase x{D_FIELD/oli:.0f}")
# Ca-bearing plagioclase only: oligoclase/andesine 9 % of the trial-county soil (Lawrence 2026 Table S1) [S]
a9 = SOIL*1e6*.09*1.13
andes = rate("andesine", 7, 15)*a9*SEASON*.35*CO2/1e6      # 0.35 mol Ca per mol, andesine An35 [A]
print(f"only the 9% oligoclase/andesine, 1.13 m2/g, all taken as andesine: {andes:.2f} t CO2/ha/season; claim needs x{D_FIELD/andes:.0f}")
print(f"all-anorthite (not reported in this soil) at 1.13 m2/g would need only {need[1.13]/rate('anorthite',7,15):.3f} of the laboratory rate")
an = [.09*w*SOIL/56.08*CO2 for w in (.021, .105)]           # An10-An50 plagioclase holds about 2.1-10.5 % CaO [A]
print(f"cross-check: Ca in 9% oligoclase/andesine = {an[0]:.0f}-{an[1]:.0f} t CO2/ha as carbonate, {an[0]/D_FIELD:.1f}-{an[1]/D_FIELD:.1f} y at the claimed rate")
FIELD_BG = 2*44/12/100                # t CO2/ha/y, global mean chemical weathering, 2 t C/km2/y [U]
print(f"global background about {FIELD_BG:.3f} t CO2/ha/y [U]; field claim is x{D_FIELD/FIELD_BG:.0f}; x6-10 (company lab/model) gives {6*FIELD_BG:.2f}-{10*FIELD_BG:.2f}")

# ------------------------------------------------------------------ 4. net factor
head("4. Acid from nitrogen fertilizer")
for N, k in ((0, "soybean, none"), (150, "corn, 150 kg N/ha [A]")):
    a, b = (N/14.007*h/2*CO2/1e3 for h in (1, 2))      # 2 H+ dissolve one CaCO3 and release one CO2
    print(f"  {k}: {a:.2f}-{b:.2f} t CO2/ha/y at risk = " + ", ".join(f"{min(1,a/r)*100:.0f}-{min(1,b/r)*100:.0f}% of {r:.1f}" for r in (.5, 2, D_FIELD)))
NF = dict(worst=.60, central=.85, best=.95)              # [A]

# ------------------------------------------------------------------ 5. monitoring
head("5. Monitoring, $/t (own-costed, Gold Standard list levy $0.25)")
SAMPLE = 2*(15+400/20+20)             # before and after: core $15, visit $400/20 cores, assay $20 [S via ../mrv]
PROG = 600*173.47+2*2080*93.65        # ../mrv programme cost
def mon(D, Q, u=.2, z=.5244, fee=.25):
    """sampling on both arms, N points per arm; z x error of $5/t is forfeited"""
    best = None
    for i in range(20, 700):
        N = 10**(i/100)
        e = math.sqrt(u*u+(sdT**2+sdC**2)/N/D**2)
        c = 2*N*SAMPLE/Q + 5*min(1, z*e)
        if best is None or c < best[0]: best = (c, N, 2*N*SAMPLE/Q)
    return best[0]+PROG/Q+fee, best[1], best[2]
MRV = {}
for D in (.1, .5, MESO_MID, 2, 2.47, D_FIELD):
    n20 = (1.2816*math.hypot(sdT, sdC)/(.2*D))**2          # Gold Standard precision: 20% at one-tailed 90%
    r = [mon(D, q)[0] for q in (1e5, 1e6)]
    MRV[D] = r[1]
    print(f"  {D:4.2f} t/ha: ${r[0]:.1f} at 100 kt/y, ${r[1]:.1f} at 1 Mt/y; points per arm for +/-20%: {n20:,.0f} = ${2*n20*SAMPLE/1e5:.1f}/t at 100 kt/y, ${2*n20*SAMPLE/1e6:.2f} at 1 Mt/y")

head("5b. Sensitivity: Gold Standard deducts the 90 % half-width (z = 1.645), not z = 0.52")
for D in (.5, MESO_MID, 2.47, D_FIELD):
    print(f"  {D:4.2f} t/ha: ${mon(D,1e6,z=1.645)[0]:.1f}/t at 1 Mt/y against ${MRV[D]:.1f}")

# ------------------------------------------------------------------ 6. cost
head("6. Cost, $ per net tonne, 1 Mt/y programme")
PAY = 10/ACRE + .1*3/ACRE             # $10 per treated acre plus $3 on a 10% control area [S, company page]
CASES = {  # inoculant, farmer, staff ($/ha), overhead, net factor
    "documented": (9.10/ACRE, PAY, 2.0, .15, NF["worst"]),   # price of a comparable blend [S]
    "central":    (9.10/ACRE, PAY, 2.0, .15, NF["central"]),
    "best":       (2.00/ACRE, 3/ACRE, 1.0, .10, NF["best"]), # $2 inoculant [A], near $2.20 legume inoculant [S]; $3/acre access payment [S price, A use]
    "stacked":    (0.50/ACRE, 0.0, 0.3, .10, NF["best"])}    # [A]
def cost(case, D):
    i, p, s, oh, nf = CASES[case]
    m = MRV.get(D) or mon(D, 1e6)[0]
    return ((i+p+s)/D+m)*(1+oh)/nf
def threshold(case):
    lo, hi = .05, 500
    for _ in range(60):
        mid = (lo*hi)**.5
        i, p, s, oh, nf = CASES[case]
        c = ((i+p+s)/mid+mon(mid, 1e6)[0])*(1+oh)/nf
        lo, hi = (mid, hi) if c > 5 else (lo, mid)
    return hi if hi < 499 else None
RU = (.1, .5, MESO_MID, 2.47, D_FIELD)
print("t CO2/ha/y   " + " ".join(f"{r:8.2f}" for r in RU) + "   uptake needed for $5")
TAB = {}
for c in CASES:
    TAB[c] = [cost(c, r) for r in RU]; th = threshold(c)
    print(f"{c:12s} " + " ".join(f"{x:8.1f}" for x in TAB[c]) + f"   {th:.1f}" if th else f"{c:12s} " + " ".join(f"{x:8.1f}" for x in TAB[c]) + "   never")
    print(f"             per hectare ${sum(CASES[c][:3]):.1f}")
print(f"farmer payment alone ${PAY:.1f}/ha: " + ", ".join(f"${PAY/r:.1f}/t at {r:.2f}" for r in (.5, MESO_MID, 2.47, D_FIELD)))
print(f"stacked with the Puro fee (EUR 0.90 x 1.13) in place of $0.25, at the field claim: ${((CASES['stacked'][0]+.3)/D_FIELD+mon(D_FIELD,1e6,fee=1.02)[0])*1.1/.95:.1f}")
for nm, fee in (("Puro EUR 0.90", 1.02), ("Isometric $3, auditor included", 3-600*173.47/1e6)):
    i, p, st, oh, nf = CASES["best"]
    print(f"best case with {nm}: " + ", ".join(f"${((i+p+st)/r+mon(r,1e6,fee=fee)[0])*(1+oh)/nf:.1f} at {r:.2f}" for r in (2.47, D_FIELD)))
for y, tn, ac in ((2022, 23807, 25000), (2023, 95466, 50000)):
    print(f"company tonnes {y}: {tn} on {ac} acres [U acreage] = {tn/ac/ACRE:.2f} t/ha")
print("company tonnes 2022-2024:", 23807+95466+131624)

# ------------------------------------------------------------------ 7. test design
head("7. Decisive test")
def npts(D): return (1.96+.8416)**2*(sdT**2+sdC**2)/D**2
for D in (.5, 1, 2, D_FIELD): print(f"  points per arm, 80% power, 5% two-sided, {D:.1f} t/ha: {npts(D):,.0f}")
A = dict(columns_and_growth=60, extraction_and_leachate=90, isotopes=60, mineralogy=30, staff=160)          # $k [A]
B = dict(strips_8_fields=80, cores_to_1m=8*2*12*2*3*75/1e3, isotopes=100, lysimeters=120, staff=300, analysis=60)
print(f"stage A blinded closed columns ${sum(A.values())}k; stage B 8 split fields, two seasons ${sum(B.values()):.0f}k [A]")
for ha, D in ((1e8, .5), (1e8, 2.47)): print(f"scale: {ha/1e6:.0f} Mha at {D} t/ha = {ha*D/1e6:.0f} Mt/y")

# ------------------------------------------------------------------ outputs
L = [["route","variant","evidence_class","basis_year","gross_cost_usd_per_t","net_factor","net_cost_usd_per_net_t","lowest_credible_usd_per_net_t","durability_class","scale_mt_per_yr_at_that_cost","items_included","items_missing","binding_constraint","source_keys","tag"]]
inc = "inoculant; farmer payment; staff; sampling; levy; forfeited uncertain tonnes; overhead"
mis = "research and strain development; proof of cation source; buffer pool"
names = {"documented":"documented-worst prices","central":"central","best":"best-defensible","stacked":"STACKED best case, not evidence"}
for c in CASES:
    for r, x in zip(RU, TAB[c]):
        ev = {RU[0]:"assumed uptake",RU[1]:"uptake at top of x6-10 on background, AI estimate",RU[2]:"uptake from seller-funded mesocosm preprint",RU[3]:"low end of company-stated range",RU[4]:"uptake is authors' upper limit, seller-funded field trial"}[r]
        nf = CASES[c][4]
        L.append(["microbial", f"{names[c]}, true uptake {r:.2f} t CO2/ha/y", ev, 2025, f"{x*nf:.1f}", nf, f"{x:.1f}", "", "A if silicate-sourced; otherwise not removal", "1 (programme size assumed)", inc, mis, "true net uptake per hectare, not established", "timmermann2025; lawrence2026; andes_signup; unl2026; mrv note", "D on S, A" ])
w("ledger.csv", L)
S = [["key","url","what_was_read","date_opened","status"]]
def s(*a): S.append([a[0], a[1], a[2], "2026-12-31", a[3] if len(a) > 3 else "opened"])
s("timmermann2025","https://doi.org/10.1111/gcb.70216","full text via PubMed Central PMC12046632; methods 2.5-2.9, results 3.2-3.3, section 4, conflicts. Supplement not read")
s("yang2026","https://doi.org/10.1111/gcb.70705","full text via PMC12811823; results 3.1-3.3 and conflicts")
s("lawrence2026","https://doi.org/10.70212/cdrxiv.2026464.v3","full preprint text, sections 2-5, competing interests")
s("lawrence2026_supp","https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4145/egusphere-2026-4145-CC1-supplement.pdf","Tables S1-S3")
s("lawrence2026_reviews","https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4145/","four referee reports; author replies AC2, AC3")
s("niron2024","https://doi.org/10.1111/gcb.17511","abstract only (PubMed)")
s("goldstandard2026","https://globalgoals.goldstandard.org/standards/458_v1.0_PAA-M400-04_Microbial-Carbon-di-oxide-Mineralisation.pdf","sections 2, 7, 11, 12, 14, 15")
s("andes_ab1305","https://gonzalo-fuenzalida-tr49.squarespace.com/california-ab1305-disclosures","company disclosure: annual tonnes, own registry, verifier")
s("andes_signup","https://gonzalo-fuenzalida-tr49.squarespace.com/signup","company grower terms: $10 and $3 per acre")
s("andes_conf","https://gonzalo-fuenzalida-tr49.squarespace.com/scientific-conferences","company summary: 300 fields, x7 and x10 model rates")
s("klimate","https://klimate.co/project/andes-microbial-carbon-mineralization","reseller page: 50,000 acres")
s("newatlas2023","https://newatlas.com/environment/andes-microbes-farmers-fields-carbon-sequestration/","company claim of 1-3 t per acre per season")
s("palandri2004","https://pubs.usgs.gov/of/2004/1068/pdf/OFR_2004_1068.pdf","Tables 13, 15, 27")
s("wild2022","https://www.nature.com/articles/s41529-022-00312-7","review: biological weathering enhancement factors")
s("neon_wood","https://data.neonscience.org/api/v0/documents/WOOD_PedonDescription","Stutsman County soil descriptions, 2015: carbonate depths (grassland and wetland, not cropland)")
s("kanzaki2023","https://doi.org/10.1093/pnasnexus/pgad059","abstract only (PubMed)")
s("unl_drybean","https://cropwatch.unl.edu/using-rhizobium-inoculant-dry-edible-beans/","Exceed legume inoculant $2.20/acre in 2025")
s("timmermann2025_supp","https://pmc.ncbi.nlm.nih.gov/articles/instance/12046632/bin/GCB-31-e70216-s001.pdf","download gate; Europe PMC supplement API returned 500; baseline carbonate by field not read","could_not_open")
s("unl2026","https://cropwatch.unl.edu/cutting-seed-treatment-costs-midwest-soybean/","biological seed treatment cost $9.00-9.20/acre")
s("usgs_white2001","https://www.usgs.gov/publications/differential-rates-feldspar-weathering-granitic-regoliths","403; field feldspar rates seen in search result only","could_not_open")
s("hartmann2009","https://epic2-clone.awi.de/20640/1/Har2009d.pdf","timed out; 2 t C/km2/y seen in search result only","could_not_open")
s("verra_m0265","https://verra.org/methodologies/methodology-for-microbial-carbon-mineralization-mcm/","403; 'under development' seen in search result only","could_not_open")
s("zenodo_mesocosm","https://doi.org/10.5281/zenodo.18420180","403; dataset cited in the preprint","could_not_open")
s("farmprogress2023","https://farmprogress.com/technology/bio-based-technology-offers-carbon-opportunity","403; 25,000 acres in 2022 and 50,000 in 2023 seen in search result only","could_not_open")
s("osd_barnes","https://soilseries.sc.egov.usda.gov/OSD_Docs/B/BARNES.html","timed out","could_not_open")
s("andes_registry","https://registry.andes.bio/","page needs scripts; no records read","could_not_open")
s("agweb_inoculant","https://www.agweb.com/news/crops/crop-production/bacteria-give-beans-boost","$2-4 per acre inoculant in search result; related AgWeb page returned 403","could_not_open")
w("sources.csv", S)
