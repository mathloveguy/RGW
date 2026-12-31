#!/usr/bin/env python3
"""Expected-$20 sweep: design envelope, candidate screen, four priced cases.
Standard library only, no network, deterministic. AI desk calculation."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
CRF = 0.075          # A, study convention (yearly charge on capital)
OH = 1.10            # A, overhead, insurance, closure on all lines
BBL = 0.158987       # m3 per barrel
CO2C = 44.01/12.011

def sig(x, n=3):
    if x is None: return ""
    if x == math.inf: return "no removal"
    if x == 0: return "0"
    d = n-1-int(math.floor(math.log10(abs(x))))
    v = round(x, d)
    return str(int(v)) if d <= 0 else f"{v:.{d}f}"

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---------------------------------------------------------------- A. envelope
# In-place (soil-sampling) monitoring + registry, central, from replication/ancillary/frozen.csv [N]:
# registry fee 5.54 / 2.18, sampling 2.82 / 2.82, modelling-staff-audit program 6.00 / 1.00 at 100 kt / 1 Mt.
MRV100, MRV1000 = 14.36, 6.00
FEE100, FEE1000 = 5.54, 2.18   # N: cost of issuing a credit (Isometric's share also buys its verification)
EMRV100, EMRV1000 = 18.5, 9.76  # N: the expected-cost note's expected value of the same lines, fee included
NET = 0.90           # A, net tonnes per gross tonne
ROOM = 20*NET/OH     # D: what all lines before overhead may cost per gross tonne
B1, B01, F1, F01 = ROOM-MRV1000, ROOM-MRV100, ROOM-(MRV1000-FEE1000), ROOM-(MRV100-FEE100)
POWER = 0.067        # N, $/kWh central of the ancillary rebuild
HAUL0 = 1.31         # N, $/t in-pit loading and haul (replication/slag)
TKM_LO, TKM_HI = 2.336/1.609344/22*2, 0.336  # N: replication/slag script ($0.132/t-km); Vienne preprint via replication/riverfines
SWD = 0.60/BBL       # S, $0.6/bbl fee giving 10% IRR on a 20,000 bbl/d disposal well
def water(b, h): return b/(9.81*h/3600/0.75*POWER)
def cell(v): return sig(v) if v > 0 else "none"
env = []
def E(line, unit, f, tag, note): env.append([line, unit] + [cell(f(b)) for b in (B1, B01, F1, F01)] + [tag, note])
env.append(["Monitoring and registry (already spent), at central monitoring costs", "$/gross t", sig(MRV1000), sig(MRV100), sig(MRV1000-FEE1000), sig(MRV100-FEE100), "N", "replication/ancillary/frozen.csv d_inplace_total, central, scales 1Mt and 100kt; last two columns drop the registry fee and keep sampling, staff and audits"])
env.append(["of which registry fee", "$/gross t", sig(FEE1000), sig(FEE100), "0", "0", "N", "frozen.csv d_inplace_registry_fee"])
E("Left for everything else, at central monitoring costs", "$/gross t", lambda b: b, "D", "20 x 0.90 / 1.10 minus the two rows above (replication/ancillary/frozen.csv)")
FE1000, FE100 = (1.08+2.18+3.00)/3, (4.80+5.54+6.00)/3  # D on N: mean of frozen.csv d_inplace_registry_fee low, central, high
env.append(["Left for everything else, at expected monitoring costs", "$/gross t", cell(ROOM-EMRV1000), cell(ROOM-EMRV100), cell(ROOM-EMRV1000+FE1000), cell(ROOM-EMRV100+FE100), "D on N", "20 x 0.90 / 1.10 minus expected/results.csv expected_usd_per_net_t, rows inp1 (9.76) and inp01 (18.5); no-fee columns add back the mean fee from replication/ancillary/frozen.csv. The expected note's own 1.5 at 100 kt is 20 - 18.5, with net factor 1 and no added overhead"])
E("Capital if nothing else is bought", "$ per t handled a year", lambda b: b/CRF, "D", "7.5% a year")
E("Electricity at $67/MWh if nothing else is bought", "kWh/t", lambda b: b/0.067, "D", "")
E("Electricity at $30/MWh if nothing else is bought", "kWh/t", lambda b: b/0.030, "D", "")
E("Staff at $100,000 a person-year", "t CO2 per person-year, minimum", lambda b: 1e5/b, "D on A", "")
for flux, nm in ((5, "50 t/ha/y, tilled waste"), (12, "120 t/ha/y, open pond"), (40, "400 t/ha/y, wetted film")):
    E(f"Contact surface at {flux} kg CO2/m2/y ({nm})", "$/m2 installed", lambda b, q=flux: b*q/1000/(CRF+0.03), "D on A", "7.5% capital + 3% upkeep a year")
for km in (0, 20, 100):
    for tkm, nm in ((TKM_LO, "0.132"), (TKM_HI, "0.336")):
        if km == 0 and tkm == TKM_HI: continue
        E(f"Solids moved, {km} km by truck" + (f" at ${nm}/t-km" if km else ""), "kg CO2 per t moved, minimum", lambda b, k=km, r=tkm: 1000*(HAUL0+r*k)/b, "D on N", "$1.31/t loading and pit haul plus the truck rate")
for h in (2, 10):
    E(f"Water lifted {h} m", "m3 per t CO2, maximum", lambda b, q=h: water(b, q), "D on N", "75% pump efficiency, power only")
E("Liquid or slurry down a disposal well", "kg CO2 per m3, minimum", lambda b: 1000*SWD/b, "D on S", "$0.60 per barrel = $3.77/m3, wells built and run")
E("Bought base or nutrient", "$/t CO2, maximum", lambda b: b, "D", "quicklime is 196 [N]")
E("Total the project may spend per t if the effect has a 50% chance of being nil", "$/net t", lambda b: 10.0, "D", "cost is spent either way")
# compress and inject: the 17.31 chain already holds overhead, decommissioning and storage monitoring
INJ = 20*NET - 17.31; REG1 = 1.02   # N: lowest frozen chain and lowest frozen registry fee at 1 Mt
env.append(["Left for capture after compressing and injecting gas", "$/gross t", cell(INJ-REG1), "none", sig(INJ), "none", "D on N", "lowest frozen chain 17.3 at 1 Mt/y (59 at 100 kt/y); central chain 29.6 leaves nothing"])
write("envelope.csv", ["line", "unit", "with_fee_1_Mt_per_y", "with_fee_100_kt_per_y", "no_fee_1_Mt_per_y", "no_fee_100_kt_per_y", "tag", "note"], env)

# -------------------------------------------------------------- B, C. screen
def mrv(t):  # central in-place monitoring curve [D on N]
    return 5.54+0.882e6/t if t < 1e5 else MRV100*(t/1e5)**(-0.379)
M = {"A": "destroyed or wasted alkalinity", "B": "biogenic carbon already collected", "C": "material swap in a paid operation",
     "D": "existing water bodies and flows", "E": "self-reacting geology", "F": "biology with mineral or deep storage"}
# id, mech, name, unit t/y, handling+other $/gross t, net factor, supply Mt/y, class, field?, reason, basis
C = [
 (1,"B","Fermentation CO2 dissolved in brine that disposal wells already take (Kansas)",9e4,37,.88,"0.09 at one site; about 4 if all Kansas Arbuckle water","A","dissolved injection yes (Iceland); this setting no","FAILS: one site takes under 100 kt/y; compression stays","priced below"),
 (2,"B","Distillery stillage (vinasse) down deep wells",6e4,58,.78,"0.06 one region; 0.2 all Jalisco","A","one furfural-waste well, which leaked upward","FAILS: about 0.1 t CO2 per m3, against 0.36 needed","priced below"),
 (3,"B","Sewage sludge slurried into deep wells",3e4,80,.93,"0.03 at Los Angeles","A","yes: two operating sites","FAILS: dilution water multiplies the well bill; small unit","priced below"),
 (4,"B","Manure slurry down existing disposal wells",3e4,75,.90,"not established","A","mixed feed at Hutchinson only","FAILS: about 0.07 t CO2 per t at 5% solids","3.77/m3 + 1.5 pumping over 0.07 [D on A]"),
 (5,"B","Palm-oil mill effluent down wells",1.5e4,75,.90,"about 8 in Indonesia on paper (121.5 million m3 [U])","A","no","FAILS: a mill is about 15 kt/y, so checking alone is $64","0.07 t CO2/m3 [A]"),
 (6,"B","Olive-mill wastewater instead of evaporation ponds",3e3,40,.90,"not established","A","no","FAILS: seasonal mills of a few kt/y","0.14 t CO2/m3 [A]"),
 (7,"B","Storm debris put in an existing landfill instead of burned",1.5e5,33,.75,"0.1-0.2 in a storm year, assumed","B","landfill wood dug up in Australia","FAILS: weight of wet wood, methane from branches; class B","priced below"),
 (8,"B","Construction wood to a dry landfill instead of boiler or mulch",1e5,16,.45,"small: much US building wood is already landfilled [U]","B","yes (excavations)","FAILS: the boiler burns gas instead; landfilled wood is baseline","$22/t over 1.6 t/t [A]; displaced heat costs half [A]"),
 (9,"B","Biogas-upgrading CO2 into a neighbour's existing well",2e4,60,.88,"not established","A","no","FAILS: 5-50 kt/y units; compression alone about $47 at 100 kt [N]","[N, A]"),
 (10,"B","Water hyacinth and other harvested weeds injected or sunk",1e4,150,.80,"not established","A or B","no","FAILS: about 0.07 t CO2 per wet tonne, so $20 allows about $1","harvest $10/wet t [A]"),
 (11,"B","Driftwood already lifted from reservoirs, buried on site",5e3,40,.65,"not established","B","one buried log","FAILS: a dam yields too little to verify","[A]"),
 (12,"B","Beet pulp, filter cake, bagasse surplus into wells",3e4,70,.85,"not established","A","no","FAILS: sold as feed, soil improver or fuel, so it must be bought","[A]"),
 (13,"A","Restart denitrification so nitrified sewage recovers alkalinity",1e4,80,.60,"0.01 per million people","A","alkalinity recovery is routine; uptake not measured","FAILS: nitrate discharged would regain it downstream anyway","2.7 kg CO2 per kg N [D]; $0.2/kg N [A]"),
 (14,"A","Stop acid dosing of cooling-tower or desalination feed water",1e4,None,0,"0","none","not needed","NOT REMOVAL: the acid destroys bicarbonate, so ending it avoids a release","replication/effluent table [N]"),
 (15,"A","Lime-softened drinking water recarbonated by air, not bought gas",1e4,None,0,"0","none","not needed","NOT REMOVAL: by-product gas would be vented instead (dropped before; reason holds)","redteam2/industrial [N]"),
 (16,"C","Steel slag instead of soil as landfill daily cover",3e4,75,.85,"not established","A","laboratory and test plots","FAILS: about 40 kg CO2 per t slag; at 100 kg/t it would still need free slag","$3/t extra [A]"),
 (17,"C","Slag instead of sand or rock in dredged-spoil dikes and caps",5e4,110,.90,"not established","A","no","FAILS: 15% reacts in ten years [N], so about 45 kg/t","$5/t extra [A]"),
 (18,"C","Olivine or slag grit instead of road sand in winter",2e4,250,.80,"not established","A","no","FAILS: premium $20/t over about 80 kg/t in decades","[A]"),
 (19,"D","Fertilizing a pit lake that keeps its bottom water",6e2,60,.60,"0.0006 per lake","B, unproven","fertilized since 2001 for metals; carbon not reported","FAILS: 1-2 km2 of water cannot carry the checking cost","100 g C/m2/y [A]"),
 (20,"D","Organic waste into sulfate-rich pit lakes to make alkalinity",2e3,120,.50,"not established","A if sulfide stays","metal removal only","FAILS: first neutralizes the lake's own acid; tiny","[A]"),
 (21,"D","Rock-filled beds in irrigation canals or tailraces",5e4,110,.80,"not established","A","no","FAILS: rock must be brought and mostly stays unreacted","$20/t over 180 kg/t [A]"),
 (22,"E","More flow from natural hyperalkaline springs",1e4,150,.90,"natural uptake 0.01-0.1 in all Oman [U]","A","natural rate only","FAILS: existing flow is baseline; new flow needs wells","[A]"),
 (23,"E","Mine dewatering water sprayed over magnesium-rich waste rock",1e4,400,.90,"not established","A","streams only","FAILS: 1-3 mmol/L per pass is 44-130 g CO2/m3","$0.05/m3 spreading [A], 1-3 mmol/L [A on N]"),
 (24,"F","Microbes that make carbonate in tailings ponds",3e4,90,.85,"not established","A","none at a mine","FAILS: needs calcium or magnesium the pond lacks; no field gain (tailings enzyme case [N])","[A]"),
 (25,"B","Added by check: city tree and yard wood to a landfill instead of mulch or compost",3e4,33,.75,"not established","B","landfill wood dug up in Australia","FAILS: as storm wood, but steady and smaller","as candidate 7 [A]"),
 (26,"B","Added by check: biogenic CO2 added to an existing acid-gas injection well",3e4,55,.88,"not established","A","acid-gas wells operate; no added biogenic CO2","FAILS: compression about $47 at 100 kt [N] plus pipe","47 + 8 pipe [N, A]"),
 (27,"B","Added by check: paper-mill sludge slurried down wells",3e4,69,.90,"not established","A","no","FAILS: four parts water per part sludge; 0.35 t CO2 per t","4 x 3.77 + 9 over 0.35 [A]"),
]
rows, screen = [], {}
for i, m, nm, t, h, nf, sup, cl, fld, why, basis in C:
    mv = mrv(t)
    cost = None if h is None else (h+mv)*OH/nf
    screen[i] = cost
    rows.append([i, M[m], nm, int(t), "" if h is None else h, "" if h is None else sig(mv, 3), nf if nf else "0", "not removal" if cost is None else sig(cost, 2), sup, cl, fld, why, basis, "D on A" if i not in (1,2,3,7) else "D on S, N, A", "not removal" if h is None else sig(h*OH/nf, 2)])
write("candidates.csv", ["id","mechanism","candidate","unit_t_per_y","handling_and_other_usd_per_gross_t","verification_usd_per_gross_t","net_factor","rough_central_usd_per_net_t","supply_mt_per_y","class","field_measurement","verdict","basis","tag","central_usd_if_monitoring_were_free"], rows)

# ------------------------------------------------------- D. four priced cases
def tri(lo, mode, hi): return (lo, mode, hi)
# (low, mode, high); 'good' says which end is favorable: -1 low, +1 high
A = {"water_Mm3":(tri(2.2,2.8,3.0),1,"S: two city wells took 28.13 Mm3 in 10 years"),
     "load_kg_m3":(tri(25,38,50),1,"S: 46 in a published case; lower for part filling [A]"),
     "uptime":(tri(.75,.88,.95),1,"A"),
     "compress":(tri(21,35,53),-1,"S/N: low = Kansas study 20.7 (2025 dollars); high = rebuilt note high at 100 kt; mode between the two central figures 20.7 and 46.5"),
     "low_pressure":(tri(.70,.80,.95),-1,"A: about 2.5-6 MPa instead of 15"),
     "pipe_M":(tri(.6,1.0,1.9),-1,"D on N: 9.7 per t at 100 kt and 50 km"),
     "well_cap_M":(tri(4,9,20),-1,"A: acid-proof tubing, mixing, spare well"),
     "well_om_M":(tri(.3,.6,1.2),-1,"A"),
     "mrv_M":(tri(.4,.7,1.3),-1,"N: metered site 0.67"), "fee":(tri(4.8,5.5,6.0),-1,"N"),
     "net":(tri(.85,.90,.93),1,"N")}
V = {"vol_Mm3":(tri(.627,.878,1.076),1,"S: Valles region minimum, mean, maximum"),
     "share":(tri(.40,.65,.90),1,"A: distilleries that join"),
     "load":(tri(55,95,200),1,"D on S: COD 42-100 g/L, BOD mean 119 g/L"),
     "net":(tri(.60,.78,.90),1,"A: biogas and field use displaced, some carbon would stay in soil"),
     "well":(tri(2.5,4.5,8.0),-1,"S: 3.77 for salt water; filtering and acid extra [A]"),
     "gather":(tri(.3,.8,2.0),-1,"A: plants lie within about 5 km [S]"),
     "mrv_M":(tri(.4,.7,1.2),-1,"N"), "fee":(tri(4.8,5.5,6.0),-1,"N")}
S = {"cake_kt":(tri(80,104,104),1,"S: 400 short tons a day allowed, 85 already injected"),
     "yield":(tri(.20,.28,.34),1,"S: 47/157 and 79/230 at Hutchinson are the top; digested cake lower [A]"),
     "net":(tri(.85,.93,.98),1,"A: fertilizer replaced"),
     "dil":(tri(2.0,4.0,5.5),-1,"D on S: about 5.5 m3 per t cake at Los Angeles"),
     "well":(tri(1.9,3.77,6.3),-1,"S: $0.3-1.0 per barrel"),
     "solids":(tri(4,9,20),-1,"A"),
     "mrv_M":(tri(.4,.7,1.2),-1,"N"), "fee":(tri(4.8,5.5,6.0),-1,"N")}
W = {"wet_kt":(tri(100,250,600),1,"A: one regional programme"),
     "dry":(tri(.50,.60,.75),1,"A"),
     "loss":(tri(.014,.07,.22),-1,"S/N: 1.4% proposed for landfill wood; branches 14% mean"),
     "ox":(tri(0,.1,.36),1,"N"),
     "base":(tri(.05,.12,.30),-1,"A: would have been landfilled or kept anyway"),
     "place":(tri(12,22,40),-1,"A: full landfill cost, not the gate fee"),
     "haul":(tri(0,4,12),-1,"A: distance beyond the trip already paid"),
     "mrv_M":(tri(.5,1.0,2.0),-1,"N/A"), "fee":(tri(3.0,4.0,6.0),-1,"N")}
def fA(x, extra=0.0):
    g = x["water_Mm3"]*1e6*x["load_kg_m3"]/1000*x["uptime"]
    c = g*(x["compress"]*x["low_pressure"]+x["fee"])+1e6*(x["pipe_M"]+CRF*x["well_cap_M"]+x["well_om_M"]+x["mrv_M"]+extra)
    return c*OH, g*x["net"]
def fV(x):
    v = x["vol_Mm3"]*1e6*x["share"]; g = v*x["load"]/1000
    return (v*(x["well"]+x["gather"])+1e6*x["mrv_M"]+g*x["fee"])*OH, g*x["net"]
def fS(x):
    k = x["cake_kt"]*1e3; g = k*x["yield"]
    return (k*(x["dil"]*x["well"]+x["solids"])+1e6*x["mrv_M"]+g*x["fee"])*OH, g*x["net"]
def fW(x):
    k = x["wet_kt"]*1e3; g = k*x["dry"]*0.49*CO2C
    n = g*(1-x["loss"]-x["base"]-0.5*x["loss"]*(16.04/12.011)*27.9/CO2C*(1-x["ox"]))-k*0.01
    return (k*(x["place"]+x["haul"])+1e6*x["mrv_M"]+max(n,0)*x["fee"])*OH, n
def point(P, which):
    o = {}
    for k, (t, good, _) in P.items():
        o[k] = t[1] if which == "central" else (t[2] if (good > 0) == (which == "best") else t[0])
    return o
N = 200000
STUDY = 0.5e6*CRF     # N: a refused permit costs $0.5M of study money (expected note)
def run(sampler):
    rng = random.Random(20261231); tc = tn = 0.0; cs = []; bc = bn = 0.0
    for _ in range(N):
        c, n, built = sampler(rng)
        tc += c; tn += n
        if built: bc += c; bn += n
        cs.append(c/n if n > 0 else math.inf)
    cs.sort(); q = lambda p: cs[int(p*(N-1))]
    sh = lambda v: sum(1 for a in cs if a <= v)/N
    return dict(exp=tc/tn, med=q(.5), p10=q(.1), p90=q(.9), none=sum(1 for a in cs if a == math.inf)/N,
                s20=sh(20), s50=sh(50), s100=sh(100), tonnes=tn/N, built=bc/bn)
def draw(P, r): return {k: r.triangular(t[0], t[2], t[1]) for k, (t, _, _) in P.items()}
def sA(r):
    u = r.random(); x = draw(A, r)
    if u < .40: return STUDY, 0.0, False                 # refused or city declines
    extra = 0.0 if u < .55 else r.triangular(1.0, 4.0, 2.0)  # 45 of 60: storage-well (Class VI) terms, 40 CFR 144.6(f), 146.81(c)
    c, n = fA(x, extra); return c, n, True
def sV(r):
    u = r.random(); v = r.random(); x = draw(V, r); test = r.triangular(3, 10, 5)*1e6*CRF
    if u < .50: return STUDY, 0.0, False                 # consent refused
    if u < .80: return STUDY+test, 0.0, False            # test well finds no suitable rock
    c, n = fV(x)
    return (c+test, n*(.4 if v < .2 else 1.0), True)     # 20%: leakage closes it early
def sS(r):
    u = r.random(); v = r.random(); x = draw(S, r)
    if u < .25: return STUDY, 0.0, False                 # expansion refused
    if u < .55: x["cake_kt"] *= .5                       # half granted
    c, n = fS(x); return c, n*(.6 if v < .10 else 1.0), True  # 10%: methane drawn off and burned
def sW(r):
    x = draw(W, r)
    if r.random() < .15: return STUDY, 0.0, False        # landfill space or rules refuse it
    c, n = fW(x); return c, n, True
cases = [("A_dissolved_brine","Fermentation CO2 in Hutchinson disposal water",A,fA,sA,"A"),
         ("B_vinasse","Tequila stillage down wells, Valles region",V,fV,sV,"A"),
         ("C_sludge","Los Angeles sludge, 85 to 400 short tons a day",S,fS,sS,"A"),
         ("D_storm_wood","Storm wood in existing landfills",W,fW,sW,"B")]
res, inp, led, out = [], [], [], {}
SRC = {"A_dissolved_brine":"newell;pw2021;ickan;lyons;carey","B_vinasse":"tequila;usgs76;thunder","C_sludge":"cao26;la_epa;esgdive;ap;thunder;labpw","D_storm_wood":"rune;crs"}
MISS = {"A_dissolved_brine":"biogenic point source, not direct air capture; adds to no air-capture supply; consent of the city that owns the wells; well class ruling; corrosion test; farm and fuel-chain emissions stay with the ethanol; buying the CO2 if it is already sold",
        "B_vinasse":"no receiving rock shown in volcanic Jalisco; consent; loss of water and potassium to fields",
        "C_sludge":"SUPERSEDED by slurry_e20: contract injection and upkeep fees left out, storage class unproven; land-applied nutrients lost to the city farm",
        "D_storm_wood":"no named landfill; decay of storm branches unmeasured; yearly supply irregular"}
BIND = {"A_dissolved_brine":"compression at under 100 kt/y","B_vinasse":"carbon per m3 and finding rock","C_sludge":"dilution water and small unit","D_storm_wood":"placing wet wood; methane"}
HAVE = "all lines in results.csv: handling, wells or placing, energy, monitoring, registry, overhead 10%, refused-permit study money (expected rows only)"
for key, nm, P, f, s, cl in cases:
    pt = {}
    for w in ("worst", "central", "best"):
        c, n = f(point(P, w)); pt[w] = (c/n if n > 0 else math.inf, n)
    r = run(s); out[key] = (pt, r)
    res.append([key, nm, cl]+[sig(pt[w][0]) for w in ("worst","central","best")]+[sig(r["exp"]), sig(r["built"]), sig(r["med"]), sig(r["p10"]), sig(r["p90"])]+[f'{100*r[k]:.0f}%' if r[k] >= .01 or r[k] == 0 else "under 1%" for k in ("none","s20","s50","s100")]+[sig(r["tonnes"]/1000), sig(pt["central"][1]/1000)])
    for k, (t, _, src) in P.items(): inp.append([key, k, *t, "unknown" , src])
    tagb = " (class B)" if cl == "B" else ""
    for w in ("worst","central","best"):
        miss = MISS[key]
        if pt[w][0] != math.inf and pt[w][0] <= 20: miss = "ASSUMES every input at its favorable end, permission granted, placing $12 per wet tonne and no added haul; no documented landfill or site; " + miss
        led.append(["sweep_e20", f"{nm}, {'documented-worst' if w=='worst' else w}{tagb}", "AI calculation", 2025, "", "", sig(pt[w][0]) if pt[w][0] != math.inf else "", sig(pt["best"][0]), cl, sig(pt[w][1]/1e6) if pt[w][0] != math.inf else "", HAVE, miss, BIND[key], SRC[key], "D on S, N, A"])
    led.append(["sweep_e20", f"expected (E20): {nm}{tagb}", "AI simulation, 200,000 draws", 2025, "", "", sig(r["exp"]), "" if r["p10"] == math.inf else sig(r["p10"]), cl, sig(r["tonnes"]/1e6), HAVE, MISS[key], BIND[key], SRC[key], "D on S, N, A"])
write("results.csv", ["case","deployment","class","documented_worst","central","best","expected","expected_if_built","median","p10","p90","no_removal","le20","le50","le100","expected_kt_per_y","central_kt_per_y_if_built"], res)
write("inputs.csv", ["case","input","low","mode","high","kind","source"], inp)

# ------------------------------------------- E. what a passing route looks like
comb = []
def add(n, spec, val, note): comb.append([n, spec, sig(val), note])
def thick(kg, T, m=SWD, solids=0.0): return (1000*(m+solids)/kg+mrv(T))*OH/.95
add("thick organic slurry, 1 Mt/y hub","300 kg CO2/m3, $3.77/m3, nothing for solids or haul", thick(300,1e6), "SUPERSEDED 1 Jan 2027 (liquid-only well cost); PAPER CASE")
add("same with solids handling","as above plus $4/m3", thick(300,1e6,solids=4), "SUPERSEDED 1 Jan 2027 (liquid-only well cost); PAPER CASE")
add("same at 100 kt/y","300 kg CO2/m3, $3.77/m3", thick(300,1e5), "SUPERSEDED 1 Jan 2027 (liquid-only well cost); PAPER CASE")
for lab, m in (("lowest cavern fee",20.1),("lowest slurry-injection fee",50.2),("highest slurry-injection fee",105),("highest cavern fee",151)):  # N, slurry_e20/fees.csv
    add(f"thick organic slurry, 1 Mt/y hub, {lab}", f"300 kg CO2/m3, ${m}/m3 (2005-06 fee in 2025 $), nothing for haul", thick(300,1e6,m=m), "PAPER CASE; replaces the liquid-only rows")
add("needed carbon content for $20 at 1 Mt/y, kg CO2/m3","$3.77/m3, no solids cost", 1000*SWD/(20*.95/OH-mrv(1e6)), "threshold")
add("needed carbon content for $20 at 1 Mt/y with $4/m3 solids cost","$7.77/m3", 1000*(SWD+4)/(20*.95/OH-mrv(1e6)), "threshold")
add("dissolved CO2, 1 Mt/y at one well field","compression 0.8 x 19.1, pipe 1.2, wells 2, monitoring 6 [N, A]", (.8*19.06+1.16+2+6)*OH/.9, "PAPER CASE")
write("passing_routes.csv", ["combination","specification","usd_per_net_t_or_value","note"], comb)

AF = {k: t[1] for k, (t, _, _) in A.items()}
fig = [["disposal well cost, $/m3", sig(SWD), "0.60/bbl [S]"],
 ["CO2 needed per m3 at 1 Mt/y, kg", sig(1000*SWD/B1), "D"], ["same without registry fee", sig(1000*SWD/F1), "D"],
 ["distillery waste, kg CO2/m3", "95", "COD 70 g/L x 44/32 [U input, D]"], ["Los Angeles slurry as injected, kg CO2/m3", sig(1000*0.34*165600/908000), "0.34 t/t x 165,600 t cake in 908,000 m3 (240 million gallons, five years assumed)"],
 ["slurry volume per tonne cake at Los Angeles, m3", sig(908000/165600), "D on S, A"],
 ["Kansas removal per tonne waste", sig(79/230), "79,000 of 230,000 t [S]"],
 ["Hutchinson water, million m3 a year", sig(28.133706/10), "S"], ["Hutchinson effluent dissolved solids, ppm", "1780", "S Newell, City of Hutchinson #1, 2017"],
 ["Lyons plant CO2, t a year", sig(77e6*165224/55e6), "77 [U] million gal x Kansas study ratio [S]"],
 ["all Kansas Arbuckle water, Mt CO2 a year", sig(127*38/1000), "127 million m3 x 38 kg"],
 ["cheapest screened removal with monitoring free, $/net t", sig(min(h*OH/nf for _,_,_,_,h,nf,*_ in C if h is not None), 2), "D"],
 ["truck rate quoted in replication/slag prose, $/t-km", "0.18", "N; its script computes 0.132"],
 ["Hutchinson expected, compression change alone", "107", "a separate scratch calculation, kept outside the repository"],
 ["Hutchinson expected, permit weights alone", "112", "same"],
 ["alkaline wastewater 200,000 t/y expected", "48", "N, expected/results.csv row eff200; hypothetical works"],
 ["alkali needed for $20, t/y", "700000", "N, expected/what_if.csv row eff700, 17.8"],
 ["site size needed for $20, net t/y", "374000", "N, effluent_sites/thresholds.csv size for USD 20"],
 ["best documented ethanol plant, expected", "75", "N, replication/fermentation/reconciled.csv Red Trail, 74.7"],
 ["ethanol plants examined, 2.4 Mt/y, expected", "74", "N, replication/fermentation/reconciled.csv fleet, 74.1"],
 ["expected note's own remainder at 100 kt", "1.5", "20 - 18.5, expected note"],
 ["contact surface at 12 kg/m2/y, 100 kt, rounded", "0.23", "envelope.csv 0.229"],
 ["Frontier price, $/t", sig(58.3e6/152480), "U; a price, not a cost"],
 ["Hutchinson expected under the first-session compression and permit weights", "101", "first session, reproduced exactly by a separate scratch calculation"]]
write("figures.csv", ["figure", "value", "basis"], fig)
H = ["route","variant","evidence_class","basis_year","gross_cost_usd_per_t","net_factor","net_cost_usd_per_net_t","lowest_credible_usd_per_net_t","durability_class","scale_mt_per_yr_at_that_cost","items_included","items_missing","binding_constraint","source_keys","tag"]
write("ledger.csv", H, led)
if __name__ == "__main__":
    for r in env+rows+res+comb: print(" | ".join(str(a) for a in r[:17]))
