#!/usr/bin/env python3
"""Design study: fermentation CO2 stored underground (biogenic point source, NOT direct air capture).
2025 USD per NET tonne. Standard library, deterministic, no network. Writes every CSV in this folder.
Tags: [S] read in an opened source, [D] derived here, [A] assumed, [U] search excerpt only, [N] sibling note
(FER = replication/fermentation, BIO = biogenic_e20, ANC = replication/ancillary, BAS = basis)."""
import bisect, csv, math, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent
SEED, N = 20261231, 200_000
CHG = 0.075                                   # study rule: flat yearly charge on capital
CEPCI = {2011: 541.7*207.6/228, 2013: 541.7*218.3/228, 2015: 541.7*225.8/228, 2017: 567.5, 2020: 596.2,
         2022: 816.0, 2023: 797.9, 2025: 807.7}                                   # [N] BAS indices.csv
GDP = {2017: 100.0, 2018: 102.291, 2019: 103.979, 2020: 105.377, 2021: 110.159, 2022: 118.026, 2025: 128.893}  # [N] BAS
cap25 = lambda y: CEPCI[2025]/CEPCI[y]
T_PER_MMGAL = 6.31*0.45359237*1000            # t CO2 per million gallons [N FER, NETL 6.31 lb/gal]
tri = lambda r, a, m, b: r.triangular(a, b, m)
sink = lambda n=20, i=0.03: i/((1+i)**n-1)    # [N FER] 3% real closure fund

# ------------------------------------------------ ADM final report, Table 1 [S] (nominal $)
ADM = {"total": 208_275_489, "definition": 2_563_448, "design": 7_485_298, "construction": 155_104_024,
       "c_compression_pipeline": 50_154_000, "c_substation": 45_412_275, "c_training": 4_276_913,
       "c_injection_monitoring": 49_439_919, "c_mva": 3_797_690, "c_management": 2_023_227, "operation": 43_122_718,
       "o_management": 2_798_862, "o_compression_pipeline": 35_141_553, "o_substation": 82_052,
       "o_training": 508_058, "o_injection_monitoring": 3_847_861, "o_mva": 744_332}
ADM_T, SOFTWARE = 2_829_554, 19.0e6
YEARS = (30-7+1+31+30+31+31+30+31+30+31)/365 + 4 + 273/365     # 7 Apr 2017 to 30 Sep 2022
ADM_TPY = ADM_T/YEARS
TONS = {2017: 507157, 2018: 525670, 2019: 520572, 2020: 521568, 2021: 447587, 2022: 430522}   # [S] Table 2
OPIDX = sum(TONS.values())/sum(t*GDP[y]/GDP[2025] for y, t in TONS.items())     # tonne-weighted deflator [D]
CAP_ALL = ADM["total"]-ADM["operation"]
CAP_CORE = CAP_ALL-SOFTWARE-ADM["c_training"]
OP_CORE = ADM["operation"]-ADM["o_training"]

# ------------------------------------------------ Trimeric for ISGS, OSTI 1871212, Table 7-1 [S] (2020 $)
GAS = [(246e3, 15.3, 112), (383e3, 22.5, 112), (450e3, 24.8, 112), (1e6, 53.0, 112), (3e6, 81.7, 76), (6e6, 123.5, 76)]
LIQ = [(246e3, 17.2, 154), (383e3, 23.7, 154), (450e3, 26.1, 154), (1e6, 55.8, 154), (3e6, 86.0, 133), (6e6, 130.0, 133)]
def curve(tab, q, col):
    """log-log interpolation; below the table, exponent 0.7 for cost [A]; kWh flat."""
    if q <= tab[0][0]:
        return tab[0][1]*(q/tab[0][0])**0.7 if col == 1 else tab[0][2]
    for a, b in zip(tab, tab[1:]):
        if q <= b[0]:
            f = math.log(q/a[0])/math.log(b[0]/a[0])
            return a[col]*(b[col]/a[col])**f
    return tab[-1][1]*(q/tab[-1][0])**0.6 if col == 1 else tab[-1][2]
skid = lambda q, liq=False: curve(LIQ if liq else GAS, q, 1)*1e6*cap25(2020)      # 2025 $, engineering estimate

# ------------------------------------------------ Red Trail filings [S]: ethanol gallons, electricity $/gal
RT = [("H1 FY2022 (before capture)", 50_354_306-15_899_612, .048), ("FY2021 (before capture)", 51_893_094, .045),
      ("FY2020 (before capture)", 56_510_517, .042), ("FY2022 (4 months of capture)", 66_268_466, .052),
      ("9 months to Jun 2023 (capturing)", 48_317_107, .090), ("FY2023 as printed in 10-K", 64_779_275, .074),
      ("quarter to Dec 2023", 16_704_306, .118), ("quarter to Jun 2024", 15_292_810, .096),
      ("FY2024 as printed in 10-K", 67_122_136, .035), ("quarter to Dec 2024", 16_559_396, .095)]
RT_TPY = 180_000*12/14                        # [N BIO] 180,000 t captured June 2022 to July 2023
rt_q = (.090-.048)*48_317_107/(RT_TPY*.75)    # $/t captured, quarterly reports
rt_a = (.074-.045)*64_779_275/RT_TPY          # $/t captured, annual report
KWH_RT = 184                                  # [N BIO] audited

# ------------------------------------------------ draws shared by all designs in one possible world
def world(r):
    w = dict(gas=tri(r, 100, 112, 136),       # [S] 112 estimate; 136 = installed ADM motors at full rate [D]
             liq=tri(r, 175, 184, 197),       # [N BIO]
             R=tri(r, 1.3, 1.65, 2.1),        # built cost over engineering estimate, from four built plants [D], shape [A]
             u=tri(r, .75, .87, .93),         # share of fermentation CO2 stored: ADM 87.3% then 70.3% [S]; Red Trail 0.90 [D]
             pND=tri(r, 60, 80, 95), pIL=tri(r, 60, 76, 95), pIN=tri(r, 65, 85, 105), pNE=tri(r, 42, 50, 80),
             gW=tri(r, .25, .42, .55), gE=tri(r, .30, .52, .65),       # t/MWh over the plant's life [A] around eGRID [N FER]
             other=tri(r, .005, .015, .03),   # other chain emissions and losses [A]
             out=tri(r, 0, .03, .15),         # outages [N FER]
             ins=tri(r, .005, .01, .02),      # insurance and property tax, share of capital [A]
             reg=tri(r, .5, 1.5, 3.5),        # verification and registry $/t [A], between the two notes
             store=tri(r, .8, 1.0, 1.6), closure=1e6*tri(r, 7, 9.4, 16), assure=1e6*tri(r, .1, .25, .6),
             rem=1e6*tri(r, .01, .04, .10)*tri(r, 1, 4, 15), land=tri(r, .25, 1.0, 2.5),
             wells=tri(r, .6, .8, 1.1), site=1e6*tri(r, 5, 9, 18), conn=1e6*tri(r, 1, 4, 12),
             mva=1e6*tri(r, 2, 4, 6), delay=r.random(), grant=r.random(), ext=r.random(), sell=tri(r, .3, .6, .9),
             pipe=tri(r, 51e3, 85e3, 119e3), adm_t=1e3*tri(r, 420, 516, 650), more=1e3*tri(r, 560, 780, 950),
             addcap=1e6*tri(r, 2, 10, 25), fee=tri(r, 14, 22, 45), rep=1e6*tri(r, 3, 8, 20), old=r.random(),
             idxA=tri(r, cap25(2015), cap25(2013), cap25(2011)), idxR=tri(r, .98, .99, 1.10), x=r.random(), y=r.random(),
             bfk=tri(r, 100, 150, 185), rte=1e3*tri(r, 150, 169, 180), bft=1e3*tri(r, 170, 187, 205),
             nfR=tri(r, .86, .873, .90), extra=1e6*tri(r, 1, 3, 7))
    hist = 0.0 if r.random() < .10 else tri(r, 95, 113, 136)*tri(r, 50, 62, 75)/1000   # power inside ADM's 12.42 [A]
    w["A"] = max(1.0e6, (ADM["o_compression_pipeline"]/YEARS-hist*ADM_TPY)*OPIDX)       # ADM non-power upkeep, 2025 $/y
    return w
WELLSET = 20.0e6*cap25(2013)                  # [S] ADM "Injection and monitoring wells CAPEX was ~$20.0 million"
STORE_OP = (ADM["o_injection_monitoring"]+ADM["o_mva"]+ADM["o_management"])/YEARS*OPIDX

LINES = ["capital", "power", "capture upkeep and labour", "injection and monitoring", "closure and assurance",
         "insurance and tax", "land, pore space, state fee", "repairs after incidents", "registry", "transport and storage fee"]
def total(w, cap, t, kwh, price, grid, upkeep, storage=1.0, landrate=None, statefee=0.0, fee=0.0, nf=None, regm=1.0, share=1.0):
    """Yearly cost lines and net tonnes. t = tonnes stored a year; upkeep and storage in $ a year."""
    s = 1.0 if storage else 0.0
    L = [CHG*cap, kwh*price/1000*t, upkeep, storage*STORE_OP*w["store"]*share,
         s*(w["closure"]*sink()+w["assure"])*share + .07*cap*sink(), w["ins"]*cap,
         (w["land"] if landrate is None else landrate)*t+statefee*t, s*w["rem"]*share, w["reg"]*regm*t, fee*t]
    return L, t*((1-kwh*grid/1000-w["other"]) if nf is None else nf)

def new_site(w, plants, wells, depth, price, grid, P, D, R=None, liq=False, km_in=(), statefee=0.0, life6=0.0,
             granted=False, strategy="wait", util=None, regm=1.0):
    """plants: tonnes a year of CO2 made at each. P: chance the permit stands. D: (low, mode, high) years of waiting."""
    u = (w["u"] if util is None else util)*(1-w["out"]); R = R or w["R"]
    q = sum(plants)
    a, m, b = D; c = (m-a)/(b-a) if b > a else 0                       # invert the triangular delay
    dl = a if b <= a else (a+math.sqrt(w["delay"]*(b-a)*(m-a)) if w["delay"] < c else b-math.sqrt((1-w["delay"])*(b-a)*(b-m)))
    carry = (1+CHG)**dl
    site = w["site"]*(.4 if granted else 1.0)
    K = sum(skid(p, liq) for p in plants)*R+w["conn"]*q/1.1e6+WELLSET*w["wells"]*depth*(1+.27*(wells-1))+w["mva"] \
        + sum(km/1.609*inch*w["pipe"]*cap25(2017) for km, inch in km_in)
    if w["grant"] > P:
        L = [0.0]*len(LINES); L[0] = CHG*(site*carry+(.9*K*carry if strategy == "build first" else 0))
        return L, 0.0
    cap = site*carry+K*(carry if strategy == "build first" else 1.0)
    t = q*u
    up = sum(w["A"]*(p*u/ADM_TPY)**.6 for p in plants)
    L, n = total(w, cap, t, w["liq"] if liq else w["gas"], price, grid, up, (t/ADM_TPY)**.3, None, statefee, regm=regm)
    if life6 and w["ext"] < life6:                                      # permit not extended: capital recovered in 6 years
        L[0] = cap*.075*1.075**6/(1.075**6-1)
    return L, n

# ------------------------------------------------ the designs
km = lambda a, b: 12742*math.asin(math.sqrt(math.sin(math.radians(b[0]-a[0])/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(math.radians(b[1]-a[1])/2)**2))
TOWN = {"Union City IN (Cardinal)": (40.1994, -84.8206), "Greenville OH (Andersons)": (40.1194, -84.6258),
        "Portland IN (POET)": (40.4356, -85.0019), "Pekin IL (Alto, 3 mills)": (40.5706, -89.6153),
        "Peoria IL (BioUrja)": (40.6928, -89.5906), "Hennepin IL (Marquis)": (41.2481, -89.3250)}
T = list(TOWN.values()); D_GRE, D_POR, D_PEO = km(T[0], T[1]), km(T[0], T[2]), km(T[3], T[4])
G = T_PER_MMGAL; ILFEE = .62                  # [U] search excerpt of 415 ILCS 5/59.17

def adm(w, full=False, stack=False, allcap=False):
    cap = (CAP_ALL if allcap else CAP_CORE)*w["idxA"]+w["rep"]+w["old"]*skid(383e3)
    t = w["adm_t"]*(1-w["out"]); base = w["adm_t"]
    if full:
        cap += w["addcap"]
        if w["x"] > .25: base = max(base, w["more"])                    # 25%: rate not reached [A]
        t = base*(1-w["out"])
    share = .9/(.9+2.0*.907) if stack and w["y"] < .7 else 1.0          # storage work shared with Broadwing [A]
    price = min(w["pIL"], 60) if stack else w["pIL"]
    return total(w, cap, t, w["gas"], price, w["gE"], w["A"]*(base/ADM_TPY)**.3, (base/ADM_TPY)**.3, .1, ILFEE,
                 regm=.6 if stack else 1.0, share=share)
def redtrail(w):
    t = w["rte"]*(1-w["out"])
    return total(w, 38.5e6*w["idxR"]+w["extra"], t, w["liq"], w["pND"], w["gW"], w["A"]*(t/ADM_TPY)**.6, (t/ADM_TPY)**.3, None, .08, nf=w["nfR"])
def blueflint(w):
    t = w["bft"]*(1-w["out"])
    return total(w, 60e6*(w["idxR"]+.02), t, w["bfk"], w["pND"], w["gW"], w["A"]*(t/ADM_TPY)**.6, (t/ADM_TPY)**.3, None, .08)
NEB = [130, 121, 55, 313, 100]                # Green Plains Central City, Wood River, York; ADM Columbus dry, wet [S, RFA]
def trail(w, price=None, fee=None):
    q = sum(NEB)*G*1.0; t = q*w["u"]*(1-w["out"])
    cap = 130e6/(306*G)*q*w["idxR"]           # [S] Green Plains' $130M for its three plants, same $ per t for ADM [A]
    up = sum(w["A"]*(p*G*w["u"]/ADM_TPY)**.6 for p in NEB)
    return total(w, cap, t, w["gas"]+12, price or w["pNE"], w["gW"], up, 0, .1, 0, w["fee"] if fee is None else fee)
def redtrail_gas(w):                          # what-if: same plant and tonnes, compression only
    return new_site(w, [67*G], 1, .7, w["pND"], w["gW"], 1.0, (0, 0, 0), granted=True, util=.90)
def cardinal(w, s="wait"): return new_site(w, [135*G], 1, .6, w["pIN"], w["gE"], .95, (0, .5, 1.5), granted=True, strategy=s)
def marquis(w, s="wait", life6=.25, **k): return new_site(w, [400*G], 1, .7, w["pIL"], w["gE"], .85, (.3, 1, 2.5), statefee=ILFEE, life6=life6, granted=True, strategy=s, **k)
def indiana(w, s="wait"):
    if w["grant"] > .80:                      # expansion refused: Cardinal alone, expansion studies lost
        g = w["grant"]; w["grant"] = 0; L, n = cardinal(w, s); w["grant"] = g
        L[0] += CHG*w["site"]*.6; return L, n
    return new_site(w, [135*G, 150*G*w["sell"], 90*G*w["sell"]], 2, .6, w["pIN"], w["gE"], .80, (1.5, 3, 5), km_in=[(D_GRE*1.2, 6), (D_POR*1.2, 6)], strategy=s)
def pekin(w, s="wait"): return new_site(w, [250*G, 135*G], 1, .65, w["pIL"], w["gE"], .75, (2, 3.5, 6), km_in=[(D_PEO*1.2, 8), (8, 10)], statefee=ILFEE, strategy=s)
def marquis_stack(w):
    p, w["pIL"] = w["pIL"], min(w["pIL"], 60)
    o = marquis(w, life6=0, R=.85*w["R"], regm=.6); w["pIL"] = p
    return o
DESIGNS = [
 ("1a", "as built: Red Trail ND", "running costs from filings and ADM", redtrail, "documented"),
 ("1b", "as built: Blue Flint ND", "running costs scaled from ADM", blueflint, "documented"),
 ("1c", "as built: ADM Decatur IL", "capital and running cost from ADM's final report", adm, "documented"),
 ("1d", "as built: ADM Decatur IL with donated software and training centre", "all of Table 1", lambda w: adm(w, allcap=True), "documented"),
 ("1e", "as built: Trailblazer shippers NE (Green Plains, ADM Columbus)", "power at $70", lambda w: trail(w, price=70), "documented"),
 ("2a", "gas compression, own well: Red Trail redesigned", "what-if at a real plant", redtrail_gas, "what-if"),
 ("2b", "gas compression, own well: Cardinal IN", "permit granted March 2026", cardinal, "permitted"),
 ("3", "one very large plant: Marquis IL", "permit issued, stayed by appeal", marquis, "permitted, stayed"),
 ("4a", "shared well field: Cardinal + Greenville + Portland (IN/OH)", "needs a larger permit", indiana, "proposed here"),
 ("4b", "shared well field: Pekin + Peoria IL", "no permit filed that we found", pekin, "proposed here"),
 ("5", "fill spare permitted rate: ADM Decatur IL", "same well and skids, more tonnes", lambda w: adm(w, full=True), "what-if"),
 ("6", "low-cost power: Trailblazer shippers NE", "Nebraska public power price", trail, "documented"),
 ("7a", "stacked: ADM Decatur IL", "5 + shared storage work + power at $60 or less + lean verification", lambda w: adm(w, full=True, stack=True), "what-if"),
 ("7b", "stacked: Marquis IL", "3 + cheaper skids + permit extended + power at $60 or less + lean verification", marquis_stack, "what-if"),
]

def sig(v, n=3):
    if v is None or math.isinf(v): return "no removal"
    if v == 0: return "0"
    d = n-1-int(math.floor(math.log10(abs(v)))); return "%.*f" % (max(0, d), round(v, d))
def stats(cost, net):
    per = sorted((c/n if n > 0 else math.inf) for c, n in zip(cost, net)); L = len(per)
    sh = lambda v: bisect.bisect_right(per, v)/L
    return dict(expected=sum(cost)/sum(net), p10=per[L//10], median=per[L//2], p90=per[9*L//10], le20=sh(20), le30=sh(30),
                le50=sh(50), le75=sh(75), le100=sh(100), nonet=sum(n <= 0 for n in net)/L, mt=sum(net)/L/1e6)
def out(name, head, rows):
    with open(HERE/name, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ------------------------------------------------ mean-value model for thresholds, floor and supply curve
def mean_world(r, n=20000):
    ws = [world(r) for _ in range(n)]
    return {k: sum(w[k] for w in ws)/n for k in ws[0]}
def generic(M, q, inj=1.0, depth=.7, price=None, R=None, P=1.0, floor=False, plants=1, fee=None, grid="gE", registry=None):
    """Expected-value cost of a new on-site hub storing q tonnes a year (already after availability)."""
    w = dict(M); w["grant"] = 0; w["out"] = 0
    if floor: w.update(gas=100, ins=.005, reg=.5, store=.8, closure=7e6, assure=.1e6, rem=.0002e6, land=.25, site=5e6, conn=1e6, mva=2e6, wells=.6, other=.005, A=1.4e6)
    if registry is not None: w["reg"] = registry
    w["gas"] *= curve(GAS, q/plants, 2)/112
    price = price or w["pIL"]
    if fee is not None:
        t = q; cap = skid(q/plants)*plants*(R or w["R"])+w["conn"]*q/1.1e6
        return total(w, cap, t, w["gas"]+12, price, w[grid], plants*w["A"]*(q/plants/ADM_TPY)**.6, 0, .1, 0, fee)
    L, n = new_site(w, [q/plants]*plants, max(1, math.ceil(q/(inj*1e6)-1e-9)), depth, price, w[grid], 1.0, (0, 0, 0), R=R, util=1.0)
    L[0] += CHG*(w["site"]*(1.075**3-1)+(1-P)/P*w["site"]*1.075**3)     # waiting for, or losing, the permit
    return L, n
cost = lambda a: sum(a[0])/a[1]

def main():
    r = random.Random(SEED)
    res = {d[0]: ([], []) for d in DESIGNS}; tot = {d[0]: [0.0]*len(LINES) for d in DESIGNS}; gross = dict.fromkeys(res, 0.0)
    alt = {k: [0.0, 0.0] for k in ("marquis", "indiana", "pekin", "cardinal")}
    m0 = [0.0, 0.0]; feesum = [0.0, 0.0]
    for i in range(N):
        w = world(r)
        for k, _, _, f, _ in DESIGNS:
            L, n = f(w); res[k][0].append(sum(L)); res[k][1].append(n)
            t = tot[k]
            for j, v in enumerate(L): t[j] += v
        if i % 4 == 0:
            for k, f in (("marquis", marquis), ("indiana", indiana), ("pekin", pekin), ("cardinal", cardinal)):
                L, n = f(w, "build first"); alt[k][0] += sum(L); alt[k][1] += n
            L, n = marquis(w, life6=0); m0[0] += sum(L); m0[1] += n
            L, n = trail(w, fee=0); feesum[0] += sum(L); feesum[1] += n
    st = {k: stats(*res[k]) for k in res}
    F = ("expected", "p10", "median", "p90")
    out("options.csv", ["key", "design", "note", "status", "expected_usd_per_net_t", "p10", "median", "p90", "share_le20", "share_le30",
                        "share_le50", "share_le75", "share_no_removal", "mean_net_mt_per_yr", "expected_without_registry_fee", "expected_at_5pct_charge", "expected_at_12.5pct_charge"],
        [[k, a, b, s]+[sig(st[k][x]) for x in F]+["%.3f" % st[k][x] for x in ("le20", "le30", "le50", "le75", "nonet")]
         + [sig(st[k]["mt"]), sig((sum(tot[k])-tot[k][8])/sum(res[k][1])), sig((sum(tot[k])-tot[k][0]/3)/sum(res[k][1])), sig((sum(tot[k])+tot[k][0]*2/3)/sum(res[k][1]))] for k, a, b, _, s in DESIGNS])
    out("lines.csv", ["key", "design"]+LINES+["total"], [[k, a]+["%.1f" % (v/sum(res[k][1])) for v in tot[k]]+["%.1f" % (sum(tot[k])/sum(res[k][1]))] for k, a, *_ in DESIGNS])
    fleet = lambda ks: stats([sum(x) for x in zip(*(res[k][0] for k in ks))], [sum(x) for x in zip(*(res[k][1] for k in ks))])
    f3, f4 = fleet(["1a", "1b", "1c"]), fleet(["1a", "1b", "1c", "6"])
    key2 = {"marquis": "3", "indiana": "4a", "pekin": "4b", "cardinal": "2b"}
    out("permit_choice.csv", ["site", "expected_if_waiting_for_permit", "expected_if_building_first", "better"],
        [[k, sig(st[key2[k]]["expected"]), sig(v[0]/v[1]), "wait" if st[key2[k]]["expected"] < v[0]/v[1] else "build first"] for k, v in alt.items()])

    # --- ADM Table 1 rebuilt
    rows = [["ADM total, all spending over tonnes injected", ADM["total"], "%.2f" % (ADM["total"]/ADM_T), "S; no capital recovery, no life beyond the period, nominal dollars"],
            ["of which operation", ADM["operation"], "%.2f" % (ADM["operation"]/ADM_T), "S; nominal, Apr 2017 to Sep 2022"]]
    rows += [["  "+k, ADM[k], "%.2f" % (ADM[k]/ADM_T), "S"] for k in ADM if k not in ("total", "operation")]
    c_all, c_core = CHG*CAP_ALL*cap25(2013)/ADM_TPY, CHG*CAP_CORE*cap25(2013)/ADM_TPY
    op = OP_CORE/ADM_T*OPIDX
    rows += [["years of operation covered", "%.2f" % YEARS, "", "D"], ["tonnes a year", "%.0f" % ADM_TPY, "", "D"],
             ["study rule, nominal: 7.5% of capital plus operation", "", "%.1f" % (CHG*CAP_ALL/ADM_TPY+ADM["operation"]/ADM_T), "D"],
             ["capital charge, 2025 $, all capital", "%.0f" % (CAP_ALL*cap25(2013)), "%.1f" % c_all, "D, plant-cost index 2013 to 2025 = %.3f" % cap25(2013)],
             ["capital charge, 2025 $, without donated software and training centre", "%.0f" % (CAP_CORE*cap25(2013)), "%.1f" % c_core, "D"],
             ["operation without training centre, 2025 $", "%.0f" % (OP_CORE*OPIDX), "%.1f" % op, "D, GDP deflator %.3f" % OPIDX],
             ["partial, 2025 $ per net t at net factor 0.925, core capital", "", "%.1f" % ((c_core+op)/.925), "D"],
             ["partial, 2025 $ per net t at net factor 0.925, all capital", "", "%.1f" % ((c_all+op)/.925), "D"],
             ["full rebuild 1c, expected, all missing items added", "", sig(st["1c"]["expected"]), "D on A"],
             ["full rebuild 1d, expected, all capital", "", sig(st["1d"]["expected"]), "D on A"]]
    out("adm_table1.csv", ["item", "usd", "usd_per_t_injected", "tag_and_note"], rows)
    nA = sum(res["1c"][1]); T1 = [v/nA for v in tot["1c"]]
    base_c, base_o = c_core/.925, op/.925
    out("adm_bridge.csv", ["step", "usd_per_net_t", "tag"], [
        ["capital charge from Table 1, core", "%.1f" % base_c, "D on S"], ["operation from Table 1, without training centre", "%.1f" % base_o, "D on S"],
        ["added capital: older compressor (half), repairs since 2022, fewer tonnes in outages", "%.1f" % (T1[0]-base_c), "A"],
        ["power price now against then, outage effect on fixed costs, chance that electricity was left out", "%.1f" % (sum(T1[1:4])-base_o), "A"],
        ["closure fund, assurance, dismantling", "%.1f" % T1[4], "A on S amounts"], ["insurance and property tax", "%.1f" % T1[5], "A"],
        ["pore space and state fee", "%.1f" % T1[6], "A, U"], ["repairs after incidents", "%.1f" % T1[7], "A"], ["verification and registry", "%.1f" % T1[8], "A"],
        ["total, expected", "%.1f" % sum(T1), "D on A"]])
    out("redtrail_electricity.csv", ["period", "gallons_sold", "electricity_usd_per_gal", "electricity_usd", "tag"],
        [[a, b, c, "%.0f" % (b*c), "S; D"] for a, b, c in RT]
        + [["added by capture, quarterly reports, $ per t captured", "", "", "%.1f" % rt_q, "D"], ["added by capture, annual report, $ per t captured", "", "", "%.1f" % rt_a, "D"],
           ["implied $/MWh at 184 kWh/t: quarterly; annual", "", "", "%.0f; %.0f" % (rt_q/KWH_RT*1000, rt_a/KWH_RT*1000), "D"]])

    # --- how built plants compare with the engineering curve
    ratio = [["ADM compression and pipeline (no substation)", ADM["c_compression_pipeline"]*cap25(2013), skid(2000*365)],
             ["Green Plains, three plants", 130e6, sum(skid(x*G) for x in (130, 121, 55))],
             ["Blue Flint, $34M systems and equipment", 34e6*cap25(2023), skid(200e3)],
             ["Red Trail, $38.5M less $12M for wells and flowline [A]", 26.5e6*cap25(2022), skid(180e3, True)]]
    out("built_vs_estimate.csv", ["plant", "built_2025_usd", "engineering_estimate_2025_usd", "ratio"], [[a, "%.0f" % b, "%.0f" % c, "%.2f" % (b/c)] for a, b, c in ratio])

    # --- thresholds and floor
    M = mean_world(random.Random(SEED+1))
    th = []
    for name, kw in [("expected inputs", {}), ("power $45", dict(price=45)), ("built at the engineering estimate", dict(R=1.0)),
                     ("power $45 and engineering-estimate cost", dict(price=45, R=1.0)), ("poor rock: 0.25 Mt/y per well, 7,200 ft", dict(inj=.25, depth=1.0)),
                     ("shallow good rock: 2 Mt/y per well, 3,600 ft", dict(inj=2.0, depth=.6)), ("floor inputs, power $45", dict(floor=True, price=45, R=1.0, inj=2.0, depth=.6))]:
        qs = [10**(4.7+.01*i) for i in range(250)]                        # 50 kt to about 15.5 Mt a year
        row = [name]+[sig(cost(generic(M, q*1e6, **kw))) for q in (.17, .4, 1.0, 3.0, 6.0)]
        for lim in (50, 30, 20):
            hit = next((q for q in qs if cost(generic(M, q, **kw)) <= lim), None); row.append(sig(hit/1e6) if hit else "never up to 15 Mt/y")
        th.append(row)
    out("thresholds.csv", ["case", "cost_at_0.17_Mt", "cost_at_0.4_Mt", "cost_at_1_Mt", "cost_at_3_Mt", "cost_at_6_Mt", "Mt_per_yr_for_50", "Mt_per_yr_for_30", "Mt_per_yr_for_20"], th)
    hubs = []
    for size in (.35e6, .95e6):                                          # hub of equal plants, each with its own train
        c = [sig(cost(generic(M, size*n, plants=n))) for n in (1, 2, 4, 8, 16)]
        hubs.append(["expected inputs, each plant storing %.2f Mt with its own compressor, no gathering-line cost" % (size/1e6)]+c)
    out("hubs.csv", ["plants_sharing_wells", "1", "2", "4", "8", "16"], hubs)
    fl = []
    for q in (.17, .4, 1.0, 2.0, 3.0):
        L, n = generic(M, q*1e6, floor=True, price=45, R=1.0, inj=2.0, depth=.6)
        fl.append([q]+["%.1f" % (v/n) for v in L]+["%.1f" % (sum(L)/n)])
    # floor with its storage lines swapped for the ancillary note's NETL fit [N], per tonne stored: added by the 1 Jan 2027 check
    L, n = generic(M, 1e6, floor=True, price=45, R=1.0, inj=2.0, depth=.6)
    own = L[3]+L[4]+L[6]+L[7]+CHG*(WELLSET*.6*.6+2e6+5e6*1.075**3)       # wells, site, baseline, injection, monitoring, closure, land
    chk = [["floor at 1 Mt: storage part inside it, $ per net t", "%.1f" % (own/n), "D"]]
    chk += [["floor at 1 Mt with NETL storage at $%s per t stored" % v, "%.1f" % ((sum(L)-own)/n+v/(n/1e6)), "D on N"] for v in (4.9, 8.6, 11.5)]
    out("floor.csv", ["stored_Mt_per_yr"]+LINES+["total"], fl)

    # --- supply (model) from the RFA plant table
    BIG = dict(IL=[375, 250, 129, 135, 130, 138, 400, 150, 60, 95, 60, 55], IN=[135, 140, 140, 140, 100, 100, 90, 90, 95, 90, 90, 98, 55, 60, 37],
               OH=[155, 150, 140, 75, 90, 90, 55], MI=[145], ND=[75, 67], KS=[120, 70, 70, 45, 80, 55, 55, 52],
               NE=[413, 210, 75, 48, 50, 100, 55, 65, 130, 121, 55, 110, 83, 135, 130, 48, 26, 50, 131, 55, 100, 50, 140])
    on, line = [], []
    for s, v in BIG.items():
        for c in v:
            q = c*G*M["u"]*(1-M["out"])
            if s == "NE":
                L, n = generic(M, q, price=M["pNE"], fee=M["fee"], grid="gW"); line.append((cost((L, n)), n, s, c))
            else:
                L, n = generic(M, q, P=.8, price={"IL": M["pIL"], "ND": M["pND"], "KS": M["pND"]}.get(s, M["pIN"]), grid="gW" if s in ("ND", "KS") else "gE"); on.append((cost((L, n)), n, s, c))
    sup = []
    for lim in (20, 30, 40, 50, 60, 75, 100):
        a = [x for x in on if x[0] <= lim]; b = [x for x in line if x[0] <= lim]
        doc = [k for k in ("1a", "1b", "1c", "6") if st[k]["expected"] <= lim]
        sup.append([lim, len(a), sig(sum(x[1] for x in a)/1e6), len(b), sig(sum(x[1] for x in b)/1e6), "+".join(doc) or "none", sig(sum(st[k]["mt"] for k in doc))])
    out("supply.csv", ["expected_cost_at_or_below", "MODEL_plants_over_likely_storage", "MODEL_net_Mt_per_yr_if_80pct_permits_all_granted", "MODEL_nebraska_plants_by_pipeline",
                       "MODEL_nebraska_net_Mt_per_yr", "DOCUMENTED_injecting_or_shipping", "DOCUMENTED_net_Mt_per_yr"], sup)
    us, wd = 16494*G/1e6, 32000*G/1e6
    out("totals.csv", ["item", "value", "tag"], [["US fuel ethanol 2025, million gallons", 16494, "S"], ["world 2025, million gallons", 32000, "S"],
        ["US fermentation CO2, Mt/y", sig(us), "D"], ["world fermentation CO2, Mt/y", sig(wd), "D"],
        ["Greenville OH to Cardinal, km, straight line between towns", "%.0f" % D_GRE, "D"], ["Portland IN to Cardinal, km", "%.0f" % D_POR, "D"], ["Peoria to Pekin, km", "%.0f" % D_PEO, "D"],
        ["Marquis expected if its 6-year permit is surely extended", sig(m0[0]/m0[1]), "D on A"],
        ["Trailblazer shippers before any transport and storage fee", sig(feesum[0]/feesum[1]), "D on A"],
        ["three injecting plants together, expected", sig(f3["expected"]), "D"], ["three injecting plants, net Mt/y", sig(f3["mt"]), "D"],
        ["with Trailblazer shippers, expected", sig(f4["expected"]), "D"], ["with Trailblazer shippers, p10 to p90", sig(f4["p10"])+" to "+sig(f4["p90"]), "D"], ["with Trailblazer shippers, net Mt/y", sig(f4["mt"]), "D"],
        ["ADM: cost of each ADDED net tonne when spare rate is filled", sig((sum(res["5"][0])-sum(res["1c"][0]))/(sum(res["5"][1])-sum(res["1c"][1]))), "D on A"],
        ["ADM: running cost only, capital sunk, per net tonne", sig((sum(tot["1c"])-tot["1c"][0])/sum(res["1c"][1])), "D on A"],
        ["ADM as built net Mt/y left after 58% / 80% fuel claims (Red Trail shares)", sig(st["1c"]["mt"]*.42)+" / "+sig(st["1c"]["mt"]*.20), "A"],
        ["documented fleet net Mt/y left after 58% / 80% fuel claims", sig(f4["mt"]*.42)+" / "+sig(f4["mt"]*.20), "A"],
        ["share of ADM spending that was electricity, unknown: assumed included with chance", .9, "A"]]+chk)

    # --- which action removes most
    b = st["5"]["expected"]; act = []
    n5 = st["5"]["mt"]*1e6
    def adm_mean(**k):
        w = dict(M); w["x"], w["y"], w["out"] = 1.0, 1.0, M["out"]; w.update(k); return cost(adm(w, full=True))
    am = adm_mean()
    act = [["Fill ADM Decatur's spare permitted rate", "ADM", st["1c"]["expected"]-b, st["1c"]["mt"]*1e6, 12.3e6, "[A] $2-25M collection piping", "rock and well; permit changes in comment to 24 Jan 2027"],
           ["Build a new large site at the engineering estimate instead of 1.7 times it", "builders, lenders", cost(generic(M, 1e6))-cost(generic(M, 1e6, R=1.0)), 9.2e5, 5e6, "[A] standard design, open books", "technology and contracts"],
           ["End the Marquis appeal and extend its 6-year permit", "EPA, appeals board, Marquis", st["3"]["expected"]-m0[0]/m0[1], 8.5e5, 5e6, "[A] added studies and monitoring", "rules"],
           ["Power at $45 instead of $77 per MWh, 1 Mt site", "utility, plant", cost(generic(M, 1e6))-cost(generic(M, 1e6, price=45)), 9.2e5, .5e6, "[A] negotiation", "contract"],
           ["Compress gas instead of liquefying at the next plant of Red Trail's size", "plant owner", st["1a"]["expected"]-st["2a"]["expected"], st["1a"]["mt"]*1e6, .1e6, "[A] design choice; not a refit", "nothing"],
           ["Verification at $0.50 instead of $1.8 per tonne", "registries", cost(generic(M, 1e6))-cost(generic(M, 1e6, registry=.5)), 9.2e5, .5e6, "[A]", "rules"]]
    act = sorted([[a, who, d, d*t/1e6, c/1e6, d*t/c, bas, wait] for a, who, d, t, c, bas, wait in act], key=lambda z: -z[5])
    out("actions.csv", ["action", "by_whom", "usd_removed_per_net_t", "saving_million_usd_per_yr", "one_off_cost_million_usd", "yearly_saving_per_dollar_spent", "basis_of_cost", "waiting_on"],
        [[a, b_, "%.1f" % d, "%.1f" % s, "%.1f" % c, "%.1f" % q, ba, wa] for a, b_, d, s, c, q, ba, wa in act])

    P = lambda k, u, t, s="opened": SRC.append([k, u, t, "2026-12-31", s])
    SRC = []
    P("adm_final", "https://www.osti.gov/servlets/purl/2315702", "ADM final report DE-FE0001547. Table 1 (an image, read by eye): total $208,275,489, $73.61 per t; operation $43,122,718, $15.24; footnotes 1-3. Table 2 yearly tonnes. p.11 plugging and 87.3% to 70.3% capture; p.15-16 motors; one operator per shift")
    P("trimeric", "https://www.osti.gov/servlets/purl/1871212", "Trimeric for ISGS: 'operating costs could range between $7 and $11 per tonne' for ADM; Table 7-1 cost curve 246,000 to 6,000,000 t/y; pipelines $51,000-119,000 per inch-mile")
    P("trimeric2018", "https://www.osti.gov/servlets/purl/1462187", "1.6 Mt/y compression: 17,429 kW; maintenance $53.62/kW-yr 'based on past experience'; fixed operating $1,567,000; power $0.0712/kWh; plant $44.0M")
    P("ibdp_osti", "https://www.osti.gov/servlets/purl/1874347", "CarbonSAFE Illinois Macon County report; no measured power or running cost found by keyword")
    P("rte10k21", "https://www.sec.gov/Archives/edgar/data/1359687/000135968721000015/rte-20210930.htm", "electricity $0.045/gal (FY2020 0.042); 51,893,094 gal; 46 employees; read through a page-reading tool")
    P("rte10k22", "https://www.sec.gov/Archives/edgar/data/1359687/000135968722000020/rte-20220930.htm", "electricity $0.052/gal; 66,268,466 gal; 49 employees; $38.5M capitalised; G&A $3,801,583")
    P("rte10k23", "https://sec.gov/Archives/edgar/data/1359687/000135968723000028/rte-20230930.htm", "electricity $0.074/gal; 64,779,275 gal; 49 employees; G&A $5,812,462, attributed to carbon and industrial-alcohol fees and permitting")
    P("rte10k24", "https://www.sec.gov/Archives/edgar/data/1359687/000135968725000002/rte-20240930.htm", "electricity printed as $0.035/gal, which conflicts with $0.096-0.118 in that year's quarterly reports; 48 employees; closure obligation $1,002,032")
    P("rte10q_mar23", "https://www.sec.gov/Archives/edgar/data/1359687/000135968723000018/rte-20230331.htm", "electricity six months $0.090 against 0.048 a year before; no cause given; no capture running cost")
    P("rte10q_jun23", "https://www.sec.gov/Archives/edgar/data/1359687/000135968723000023/rte-20230630.htm", "electricity nine months $0.090 against 0.049; G&A up 'due to additional consulting fees and CCS payments to pore space owners'")
    P("rte10q_dec23", "https://www.sec.gov/Archives/edgar/data/1359687/000135968724000008/rte-20231231.htm", "electricity $0.118 against 0.097")
    P("rte10q_jun24", "https://sec.gov/Archives/edgar/data/1359687/000135968724000022/rte-20240630.htm", "electricity quarter $0.096 against 0.091")
    P("rte10q_dec24", "https://www.sec.gov/Archives/edgar/data/1359687/000135968725000016/rte-20241231.htm", "electricity $0.095 against 0.118; plant sold for $210M; no split for the carbon assets")
    P("gevo_q1_26", "https://last10k.com/sec-filings/gevo/0001392380-26-000012.htm", "46,000 t in Q1 2026; no capture running cost")
    P("rex_call", "https://www.fool.com/earnings/call-transcripts/2026/03/26/rex-rex-q4-2025-earnings-call-transcript", "One Earth capture 'already complete', waiting for permits; capital not split from expansion")
    P("green_tariff", "https://www.rrc.state.tx.us/media/0d5pi4z5/1-0-0.pdf", "Denbury Green Pipeline Texas local tariff, effective 1 April 2024: uncommitted shipper rate $12.72 per metric ton, transport only")
    P("marquis_fa", "https://www.epa.gov/system/files/documents/2025-09/508_2-il-155-6a-0001-attachment-i.pdf", "Marquis financial responsibility: closure and 12 years of care $9,370,170; emergency $7,342,390")
    P("marquis_appeal", "https://ecojusticecollaborative.org/wp-content/uploads/2026/05/Marquis_Appeal_Summary_05-29-26.pdf", "opponents' summary: permit 10 April 2026, 9 Mt over six years, eleven issues")
    P("cardinal_fs", "https://www.epa.gov/system/files/documents/2025-10/in-135-6a-0001-fact-sheet-508ed.pdf", "Cardinal draft permit: one well, 450,000 t/y, 13.5 Mt, 3,100-3,659 ft; assurance $8,687,704 plus $8,300,000")
    P("adm_notice", "https://www.epa.gov/node/302016", "10 Dec 2026 notice: changes to ADM's two permits and two more wells, for CO2 from the ethanol plant and five other sources; comments to 24 Jan 2027")
    P("adm_attA", "https://www.epa.gov/system/files/documents/2022-01/adm-ccs2-att-a-summary-of-requirements.pdf", "2,750 t/day is 83.3% of the permitted maximum, so 3,300 t/day")
    P("crs", "https://www.everycrsreport.com/files/2026-10-19_R48033_f9e0381b23dcc2e42f25b43b8799a2c4c59855ff.pdf", "EPA has issued at least 23 storage well permits; 44 projects pending September 2026")
    P("rfa", "https://ethanolrfa.org/resources/ethanol-biorefinery-locations", "plant list with capacities, read through a page-reading tool")
    P("rfa_world", "https://ethanolrfa.org/markets-and-statistics/annual-ethanol-production", "2025: world 32,000, US 16,494 million gallons")
    P("er_roughrider", "https://electricrates.org/north-dakota/electric-utilities/roughrider-electric-cooperativ/", "Red Trail's supplier: industrial average 8.8 cents/kWh in 2025 (site's rendering of EIA-861)")
    P("er_ameren", "https://electricrates.org/illinois/electric-utilities/ameren-illinois-company/", "industrial 7.6 cents/kWh in 2025, full service")
    P("er_nppd", "https://electricrates.org/nebraska/electric-utilities/nebraska-public-power-district/", "industrial 4.5 cents/kWh in 2025; plants' own suppliers not confirmed")
    P("towns", "https://en.wikipedia.org/w/api.php", "town coordinates for the distances")
    for k, u, t in [("quest_reports", "https://open.alberta.ca/publications/quest-carbon-capture-and-storage-project-report-2017", "403 on the 2021 cost-per-tonne table and the 2021 and 2022 summaries; not pursued"),
                    ("cbc_quest", "https://www.cbc.ca/1.5645077", "403; search excerpt only: Quest operating cost about C$25 per t against C$40 forecast, including solvent capture"),
                    ("sleipner", "https://sequestration.mit.edu/tools/projects/sleipner.html", "not opened; search excerpt only: injection about $17 per t"),
                    ("nd_grants", "https://www.ndic.nd.gov/", "three project documents timed out"), ("ideals_ibdp", "https://www.ideals.illinois.edu/items/110908", "403; Decatur surface facilities report with measured power not read"),
                    ("gevo_10k", "https://investors.gevo.com/static-files/c0f7bef4-7854-4656-8d23-778902481df4", "not retried; refused earlier tonight"), ("uschamber", "https://www.uschamber.com/economy/your-electric-bill-is-going-up-but-where-you-live-decides-how-much", "403; search excerpt only: Indiana industrial 8.89 cents/kWh"),
                    ("il_fee", "https://ilga.gov/legislation/ilcs/documents/041500050K59.17.htm", "not opened; search excerpt only: $0.62 per ton"), ("levelten", "https://www.leveltenenergy.com/post/levelten-energy-north-america-ppa-price-index-q3-2025", "opened, but dollar prices are for subscribers; search excerpts give wind contracts at about $75-79/MWh")]:
        P(k, u, t, "could_not_open")
    P("FER, BIO, ANC, BAS", "../replication/fermentation/, ../biogenic_e20/, ../replication/ancillary/, ../basis/", "sibling notes: inputs marked [N] in the script", "sibling note")
    out("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], SRC)

    # --- ledger
    cols = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    inc = "capital; power; upkeep and labour; injection and monitoring; closure and assurance; insurance and tax; land and state fee; repairs; registry; outage; permit risk where new"
    miss = {"documented": "insurance, closure, registry and land assumed; much of the storage is also claimed as lower-carbon fuel",
            "permitted": "not built; skid and well cost modelled", "permitted, stayed": "not built; permit under appeal and for 6 years only; skid and well cost modelled",
            "what-if": "design what-if at a real site, not a plan of the owner", "proposed here": "no such project exists; partners not asked; part of the CO2 is already sold"}
    nfs = {"1a": .876}
    led = []
    for k, a, b_, _, s in DESIGNS:
        nf = nfs.get(k, 1-(M["liq"] if k == "1a" else M["bfk"] if k == "1b" else M["gas"]+(12 if k in ("1e", "6") else 0))*(M["gW"] if k in ("1a", "1b", "1e", "2a", "6") else M["gE"])/1000-M["other"])
        led.append(["fermentation CO2 stored underground (biogenic point source, not direct air capture)", "expected (E20) %s %s" % (k, a), "AI Monte Carlo on reported and assumed inputs", 2025,
                    sig(st[k]["expected"]*nf), "%.3f" % nf, sig(st[k]["expected"]), sig(st[k]["p10"]), "A", sig(st[k]["mt"]), inc+("; transport and storage fee (assumed)" if k in ("1e", "6") else ""), miss[s],
                    "capital per tonne at plant scale; permits", "adm_final;trimeric;rte filings;rfa;marquis_fa;cardinal_fs", "D"])
    Lf, nf_ = generic(M, 1e6, floor=True, price=45, R=1.0, inj=2.0, depth=.6); f1 = sum(Lf)/nf_
    led.append([led[0][0], "floor (not an expected cost): all inputs at their best end, 1 Mt stored a year", "AI arithmetic on assumed best-case inputs", 2025, sig(f1*nf_/1e6), "%.3f" % (nf_/1e6), sig(f1), sig(f1), "A",
                sig(nf_/1e6), "capital; power; upkeep; injection and monitoring; closure; insurance; land; registry", "ASSUMES power at $45/MWh, equipment at the engineering estimate, one shallow well taking 2 Mt/y, granted permit, no outage, minimum upkeep, insurance and registry, all together; NO SUCH DEPLOYMENT EXISTS",
                "no plant has shown these inputs together", "trimeric;adm_final;er_nppd", "D on A"])
    out("ledger.csv", cols, led)

    for k, a, *_ in DESIGNS: print(k, a, {x: sig(st[k][x]) for x in F}, "le20/30/50 %.3f %.3f %.3f none %.2f Mt %.3f" % (st[k]["le20"], st[k]["le30"], st[k]["le50"], st[k]["nonet"], st[k]["mt"]))

if __name__ == "__main__":
    main()
