#!/usr/bin/env python3
"""Bottom-up MRV cost model, 2025 USD. Stdlib only, deterministic, no network.

"Claim on the $5 budget" per tonne truly stored:
    B(N) = [program + sites*site_cost + area*area_cost + N*c]/Q + fee + V*d
    d    = z*sqrt(u^2 + s^2/N)        share of true tonnes not credited
Q tonnes in one reporting period of T years; V = $5, value of a tonne at target;
z = quantile of the crediting rule; u = relative systematic (non-averaging) error;
s = relative SD of the removal estimate contributed by one sample.
Tags: [S] opened source, [D] derived, [A] assumed, [U] unverified. See README.
"""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
V = 5.0
Z = {"P50": 0.0, "P40": 0.2533, "P30": 0.5244, "P16": 1.0, "P5": 1.6449}

# ---------------- unit prices -------------------------------------------------
P = dict(
    core=15.0,        # [S] Potash 2025 Table 1, sample and process one location
    visit=400.0,      # [S] Potash 2025 Table 1, visit one field
    tic=27.5,         # [S] Colorado State, TC+TOC+TIC (code S15)
    digest=30.0,      # [S] U. Montana HF microwave digestion (internal rate)
    icpms=43.75,      # [S] U. Montana ICP-MS <20 elements, external
    dic=32.10,        # [S] U. Saskatchewan DIC, higher price column
    tech_h=64.36, eng_h=93.65,  # [S] CARB SB905 App. C wages
    audit_h=173.47,  # [A] as an auditor rate; in the source it is a recordkeeping/reporting labour rate
    levy=0.23,        # [S] Verra Program Fee Schedule, VCU issuance levy (excludes the verification body)
)
FTE = 2080
PROG = 600*P["audit_h"] + 2*FTE*P["eng_h"]        # [A] hours and staff
PROG_LOW = 300*P["audit_h"] + 1*FTE*P["eng_h"]    # [A]
PROG_REACTOR_SITE = 100e3/5 + FTE*P["tech_h"] + 700*P["dic"]  # [A] $100k sensors/5 y, 1 technician, 700 DIC/y

# ---------------- signal and noise, t CO2/ha ----------------------------------
# tailings: background carbonate 0.2 wt% C [S Woodsreef], CV 0.5 [A], 0.2 m [A], 1500 kg/m3 [A]
sig_tail = 0.2/100*44/12*0.5 * 0.2*1500 * 10          # kg/m2 -> t/ha
D_cass_passive = 0.17*365*44/12/1000*10               # [D] Cassiar 0.17 gC/m2/d
D_cass_worked = 0.64*365*44/12/1000*10                # [D] 0.64 gC/m2/d if sustained all year
TSF_HA = 1660.0      # [U] tailings area recalled for Mount Keith; not found in an opened source
D_MK = 39800/TSF_HA  # [U] its reported 39,800 t/y (search excerpt) over that area
# cropland: Ca+Mg 0.3 mol/kg [A], sigma 0.45 [S, mid of Suhrhoff Table 1 Ca .355-.582],
# 0.2 m x 1300 kg/m3 [A]; 2 mol CO2 per mol divalent cation
sig_crop = 0.45*0.3 * 0.2*1300*1e4 * 2*0.044/1000     # t CO2/ha
sig_soc = 5*44/12                                     # Potash relocation SD, for comparison

def s_stock(noise, D, T, cv=1.0, control=True):
    """relative SD per sample; control arm of equal SD doubles it (half the samples each)."""
    s = math.sqrt(noise**2 + (cv*D*T)**2)/(D*T)
    return 2*s if control else s

def disc(z, u, s, N): return min(1.0, z*math.sqrt(u*u + s*s/N))   # cannot forfeit more than everything

def delay_cost(T, r=0.075):
    """V lost because tonnes removed during a T-year period are credited at its end (7.5 %/y)."""
    return V*(1 - sum((1+r)**-k for k in range(int(T)))/int(T))

def optimum(c, Q, z, u, s, nmin=30):
    """minimise N*c/Q + V*d over N by golden section in log N."""
    f = lambda x: math.exp(x)*c/Q + V*disc(z, u, s, math.exp(x))
    a, b = math.log(nmin), math.log(1e9); g = (math.sqrt(5)-1)/2
    for _ in range(120):
        x1, x2 = b-g*(b-a), a+g*(b-a)
        if f(x1) < f(x2): b = x2
        else: a = x1
    return math.exp((a+b)/2)

def closed_form(c, Q, z, s): return 3*(c/Q)**(1/3)*(V*z*s/2)**(2/3)
def n_halfwidth(s, h, zc=1.96): return (zc*s/h)**2

# ---------------- settings ----------------------------------------------------
# D t/ha/y (None = not area based); cap = t/y per site; site $/y; area $/ha/y; c $/sample over the period
crop_c = 2*(P["core"]+P["visit"]/20+P["digest"]+P["icpms"])    # before + after, 20 cores per field [A]
crop_lab = 2*(P["core"]+P["visit"]/20+20.0)                    # floor: $20 assay [S Potash]
S = {
 ("tailings","achievable"): dict(D=D_cass_worked,T=1,noise=sig_tail*2**.5,cap=TSF_HA*D_cass_worked,site=25e3,area=0,c=2*(P["core"]+P["tic"]),u=.10,z="P30",prog=PROG,fee=P["levy"]),
 ("tailings","floor"):      dict(D=D_MK,T=1,noise=sig_tail*2**.5,cap=TSF_HA*D_MK,site=15e3,area=0,c=2*(P["core"]+5),u=.05,z="P40",prog=PROG_LOW,fee=.05),
 ("slag_heap","achievable"):dict(D=None,s=2*1.2,T=1,cap=50e3,site=25e3,area=0,c=2*(150+P["tic"]),u=.10,z="P30",prog=PROG,fee=P["levy"]),
 ("slag_heap","floor"):     dict(D=None,s=2*.85,T=1,cap=200e3,site=15e3,area=0,c=2*(150+5),u=.05,z="P40",prog=PROG_LOW,fee=.05),
 ("cropland","achievable"): dict(D=2,T=1,noise=sig_crop/2,cap=1e12,site=0,area=1.0,c=crop_c,u=.20,z="P30",prog=PROG,fee=P["levy"]),
 ("cropland","floor"):      dict(D=5,T=5,noise=sig_crop/2,cap=1e12,site=0,area=0.2,c=crop_lab,u=.10,z="P40",prog=PROG_LOW,fee=.05),
 ("closed_reactor","achievable"):dict(D=None,s=.1,T=1,cap=250e3,site=PROG_REACTOR_SITE,area=0,c=0,N=700,u=.03,z="P30",prog=PROG,fee=P["levy"]),
 ("closed_reactor","floor"):dict(D=None,s=.1,T=1,cap=1e6,site=PROG_REACTOR_SITE,area=0,c=0,N=700,u=.01,z="P40",prog=PROG_LOW,fee=.05),
 ("ocean_outfall","achievable"):dict(D=None,s=.1,T=1,cap=250e3,site=PROG_REACTOR_SITE+50e3,area=0,c=0,N=700,u=.15,z="P30",prog=PROG+400e3,fee=P["levy"]),
 ("ocean_outfall","floor"): dict(D=None,s=.1,T=1,cap=1e6,site=PROG_REACTOR_SITE+50e3,area=0,c=0,N=700,u=.03,z="P40",prog=PROG_LOW+200e3,fee=.05),
}

def burden(k, Qy, **over):
    p = dict(S[k]); p.update(over); T = p["T"]; Q = Qy*T; z = Z[p["z"]]
    s = p.get("s") or s_stock(p["noise"], p["D"], T)
    if p["D"]: s = s_stock(p["noise"], p["D"], T)
    N = p.get("N") or optimum(p["c"], Q, z, p["u"], s)
    sites = max(1, math.ceil(Qy/p["cap"] - 1e-9))
    r = dict(s=s, N=N, sites=sites, rel_se=s/math.sqrt(N), program=p["prog"]/Qy, site=sites*p["site"]/Qy,
             area=(p["area"]/p["D"] if p["D"] else 0), sampling=N*p["c"]/Q, fee=p["fee"],
             d=disc(z, p["u"], s, N))
    r["cash"] = sum(r[x] for x in ("program","site","area","sampling","fee"))
    r["discount"] = V*r["d"]; r["delay"] = delay_cost(T); r["claim"] = r["cash"]+r["discount"]+r["delay"]
    return r

def min_scale(k, target):
    for e in range(0, 501):
        q = 10**(3+e/100)
        if burden(k, q)["claim"] < target: return q
    return None

def w(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        x = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); x.writeheader(); x.writerows(rows)

print("== signal and noise (t CO2/ha)")
print(f"tailings noise {sig_tail:.1f}; Cassiar passive {D_cass_passive:.2f}/y, reworked {D_cass_worked:.2f}/y")
print(f"cropland noise {sig_crop:.1f} (paired, half: {sig_crop/2:.1f}); Potash soil carbon relocation SD {sig_soc:.1f}")
print(f"programme overhead ${PROG:,.0f}/y, lean ${PROG_LOW:,.0f}/y; metered site ${PROG_REACTOR_SITE:,.0f}/y")
print(f"Consett carbon: max SD for range 0-12.1% of capacity, mean 3.6%: CV <= {math.sqrt(3.6*(12.1-3.6))/3.6:.2f}; range/4 rule CV {12.1/4/3.6:.2f}")

print("\n== claim on the $5 budget, $/t stored, by yearly scale")
rows = []
for k in S:
    line = f"{k[0]:15s}{k[1]:11s}"
    for q in (1e3,1e4,1e5,1e6,1e7):
        r = burden(k, q); line += f"{r['claim']:9.2f}"
        rows.append(dict(setting=k[0], case=k[1], t_per_year=int(q), **{a:round(r[a],4) for a in
            ("s","N","rel_se","sites","program","site","area","sampling","fee","discount","delay","cash","claim")}))
    print(line)
w("mrv_by_scale.csv", rows)
print("\n== breakdown")
for k in S:
    q = 1e6 if k[1]=="achievable" else 1e7; r = burden(k,q)
    print(f"{k[0]:15s}{k[1]:11s}{q:9.0e} " + " ".join(f"{a}={r[a]:.3f}" for a in ("s","N","rel_se","sites","program","site","area","sampling","fee","discount","claim")))
print("\n== smallest scale (t/y) for claim < $1 and < $0.5")
for k in S: print(f"{k[0]:15s}{k[1]:11s}", *[("never" if m is None else f"{m:,.0f}") for m in (min_scale(k,1),min_scale(k,.5))])

print("\n== signal density: s and N for +/-10% at 95%, sampling $/t at 100 kt/y and 1 Mt/y")
den = []
for name,noise,Ds,c in (("tailings",sig_tail*2**.5,(D_cass_passive,D_cass_worked,D_MK),85),("cropland",sig_crop/2,(.5,1,2,5),crop_c)):
    for D in Ds:
        for T in (1,5):
            s = s_stock(noise,D,T); N = n_halfwidth(s,.10); row=dict(setting=name,t_per_ha_y=round(D,2),interval_y=T,s=round(s,2),N_10pct_95=round(N))
            for q in (1e5,1e6):
                row[f"halfwidth10_usd_t_{int(q)}"]=round(N*c/(q*T),3); row[f"optimum_P30_usd_t_{int(q)}"]=round(closed_form(c,q*T,Z["P30"],s),3)
            den.append(row); print(row)
w("signal_density.csv", den)

print("\n== why today costs what it costs")
for A,D in ((1000,2),(10000,2),(10000,5)):
    p = .025 if A<=1000 else .01
    n = 2*p*A/.075 + (1-2*p)*A/2.85
    cost = 2*n*(crop_c/2)
    print(f"cropland, Isometric 3-plot recommended density, {A} ha, {D} t/ha/y: {n:.0f} samples/round, 2 rounds ${cost:,.0f} = ${cost/(A*D):.1f}/t; programme overhead ${PROG/(A*D):.1f}/t")
pot = 129*400*2 + (34*25*3.8+95*25*1.4)*15*2 + (34*25*3.8/4+95*25*1.4/4)*20*3
print(f"check on Potash box 1: my rebuild ${pot:,.0f} against 'about $400 000'; ${4e5/(7000*44/12):.1f}/t credited; 10,000-field case $3/ha/y over 1.1 t = ${3/(0.3*44/12):.2f}/t")
print(f"eddy covariance everywhere: EUR 40,000 tower [EUR 1.13, U], 5 y, plus 200 technician h/y, 1 km2, 8.6 t/ha/y: ${(40000*1.13/5+200*P['tech_h'])/(100*D_cass_worked):.1f}/t")
for q in (1e3,1e4,1e5,1e6): print(f"   programme overhead alone at {q:,.0f} t/y: ${PROG/q:.2f}/t")

print("\n== levers, cropland 2 t/ha/y and tailings 8.6 t/ha/y at 1 Mt/y")
lev = []
def L(name, a, b): lev.append(dict(lever=name, before=round(a,2), after=round(b,2), saves=round(a-b,2))); print(f"{name}: {a:.2f} -> {b:.2f}")
k = ("cropland","achievable"); q = 1e6
s = s_stock(sig_crop/2,2,1); units = q/2/2000; N1 = n_halfwidth(s,.10)
L("cropland: +/-10% (95%) proved in every 2000 ha unit -> once for the pooled project (sampling $/t)", N1*units*crop_c/q, N1*crop_c/q)
L("cropland: recommended plot density -> cost-optimal pooled sampling, incl. random discount ($/t)", 2*(2*.01/.075+.98/2.85)*(crop_c/2)/2, closed_form(crop_c,q,Z['P30'],s))
L("cropland: yearly -> 5-yearly remeasurement (total claim)", burden(k,q)["claim"], burden(k,q,T=5)["claim"])
L("cropland: P5 -> P30 crediting (total claim)", burden(k,q,z="P5")["claim"], burden(k,q)["claim"])
L("cropland: systematic error 20% -> 5% (total claim)", burden(k,q)["claim"], burden(k,q,u=.05)["claim"])
L("ocean: systematic error 15% -> 3% (total claim)", burden(("ocean_outfall","achievable"),q)["claim"], burden(("ocean_outfall","achievable"),q,u=.03)["claim"])
L("tailings: 14 -> 40 kt/y per site (total claim)", burden(("tailings","achievable"),q)["claim"], burden(("tailings","achievable"),q,D=D_MK,cap=TSF_HA*D_MK)["claim"])
L("reactor: 100 kt/y -> 1 Mt/y per metered site (total claim)", burden(("closed_reactor","achievable"),q,cap=1e5)["claim"], burden(("closed_reactor","achievable"),q,cap=1e6)["claim"])
w("levers.csv", lev)

print("\n== discount alone, $ of the $5, by systematic error and crediting percentile")
print("u      " + "".join(f"{x:>7s}" for x in ("P40","P30","P16","P5")))
for u in (.02,.05,.10,.20,.30,.50): print(f"{u:4.0%}   " + "".join(f"{V*Z[x]*u:7.2f}" for x in ("P40","P30","P16","P5")))
print("largest u with $0.25 of discount:", {x: round(.25/V/Z[x],3) for x in ("P40","P30","P16","P5")})

print("\n== Monte Carlo check of the lower-bound rule (lognormal single-sample errors, s=4, N=2000, P30)")
rng = random.Random(1); s0=4.0; N0=2000; sg=math.sqrt(math.log(1+s0*s0)); tot=0; over=0; R=400
for _ in range(R):
    x=[rng.lognormvariate(-sg*sg/2,sg) for _ in range(N0)]; m=sum(x)/N0
    sd=math.sqrt(sum((a-m)**2 for a in x)/(N0-1)); cr=m-Z["P30"]*sd/math.sqrt(N0); tot+=cr; over+=cr>1
print(f"mean credited share {tot/R:.3f}, formula {1-disc(Z['P30'],0,s0,N0):.3f}; over-credited in {over/R:.0%} of trials")

print("\n== one-at-a-time sensitivity of the claim, achievable case, 1 Mt/y")
sens=[]
for k in [x for x in S if x[1]=="achievable"]:
    p=S[k]; row=dict(setting=k[0],base=burden(k,1e6)["claim"],programme_half=burden(k,1e6,prog=p["prog"]/2)["claim"],programme_double=burden(k,1e6,prog=p["prog"]*2)["claim"],
        site_cost_double=burden(k,1e6,site=p["site"]*2)["claim"],u_half=burden(k,1e6,u=p["u"]/2)["claim"],u_double=burden(k,1e6,u=p["u"]*2)["claim"],
        sample_price_double=burden(k,1e6,c=p["c"]*2)["claim"],P16=burden(k,1e6,z="P16")["claim"],P5=burden(k,1e6,z="P5")["claim"],
        noise_double=(burden(k,1e6,noise=p["noise"]*2) if p["D"] else burden(k,1e6,s=p["s"]*2))["claim"],
        at_10Mt=burden(k,1e7)["claim"])
    row={a:(round(b,2) if isinstance(b,float) else b) for a,b in row.items()}; sens.append(row); print(row)
w("sensitivity.csv", sens)

# ---------------- ledger ------------------------------------------------------
cols = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
bind = dict(tailings="tonnes per site; carbonate baseline noise", slag_heap="drilling cost, heterogeneity, additionality",
  cropland="systematic downstream-loss error; area records", closed_reactor="tonnes per metered site", ocean_outfall="error in modeled air-sea uptake")
src = dict(tailings="cassiar;woodsreef;csu;potash;osem;carb905;verra", slag_heap="pullin;csu;carb905;verra", cropland="suhrhoff;umt;potash;iso_ew;carb905;verra",
  closed_reactor="iso_closed;usask;carb905;verra", ocean_outfall="iso_oae;tyka;usask;carb905;verra")
dur = dict(tailings="A",slag_heap="A",cropland="A",closed_reactor="A",ocean_outfall="A")
led=[]
for k in S:
    q = 1e6 if k[1]=="achievable" else 1e7; r=burden(k,q)
    led.append(dict(zip(cols,["mrv",f"{k[0]}_{k[1]}","AI calculation from price lists, field variances and assumed systematic error",2025,round(r["claim"],2),"","","",dur[k[0]],q/1e6,
      "audit, staff, site monitoring, sampling, registry levy, value of uncredited tonnes at $5","everything except MRV; divide by the route's net factor for net tonnes",bind[k[0]],src[k[0]],"D"])))
for k in [x for x in S if x[1]=="achievable"]:
    r=burden(k,1e6); v=r["claim"]-r["fee"]-600*P["audit_h"]/1e6+3.0
    led.append(dict(zip(cols,["mrv",f"{k[0]}_published_isometric_fee","AI calculation with published registry fee",2025,round(v,2),"","","",dur[k[0]],1.0,
      "as achievable case, with the $3/t fee (includes verification body) replacing levy and auditor","everything except MRV",
      "registry certification fee",src[k[0]]+";isofee","D"])))
led.append(dict(zip(cols,["mrv","geologic_reference","survey averages, from ancillary note",2024,"2.6-83","","","","A","","MRV as reported by survey respondents","overlaps storage monitoring","small sample; undefined scope","ancillary;lse","S"])))
w("ledger.csv", led)

# ---------------- independent check: published registry fees, pairing, optimum --------------
# [S] isometric.com/pricing, fee bands embedded in the page; fee includes the verification body.
# Same bands for open and closed removal pathways from 50 kt/y up.
ISO = [(5e3,30),(1e4,25),(1.5e4,20),(2.5e4,15),(5e4,10),(7.5e4,8),(1e5,7),(1.5e5,6),(2e5,5),(2.5e5,4),(3e5,3.5),(3.5e5,3.4),(4e5,3.3),(4.5e5,3.2),(5e5,3.1),(math.inf,3.0)]
# [S] puro.earth/fees, EUR per CORC by volume (verification body not included [A]); EUR 1.13 [U]
PURO = {1e5: 4.00, 1e6: 0.90, 1e7: 0.40}
PURO_PREM = dict(tailings=1.06, slag_heap=1.06, cropland=1.12, closed_reactor=1.12, ocean_outfall=1.0)  # [A] mapping
def iso_fee(q): return next(f for top,f in ISO if q < top)
print("\n== independent check: achievable case with published registry fees, $/t stored")
print("setting          t/y      model(Verra levy)  Puro      Isometric(incl. VVB)")
fees=[]
for k in [x for x in S if x[1]=="achievable"]:
    for q in (1e5,1e6,1e7):
        r=burden(k,q); base=r["claim"]
        puro=base-r["fee"]+PURO[q]*PURO_PREM[k[0]]*1.13
        iso=base-r["fee"]-600*P["audit_h"]/q+iso_fee(q)   # fee replaces levy and our auditor hours
        fees.append(dict(setting=k[0],t_per_year=int(q),model_levy=round(base,2),puro=round(puro,2),isometric=round(iso,2),isometric_fee=iso_fee(q)))
        print(f"{k[0]:15s}{q:9.0e}{base:12.2f}{puro:14.2f}{iso:12.2f}")
w("registry_fees.csv", fees)
print(f"\ndelay cost of crediting every 5 years instead of yearly: ${delay_cost(5):.2f}/t")
for D in (D_cass_worked,):
    a=burden(("tailings","achievable"),1e6); b=burden(("tailings","achievable"),1e6,noise=sig_tail/2)
    print(f"tailings, paired resampling (difference SD = half of one-sample SD): s {a['s']:.2f} -> {b['s']:.2f}, claim ${a['claim']:.2f} -> ${b['claim']:.2f}")
a=burden(("cropland","achievable"),1e6,noise=sig_crop*2**.5)
print(f"cropland with no pairing (independent resampling): s {a['s']:.1f}, claim ${a['claim']:.2f}")

def analytic_N(c,Q,z,u,s):
    """root of c/Q = V z s^2 / (2 N^2 sqrt(u^2+s^2/N)) by bisection."""
    lo,hi=1.0,1e12
    for _ in range(200):
        m=math.sqrt(lo*hi)
        if V*z*s*s/(2*m*m*math.sqrt(u*u+s*s/m)) > c/Q: lo=m
        else: hi=m
    return lo
for label,u in (("cropland achievable, no systematic term",0.0),("cropland achievable, u=0.2",0.2)):
    r=burden(("cropland","achievable"),1e6,u=u)
    extra = f", closed form (5zsQ/2c)^(2/3) = {(V*Z['P30']*r['s']*1e6/(2*crop_c))**(2/3):.1f}" if u==0 else ""
    print(f"optimum check, {label}: script N {r['N']:.1f}, derivative root {analytic_N(crop_c,1e6,Z['P30'],u,r['s']):.1f}{extra}")
