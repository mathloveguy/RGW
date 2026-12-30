#!/usr/bin/env python3
"""Uptake of dilute, moist CO2 by existing alkaline solids. Standard library only.
Run: python3 -B sink.py   Rewrites model.csv, sink.csv, ledger.csv, sources.csv.
Tags: S read in an opened source, D derived here, A assumed, U unverified."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
YR = 3.15576e7; DAY = 86400.0
RHO_CO2 = 101325*0.04401/(8.314*298.15)      # kg/m3 pure CO2 at 25 C, 1 atm
C = {"0.042%": .00042, "1%": .01, "2%": .02, "5%": .05, "10%": .10}
rows = []
def out(name, val, unit, tag, note=""):
    rows.append([name, f"{val:.4g}" if isinstance(val, float) else val, unit, tag, note])
    print(f"{name:62s} {rows[-1][1]:>10} {unit:18s} [{tag}] {note}")

# ---------- 1. Stoichiometry and coordinator checks ----------
BRC = 44.01/58.32                            # kg CO2 per kg brucite, Mg:C = 1:1
out("CO2 per kg brucite, 1:1 (nesquehonite)", BRC, "kg/kg", "D", "IMWA 2013 gives 0.75 [S]")
MK_CAP = 25*BRC
out("Mount Keith capacity at 2.5% brucite", MK_CAP, "kg/t", "D")
out("Mount Keith arisings x capacity", 11*MK_CAP/1000, "Mt/y", "D", "11 Mt/y tailings [S]; upper end")
out("Mount Keith capacity range, 1.0-2.5% brucite", f"{10*BRC:.1f}-{25*BRC:.1f}", "kg/t", "D", "0.11-0.28 Mt brucite in 11 Mt/y (Harrison 2013) [S]")
out("Gas per tonne CO2 at 2%", 1000/(RHO_CO2*.02), "m3/t", "D")
out("Linear speed-up 10% vs 0.042%", .10/.00042, "x", "D")
out("Water bound per kg CO2 as nesquehonite", 36.03/44.01, "kg/kg", "D")
out("CO2 released if nesquehonite turns to hydromagnesite", .2, "fraction", "D", "5 MgCO3 -> Mg5(CO3)4(OH)2")

# ---------- 2. What the few-percent tests imply ----------
fed_day = 4e-6*1440*.10*RHO_CO2/.5*1000      # kg/t/day: 4 mL/min, 10%, 0.5 kg
q14 = (7.3+8.4)/2
early = .60*q14/3.5
out("FPX 2022: CO2 fed", fed_day, "kg/t/day", "D", "4 mL/min, 10% CO2, 0.5 kg [S]")
out("FPX 2022: uptake rate, first 3.5 d (at least)", early, "kg/t/day", "D", "60% of 7.3-8.4 kg/t [S]")
out("FPX 2022: capture in first 3.5 d (at least)", early/fed_day, "fraction", "D")
out("FPX 2022: capture over 14 d, low", 7.3/(fed_day*14), "fraction", "D")
out("FPX 2022: capture over 14 d, high", 8.4/(fed_day*14), "fraction", "D")
gk = 1e-3*60*44*.10*RHO_CO2/.25              # kg/t
out("Gahcho Kue pipe: uptake at 44 h without breakthrough", gk, "kg/t", "D", "1 L/min, 10%, 250 kg [S]")
out("Gahcho Kue pipe: rate (supply limited)", gk/44*24, "kg/t/day", "D")
out("Independent check from Harrison rate", 1e6*.0145*6.6*.3*.04401/365, "kg/t/day", "D",
    "0.3 mol/m2/y at 10%, 6.6 m2/g, 1.45% brucite [S]")

# ---------- 2b. Sparged slurry (independent check) ----------
out("Harrison 2013 slurry: CO2 retained, single pass, 10-50% CO2", "0.43-0.51", "fraction", "S", "3 L stirred flasks, brucite ore; no 1-5% data")
for c, ret in ((.02,1.0),(.02,.47),(.05,.47),(.10,.47)):
    e = 1000/(RHO_CO2*c*ret)*9810/.6/3.6e6      # kWh per t; 1 m water head, 60% blower
    out(f"Sparging 1 m head, {int(c*100)}% CO2, {int(ret*100)}% retained: kWh/t / $/t", f"{e:.0f}/{e*.04:.1f}", "", "D", "0.04 $/kWh [A]; power only")

# ---------- 3. Diffusion-fed bed ----------
POR, SAT, DS = .46, .55, 2600.; DAIR = 1.6e-5
rho = DS*(1-POR); ea = POR*(1-SAT)
De_lo = DAIR*ea**(10/3)/POR**2               # Millington-Quirk
De_mid = .66*ea*DAIR                         # Penman
Qb = .08/100*44.01/12.011*rho                # Baptiste column: 0.08 -> 0.16 %C
De_hi = (Qb*.10)**2/(2*.00042*RHO_CO2*Qb*80*DAY)
for n, v in (("low, Millington-Quirk", De_lo), ("central, Penman", De_mid), ("high, fitted to Baptiste column", De_hi)):
    out("Effective diffusivity "+n, v, "m2/s", "D", "porosity 46%, saturation 55% [S]; D air 1.6e-5 [S]")
def front(De, c, Q, t=YR): return math.sqrt(2*De*c*RHO_CO2*Q*t)   # kg CO2 per m2
Qmk = MK_CAP/1000*rho*.85                    # 85% of brucite reacts (70-99% [S])
for k, c in C.items():
    u = [front(d, c, Qmk) for d in (De_lo, De_mid, De_hi)]
    out(f"Tailings bed, first-year uptake at {k}", f"{u[0]:.1f}-{u[1]:.1f}-{u[2]:.1f}", "kg/m2/y", "D", "low-central-high diffusivity")
    out(f"Tailings bed, depth used in one year at {k}", f"{u[0]/Qmk:.2f}-{u[1]/Qmk:.2f}-{u[2]/Qmk:.2f}", "m", "D")
out("Area for 1 Mt/y, tailings, 5% CO2, central", 1e9/front(De_mid,.05,Qmk)/1e6, "km2", "D")
QCL = 800*.82*.594*.75                       # carbide lime, 0.8 t/m3 [A], 82% Ca(OH)2 [S], 75% conversion [A]
DeCL = .66*.30*DAIR                          # air-filled porosity 0.30 [A]
for k, c in C.items():
    u = front(DeCL, c, QCL)
    out(f"Carbide lime bed, first-year uptake at {k}", u, "kg/m2/y", "D", f"depth {u/QCL:.2f} m; must be drained")
out("Carbide lime pile 10 m deep: share taken from air in 10 y", front(DeCL,.00042,QCL,10*YR)/(QCL*10), "fraction", "D")

# ---------- 4. Flow through a bed (Bohart-Adams, linear in c and in remaining capacity) ----------
qm = q14/1000
def X(N, tau): return 1-(1/N)*math.log1p(math.expm1(N)*math.exp(-tau)) if N < 600 else min(1, tau/N)
def bis(f, a, b):
    fa = f(a)
    for _ in range(200):
        m = .5*(a+b); fm = f(m)
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return .5*(a+b)
ratio = fed_day*3.5/1000/qm                  # tau/N at 3.5 days
N0 = bis(lambda N: X(N, N*ratio)-.60, .01, 50)
MF = .5/(4e-6/60)                            # kg s / m3
kk = N0/(qm*MF)
out("FPX bed: fitted transfer number N", N0, "-", "D")
out("Fitted rate constant k", kk, "m3/kg/s", "D", "lower bound: source says over 60%")
lam = math.sqrt(De_mid/(rho*kk*qm))
out("Reaction-zone thickness in a diffusion-fed bed", lam*100, "cm", "D", "thin compared with yearly depth, so sharp front is fair at 1% or more")

def bed_numeric(c, De=De_mid, L=3., n=240):  # finite kinetics; quasi-steady gas
    dz = L/n; q0 = Qmk/rho; q = [q0]*n; t = 0.; c0 = c*RHO_CO2; tot = 0.; res = []
    edges = [3600*(YR/3600)**(i/500) for i in range(501)]; marks = {30*DAY, YR/4, YR}
    for t1 in [0]+edges:
        dt = t1-t
        if dt <= 0: continue
        a = De/dz**2; b = [0.]*n; d = [0.]*n
        for i in range(n):
            r = rho*kk*q[i]; di = r+a+(a if i else 2*a); rh = 2*a*c0 if i == 0 else 0.
            if i == n-1: di = r+a
            if i: w = a/b[i-1]; di -= w*a; rh += w*d[i-1]
            b[i] = di; d[i] = rh
        x = [0.]*n; x[-1] = d[-1]/b[-1]
        for i in range(n-2, -1, -1): x[i] = (d[i]+a*x[i+1])/b[i]
        for i in range(n): q[i] *= math.exp(-kk*x[i]*dt)
        t = t1; tot = sum(q0-v for v in q)*rho*dz; res.append((t, tot))
    pick = lambda T: min(res, key=lambda r: abs(r[0]-T))[1]
    return pick(30*DAY), pick(YR/4), pick(YR), sum(1 for v in q if v < .5*q0)*dz
for k, c in C.items():
    a, b, d, z = bed_numeric(c)
    out(f"Numerical bed at {k}: 30 d / 91 d / 1 y", f"{a:.2f}/{b:.2f}/{d:.2f}", "kg/m2", "D", f"half-used to {z:.2f} m")
out("Time to fill a fixed lift depth: speed-up 10% vs 0.042%", .10/.00042, "x", "D", "front depth ~ sqrt(c t); the 15x is uptake in a fixed time, unlimited depth")
# covered bed swept by gas: flux ~ sqrt(c)
s = .10; A = 2*(1-math.sqrt(s))
out("Covered bed at 10% slip: mean flux / inlet flux", (1-s)/A, "fraction", "D")

def slip(N, x):
    tau = bis(lambda T: X(N, T)-x, 1e-9, 50*N+200); return 1-x*N/tau, tau
N10 = bis(lambda N: slip(N, .7)[0]-.10, .5, 400)
tau10 = slip(N10, .7)[1]
out("N needed for 10% mean slip at 70% use of capacity", N10, "-", "D")
MU = 1.85e-5
for k in ("1%", "2%", "5%", "10%"):
    c0 = C[k]*RHO_CO2; t = tau10/(kk*c0); L = 2.
    u = L*rho*kk*qm/N10
    for K in (1e-11, 1e-12):
        dp = MU*u*L/K; e = dp/.6/(c0*.9)*1000/3.6e6
        out(f"2 m bed, {k}, K={K:.0e}: days / kPa / kWh per t", f"{t/DAY:.0f}/{dp/1000:.2f}/{e:.1f}", "", "D", f"face velocity {u*1000:.3f} mm/s, fan 60% [A]")
for k in ("1%", "2%", "5%"):                 # deep heap filled slowly: one year to reach 70% use
    c0 = C[k]*RHO_CO2; L = 10.
    u = .7*L*rho*qm/(YR*c0*.95)
    for K in (1e-11, 1e-12):
        dp = MU*u*L/K; e = dp/.6/(c0*.95)*1000/3.6e6
        out(f"10 m heap over one year, {k}, K={K:.0e}: kPa / kWh per t / $ per t", f"{dp/1000:.2f}/{e:.0f}/{e*.04:.2f}", "", "D", f"N={L*rho*kk*qm/u:.0f}; 0.04 $/kWh [A]")
S1 = slip(N0, .85)
out("Single FPX-type bed run to 85% use: slip", S1[0], "fraction", "D")

# ---------- 5. Why kg stored per m2 decides cost ----------
for n, q, d in (("brucite tailings", 8., 1.4), ("steel-slag fines", 60., 1.8), ("carbide lime", 365., .8)):
    m = q*d*2
    out(f"2 m lift, {n}: CO2 stored", m, "kg/m2", "D", f"{q} kg/t, {d} t/m3")
    out(f"   ...cover+pipe budget at $1.63/t", m/1000*1.63, "$/m2", "D", "greenhouse film alone 0.51 $/m2 [S, cycle note]")
items = dict(contactor=1.64, sorbent=2.11, water=.26, blower=.31, enclosure=.47, storage=1.63, land=.11, om=.35)
tot = sum(items.values()); up = tot-1.63
for s in (0, .05, .10, .30, .70):
    out(f"B' favorable total with {int(s*100)}% slip", (up/(1-s)+1.63)/.98, "$/net t", "D", "upstream lines from cycle/items.csv")
def film(q): return 1000/q/16*1.0+1.0       # cycle note formula: 16 t/m2 (about 10 m), $1.0/m2 cover, $1 monitoring
for n, q in (("cycle note assumption", 100.), ("steel-slag fines", 60.), ("brucite tailings", 8.)):
    out(f"Storage line at {q:.0f} kg/t, {n}", film(q), "$/t", "D", "same formula as cycle note")
    out(f"   ...B' favorable total, 10% slip", (up/.9+film(q))/.98, "$/net t", "D")
CAD = .73
for st in (11, 26):
    out(f"B' with storage at C${st}/t (published opex model)", (up/.9+st*CAD)/.98, "$/net t", "D", "10% slip; 0.73 USD/CAD [A]")

# ---------- 6. Supply ----------
B = 11*10*BRC/1000-.04, 11*25*BRC/1000-.04
S = []
def sup(mat, site, aris, stock, cap, r1, r5, r10, ru, lo, hi, ev, clim, comp, base, key, tag):
    m = "" if lo is None else (f"{lo:.2g}-{hi:.2g}" if lo != hi else f"{lo:.2g}")
    S.append([mat, site, aris, stock, cap, r1, r5, r10, ru, m, ev, clim, comp, base, key, tag])
r = early
def lin(x, at): return [f"{x*c/at:.2g}" for c in (.01, .05, .10)]
f = lin(r, .10); sl = lin(94, .20); cl = [f"{front(DeCL,c,QCL):.0f}" for c in (.01,.05,.10)]
sup("Brucite nickel tailings","Mount Keith, Australia","11 (before suspension)","","7.5-19",*f,"kg/t/day",*B,"documented tonnage, extrapolated uptake; 0 today: suspended Oct 2024, decision due by Feb 2027","arid [S]","none known","0.04 Mt/y subtracted","power20;fpx22;era26","S/D")
sup("Brucite nickel tailings","Baptiste, Canada","40 (proposed)","","7.3-15.3",*f,"kg/t/day",40*7.3/1e3,40*15.3/1e3,"lab-measured uptake, mine not built","cold, below 0 C five months [S]","in-mine offsets","small if buried in 12 days","power20;fpx22;cmj21a","S/D")
sup("Brucite nickel tailings","Crawford, Canada","","","","","","","",1.3,1.3,"company design for concentrated industrial CO2 in slurry, not built","cold, humid [U]","already offered to industrial emitters","","crawford24","S")
sup("Chrysotile tailings","Quebec","0","800+","about 20 (best 22)","","","","",800*.02/30,800*.02/30,"extrapolated: stock spread over 30 y [A]","humid [U]","Mg and Ni recovery","interior already vents CO2-poor air","assima12;minerals","S/A")
sup("Chrysotile tailings","Woodsreef, Australia","0","24.2","10 [A]","","","","",24.2*.01/30,24.2*.01/30,"extrapolated over 30 y [A]","semi-arid [U]","none known","0.23-0.41 kg/m2/y","ham18;power20","S/A")
sup("Kimberlite residue","world","231 (2030 forecast)","3900","3-12","",f"{gk/44*24/2:.2g}",f">={gk/44*24:.2g}","kg/t/day",231*.003,231*.012,"extrapolated from two mines","South Africa partly dry [U]","none known","0.38-0.51 kg/m2/y","schaffer25;cmj21b;minerals","S/D")
sup("Kimberlite residue","Venetia, South Africa","4.74 ore (2016)","","3-12","","","","",4.74*.003,4.74*.012,"documented tonnage, extrapolated uptake","dry [U]","none known","0.47 kg/m2/y","jones24;schaffer25","S/D")
sup("Steel slag, dumped fraction","world","19-87 of 190-290","800+ (China)","15-94 by grain size",*sl,"kg/t/day (fines, scaled linearly from 20%)",19*.015,87*.094,"extrapolated; dumped share 10-30% [A]","mixed","aggregate, cement","about 3-4% of capacity used in decades","zhao23;ss23;minerals","S/A/D")
sup("Carbide lime","China","32.4, under 40% used","","290-440",*cl,"kg/m2/y diffusion-fed",32.4*.6*.82*.594*.6,32.4*.6*.82*.594*.9,"documented tonnage, extrapolated conversion","many plants in dry northwest [U]","cement raw meal replacing limestone: better use","under 1% of a 10 m pile in 10 y from air","carbide24;abanades22","S/D")
sup("Cement kiln dust","Egypt","about 1 [U]","","82-260","","","","",.082,.26,"extrapolated","arid [U]","kiln recycling limited by alkali","unknown","renforth19;huntzinger09","S/U")
sup("Cement kiln dust","world, ceiling","287 (production, mostly landfilled)","","88 (seawater dissolution)","","","","",None,None,"ceiling 25 Mt/y by ocean alkalinity route; not a carbonation measurement, availability unknown","mixed","cement, soil stabilisation","unknown","flipkens26","S")
sup("Lime kiln dust","world, ceiling","29 (production)","","297 (seawater dissolution)","","","","",None,None,"ceiling 8.7 Mt/y by ocean alkalinity route; availability unknown","mixed","soil stabilisation and other","unknown","flipkens26","S")
sup("Concrete fines","world","30-60 (10-20% of 300)","","about 28","","","","",30*.028,60*.028,"extrapolated from lab concrete powder","mixed","aggregate, clinker replacement","thin layers fill in 2 weeks in air","concrete22;renforth19","S/D")
sup("Coal ash, unused","world","about 800 total [U]","","20-30 hard coal","","","","",None,None,"not counted: no dilute-CO2 ambient rate found","mixed","cement and concrete","China ash took up about 23 Mt in 2020 by model","renforth19;ma22","S/U")
sup("Bauxite residue","world","150","","below 20; about 12","","","","",150*.012,150*.012,"extrapolated; bicarbonate share returns to air in days","mixed","limited","slow","wp26;renforth19","S/D")
sup("Paper-mill lime mud","world","","","0","","","","",0,0,"already CaCO3","","lime kiln feed","","","D")
sup("Oil shale ash","Estonia","5 (2006)","","22-52","","","","",None,None,"mostly carbonates anyway: about 0.1 Mt/y","humid [U]","","9-31 kg/t binds naturally","uibu","S")
SH = "material,site,arisings_mt_per_yr,stock_mt,labile_capacity_kg_per_t,rate_1pct,rate_5pct,rate_10pct,rate_unit,mt_co2_per_yr,evidence_class,climate,competing_use,baseline,source_keys,tag".split(",")
def dump(fn, head, data):
    with open(os.path.join(HERE, fn), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(head); w.writerows(data)
dump("sink.csv", SH, S)
for x in S: out("Supply: "+x[0]+", "+x[1], x[9] or "not counted", "Mt CO2/y", x[-1])
keep = [x for x in S if x[9] and not any(w in x[1]+x[0] for w in ("Mount Keith","Baptiste","Crawford","Bauxite","Venetia","lime mud"))]
rng = [[float(v) for v in x[9].split("-")] for x in keep]
out("Sum of extrapolated sinks that exist today", f"{sum(r[0] for r in rng):.0f}-{sum(r[-1] for r in rng):.0f}", "Mt/y", "D", "no Mount Keith, unbuilt mines, bauxite")
out("China ash natural uptake 2020", 64.27*.359, "Mt/y", "D")

# ---------- 7. Bench test ----------
c2 = .02*RHO_CO2; M = 10.
F = M*kk*qm/N10
out("Bench: flow for 10 kg at N above", F*6e7, "mL/min", "D", "same for any CO2 level")
out("Bench: days to 70% use at 2%", tau10/(kk*c2)/DAY, "days", "D")

LH = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
def b(s, st): g = up/(1-s)+st; return f"{g:.1f}", ".98", f"{g/.98:.1f}"
miss = "decommissioning; earthworks; dust, asbestos and dam-safety controls; everything the cycle note omits"
for q in (16., 19.):
    out(f"Storage line at {q:.0f} kg/t / B' total, 10% slip", f"{film(q):.2f}/{(up/.9+film(q))/.98:.2f}", "$/t / $/net t", "D", "Mount Keith capacity at 2.5% brucite, 85% and 100% reacted")
rng2 = lambda i: f"{b(.1,film(19))[i]}-{b(.1,film(8))[i]}"
L0 = [["enrich/sink","B' feed, brucite tailings at 8-19 kg/t, 10% slip","AI calculation","mixed 2013-2024",rng2(0),".98",rng2(2),b(.1,film(19))[2],"A","","cycle note lines corrected for slip and capacity",miss,"cover per tonne at low capacity","cycle;fpx22","D/A"]]
L = L0+[["enrich/sink","B' feed, assumed 100 kg/t sink, 10% slip","AI calculation","mixed 2013-2024",*b(.1,1.63),"","A","","cycle note lines corrected for slip",miss,"cover and pipe budget of cents per m2","cycle;fpx22","D/A"],
     ["enrich/sink","B' feed, published tailings-injection opex C$11","AI calculation on published model","mixed",*b(.1,11*CAD),"","A","","as above, storage replaced by piping, power and handling opex","injection capital; "+miss,"piping re-laid for every lift","cycle;tea24","D/S/A"],
     ["enrich/sink","B' feed, published tailings-injection opex C$26","AI calculation on published model","mixed",*b(.1,26*CAD),"","A","","as above","injection capital; "+miss,"piping and compression","cycle;tea24","D/S/A"]]
dump("ledger.csv", LH, L)
dump("model.csv", ["quantity","value","unit","tag","note"], rows)
d = "2026-12-31"; o = "opened"; n = "could_not_open"
SRC = [
("power20","https://doi.org/10.1016/j.ijggc.2020.102895","Full text incl. Table 5, sections 3-5; read in copy at remineralize.org, licence of that copy not verified",d,o),
("imwa13","https://www.imwa.info/docs/imwa_2013/IMWA2013_Harrison_464.pdf","Full paper summarising Harrison 2013 rates",d,o),
("harrison13","https://doi.org/10.1021/es3012854","Full text (copy on the research group site): sparged slurry, rates, retention, Mount Keith brucite",d,o),
("pronost11","https://doi.org/10.1021/es203063a","Abstract via PubMed",d,"opened (abstract only)"),
("assima12","https://agris.fao.org/search/en/records/65dfb6ea63b8185d9cae4598","Abstract",d,"opened (abstract only)"),
("assima13","https://www.infona.pl/resource/bwmeta1.element.elsevier-f7348582-10f8-38ca-b9c4-77987b22f889","404; only a search excerpt seen",d,n),
("harrison15","https://boris.unibe.ch/176923","Only search excerpts seen",d,n),
("hamilton20","https://doi.org/10.5382/econgeo.4710","Only search excerpts seen",d,n),
("power21","https://doi.org/10.1021/acs.est.1c01570","Abstract via PubMed",d,"opened (abstract only)"),
("fpx22","https://fpxnickel.com/blog/2022/05/31/fpx-nickel-testing-continues-to-demonstrate-potential-for-significant-carbon-mineralization-at-baptiste-nickel-project/","Company release: gas, flow, mass, moisture, uptake",d,o),
("cmj21a","https://canadianminingjournal.com/news/capturing-carbon-with-tails-could-make-fpx-nickels-batiste-project-carbon-neutral","13.3-15.3 g/kg in 8-18 days at 10% CO2",d,o),
("cmj21b","https://canadianminingjournal.com/featured-article/using-tailings-to-get-to-net-zero","Gahcho Kue pipe test, trade press interview",d,o),
("kimb20","https://mdpi.com/2075-163X/10/7/611","Thin-film kimberlite test at 10 and 20% CO2",d,o),
("schaffer25","https://doi.org/10.3389/fclim.2025.1592626","Stocks, passive rates, 11.9 kg/t",d,o),
("jones24","https://doi.org/10.3389/fclim.2024.1345085","Venetia treated ore 4.74 Mt in 2016",d,o),
("abanades22","https://doi.org/10.1021/acs.iecr.2c01675","Full text via PubMed Central: Ca(OH)2 fronts, 450 ppm to 12%",d,o),
("zhao23","https://www.mdpi.com/2075-163X/13/6/795","Steel slag at 20% CO2, 25 C, 75% RH",d,o),
("reddy","https://par.nsf.gov/servlets/purl/10104623","BOF slag batch and column tests at 50% CO2",d,o),
("ss23","https://doi.org/10.3390/ma16186204","China steel slag stock and use rate, introduction",d,o),
("concrete22","https://doi.org/10.3390/ma15196513","Cement paste powder, 0.04-80% CO2",d,o),
("huntzinger09","https://doi.org/10.1016/j.jhazmat.2009.01.122","Abstract via PubMed",d,"opened (abstract only)"),
("carbide24","https://doi.org/10.3390/ma17051068","Section 4: 32.4 Mt/y; 82% Ca(OH)2",d,o),
("renforth19","https://doi.org/10.1038/s41467-019-09475-5","Full text via PubMed Central, Table 1",d,o),
("ma22","https://authors.library.caltech.edu/117193","Abstract: China natural uptake",d,"opened (abstract only)"),
("wp26","https://international-aluminium.org/wp-content/uploads/2026/01/Bauxite-White-Paper-FINAL.pdf","Section 3 end; abstract",d,o),
("uibu","https://digikogu.taltech.ee/en/Download/9cad3105-d391-4929-b4b6-b5d8d6a063af","Section 4.5, Tables 15-16",d,o),
("tea24","https://doi.org/10.1016/j.heliyon.2024.e27791","Tailings injection opex model at 10% CO2",d,o),
("perm23","https://mdpi.com/2075-163X/13/7/855","Tailings permeability range",d,o),
("crawford24","https://ceaa-acee.gc.ca/050/documents/p83857/159990E.pdf","In-process tailings carbonation section, 1.3 Mt/y",d,o),
("ham18","https://eprints.whiterose.ac.uk/128794/1/Manuscript%20IJGGC_2017_767%20Hamilton%20et%20al_REVISED.pdf","Woodsreef 24.2 Mt; trace metals",d,o),
("era26","https://www.erawa.com.au/sites/default/files/notice-bhp-nickel-west-pty-ltd-2025-asset-management-system-review.pdf","Suspended October 2024, care and maintenance; does not give a review date",d,o),
("bhp20f","https://www.sec.gov/Archives/edgar/data/0000811809/000119312526354647/bhp-20260630.htm","403; review by February 2027 seen only in a search summary",d,n),
("flipkens26","https://bg.copernicus.org/articles/23/399/2026/bg-23-399-2026.pdf","Kiln dust tonnage, capacity, landfilling",d,o),
("kandji17","https://agris.fao.org/search/en/records/65de4ff04c5aef494fdb926a","Abstract: pH 9-10, low metals, hardpan",d,"opened (abstract only)"),
("cbc20","https://amp.cbc.ca/news/canada/montreal/quebec-asbestos-1.5685615","403",d,n),
("minerals","../../minerals/README.md","Sibling note: Quebec stock, slag arisings, kimberlite forecast, Consett",d,o),
("plant","../plant/README.md","Sibling note: whole-plant cost about $24 best, $406 documented",d,o),
("cycle","../../cycle/items.csv","Sibling note: cost lines of variant B'",d,o)]
dump("sources.csv", ["key","url","what_was_read","date_opened","status"], SRC)
