"""Recirculating alkaline leachate over waste heaps: rate, water, cost. Stdlib only.
Tags: [S] opened source, [D] derived here, [A] assumed, [U] unverified. Run: python3 leachate.py"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
M, YR = 44.01e-3, 3.156e7          # kg/mol CO2, s/y
CRF = 0.075                        # study baseline
FX_ESC = 0.90*1.37                 # [A] 2014 AUD -> 2025 USD (exchange rate x price growth)
ESC14 = 1.35                       # [A] 2014 USD -> 2025 USD

# ---------- 1 rate: flat film, fast reaction CO2 + OH-, flux = C* sqrt(D k [OH])
def film(oh, T=288.15):            # oh mol/L -> kg CO2/m2/y
    D = 1.91e-9*math.exp(-2119*(1/T-1/298.15))     # [U] recalled
    k = 10**(11.916-2382/T)                        # [U] recalled form; 8.4e3 at 25 C
    C = 420e-6*0.034*math.exp(2400*(1/T-1/298.15))*1000
    return C*math.sqrt(D*k*oh)*M*YR
def film_mean(hi, lo, T=288.15):   # mean over Ca falling hi->lo mM (flux ~ sqrt OH, exact for this law)
    return (film(2e-3*hi, T)+film(2e-3*lo, T))/2
def field(gcaco3, atm=1.0):        # g CaCO3/m2/d -> kg atmospheric CO2/m2/y
    return gcaco3*44.01/100.09*365/1000*atm
def water(hi, lo): return 1000/M/(hi-lo)           # m3 per t CO2
def kwh(V, h, eff): return V*1000*9.81*h/3.6e6/eff

print("== film uptake, kg CO2/m2/y (flat, clean, 420 ppm)")
for T in (283.15, 288.15, 298.15):
    print(f"  {T-273.15:.0f} C:", {f"Ca {c} mM": round(film(2e-3*c, T), 1) for c in (21, 10, 5, 1, .5)})
print("== measured")
meas = {"Howden Burn cascade": field(147, .80), "Dene Burn": field(31, .64), "Hownsgill wetland": field(5, .79),
        "Howden max (all C)": field(259), "raceway pH 12 (10 g C/m2/d)": 10*44.01/12.011*365/1000,
        "raceway pH 11.7 (15 g AFDW x 0.47)": 15*.47*44.01/12.011*365/1000}
for k, v in meas.items(): print(f"  {k}: {v:.1f}")
oh = lambda mgL: 2*mgL/40.08/1000
f_how, f_dene = meas["Howden Burn cascade"]/film(oh(149)), meas["Dene Burn"]/film(oh(58))
print(f"  measured / film theory at median Ca: Howden {f_how:.1f}, Dene {f_dene:.1f}")

print("== water and lift")
for hi, lo in ((21, 0), (20, 5), (10, 1), (5, 1), (3.7, 1), (2.5, .5)):
    V = water(hi, lo); print(f"  Ca {hi}->{lo} mM: {V:,.0f} m3/t; ideal kWh/t per 10 m {kwh(V,10,1):.0f}; at 70% {kwh(V,10,.7):.0f} = ${kwh(V,10,.7)*.06:.1f} at $0.06")
print(f"  volume x lift affordable for $1/t at $0.05, 70%: {1/.05*.7*3.6e6/9810:,.0f} m3 m; lift at full saturation {1/.05*.7*3.6e6/9810/water(21,0):.1f} m")
print(f"  Rain only, 0.5 m/y infiltration [A]: {0.5*1e4/water(5,0):.1f} t/ha/y at 5 mM, {0.5*1e4/water(21,0):.1f} at saturation")
print(f"  Consett streams: {281/37:.0f}-{2890/37:.0f} t CO2/y")

# ---------- 2 cost model.  (best, central, high)
P = dict(
 hi=(20, 5, 2.5), lo=(5, 1, .5),            # Ca, mM: Calumet 18-27 [S]; Consett ~1-5 [S]
 T=(293.15, 288.15, 283.15),
 f=(3.4, 2.0, .9),                          # surface/roughness factor bracketed by Howden, Dene [D]; centre [A]
 up=(.9, .85, .7),                          # [A]
 head=(6, 13, 30), eff=(.8, .7, .6),        # [A] heap height + losses
 pw=(.03, .06, .086),                       # [A]
 dist=(.3, 7500/1e4*FX_ESC, 10000/1e4*FX_ESC*2),   # $/m2: [A]; pipe-and-riser A$7,500/ha [S]; drip A$10,000/ha x2
 coll=(.2, 1.0, 2.22*ESC14),                # $/m2 toe drain + basin: [A],[A], pond analogue 2.22 [U]
 om=(.04, .08, .15),                        # [A] upkeep, descaling, renewal as share of capital
 labor=(268, 268, 800),                     # $/ha/y: A$279 [S] x .75 x 1.28 [A]
 fixed=(50e3, 100e3, 200e3), ha=(300, 100, 30),    # [A] staff, water-quality compliance per site
 rip=(46.5, 186, 1116),                     # $/ha/y: farm pass $46.5 [S, minerals note] x1; 2 passes x2; 12 x2
 mrv=(.60, 2.62-.5, 4.44-.5),               # mrv note, slag heap 1 Mt/y: floor; Puro; Isometric, site part removed
 mrvsite=(0, 25e3, 25e3),
 oh=(.10, .15, .20), ef=(.05, .35, .5),     # overhead; kg CO2/kWh [A]
 base=(.5, 2, 5), emb=(.99, .98, .96), water=(0, 0, 0))   # baseline t/ha/y; [A]; make-up $/ha/y (humid site)
pick = lambda i, **o: {**{k: v[i] for k, v in P.items()}, **o}
def cost(p, detail=False):
    V = water(p["hi"], p["lo"])
    J = film_mean(p["hi"], p["lo"], p["T"])*p["f"]*p["up"]      # kg/m2/y gross
    g = J*10 ; a = max(g-p["base"], .1)                         # t/ha/y gross, additional
    e = kwh(V, p["head"], p["eff"])*g/a
    pumpkw = e/(8766*p["up"])
    L = dict(power=e*p["pw"], pumps=pumpkw*1000*(CRF+p["om"]),   # $1,000/kW [A]; irrigation analogue A$20,000 for 17 kW [S]
            
             distribution=p["dist"]*1e4*(CRF+p["om"])/a, collection=p["coll"]*1e4*(CRF+p["om"]/2)/a,
             labor=p["labor"]/a, site_fixed=p["fixed"]/p["ha"]/a, crust_ripping=p["rip"]/a, water=p["water"]/a)
    L["overhead"] = p["oh"]*sum(L.values())
    L["mrv"] = p["mrv"]+p["mrvsite"]/(a*p["ha"])
    gross = sum(L.values()); nf = p["emb"]-e*p["ef"]/1000
    r = dict(V=V, J=J, a=a, kwh=e, L=L, gross=gross, nf=nf, net=gross/nf if nf > .05 else float("inf"),
             irr=V*J/1000/8.766/p["up"], pump_kw=pumpkw)
    return r if detail else r["net"]
def show(name, p):
    r = cost(p, True); print(f"{name}: ${r['net']:.1f}/net t | uptake {r['J']:.1f} kg/m2/y, additional {r['a']:.0f} t/ha/y, {r['V']:,.0f} m3/t, {r['irr']:.1f} L/m2/h, {r['kwh']:.0f} kWh/t, nf {r['nf']:.2f}")
    print("    ", {k: round(v, 2) for k, v in r["L"].items()}); return r
print("== A. heap top as contactor")
R = {n: show(n, pick(i)) for i, n in enumerate(("best corner", "central", "high"))}
bp = show("best corner, Puro fee", pick(0, mrv=2.62-.5, mrvsite=25e3))
bi = show("best corner, Isometric fee", pick(0, mrv=4.44-.5, mrvsite=25e3))
print("== tornado around central (one input to its best / high value; Ca hi+lo together)")
tor = []
for k in P:
    if k in ("lo", "water", "mrvsite"): continue
    o = lambda i: {"hi": P["hi"][i], "lo": P["lo"][i]} if k == "hi" else ({"mrv": P["mrv"][i], "mrvsite": P["mrvsite"][i]} if k == "mrv" else {k: P[k][i]})
    tor.append((k, cost(pick(1, **o(0))), cost(pick(1, **o(2)))))
tor.sort(key=lambda x: x[1])
for k, a, b in tor: print(f"  {k:6s} {a:7.1f} {b:7.1f}")
print("== one step back from the best corner (that input at central)")
back = []
for k in P:
    if k in ("lo", "water", "mrvsite"): continue
    o = {"hi": 5, "lo": 1} if k == "hi" else ({"mrv": P["mrv"][1], "mrvsite": P["mrvsite"][1]} if k == "mrv" else {k: P[k][1]})
    back.append((k, cost(pick(0, **o))))
back.sort(key=lambda x: -x[1])
for k, a in back: print(f"  {k:6s} {a:6.1f}")
print("  CRF 5 / 12.5 % on central:", end=" ")
for c in (.05, .125):
    CRF = c; print(round(cost(pick(1)), 1), end=" ")
CRF = .075; print()
random.seed(5); n = 40000; xs = []
for _ in range(n):
    u = {k: random.triangular(0, 2, 1) for k in P}; u["lo"] = u["hi"]; u["mrvsite"] = u["mrv"]
    q = {k: (v[0]+(v[1]-v[0])*u[k] if u[k] < 1 else v[1]+(v[2]-v[1])*(u[k]-1)) for k, v in P.items()}
    xs.append(cost(q))
xs.sort(); print(f"  draws <= $5: {sum(x<=5 for x in xs)/n:.4%}; <= $20: {sum(x<=20 for x in xs)/n:.2%}; 5/50/95 pct {xs[n//20]:.0f}/{xs[n//2]:.0f}/{xs[int(n*.95)]:.0f}")

print("== other variants")
grav = show("E. gravity-fed (no pumping)", pick(1, head=0))
lag_c = show("D. lime lagoon, central", pick(1, hi=20, lo=10, f=1.3, head=3, ha=20, coll=.3))
lag_b = show("D. lime lagoon, favourable", pick(0, hi=20, lo=10, f=1.3, head=2, ha=100, coll=.1))
lag_p = show("D. lime lagoon, favourable, Puro fee", pick(0, hi=20, lo=10, f=1.3, head=2, ha=100, coll=.1, mrv=2.62-.5, mrvsite=25e3))
calu = show("A central with Calumet-strength water (20->5 mM)", pick(1, hi=20, lo=5))
print(f"  best corner with no MRV at all: ${cost(pick(0, mrv=0)):.1f}")
arid = show("A central in 1 m/y net evaporation at $0.10/m3", pick(1, water=1000.))
Jc, Jb, Jh = R["central"]["J"], R["best corner"]["J"], meas["Howden Burn cascade"]
def surf(c, J): return c*CRF/J*1000
print(f"  purpose-built area, capital charge only: $1/m2 costs ${surf(1,Jc):.1f}/t central, ${surf(1,Jh):.1f} at Howden rate, ${surf(1,Jb):.1f} best")
liner = 8.95*ESC14; pad = 21.53*ESC14; pond = 32000/4046.9*ESC14
print(f"  C. liner system ${liner:.1f}/m2: ${surf(liner,Jc):.0f} central, ${surf(liner,Jb):.0f} best; cheapest full pad ${pad:.0f}/m2: ${surf(pad,Jc):.0f}, ${surf(pad,Jb):.0f}")
print(f"  B. raceway-type pond ${pond:.1f}/m2: ${surf(pond,Jc):.0f} central, ${surf(pond,Jh):.0f} at Howden rate; $1/t allows ${Jh/1000/CRF:.2f}/m2 at Howden rate")
print("== mass, life, scale")
cal = Jc*100.09/44.01; print(f"  calcite {cal:.0f} kg/m2/y = {cal/2710/.5*1000:.0f} mm/y at 50% porosity; best {Jb*100.09/44.01/2710/.5*1000:.0f} mm")
inv = 10*1790*.05*44.01/56.08; print(f"  free lime 5% [A], 10 m heap: {inv:.0f} kg CO2/m2; 30% reached lasts {inv*.3/Jc:.0f} y central, {inv*.3/Jb:.0f} best")
print(f"  1 Mt/y needs {1e6/R['central']['a']/100:.0f} km2 central, {1e6/R['best corner']['a']/100:.0f} best; 10-50 km2 [A] gives {10*100*R['central']['a']/1e6:.2f}-{50*100*R['central']['a']/1e6:.2f} Mt/y")
print(f"  free lime in 190-290 Mt/y steel slag at 5%: {190*.05*.785:.0f}-{290*.05*.785:.0f} Mt CO2/y; with 10-30% dumped {190*.05*.785*.1:.1f}-{290*.05*.785*.3:.1f}")
print(f"  carbide slag 33 Mt/y [U], 90% Ca(OH)2 [U]: {33*.9*44.01/74.09:.0f} Mt CO2/y chemical ceiling")
print(f"  vanadium aerated 0.065 mM = {.065*50.94:.1f} mg/L, air-excluded 0.007 mM = {.007*50.94:.2f}")
ts = R["central"]["a"]*100; print(f"  100 ha site = {ts:,.0f} t/y; mrv note's metered-site cost $176k is ${176000/ts:.0f}/t there; programme overhead alone at 10 kt/y $49/t")

with open(os.path.join(HERE, "sensitivity.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["input", "best_value", "central_value", "high_value", "net_cost_if_only_this_at_best", "net_cost_if_only_this_at_high", "best_corner_if_only_this_at_central"])
    b = dict(back)
    for k, x, y in tor: w.writerow([k+("+lo" if k == "hi" else ""), *[round(v, 3) for v in P[k]], round(x, 1), round(y, 1), round(b[k], 1)])
with open(os.path.join(HERE, "lines.csv"), "w", newline="") as fh:
    w = csv.writer(fh); keys = list(R["central"]["L"]); w.writerow(["case", *keys, "gross", "net_factor", "net"])
    for n_, r in [*R.items(), ("best corner, Puro fee", bp), ("best corner, Isometric fee", bi), ("gravity-fed", grav), ("lime lagoon central", lag_c), ("lime lagoon favourable", lag_b), ("lime lagoon favourable, Puro fee", lag_p), ("central, arid", arid), ("central, saturated water", calu)]:
        w.writerow([n_, *[round(r["L"][k], 2) for k in keys], round(r["gross"], 2), round(r["nf"], 3), round(r["net"], 2) if r["net"] < 1e9 else "none"])
print("== second-session checks")
h2, d2 = field(13.0e6/525/365, .80), field(17.6e6/2310/365, .64)     # Mayes 2018 Table 2 annual mass / Table 1 area
fh2, fd2 = h2/film(oh(149)), d2/film(oh(58))
print(f"  Table 2 based uptake: Howden {h2:.1f}, Dene {d2:.1f} kg/m2/y; surface factor {fh2:.2f}, {fd2:.2f}")
for n_, q in (("central, surface factor 1", pick(1, f=1.0)), ("best corner, Table 2 Howden factor", pick(0, f=fh2)),
              ("best corner, gravity-fed", pick(0, head=0)), ("best corner, gravity-fed, Puro", pick(0, head=0, mrv=2.62-.5, mrvsite=25e3))):
    print(f"  {n_}: ${cost(q):.1f}")
print(f"  $1/m2 with central upkeep, central uptake: ${(CRF+P['om'][1])/Jc*1000:.0f}/t")
# lines not charged in the model, $/ha/y (low, high), all [A] except liner unit cost [U]
sink = .0231                                         # 20 y sinking fund at 7.5 %
cap_ha = (P["dist"][1]+P["coll"][1])*1e4
UNC = {"land": (0.0, 10000*CRF),                     # derelict heap free; or $10k/ha farmland
       "closure (remove 10% of capital after 20 y)": (.1*cap_ha*sink, .3*cap_ha*sink),
       "surplus-water bleed treatment, 0.5 m/y at $0.1-1/m3": (500., 5000.),
       "make-up water, dry site, 1-2 m/y at $0.1-0.5/m3": (1000., 10000.),
       "liner on a new pad": (liner*1e4*CRF, liner*1e4*(CRF+P["om"][1])),
       "liner retrofit: move 18 t/m2 at $3/t, then line": ((54+liner)*1e4*CRF, (54+liner)*1e4*(CRF+P["om"][1]))}
with open(os.path.join(HERE, "uncharged.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["line", "central_low_usd_per_net_t", "central_high", "best_corner_low", "best_corner_high", "tag"])
    for k, v in UNC.items():
        x = [c/R[n_]["a"]/R[n_]["nf"] for n_ in ("central", "best corner") for c in v]
        w.writerow([k, *[round(t, 1) for t in x], "A"]); print(f"  {k}: central {x[0]:.1f}-{x[1]:.1f}, best {x[2]:.1f}-{x[3]:.1f}")

H = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
ALL = "power; pumps; distribution; toe collection; labor; site compliance; crust ripping; overhead; MRV"
MISS = "land; liner; metals treatment; decommissioning; make-up water (humid site assumed); surplus-water treatment (see uncharged.csv)"
def row(v, r, low, scale, miss, bind, src): return ["minerals-leachate", v, "AI calculation; no field test", 2025, round(r["gross"], 1), round(r["nf"], 2), round(r["net"], 1) if r["net"] < 1e9 else "none (emits more than it stores)", low, "A", scale, ALL, miss, bind, src, "D"]
S0 = "mayes18;rileymayes15;roadcap05;gbcma18;smithparra14;mrvnote;mineralsnote"
with open(os.path.join(HERE, "ledger.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(H)
    lowA = round(bp["net"], 1)
    w.writerow(row("heap_top_recirculation_central", R["central"], lowA, "", MISS, "dilute leachate: pumping plus irrigated area per tonne", S0))
    w.writerow(row("heap_top_recirculation_best_corner_unpublished_fee", R["best corner"], lowA, "", MISS, "every input favourable at once; registry fee not offered by any registry", S0))
    w.writerow(row("heap_top_recirculation_best_corner_puro_fee", bp, lowA, "", MISS, "every other input favourable at once; published fee", S0))
    w.writerow(row("heap_top_recirculation_high", R["high"], lowA, "", MISS, "dilute water, high lift", S0))
    w.writerow(row("heap_top_recirculation_saturated_water", calu, lowA, "", MISS, "irrigated area, collection and site cost", S0))
    w.writerow(row("gravity_fed_central", grav, "", "", MISS+"; water diversion and discharge permit", "area and site fixed cost", S0))
    w.writerow(row("lime_lagoon_central", lag_c, round(lag_p["net"], 1), "", MISS+"; caustic dust control", "small sites; reuse of lime in cement", S0))
    w.writerow(row("lime_lagoon_favourable_unpublished_fee", lag_b, round(lag_p["net"], 1), "", MISS+"; caustic dust control", "small sites; registry fee", S0))
    w.writerow(["minerals-leachate", "lined_new_pad", "AI calculation, one line", 2025, f"{surf(liner,Jb):.0f}-{surf(pad,Jc):.0f}", "", "", "", "A", "", "liner or cheapest pad capital charge only", "everything else", "liner capital per m2", "smithparra14", "U"])
    w.writerow(["minerals-leachate", "purpose_built_cascade_or_pond", "AI calculation, one line", 2025, f"{surf(pond,Jh):.0f}-{surf(pond,Jc):.0f}", "", "", "", "A", "", "pond-system capital charge only", "everything else", "built area per tonne", "davis14;mayes18", "D"])
    w.writerow(["minerals-leachate", "stolaroff_2005_published", "published model; abstract only", 2005, 8, "", "", "", "A", "", "operating cost only, per abstract", "capital and other lines not stated in abstract", "", "stolaroff05", "S"])
