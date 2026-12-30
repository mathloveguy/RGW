#!/usr/bin/env python3
"""Installed cost of a passive wind-driven contactor. Stdlib only, deterministic.
Tags: [S] opened source, [D] derived, [A] assumed, [U] search snippet only.
"Surface" = exposed sorbent face; a sheet has two, so 1 m2 sheet = 2 m2 surface."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
YR = 3.156e7
C = 420e-6 * 101325 / (8.314 * 298.15) * 0.04401     # kg CO2/m3 air [D]
CM = C / 0.04401                                       # mol/m3
RHO, NU, DIFF = 1.18, 1.56e-5, 1.60e-5                 # air 25 C, CO2 in air [A] handbook
K_KOH = 1.3e-3                                         # m/s [S via cycle note] Keith 2018
UP = 0.90                                              # uptime [A], as in cycle note
CRF = (0.05, 0.075, 0.125)
ACRE, FT, FT2 = 4046.86, 0.3048, 0.092903

def head(t): print("\n== " + t)
def ks_of(umol): return umol * 1e-6 / CM               # m/s
def fresh(ks): return ks * C * YR                      # kg/m2/yr

# ---------- 1. aerodynamics ----------
def flow(U, a, K0):
    """Speed u inside channels with loss coefficient k=a/u+K0 facing free wind U.
    u/U = 1/(1+k/4) for k<4 (porous plate), 1/sqrt(k) above (full stagnation)."""
    lo, hi = 1e-6, U
    for _ in range(50):
        u = (lo + hi) / 2
        k = a / u + K0
        r = 1 / (1 + k / 4) if k < 4 else 1 / math.sqrt(k)
        if r * U > u: lo = u
        else: hi = u
    return u
K0 = 1.5                                               # entry + exit loss [A]
def rayleigh(mean, n=24):
    """equal-probability wind speeds"""
    s = mean * math.sqrt(2 / math.pi)
    return [s * math.sqrt(-2 * math.log(1 - (i + .5) / n)) for i in range(n)]
def uptake(s, L, ks, winds):
    """kg CO2 per m2 surface per year at 100 % uptime; gap s, depth L, laminar slot."""
    Dh = 2 * s
    ka = 7.54 * DIFF / Dh
    K = 1 / (1 / ks + 1 / ka)
    a = 96 * NU * L / Dh ** 2                          # k = 4 f L/Dh, f = 24/Re
    X = 2 * L / s
    tot = 0
    for U in winds:
        u = flow(U, a, K0)
        tot += u * (1 - math.exp(-K * X / u))
    return tot / len(winds) * C * YR / X

head("1. Air side")
print(f"CO2 {C*1e3:.3f} g/m3; KOH film {K_KOH*CM*1e6:.1f} umol/m2/s = {fresh(K_KOH):.1f} kg/m2/yr;"
      f" 10/100 umol = {fresh(ks_of(10)):.0f}/{fresh(ks_of(100)):.0f} kg/m2/yr")
W = rayleigh(5.0)                                      # [A] good open site, 5 m/s at 5 m
for s in (.005, .01, .02, .05):
    print(f" gap {s*1e3:3.0f} mm: " + "; ".join(
        f"L={L} m X={2*L/s:.0f} {uptake(s,L,K_KOH,W):.1f}" for L in (.5, 1, 2, 5)) + " kg/m2/yr")

# ---------- 2. loads ----------
def q(V, Kz=0.87, Kd=0.85): return 0.613 * Kz * Kd * V * V   # Pa; ASCE 7 form [S skyciv for Kd], Kz [A]
CASES = ("low", "central", "high")
V = dict(low=40, central=45, high=50)                  # 3-s gust m/s [A]
GCF = dict(low=0.85, central=1.1, high=1.36)           # gust 0.85 x Cf 1.0/1.3/1.6 [S 1.6 lattice; A]
H = 5.0                                                # height m [A]
P = {c: q(V[c]) * GCF[c] / 1e3 for c in CASES}         # kPa on block front
head("2. Storm load on the front of a dense block")
for c in CASES: print(f" {c}: gust {V[c]} m/s, q {q(V[c]):.0f} Pa, net {P[c]:.2f} kPa")
shear = 1.18 * 0.015 * 45 ** 2                         # drag coefficient 0.015 [A]
print(f" interior of a wide low canopy: about {shear:.0f} Pa of ground = {shear*50.6/1e3:.1f} kN per hop pole"
      f"; a dense front carries {P['central']*1e3/shear:.0f}x more per m2")

# ---------- unit prices ----------
STRAND = 0.93 / FT / (15400 * 4.448e-3) * 2.2          # $/(kN working * m) [S] lifting.com; SF 2.2 [A]
WAGE = dict(low=6, central=30, high=50)                # $/h loaded; US field wage 18.58 [S]; low = low-wage country [A]
ANCH = dict(low=2, central=4, high=8)                  # $/kN working, installed [A]
CPI14 = 1.36                                           # 2014->2025 [A]
POLE = ((2120+1350)/80 + (313+750+480)/80) * CPI14     # hop pole set in ground [S MSU E3236]
PM = dict(low=.7, central=1., high=1.6)
STEEL = dict(low=1.5, central=3.0, high=4.5)           # $/kg fabricated galvanized erected [A]
OH = dict(low=1.15, central=1.45, high=1.90)           # engineering, contractor, contingency [A]
print(f" strand ${STRAND:.3f}/kN-m; hop pole set ${POLE:.0f} each")

D_HOP = 0.127                                          # m, hop field pole diameter [A]; source gives price only
def post_factor(p):
    """Independent check: two post lines share the front load; each 8 m bay post, guyed at the top,
    bends with M = (p*H*8/2)*H/8. Round timber, 50 MPa [A], load factor 1.6 [A]; cost as diameter^2."""
    M = 1.6 * p*1e3*H*8/2 * H/8
    d = (32*M/(math.pi*50e6))**(1/3)
    return max(1.0, (d/D_HOP)**2)
def guyed(c, p=None):
    """$ per m2 of front: posts every 8 m in two lines, guys both ways, 4 cable lines"""
    p = P[c] if p is None else p
    T = p * H / 2 * math.sqrt(2)                       # kN per m width
    guys = 2 * T * H * math.sqrt(2) * STRAND
    cat = p * H * 8 / 0.8 * STRAND                     # catenary, 10 % sag, 8 m span, total over lines
    anch = 2 * T * ANCH[c]
    posts = 2 / 8 * POLE * PM[c] * post_factor(P[c] if p is None else p)
    lab = 0.6 * WAGE[c]                                # rigging h per m width [A]
    return dict(guys=guys/H, cables=cat/H, anchors=anch/H, posts=posts/H, rigging=lab/H, fittings=.2*(guys+cat+posts)/H)
def rack(c):
    kg = dict(low=12, central=30, high=60)[c]          # kg steel per m2 front [A]
    up = P[c] * H * H / 2 / 2.0                        # uplift kN/m, 2 m base
    return dict(steel=kg*STEEL[c], anchors=2*up*ANCH[c]/H)
head("Structure per m2 of block front, before overhead")
for c in CASES:
    g, r = guyed(c), rack(c)
    print(f" {c}: guyed {sum(g.values()):.1f} (" + ", ".join(f"{k} {v:.1f}" for k, v in g.items())
          + f"); steel rack {sum(r.values()):.0f}")

# ---------- 3. sheet costs per m2 of surface ----------
GSM = dict(low=50, central=100, high=200)              # [A]
PKG = dict(low=1.24, central=1.98, high=2.20)          # $/kg nonwoven Q1 2026 China/US/Germany [S]
UV = dict(low=1.1, central=1.3, high=1.5)              # stabiliser, slitting, hems, freight [A]
HRS = dict(low=5*211/60/(30*67.06*7.01), central=.013, high=260/1e4)  # h/m2 sheet: low [S/D] UMN machine drape; high [S] 260 h/ha; central [A]
FAST = dict(low=.01, central=.05, high=.15)            # clips, battens $/m2 surface [A]
TENS = 2.0 * 1.0 / (8 * .003)                          # N/m to hold 3 mm bow under 2 Pa over 1 m [D/A]
FR = {c: TENS/1e3 * 7850/150e3 * STEEL[c] * 4 / 2 for c in CASES}   # reacting frame, 4x for bending [A]
def sheet(c):
    return dict(fabric=GSM[c]/1e3*PKG[c]*UV[c]/2, hanging=HRS[c]*WAGE[c]/2, fasteners=FAST[c], tension_frame=FR[c])
FILL = dict(low=.40, central=250/210, high=250/210*1.25)  # $/m2 [D from Keith <250 $/m3 at 210 m2/m3]; low [A] thin PP honeycomb
def fillc(c): return dict(fill=FILL[c], hanging=dict(low=.3, central=.6, high=1.2)[c]*WAGE[c]/210)
FAB_LIFE = dict(low=10, central=6, high=3)             # yr [S vendor 3-12 yr by type]
MAINT = dict(low=.01, central=.02, high=.04)           # /yr; PV total O&M 1.8 % [S/D], cooling tower 4 % [S]
head("3. Per m2 of surface, before overhead")
print(f" sheet tension {TENS:.0f} N/m; machine-draped net labour {HRS['low']*1e3:.2f} h per 1000 m2")
for c in CASES: print(f" {c}: " + ", ".join(f"{k} {v:.3f}" for k, v in sheet(c).items()) + f" = {sum(sheet(c).values()):.3f}")

# ---------- 5. concepts ----------
GAPS = [.004, .006, .008, .01, .0125, .015, .02, .03, .05]
DEPTHS = [.25, .5, .75, 1, 1.5, 2, 3, 4, 6]
def ann(i, n): return i/(1-(1+i)**-n)
def rate(crf, n=25):                                   # interest rate implied by the charge over 25 y [A]
    lo, hi = 1e-6, 1
    for _ in range(60):
        m = (lo+hi)/2
        if ann(m, n) < crf: lo = m
        else: hi = m
    return lo
IR = rate(.075)
def extra(c): return ann(IR, FAB_LIFE[c]) - .075       # renewal above the 25-y charge, no double count
def annual(rep, other, c, crf):
    """$/m2/yr: capital charge + sheet renewal + maintenance"""
    return crf*(rep+other) + rep*extra(c) + MAINT[c]*(rep+other)
def block(c, front, item, renew, ks, winds, gaps=GAPS, mind=.01):
    best = None
    m, F = sum(item.values())*OH[c], front*OH[c]
    rep = sum(item[k] for k in renew)*OH[c]
    for s in gaps:
        if s < mind: continue
        for L in DEPTHS:
            X = 2*L/s
            up = uptake(s, L, ks, winds)*UP/1e3
            a = annual(rep, m-rep+F/X, c, .075)
            if best is None or a/up < best['tot']:
                best = dict(s=s, L=L, X=X, up=up, cap=m+F/X, wind=F/X, rep=rep, tot=a/up)
    b = best
    b['cc'] = [r*b['cap']/b['up'] for r in CRF]
    b['ren'] = b['rep']*extra(c)/b['up']
    b['mnt'] = MAINT[c]*b['cap']/b['up']
    b['front_t'] = b['up']*b['X']
    return b
VD = 0.02                                              # m/s air resupply to a large field [A], range .01-.05
def house(c, G, ks):
    """canopy with A m2 surface per m2 ground; series resistance to the atmosphere"""
    it = sheet(c); m = sum(it.values())*OH[c]; rep = (it['fabric']+it['hanging']+it['fasteners'])*OH[c]
    best = None
    for i in range(1, 400):
        A = i*.1
        up = C*YR*VD*ks/(VD+ks*A)*UP/1e3
        a = annual(rep, m-rep+G/A, c, .075)
        if best is None or a/up < best['tot']:
            best = dict(X=A, up=up, cap=m+G/A, wind=G/A, rep=rep, tot=a/up)
    b = best; b['cc'] = [r*b['cap']/b['up'] for r in CRF]
    b['ren'] = b['rep']*extra(c)/b['up']; b['mnt'] = MAINT[c]*b['cap']/b['up']
    return b
HOP = (313+750+2120+1350+689+1000+500+480+240)/ACRE*CPI14        # $/m2 ground, 2025 [S MSU, D]
RAISIN = (6160/ACRE, 8580/ACRE)                                  # [S] AH 534.77
SHADE = (1.81/FT2, 2.13/FT2)                                     # [S] AH 534.75
GROUND = dict(low=RAISIN[0], central=HOP, high=sum(SHADE)/2)     # already contractor prices
MIND = dict(low=.01, central=.015, high=.02)                     # closest free sheet gap [A]
RATES = (("10 umol", ks_of(10)), ("KOH 22", K_KOH), ("100 umol", ks_of(100)))
RES = {}
def concept(n, c, ks):
    if n == "A curtains": return block(c, sum(guyed(c).values()), sheet(c), ("fabric","hanging","fasteners"), ks, W, mind=MIND[c])
    if n == "B trellis strips": return house(c, GROUND[c], ks)
    r = block(c, min(sum(guyed(c).values()), 1e9) if c == "low" else sum(rack(c).values()), fillc(c), (), ks, W, gaps=[2/210], mind=0)
    return r
NAMES = ("A curtains", "B trellis strips", "C cassettes")
head("5-6. Concepts (7.5 % optimum); $/t = capital charge at 5/7.5/12.5 % | sheet renewal | maintenance | total at 7.5 %")
print(f" ground structure $/m2: hop {HOP:.2f}, raisin overhead {RAISIN[0]:.2f}-{RAISIN[1]:.2f}, shade house {SHADE[0]:.1f}-{SHADE[1]:.1f}")
rows = []
for n in NAMES:
    for c in CASES:
        for rn, ks in RATES:
            b = concept(n, c, ks); RES[n, c, rn] = b
            print(f" {n:16} {c:7} {rn:8} ${b['cap']:.2f}/m2 (structure {b['wind']:.3f}) "
                  + (f"gap {b['s']*1e3:.1f} mm depth {b['L']} m " if 's' in b else "") + f"X {b['X']:.1f} uptake {b['up']*1e3:.1f} kg | "
                  + "/".join(f"{x:.2f}" for x in b['cc']) + f" | {b['ren']:.2f} | {b['mnt']:.2f} | {b['tot']:.2f}")
            rows.append([n, c, rn, f"{b['cap']:.3f}", f"{b['X']:.1f}", f"{b['up']*1e3:.1f}"] + [f"{x:.2f}" for x in b['cc']] + [f"{b['ren']:.2f}", f"{b['mnt']:.2f}", f"{b['tot']:.2f}"])
K = "KOH 22"
head("Wind-speed sensitivity, concept A central, KOH rate")
for mw in (3.5, 5, 7.7):
    b = block("central", sum(guyed("central").values()), sheet("central"), ("fabric","hanging","fasteners"), K_KOH, rayleigh(mw), mind=.015)
    print(f" {mw} m/s: ${b['cap']:.2f}/m2, uptake {b['up']*1e3:.1f}, depth {b['L']}, ${b['tot']:.2f}/t")
print(" one-factor swings, concept A at KOH rate, $/m2 installed (central %.2f):" % RES["A curtains","central",K]['cap'])
base = {d: dict(globals()[d]) for d in ("GSM","PKG","HRS","WAGE","OH","FAST","V")}
for d in base:
    out = []
    for c in ("low", "high"):
        globals()[d]["central"] = base[d][c]
        P["central"] = q(V["central"])*GCF["central"]/1e3
        b = concept("A curtains", "central", K_KOH); out.append(f"{b['cap']:.2f} (${b['tot']:.1f}/t)")
        globals()[d]["central"] = base[d]["central"]
    P["central"] = q(V["central"])*GCF["central"]/1e3
    print(f"  {d}: {out[0]} to {out[1]}")
for lf in (3, 10, 20):
    FAB_LIFE["central"] = lf; print(f"  sheet life {lf} y: ${concept('A curtains','central',K_KOH)['tot']:.2f}/t")
FAB_LIFE["central"] = 6

head("Storm strategy, concept A central")
b = RES["A curtains", "central", K]
full = sum(guyed("central").values()); furl = sum(guyed("central", P["central"]*(25/45)**2).values())
sv = (full-furl)*OH["central"]/b['X']
print(f" full-load structure {full:.1f} $/m2 front, furled at 25 m/s {furl:.1f}; furling saves ${sv:.4f}/m2 surface"
      f" of ${b['cap']:.2f}; storm-rated structure is {b['wind']/b['cap']*100:.0f} % of cost")
it = sheet("central"); loss = (it['fabric']+it['hanging']+it['fasteners'])*OH["central"]
print(f" losing every sheet once costs ${loss:.2f}/m2 = ${loss/b['up']:.1f}/t of one year's CO2; a 1-in-20-year loss adds ${loss/20/b['up']:.2f}/t")
ice = 2*.005*917
print(f" 5 mm of ice per face weighs {ice:.1f} kg/m2 sheet, {ice/.1:.0f}x the fabric; block {ice*b['X']/2/1:.0f} kg per m2 front")
v_out = P['central']*1/(8*.1)
print(f" outermost sheet broadside between 1 m battens, 10 % sag: {v_out:.2f} kN/m tension")

head("Floor: thinnest fabric, machine handling, no overhead, no profit")
fl = .020*1.24/2 + HRS['low']*WAGE['low']/2 + FR['low'] + sum(guyed('low').values())/400
print(f" ${fl:.3f}/m2 = ${.075*fl/(fresh(K_KOH)*UP/1e3):.2f}/t capital charge at KOH rate")
print(" Installed $/m2 allowed by a contactor budget B $/t at 7.5 % capital charge only, no renewal, KOH rate, fresh air:")
for B in (0.5, 1, 2, 5): print(f"  B={B}: {B*fresh(K_KOH)*UP/1e3/.075:.2f}")

print(" Installed $/m2 allowed once renewal, maintenance and real uptake count (concept A, KOH rate):")
for c in CASES:
    b = RES["A curtains", c, K]
    print(f"  {c}: yearly cost is {b['tot']*b['up']/b['cap']*100:.0f} % of installed cost; " + ", ".join(f"${B}/t allows {b['cap']*B/b['tot']:.2f}" for B in (1, 2, 5)))
b = RES["A curtains", "central", K]
print(f" uptake is {b['up']/(fresh(K_KOH)*UP/1e3)*100:.0f} % of the fresh-air value; if wind lines up with the gaps 70 % of the time, central total ${b['tot']/.7:.1f}/t")

head("Land")
g = C*YR*VD/1e3
print(f" air resupply {VD*100:.0f} cm/s gives {g:.2f} t/m2/yr (range {g/2:.2f}-{g*2.5:.2f}): at least {1/g:.1f} m2 per t/yr ({.4/g:.1f}-{2/g:.1f})")
for c in CASES:
    b = RES["B trellis strips", c, K]; print(f" B {c}: {1/(b['up']*b['X']):.1f} m2 ground per t/yr with {b['X']:.1f} m2 surface per m2")
b = RES["A curtains", "central", K]
print(f" A central: block front {b['front_t']:.2f} t/yr per m2; {b['front_t']*H:.0f} t/yr per m run, rows at least {b['front_t']*H/g*2:.0f} m apart if half the resupply is captured")

head("Liquid film extras")
X, plan = b['X'], 2*H/b['s']
KEITH = 1.6*250/210
lo = 15*2/X + 15/plan + 50/plan; ce = 50*2/X + 29/plan + 150/plan; hi = 500*2/X + 29/plan + 300/plan
print(f" bottom-up drift eliminators, basin, piping/pumps: ${lo:.2f}/{ce:.2f}/{hi:.2f} per m2; Keith contactor less fill ${KEITH:.2f}/m2")
pad = 1900/(8*2880/250*FT2); print(f" evaporative pad equipment ${pad:.0f}/m2 pad face, about ${pad/44:.1f}/m2 of wetted surface")
for n, x in (("low", lo), ("central", ce), ("Keith", KEITH)): print(f"  {n}: ${.075*x/(b['up']):.2f}/t capital charge")
pw = .1/H*9.81*H/.7                                    # W/m2 one wetted face, 0.1 kg/s per m width [A], eff .7
print(f" continuous wetting {pw:.1f} W/m2 = {pw*8.766/(b['up']*1e3)*1e3:.0f} kWh/t; at 3 % duty {pw*8.766*.03/(b['up']*1e3)*1e3:.0f} kWh/t")

head("Independent check: post strength, sheet stability, spacing, allowance")
print(" post cost multiplier " + ", ".join(f"{c} {post_factor(P[c]):.2f}" for c in CASES))
b = RES["A curtains", "central", K]
gap, L = b['s'], b['L']
ub = lambda U: flow(U, 96*NU*L/(2*gap)**2, K0)
kw = math.pi / 1.0                                     # 1 m between supports
udiv = math.sqrt(TENS*kw**2*gap/(4*RHO))               # alternate sheets bow opposite ways [D, quasi-1D inviscid]
print(f" gap {gap*1e3:.0f} mm, 1 m supports, {TENS:.0f} N/m: neighbouring sheets diverge above {udiv:.1f} m/s of flow between them")
for U in (5, 10):
    u = ub(U); T = 4*RHO*u*u/(gap*kw**2); span = math.pi/u*math.sqrt(TENS*gap/(4*RHO))
    ka = 7.54*DIFF/(2*gap); cap = 1-math.exp(-1/(1/K_KOH+1/ka)*2*L/gap/u)
    extra_t = FR['central']*(T/TENS-1)*OH['central']*(.075+MAINT['central'])/b['up']
    print(f"  free wind {U} m/s: flow {u:.1f} m/s, CO2 captured {cap*100:.0f} %, tension needed {T:.0f} N/m at 1 m"
          f" (frame +${extra_t:.1f}/t), or supports every {span:.2f} m at {TENS:.0f} N/m")
print(f" wet contact: a 50 um water film holds two sheets with about {2*.072/50e-6/1e3:.1f} kPa; 5 m/s dynamic pressure is {0.5*RHO*25:.0f} Pa")
for g_ in (.015, .02, .03, .05, .1):
    x = block("central", sum(guyed("central").values()), sheet("central"), ("fabric","hanging","fasteners"), K_KOH, W, gaps=[g_], mind=0)
    print(f"  fixed gap {g_*1e3:.0f} mm: depth {x['L']} m, ${x['cap']:.2f}/m2, ${x['tot']:.2f}/t")
print(" allowance, capital only, 90 % uptime, $/m2 (capital charge 5 / 7.5 / 12.5 %):")
for rn, ks in RATES:
    for B in (5, 1):
        print(f"  {rn} ${B}/t: " + " / ".join(f"{B*fresh(ks)*UP/1e3/r:.2f}" for r in CRF))
print(" allowance with renewal, maintenance, depletion (concept A central composition):")
for rn, ks in RATES:
    x = RES["A curtains", "central", rn]
    print(f"  {rn}: " + "; ".join(f"${B}/t " + " / ".join(f"{B*x['cap']/(x['tot']+x['cc'][i]-x['cc'][1]):.2f}" for i in range(3)) for B in (5, 1)))
print(f"  if the sheets never needed renewal: $5/t allows {5*b['cap']/(b['tot']-b['ren']):.2f}")
print(f" Riverland net in 2025 $: {36000*.75/1e4*1.34/2:.2f} per m2 surface (US CPI 2016-2025 x1.34 [A])")

# ---------- analogs ----------
INR, AUD = 88., .75                                    # INR/USD [A]; USD/AUD 2016 [A]
sil = 5.00/FT/.61
A = [ # structure, $/m2 ground lo,hi, $/m2 sheet lo,hi, faces, year, key, tag, note
("Drape hail net, material only",None,None,420/(99.97*7.01),None,2,2021,"umn2023","S","gross net area; needs trees as support"),
("Drape hail net, machine install+removal labour",None,None,HRS['low']*17,None,2,2021,"umn2023","D","5 people x 211 min (= 3.52 h/ha tractor time) = 17.6 person-h/ha"),
("Permanent citrus net, installed (Riverland)",36000*AUD/1e4,None,36000*AUD/1e4,None,2,2016,"riverland2016","S","AUD 36,000/ha"),
("Permanent cherry net, installed (Australia)",80000*.65/1e4,100000*.65/1e4,80000*.65/1e4,100000*.65/1e4,2,2025,"cherry_au","S","AUD 80-100k/ha; year not stated; 0.65 USD/AUD [A]"),
("Anti-bird/hail net norm (India)",35/INR,None,35/INR,None,2,2015,"nhb_india","S","subsidy norm, year approximate"),
("Shade net house, bamboo/tubular (India)",360/INR,710/INR,360/INR,710/INR,2,2015,"nhb_india","S","subsidy norm; year approximate"),
("Shade cloth house 0.4 ha+ (California)",SHADE[0],SHADE[1],SHADE[0],SHADE[1],2,2024,"boe534","S","posts, cables, flat shade fabric, 7-9 ft; range shared with hoop houses"),
("Hop trellis, no sheet (Michigan)",HOP/CPI14,None,None,None,None,2014,"msu_e3236","S","sum of trellis lines, 2014 $"),
("Raisin overhead trellis, no sheet (California)",RAISIN[0],RAISIN[1],None,None,None,2024,"boe534","S","$6,160-8,580/acre"),
("Fog collector",None,None,5,50,2,2018,"fog2018","S","life 5-10 y"),
("Silt fence, installed (South Dakota)",None,None,sil,None,2,2024,"sddot2024","S","$5.00/ft; 0.61 m height [A]; includes trenching"),
("Separator geotextile, laid (South Dakota)",3.31/.836127,None,3.31/.836127,None,1,2024,"sddot2024","S","rolled on the ground"),
("Chain-link fence 12 ft, stands in wind (California)",None,None,41.94/FT/(12*FT),None,2,2024,"boe534","S",""),
("PV tracker hardware",None,None,.04*220,.14*220,2,2026,"taiyang2026","S","$0.04/W India to $0.14/W US at 220 W/m2; no field labour"),
("Cooling-tower fill, material (Keith)",None,None,None,None,1,2018,"keith2018","D","1.19 per m2 surface"),
("Cooling-tower contactor, installed (Keith)",None,None,None,None,1,2018,"keith2018","D","3.10 per m2 surface, from cycle note"),
]
head("Analogs: $/m2 of exposed surface")
f = lambda x: "" if x is None else f"{x:.2f}"
with open(os.path.join(HERE, "analogs.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["structure","usd_per_m2_ground","usd_per_m2_sheet","usd_per_m2_exposed_surface","year","source_key","tag","note"])
    for n, g0, g1, s0, s1, fa, y, k, t, nt in A:
        r = lambda a, b: f(a) + ("-"+f(b) if b is not None else "")
        e = nt.split()[0] if n.startswith("Cooling") else (r(s0/fa, s1/fa if s1 else None) if s0 else "")
        w.writerow([n, r(g0, g1), r(s0, s1), e, y, k, t, nt]); print(f" {n}: ground {r(g0,g1)} sheet {r(s0,s1)} surface {e}")
with open(os.path.join(HERE, "concepts.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow("concept,case,uptake_rate,installed_usd_per_m2_surface,surface_ratio,uptake_kg_m2_yr,capital_5pct,capital_7.5pct,capital_12.5pct,sheet_renewal,maintenance,total_7.5pct_usd_per_t".split(",")); w.writerows(rows)
with open(os.path.join(HERE, "ledger.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","))
    for n in NAMES:
        lo, ce, hi = (RES[n, c, K]['tot'] for c in CASES)
        w.writerow(["contactor component", n+", KOH-film rate, low to high", "AI calculation", "mixed 2014-2026", f"{lo:.2f}-{hi:.2f} (central {ce:.2f})", "", "", "", "", "",
            "contactor capital at 7.5%; sheet renewal; maintenance", "sorbent; regeneration; liquid handling; storage; land; MRV; decommissioning; net factor",
            "sheet handling and renewal" if n[0] != "C" else "packing price", "msu_e3236; boe534; umn2023; emr2026; keith2018", "D"])
SRC = [
("lackner2009","https://www.columbia.edu/cu/alliance/documents/EDF/Wednesday/Lackner_Euro%20Physics%20Special%20Topics,%20clean.pdf","Sec. 3: 10-100 umol/m2/s; 50-500 m2 per m2 front; stagnation pressure","opened"),
("keith2018","https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf","Not reopened here; values taken from routes/cycle","opened_by_cycle_study"),
("steuben2025","https://steubencountyny.gov/Archive.aspx?ADID=2459","Not reopened here; geotextile bids from routes/cycle","opened_by_cycle_study"),
("umn2023","https://www.frontiersin.org/journals/insect-science/articles/10.3389/finsc.2023.1266426/pdf","Table of costs: DrapeNet $420 per 99.97 x 7.01 m; five people, 211 minutes; posts $15","opened"),
("msu_e3236","https://cropsandsoils.extension.wisc.edu/files/2023/08/Estimated_Costs_of_Producing_Hops_in_Michigan_E3236.pdf","Table 1: 2014 hop yard establishment per acre","opened"),
("cornell_hops2015","https://hops.cals.cornell.edu/files/2023/02/Hops_COP_NY-_April_2015.pdf","Same budget format; cross-check only","opened"),
("boe534","https://boe.ca.gov/meetings/pdf/2023/ah53424.pdf","AH 534.75 shade cloth houses; 534.77 trellis; 534.71 fences (January 2024)","opened"),
("nhb_india","https://nhb.gov.in/hindi/pdf/Cost%20Norms.pdf","Shade net house and anti-bird/hail net norms, Rs/m2","opened"),
("riverland2016","https://data.environment.sa.gov.au/Content/Publications/Netting%20Over%20Citrus%20in%20the%20Riverland%20June%202016.pdf","approximately AU$36,000 per hectare for material and installation","opened"),
("cherry_au","https://www.cherrygrowers.org.au/cherry-industry-essentials/bird-deterrent-case-study/","$80,000 to $100,000 per hectare","opened"),
("fog2018","https://mdpi.com/2073-4441/10/4/372/pdf","Sec. 2: $25-50/m2 mesh; $5/m2 Morocco; life 5-10 y; 120 km/h fabric","opened"),
("sddot2024","https://dot.sd.gov/media/qqhgg24h/2024-bid-item-price-report.pdf","734E0602 low flow silt fence $5.00/ft; 831E0210 separator fabric $3.31/sq yd","opened"),
("tdot2024","https://www.tn.gov/content/dam/tn/tdot/construction/previous_lettings/Const_aup2024.pdf","Silt fence $2.22-7.83/ft; cross-check only","opened"),
("taiyang2026","https://taiyangnews.info/technology/balancing-cost-and-value-in-solar-tracker-systems","Tracker $0.04/W India to about $0.14/W US; vendor statements","opened"),
("seto2026","https://www.energy.gov/eere/solar/solar-photovoltaic-system-cost-benchmarks","PV-only MSP $1.18/Wdc, O&M $21/kWdc-yr, 22 % modules; structure $/m2 only in an image or program file","opened"),
("nrel92536","https://docs.nlr.gov/docs/fy25osti/92536.pdf","Author: request rejected. Independent check: Table A-3, utility PV 2024 labor $0.24/Wdc, BOS $0.33/Wdc (includes electrical); no racking-only $/m2","opened"),
("emr2026","https://www.expertmarketresearch.com/price-forecast/non-woven-fabric-price-trends","Nonwoven fabric $/kg Q1 2026: China 1.24, US 1.98, Germany 2.20","opened"),
("lifting","https://lifting.com/wire-rope-ehs-038.html","3/8 in EHS strand $0.93/ft, 15,400 lb; vendor list price","opened"),
("unl_wage2025","https://cropwatch.unl.edu/news/april-hired-workers-3-gross-wage-rate-increased-3-previous-year","US field worker wage $18.58/h, April 2025","opened"),
("freshplaza2016","https://www.freshplaza.com/north-america/article/2164799/increasing-demand-for-anti-insect-nets","about 260 hours per hectare to install nets","opened"),
("eyouagro","https://eyouagro.com/guides/agricultural-netting-lifespan/","Net field life 3-12 y by type; manufacturer claim","opened"),
("iceg2023","https://www.issmge.org/uploads/publications/116/117/ICEG2023-198.pdf","Unstabilised PP nonwoven 500 g/m2, Portugal: 26 % strength loss at 6 months, >90 % by 18-21 months (independent check got HTTP 403; not re-verified)","opened"),
("porous2023","https://arxiv.org/pdf/2303.00711","Table 1: drag coefficient vs solidity for woven screens","opened"),
("skyciv","https://skyciv.com/docs/load-generator/wind/asce-7-wind-load-calculations-open-signs-frames/","ASCE 7 open-frame Cf 2.0/1.8/1.6; Kd 0.85 (secondary source)","opened"),
("stolaroff2006","https://www.cmu.edu/ceic/assets/docs/publications/phd-dissertations/2006/joshuah-stolaroff-phd-thesis-2006.pdf","Table 3.2 cooling towers $1,800-8,000 per m2 section; demister quote $500/m2; O&M 4 %/y","opened"),
("aces2019","https://www.aces.edu/blog/topics/farming/greenhouse-cooling/","Cooling pad equipment $1,800-2,000 for 30 x 96 ft house","opened"),
("wedac2025","https://www.osti.gov/servlets/purl/2998334","Georgia Tech wind-driven contactor: $231.8/t estimated; bed capital 16 %","opened"),
("nsw_dpi2017","https://www.dpi.nsw.gov.au/__data/assets/pdf_file/0004/752314/Wind-netting-Economics-Falivene-2017-Citrus-roadshow-.pdf","Citrus netting economics","could_not_open"),
("shrp_h320","https://www.maine.gov/mdot/mlrc/docs/technical/SnowFenceGuideSHRP-H-320.pdf","Snow fence guide","could_not_open"),
("puglisi2026","https://iris.unisalento.it/retrieve/4faad847-e43a-4c76-ba85-8f2ac91ed659/2026_Puglisi%20et%20al._applsci-16-04318_compressed.pdf","HDPE net ageing tests","could_not_open"),
]
with open(os.path.join(HERE, "sources.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["key","url","what_was_read","date_opened","status"])
    for k, u, r, st in SRC: w.writerow([k, u, r, "2026-12-31", st])
