#!/usr/bin/env python3
"""Blind rebuild of after-capture costs, 2025 USD per tonne of CO2 stored.

python3 -B replication.py            writes results.csv, comparison.csv and ledger.csv
python3 -B replication.py --freeze   writes frozen.csv once; refuses if it exists
Tags: S read in an opened source, D derived here, A assumed, U unverified.
"""
import csv, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = ("low", "central", "high")
SCALES = {"1Mt": 1.0e6, "100kt": 1.0e5}
CRF = 0.075                                   # study convention

# ---- price indices (FRED annual means; Dec 2018 monthly) [S]
CPI_DEC18, CPI_25 = 252.767, 321.962          # 2025 has 11 months
PPI_DEC18, PPI_25 = 241.600, 371.164          # PCU333912333912, air and gas compressors
GDP_23, GDP_25 = 122.442, 128.885
EUR = 1.131                                   # USD per EUR, 2025 mean (DEXUSEU)
defl23 = GDP_25 / GDP_23
esc_cpi, esc_ppi = CPI_25 / CPI_DEC18, PPI_25 / PPI_DEC18
ESC = {"low": esc_cpi, "central": (esc_cpi + esc_ppi) / 2, "high": esc_ppi}

# ---- (a) compression: NETL industrial-source report, Dec 2018 $ [S]
# capacity t/y at 100 % CF, TPC, TOC, plant contingency, fixed labor, maintenance, consumables, kW
NGP = dict(cap=649255, tpc=46.690e6, toc=56.764e6, cont=7.782e6, lab=.438438e6+.184314e6,
           mnt=.298819e6+.448228e6, cons=.380826e6+.016552e6, kw=6120)   # 23.52 psia suction
ETH = dict(cap=143042, tpc=20.187e6, toc=24.672e6, cont=3.364e6, lab=.438438e6+.141908e6,
           mnt=.129194e6+.193791e6, cons=.018523e6, kw=1840)             # 17.4 psia suction
SCALE_EXP = math.log(NGP["tpc"]/ETH["tpc"]) / math.log(NGP["cap"]/ETH["cap"])
kwh_ngp = NGP["kw"]*8760/NGP["cap"]
kwh_eth = ETH["kw"]*8760/ETH["cap"]
def extra_kwh(p):                             # suction from 14.7 psia up to p, 70 % isothermal [D, efficiency A]
    return 8.314*300/0.04401*math.log(p/14.7)/3.6e6*1000/0.70
KWH = {"1Mt": (kwh_ngp, kwh_ngp+extra_kwh(23.52), kwh_eth),
       "100kt": (105.0, kwh_eth+extra_kwh(17.4), 125.0)}                 # 105 and 125 are A
POWER = {"low": 35.0, "central": 67.0, "high": 85.0}  # $/MWh: S (bottom of NETL 2025 sensitivity), S (NETL 2025), A
UTIL = {"low": .95, "central": .90, "high": .85}      # A, A, S (NETL capacity factor)

def compression(scale, case):
    q = SCALES[scale]; r = NGP if scale == "1Mt" else ETH
    f = (q/UTIL[case]/r["cap"])**SCALE_EXP
    base = r["tpc"]-r["cont"] if case == "low" else r["toc"]   # low: no contingency, no owner's costs
    cap = base*f*ESC[case]
    tpc = (r["tpc"]-(r["cont"] if case == "low" else 0))*f*ESC[case]
    om = (r["lab"]*esc_cpi + r["mnt"]*f*esc_cpi + 0.02*tpc + r["cons"]*q/r["cap"]/.85*esc_cpi)/q
    kwh = KWH[scale][CASES.index(case)]
    decom = 0.10*tpc*0.03/(1.03**25-1)/q       # 10 % of plant cost, 3 % sinking fund, 25 y [A]
    return dict(capital=cap*CRF/q, om=om, kwh=kwh, power=kwh*POWER[case]/1000, decom=decom)

# ---- (b) pipeline: NETL T&S guideline Exhibit 3-2, 100 km, 85 % CF, 2023$ [S, read off chart]
P4, P8 = 4.9, 3.4                             # $/t at 4,000 and 8,000 t/d
PEXP = math.log(P8/P4)/math.log(2)
KM = {"low": 5, "central": 20, "high": 50}    # A
def pipeline(scale, case):                    # D: extrapolated below the chart, proportional to length
    tpd = SCALES[scale]/365/.85
    return P4*(tpd/4000)**PEXP*KM[case]/100*defl23

# ---- (c) saline storage: NETL T&S guideline Exhibit 3-6 (Mt/y, 2023$/t) by injection wells [S]
EX36 = {2: [(1.84,8.47),(1.80,8.55),(1.71,8.77),(1.53,9.28),(1.50,9.38),(1.42,9.65)],
        3: [(3.20,7.77),(3.17,7.80),(3.11,7.87)], 4: [(4.53,7.48),(4.31,7.65)],
        5: [(5.14,7.77),(4.89,7.88),(4.85,7.90),(4.62,8.08)]}
def lstsq(A, y):                              # normal equations, 3 unknowns
    n = 3; M = [[sum(r[i]*r[j] for r in A) for j in range(n)]+[sum(r[i]*v for r, v in zip(A, y))] for i in range(n)]
    for i in range(n):
        for k in range(n):
            if k != i:
                g = M[k][i]/M[i][i]; M[k] = [a-g*b for a, b in zip(M[k], M[i])]
    return [M[i][n]/M[i][i] for i in range(n)]
rows, ys = [], []
for w, pts in EX36.items():
    for q, c in pts: rows.append((1.0, float(w), q)); ys.append(q*c)
S0, SW, SQ = lstsq(rows, ys)                  # M$/y = S0 + SW*wells + SQ*Mt/y
real_pre_tax = .45*.1077/(1-.2574) + .55*.0391          # Exhibit 2-6 [S], D
crf_netl = real_pre_tax/(1-(1+real_pre_tax)**-30)
UPFRONT = {"low": .446, "central": .339, "high": .487}  # Exhibit 3-5 capital plus closure trust shares [S]
# low: NETL low-cost design (5.64/7.65) in the best reservoir of Exhibit 2-10 (about $6 against 7.65)
SITE = {"low": 5.64/7.65*6.0/7.65, "central": 1.0, "high": 9.51/7.65}
def storage(scale, case):
    q = SCALES[scale]/1e6                     # one injection well (limit 1.336 Mt/y)
    base = (S0+SW+SQ*q)/q
    return base*SITE[case]*(1-UPFRONT[case]*(1-CRF/crf_netl))*defl23

# ---- (d) in-place MRV
PURO = {"1Mt": 0.90, "100kt": 4.00}           # EUR per CORC, tiers 28 and 13 [S]
ISO = {"1Mt": 3.0, "100kt": 6.0}              # USD per tonne, open-system bands [S]
def registry(scale, case, premium=.06, iso=ISO):
    p = PURO[scale]*(1+premium)*EUR
    return {"low": p, "central": (p+.25*EUR+iso[scale])/2, "high": max(iso[scale], p+.25*EUR)}[case]
SAMPLE = {"low": 16+13+17.5+15, "central": 16+13+13+17.5+25, "high": 150.0}  # lab S (Delaware), field labor A
T_HA = {"low": 138192/1190, "central": 30.0, "high": 10.0}   # t CO2 per ha and year: S/D (NETL), A, A
PROGRAM = {"1Mt": (.5e6, 1.0e6, 2.0e6), "100kt": (.3e6, .6e6, 1.0e6)}        # modeling, staff, audits [A]
def inplace(scale, case):
    q = SCALES[scale]
    return dict(fee=registry(scale, case), sampling=SAMPLE[case]/T_HA[case],  # 1 sample per ha and year [S protocol]
                program=PROGRAM[scale][CASES.index(case)]/q)

OWNER = {"low": 0.0, "central": .02, "high": .05}   # (e) corporate overhead and insurance, share of lines above [A]

def results():
    out = []
    for s in SCALES:
        for c in CASES:
            a = compression(s, c); comp = a["capital"]+a["om"]+a["power"]
            b, st = pipeline(s, c), storage(s, c)
            own = a["decom"]+OWNER[c]*(comp+b+st)
            d = inplace(s, c); mrv = sum(d.values()); own2 = OWNER[c]*mrv
            reg = registry(s, c, 0.0, {"1Mt": 3.0, "100kt": 6.0})
            for line, v, u in (
                ("a_compression_capital", a["capital"], "usd_per_t"), ("a_compression_om", a["om"], "usd_per_t"),
                ("a_compression_kwh", a["kwh"], "kwh_per_t"), ("a_compression_power", a["power"], "usd_per_t"),
                ("a_compression_total", comp, "usd_per_t"), ("b_pipeline", b, "usd_per_t"),
                ("c_storage", st, "usd_per_t"), ("e_owner_decommissioning_inject", own, "usd_per_t"),
                ("TOTAL_inject_before_registry", comp+b+st+own, "usd_per_t"),
                ("registry_fee_inject_extra", reg, "usd_per_t"),
                ("d_inplace_registry_fee", d["fee"], "usd_per_t"), ("d_inplace_sampling_lab", d["sampling"], "usd_per_t"),
                ("d_inplace_fixed_program", d["program"], "usd_per_t"), ("d_inplace_total", mrv, "usd_per_t"),
                ("d_inplace_fixed_share", d["program"]/mrv, "fraction"),
                ("e_owner_inplace", own2, "usd_per_t"), ("TOTAL_inplace", mrv+own2, "usd_per_t")):
                out.append([s, line, c, f"{v:.2f}", u])
    return out

# ---- comparison, written after the freeze; never feeds back into results()
# scale, item, study low, study high, frozen lines (low case, central case), reconciled low, high, reason
COMPARE = [
 ("1Mt", "compression and drying", 7.89, 13.95, "a_compression_total", None, None,
  "study low is a 2006 bare-compressor correlation without drying or switchgear; study high uses $30/MWh and NETL's own 6.05 % capital charge; frozen central uses $67/MWh, 7.5 % and a compressor price index"),
 ("1Mt", "geological storage", 2.06, 6.29, "c_storage", None, None,
  "study low comes from a model of multi-well sites (up to nine wells at 1 Mt/y each) that does not test permitting or liability cost; study high is a 4.3 Mt/y site; neither is a 1 Mt/y cost"),
 ("1Mt", "compress and inject, sum", 7.89+2.06, 13.95+6.29, "TOTAL_inject_before_registry", None, None,
  "sum of the two lines above; frozen total adds pipeline, overhead and decommissioning; study sum has no pipeline"),
 ("1Mt", "in-place monitoring and registry", 2.42, 5.67, "d_inplace_total", 2.4, 6.0,
  "agree within a quarter; same two fee schedules, different sampling model"),
 ("100kt", "compression and drying", None, None, "a_compression_total", None, None, "study gives no figure at this scale"),
 ("100kt", "geological storage", None, None, "c_storage", None, None,
  "study gives no figure; frozen is extrapolated far below NETL's smallest case (1.42 Mt/y)"),
 ("100kt", "in-place monitoring and registry", 11.26, 16.55, "d_inplace_total", 8.3, 16.55,
  "low end differs by just over a quarter: smaller assumed fixed program (0.3 against 0.49 M$/y) and no per-site cost; all are assumptions"),
]
def comparison(r):
    v = {(a, b, c): float(d) for a, b, c, d, _ in r}
    out = []
    pct = lambda x, y: "" if y is None else f"{100*(x/y-1):+.0f}%"
    n2 = lambda x: "" if x is None else f"{x:.2f}"
    for s, item, lo, hi, ln, rl, rh, why in COMPARE:
        a, b, c = (v[(s, ln, k)] for k in CASES)
        out.append([s, item, n2(lo), n2(hi), n2(a), n2(b), n2(c), pct(a, lo), pct(b, hi),
                    n2(a if rl is None else rl), n2(b if rh is None else rh), why])
    return out

def stress(r):                                # can a kinder input set break either statement?
    v = {(a, b, c): float(d) for a, b, c, d, _ in r}
    f = lambda ln, c, s="1Mt": v[(s, ln, c)]
    free = f("a_compression_capital", "low")+f("a_compression_om", "low")
    c = compression("1Mt", "central")
    return [("inject 1Mt: frozen low compression with free electricity, no storage", free),
            ("inject 1Mt: same plus study's lowest storage", free+2.06),
            ("inject 1Mt: study's own two lowest figures", 7.89+2.06),
            ("compression 1Mt: frozen central at $30/MWh", c["capital"]+c["om"]+.030*c["kwh"]),
            ("compression 1Mt: study's $13.95 with 7.5 % for NETL's 6.05 % capital charge", 13.95+5.1*GDP_25/102.288*(7.5/6.05-1)),
            ("storage at 4.31 Mt/y, frozen low site factors", 7.65*SITE["low"]*(1-UPFRONT["low"]*(1-CRF/crf_netl))*defl23),
            ("in place 1Mt: frozen low with Isometric fee", f("d_inplace_total", "low")-f("d_inplace_registry_fee", "low")+3.0),
            ("in place 100kt: frozen low with Isometric fee", f("d_inplace_total", "low", "100kt")-f("d_inplace_registry_fee", "low", "100kt")+6.0),
            ("in place 100kt: frozen low with Verra levy 0.23 and 0.04 transfer and retirement", f("d_inplace_total", "low", "100kt")-f("d_inplace_registry_fee", "low", "100kt")+.27)]

# ---- independent check, second AI session, 31 Dec 2026: nothing below changes results() or frozen.csv
TWO_WELLS = (S0+2*SW+SQ)*(1-UPFRONT["central"]*(1-CRF/crf_netl))*defl23        # $/t at 1 Mt/y, two wells
NETL_142 = 9.65*(1-UPFRONT["central"]*(1-CRF/crf_netl))*defl23                  # Exhibit 3-6 smallest case
CEPCI = 807.7/603.1                                     # repository basis/indices.csv, 2025 value partly assumed [N]

def machine(r):
    """Change in the four reconciled machine totals if their after-capture lines are replaced by this rebuild's.
    Stored tonnes per net tonne: captured-to-stored 1.48 (plant A) or 1.30, over net factor 0.90 or 0.94 [N].
    Registry fee for an injected tonne replaces their monitoring line (storage already holds monitoring).
    Their owner's costs, decommissioning and interest lines are kept. Plant A's gas already powers its compressor."""
    v = {(a, b, c): float(d) for a, b, c, d, _ in r}
    with open(os.path.join(HERE, "..", "reconcile_machine", "quote.csv"), newline="") as f:
        q = {(x["item"].strip(), x["case"]): float(x["usd_2025_per_net_t"]) for x in csv.DictReader(f)}
    out = []
    for name, case, pick, stored, nf, power in (("documented", "documented", "high", 1.48, .90, None),
            ("central", "central", "central", 1.30, .90, None), ("best", "best", "low", 1.30, .94, None),
            ("central, compression at $30/MWh", "central", "central", 1.30, .90, 30.0)):
        g = lambda ln: v[("1Mt", ln, pick)]
        comp = g("a_compression_total")
        if case == "documented": comp -= g("a_compression_power")
        if power: comp += g("a_compression_kwh")*power/1000 - g("a_compression_power")
        new = (comp+g("b_pipeline")+g("c_storage")+g("e_owner_decommissioning_inject"))*stored/nf + g("registry_fee_inject_extra")/nf
        old = sum(q[("line: "+k, case)] for k in ("compression", "transport", "storage", "monitoring and registry"))
        total = q[("RECONCILED all-in, class A", case)]
        out.append((name, new-old, total, total+new-old))
    return out

def checks(r):
    v = {(a, b, c): float(d) for a, b, c, d, _ in r}
    a = lambda ln: v[("1Mt", ln, "central")]
    idx = CEPCI/ESC["central"]
    tpc = NGP["tpc"]*((1e6/UTIL["central"]/NGP["cap"])**SCALE_EXP)*ESC["central"]
    om_idx = 0.02*tpc/1e6                                # only the tax-and-insurance term uses the capital index
    cep = a("a_compression_total") - (a("a_compression_capital")+om_idx)*(1-idx)
    out = [("compression 1Mt: central with the plant-cost index CEPCI in place of 1.405", cep),
           ("compression 1Mt: same at $30/MWh", cep + a("a_compression_kwh")*.030 - a("a_compression_power")),
           ("compress and inject 1Mt: frozen central with compression at $30/MWh",
            v[("1Mt", "TOTAL_inject_before_registry", "central")] + 1.02*(a("a_compression_kwh")*.030 - a("a_compression_power"))),
           ("storage 1Mt: two injection wells", TWO_WELLS),
           ("storage: NETL 1.42 Mt/y case at the 7.5 % charge", NETL_142)]
    for name, d, old, new in machine(r):
        out.append((f"machine all-in, {name}: {old:.1f} becomes {new:.1f}, change", d))
    return out

SRC = {"compression": "netl_ind;netl_ew;fred_cpi;fred_ppi", "pipeline": "netl_ts;fred_gdp", "storage": "netl_ts;fred_gdp",
       "overhead": "netl_ind", "inplace": "puro;isometric;iso_ew;ud_lab;netl_ew;fred_eur"}
def ledger(r):
    v = {(a, b, c): float(d) for a, b, c, d, _ in r}
    head = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
            "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
            "binding_constraint,source_keys,tag").split(",")
    inj = "TOTAL_inject_before_registry"
    rows = []
    for variant, scale, lo, hi, inc, con, src in (
        ("line: compression and drying", "1Mt", "a_compression_total", None, "compression, drying, power", "power price; plant cost index", SRC["compression"]),
        ("line: pipeline 5-20 km", "1Mt", "b_pipeline", None, "pipeline", "distance and flow", SRC["pipeline"]),
        ("line: saline storage", "1Mt", "c_storage", TWO_WELLS, "storage, site monitoring, post-injection care", "number of wells; reservoir", SRC["storage"]),
        ("line: overhead and decommissioning", "1Mt", "e_owner_decommissioning_inject", None, "overhead, insurance, decommissioning", "assumed shares", SRC["overhead"]),
        ("total: compress and inject, before registry fee", "1Mt", inj, v[("1Mt", inj, "central")]+TWO_WELLS-v[("1Mt", "c_storage", "central")], "compression, pipeline, storage, overhead, decommissioning", "compression and storage", "netl_ind;netl_ts;netl_ew"),
        ("total: compress and inject, before registry fee", "100kt", inj, None, "as at 1 Mt/y; far extrapolation", "scale", "netl_ind;netl_ts"),
        ("total: in place, monitoring and registry", "1Mt", "d_inplace_total", None, "sampling, program, registry fee", "sampling density; registry fee", SRC["inplace"]),
        ("total: in place, monitoring and registry", "100kt", "d_inplace_total", 16.55, "sampling, program, registry fee", "registry fee; fixed program", SRC["inplace"])):
        low, high = v[(scale, lo, "low")], v[(scale, lo, "central")] if hi is None else hi
        if variant.startswith("total: in place"): low = max(low, 2.4) if scale == "1Mt" else low
        rows.append(["replication/ancillary", f"{variant}, {scale}/y", "AI desk estimate, per tonne stored", 2025,
                     f"{low:.1f}-{high:.1f}", "", "", "", "A", 1 if scale == "1Mt" else 0.1, inc,
                     "partial cost: no capture; not divided by a net factor", con, src, "D on S and A"])
    return head, rows

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def main():
    r = results(); frozen = os.path.join(HERE, "frozen.csv")
    if "--freeze" in sys.argv:
        if os.path.exists(frozen): sys.exit("frozen.csv exists; refusing to overwrite")
        t = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"], capture_output=True, text=True).stdout.strip()
        write("frozen.csv", ["scale", "line", "case", "value", "unit", "frozen_at"], [x+[t] for x in r]); return
    write("results.csv", ["scale", "line", "case", "value", "unit"], r)
    with open(frozen, newline="") as f:
        if [x[:5] for x in list(csv.reader(f))[1:]] != r: sys.exit("results differ from frozen.csv")
    write("comparison.csv", ["scale", "item", "study_low", "study_high", "frozen_low", "frozen_central", "frozen_high",
          "frozen_low_vs_study_low", "frozen_central_vs_study_high", "reconciled_low", "reconciled_high", "why"],
          [x[:10]+[f"{TWO_WELLS:.2f}"]+x[11:] if x[:2] == ["1Mt", "geological storage"] else
           x[:10]+[f"{float(x[10])+TWO_WELLS-storage('1Mt', 'central'):.2f}"]+x[11:] if x[:2] == ["1Mt", "compress and inject, sum"] else x
           for x in comparison(r)]
          + [["stress", n, "", "", f"{x:.2f}"] + [""]*7 for n, x in stress(r)]
          + [["check", n, "", "", f"{x:.2f}"] + [""]*7 for n, x in checks(r)])
    write("ledger.csv", *ledger(r))
    if "--show" in sys.argv:
        for s in SCALES:
            for ln in dict.fromkeys(x[1] for x in r):
                print(s, ln, [x[3] for x in r if x[0] == s and x[1] == ln])
        print(SCALE_EXP, PEXP, S0, SW, SQ, crf_netl, ESC, defl23)

if __name__ == "__main__":
    main()
