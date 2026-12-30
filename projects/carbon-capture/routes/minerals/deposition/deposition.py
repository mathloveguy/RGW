#!/usr/bin/env python3
"""CO2 uptake and cost of changing how brucite-bearing tailings are deposited.

Standard library only, deterministic, no network. Writes schemes.csv, ledger.csv, sources.csv.
Tags: S read in an opened source, D derived here, A assumed, U unverified.
"""
import csv, itertools, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
YEAR = 3.156e7                                   # s
C0 = 420e-6 * 101325 / 8.314 / 298.15 * 0.04401  # kg CO2 per m3 of air at 25 C
CO2_PER_BRUCITE = 44.01 / 58.32                  # kg/kg, 1 C per Mg (hydromagnesite would give 0.8 of this)
RHO = 1500.0                                     # dry density kg/m3 (A)
POR = 0.45                                       # porosity (A)
M_MK, A_MK = 11e9, 16.6e6                        # kg/y, m2 (minerals note; 4.6 km ring gives 16.6 km2)
U0 = 2.4                                         # kg CO2/m2/y measured, Mount Keith (S gazz23)
Q_MK = 0.025                                     # brucite grade (U)
CPI07, CPI23 = 1.55, 1.057                       # to 2025 USD (A, rounded US consumer prices)
OVERHEAD = 0.15                                  # same as the minerals note (A)
CRF = 0.075                                      # capital recovery per year (conventions)

# ---- practice costs, 2025 USD per tonne of tailings
CRAWFORD_OP = 19 / 624 * 0.76 * CPI23            # S: TMF operation C$19M; 624 Mt to surface; 0.76 USD/CAD
TPY_SCOLA = 225000 * 365 / 1e6
CELL = (19.3 - 1.7) / TPY_SCOLA * CPI07          # S scola07 Table 11: TMF + earthmoving, cells vs thickened
WATER = 0.60 * CPI07                             # S scola07: $0.60/m3
PRACTICE = {"low": CRAWFORD_OP, "central": math.sqrt(CRAWFORD_OP * CELL), "high": CELL}
WATER_M3 = {"low": 0.0, "central": 0.05, "high": 0.18}   # extra make-up water m3/t tailings (A)
HARROW = 46.5                                    # $/ha/pass, farm rate (minerals note, S)
HARROW_X = {"low": 1, "central": 2, "high": 3}
AREA_CAPEX = {"low": 1.0, "central": (197 + 23) * 0.76 * CPI23 / 23.0, "high": 15.0}  # $/m2; central S crawford23
NET = {"low": 0.98, "central": 0.97, "high": 0.93}       # A

# physics cases: J0 fresh-surface flux kg/m2/y; N0 present lifts/y; tw wet days per lift; hmin thinnest lift m
PHYS = {"low": (19.0, 2.0, 3.0, 0.025), "central": (8.0, 3.0, 5.0, 0.075), "high": (3.5, 4.4, 7.0, 0.075)}

# MRV claim, $/t, from ../../mrv/mrv_by_scale.csv (tailings rows)
MRV_T = [1e3, 1e4, 1e5, 1e6, 1e7]
MRV = {"floor": [263.64, 26.86, 3.27, 0.84, 0.55], "existing": [523.45, 54.02, 8.10, 3.01, 2.39]}


def mrv(kind, t):
    t = min(max(t, 1e3), 1e7)
    ys = MRV[kind]
    for i in range(4):
        if t <= MRV_T[i + 1]:
            f = math.log(t / MRV_T[i]) / math.log(10)
            return ys[i] * (ys[i + 1] / ys[i]) ** f
    return ys[-1]


# published registry fees, $/t stored, at about 1 Mt/y (S in ../../mrv: Isometric $3; Puro derived from registry_fees.csv,
# 3.86 - 3.01 + 0.23). The "floor" MRV column above assumes a $0.05 fee that neither registry offers.
FEE = {"puro": 1.08, "isometric": 3.00}


def mrv_pub(registry):
    return mrv("floor", 1e6) - 0.05 + FEE[registry]


def cap_vol(q):
    return RHO * q * CO2_PER_BRUCITE             # kg CO2 per m3 of tailings


def lift(t, J, k2):
    """Uptake of one lift after t years: t = m/J + m^2/k2 (surface resistance + diffusion front)."""
    if t <= 0:
        return 0.0
    b = 1 / J
    return (-b + math.sqrt(b * b + 4 * t / k2)) * k2 / 2


def calibrate(J, N0, tw):
    """k2 such that N0 lifts a year give the measured 2.4 kg/m2/y."""
    m = U0 / N0
    r = 1 / N0 - tw / 365 - m / J
    return m * m / r if r > 0 else None


def annual(N, J, k2, tw, q, load, passes=0):
    """kg CO2/m2/y; load = kg tailings/m2/y; harrow passes per lift restart the front."""
    n = passes + 1
    m = n * lift((1 / N - tw / 365) / n, J, k2)
    return N * min(m, load * q * CO2_PER_BRUCITE / N)


def scale_q(J, k2, q):
    s = q / Q_MK
    return J * math.sqrt(s), k2 * s


def best_N(J, k2, tw, q, load, hmin):
    nmax = max(load / RHO / hmin, 1e-6)
    grid = [nmax * i / 400 for i in range(1, 401)]
    return max(grid, key=lambda n: annual(n, J, k2, tw, q, load))


def cost(dollars_y, added_t, net):
    return dollars_y * (1 + OVERHEAD) / (added_t * net) if added_t > 0 else float("inf")


rows = []


def run(site, M, A, q, case):
    J, N0, tw, hmin = PHYS[case]
    k2 = calibrate(J, N0, tw)
    J, k2 = scale_q(J, k2, q)
    load, net = M / A, NET[case]
    kind = "floor" if case == "low" else "existing"
    base = annual(N0, J, k2, tw, q, load) * A / 1e3
    capt = M / 1e3 * q * CO2_PER_BRUCITE
    out = {}

    def add(scheme, n, area, total, dollars, limit):
        d = total - base
        c = cost(dollars, d, net)
        site_m = mrv(kind, d * net) / net
        pool_m = mrv(kind, 1e6) / net
        r = dict(site=site, brucite_pct=round(100 * q, 2), scheme=scheme, case=case, lifts_per_y=round(n, 1),
                 lift_cm=round(100 * M / area / RHO / n, 1), area_km2=round(area / 1e6, 1),
                 baseline_t=round(base), added_t=round(d), brucite_used_pct=round(100 * total / capt),
                 cost_before_mrv=c, mrv_one_site=site_m, total_one_site=c + site_m,
                 total_pooled_1Mt=c + pool_m, gross_with_mrv=(c + site_m) * net, binding=limit)
        rows.append(r)
        out[scheme] = r

    dep = (PRACTICE[case] + WATER_M3[case] * WATER) * M / 1e3
    n = max(best_N(J, k2, tw, q, load, hmin), N0)
    add("A thin lifts, same area", n, A, annual(n, J, k2, tw, q, load) * A / 1e3, dep,
        "diffusion and thinnest placeable lift")
    A2 = 2 * A
    n2 = min(N0, load / 2 / RHO / hmin)
    add("B double the area", n2, A2, annual(n2, J, k2, tw, q, load / 2) * A2 / 1e3,
        AREA_CAPEX[case] * CRF * A, "capital per m2")
    p = 1
    add("C thin lifts + 1 harrow pass per lift", n, A, annual(n, J, k2, tw, q, load, p) * A / 1e3,
        dep + HARROW * HARROW_X[case] * A / 1e4 * n * p, "uptake gained per pass")
    return out


def area_for(frac, q, case="central", M=M_MK):
    J, N0, tw, hmin = PHYS[case]
    J, k2 = scale_q(J, calibrate(J, N0, tw), q)
    a = A_MK
    while a < 1e10:
        load = M / a
        n = best_N(J, k2, tw, q, load, hmin)
        if annual(n, J, k2, tw, q, load) * a >= frac * M * q * CO2_PER_BRUCITE:
            return a, n
        a *= 1.01
    return None, None


def main():
    p = print
    load = M_MK / A_MK
    capt = M_MK / 1e3 * Q_MK * CO2_PER_BRUCITE
    p("== Physics")
    p(f"loading {load:.0f} kg/m2/y, rise {load/RHO:.2f} m/y; capacity {1000*Q_MK*CO2_PER_BRUCITE:.1f} kg/t, "
      f"{capt/1e3:.0f} kt/y; measured {U0*A_MK/1e6:.1f} kt/y = {100*U0*A_MK/1e3/capt:.0f}% ; "
      f"reacted thickness {100*U0/cap_vol(Q_MK):.1f} cm/y")
    for S in (.2, .4, .6, .8, .9):
        De = 1.6e-5 * (POR * (1 - S)) ** (10 / 3) / POR ** 2
        k2 = 2 * De * C0 * cap_vol(Q_MK) * YEAR
        p(f"  saturation {S:.1f}: De {De:.1e} m2/s, one lift in 30 / 120 d (no surface limit) "
          f"{math.sqrt(k2*30/365):.2f} / {math.sqrt(k2*120/365):.2f} kg/m2, front {100*math.sqrt(k2*120/365)/cap_vol(Q_MK):.1f} cm at 120 d")
    for c, (J, N0, tw, h) in PHYS.items():
        k2 = calibrate(J, N0, tw)
        p(f"  {c}: calibrated De {k2/YEAR/(2*C0*cap_vol(Q_MK)):.1e} m2/s with J0 {J}, {N0} lifts/y; "
          "uptake at 1,2,4,6,12,18 lifts/y: " + " ".join(f"{annual(n,J,k2,tw,Q_MK,load):.2f}" for n in (1, 2, 4, 6, 12, 18)))
    p("== Budget at $5")
    for q in (.01, .025, .05):
        p(f"  {100*q:.1f}% brucite: every gram reacted = {1000*q*CO2_PER_BRUCITE:.1f} kg/t = ${5*q*CO2_PER_BRUCITE:.3f} per t tailings")
    p(f"  practice cost $/t tailings: low {PRACTICE['low']:.3f} (Crawford operation), central {PRACTICE['central']:.3f}, high {PRACTICE['high']:.3f}; "
      f"water central/high {WATER_M3['central']*WATER:.3f}/{WATER_M3['high']*WATER:.3f}")
    p(f"  area capital $/m2 {AREA_CAPEX['central']:.1f}")
    p(f"  dewatering upgrades over conventional, 2025$/t: thickened {(.34-.24)*CPI07:.2f}, paste {(.50-.24)*CPI07:.2f}, "
      f"vacuum filter {(1.06-.24)*CPI07:.2f}, pressure filter {(1.18-.24)*CPI07:.2f}")
    p("== Schemes")
    for site, M, A, qs in (("Mount Keith", M_MK, A_MK, (Q_MK,)), ("Generic 10 Mt/y", 10e9, 10e9 / load, (.01, .025, .05))):
        for q in qs:
            for case in PHYS:
                run(site, M, A, q, case)
    for r in rows:
        p(f"  {r['site']:15s} {r['brucite_pct']:4} {r['scheme'][:22]:22s} {r['case']:7s} N {r['lifts_per_y']:4} {r['lift_cm']:5} cm "
          f"+{r['added_t']:6d} t used {r['brucite_used_pct']:3d}%  ${r['cost_before_mrv']:8.1f} | site MRV total ${r['total_one_site']:8.1f} | pooled ${r['total_pooled_1Mt']:8.1f}")
    p("== Area needed (central physics, best lift frequency)")
    for f in (.5, .9):
        a, n = area_for(f, Q_MK)
        extra = a - A_MK
        d = f * capt - U0 * A_MK / 1e3
        p(f"  {int(100*f)}%: {a/1e6:.0f} km2 total, +{extra/1e6:.0f} km2, {n:.1f} lifts/y; +{d/1e3:.0f} kt/y; "
          f"${cost(AREA_CAPEX['central']*CRF*extra, d, .97):.0f}/t at central capital, ${cost(AREA_CAPEX['low']*CRF*extra, d, .97):.0f} at $1/m2")
    p("== What it takes (Mount Keith, 2.5%)")
    need = {}
    for label, pc in PRACTICE.items():
        for kind in ("floor", "existing"):
            m = mrv(kind, 1e6) / .97
            need[label, kind] = pc * load * 1.15 / .97 / (5 - m) if m < 5 else None
    for key, v in need.items():
        p(f"  practice {key[0]}, MRV {key[1]} pooled at 1 Mt/y: added uptake needed {v:.1f} kg/m2/y (ceiling {capt/A_MK*1e3-U0:.1f})")
    J, N0, tw, h = PHYS["central"]
    k2 = calibrate(J, N0, tw)
    d = rows[3]["added_t"]
    p(f"  central added {d} t/y: total $5/t budget = ${5*d:,}/y = ${5*d/(M_MK/1e3):.4f} per t tailings")
    p("== One change at a time, scheme A central, $/net t before MRV")
    def case_a(J=J, N0=N0, tw=tw, h=h, prac=PRACTICE["central"], wat=WATER_M3["central"]):
        k = calibrate(J, N0, tw)
        n = max(best_N(J, k, tw, Q_MK, load, h), N0)
        a = (annual(n, J, k, tw, Q_MK, load) - U0) * A_MK / 1e3
        return a, cost((prac + wat * WATER) * M_MK / 1e3, a, .97)

    for name, kw in (("central", {}), ("no extra water", dict(wat=0)), ("cheapest practice", dict(prac=PRACTICE["low"])),
                     ("cheapest practice, no water", dict(prac=PRACTICE["low"], wat=0)), ("dearest practice", dict(prac=PRACTICE["high"])),
                     ("2.5 cm lifts possible", dict(h=.025)), ("present lifts 2/y", dict(N0=2.0)), ("present lifts 4.4/y", dict(N0=4.4)),
                     ("fresh flux 3.5", dict(J=3.5)), ("fresh flux 19", dict(J=19.0)), ("wet 14 d", dict(tw=14.0))):
        a, c = case_a(**kw)
        p(f"  {name:28s} +{a:7.0f} t/y  ${c:.0f}")
    for i, c in enumerate(PHYS):
        ra, rc = rows[3 * i], rows[3 * i + 2]
        extra = HARROW * HARROW_X[c] * A_MK / 1e4 * ra["lifts_per_y"]
        p(f"  harrow pass on its own, {c}: ${cost(extra, rc['added_t'] - ra['added_t'], NET[c]):.0f}/t")
    p("== Share of input combinations (assumed values, not probabilities)")
    for q in (.01, .025, .05):
        tot = a_ = b_ = s_ = 0
        for J, N0, tw, h, c in itertools.product((3.5, 8, 19), (2, 3, 4.4), (3, 5, 7), (.025, .05, .075), PRACTICE):
            k2 = calibrate(J, N0, tw)
            De = k2 / YEAR / (2 * C0 * cap_vol(Q_MK)) if k2 else 1
            if De > 2.7e-6:                       # drier than about 20% saturation: not physical here
                continue
            Jq, kq = scale_q(J, k2, q)
            n = max(best_N(Jq, kq, tw, q, load, h), N0)
            d = (annual(n, Jq, kq, tw, q, load) - annual(N0, Jq, kq, tw, q, load)) * A_MK / 1e3
            x = cost(PRACTICE[c] * M_MK / 1e3, d, .97)
            tot += 1
            a_ += x <= 5
            b_ += x + mrv("floor", 1e6) / .97 <= 5
            s_ += x + mrv("floor", max(d, 1)) / .97 <= 5
        p(f"  {100*q:.1f}%: {tot} combos; <=$5 before MRV {a_}; with floor MRV pooled at 1 Mt/y {b_}; as a single site {s_}")
    p("== Added check: published registry fee on the pooled floor, scheme A, favorable case")
    for r in rows:
        if r["site"].startswith("Generic") and r["scheme"].startswith("A") and r["case"] == "low":
            p(f"  {r['brucite_pct']}%: " + ", ".join(f"{k} ${r['cost_before_mrv'] + mrv_pub(k)/NET['low']:.1f}" for k in FEE))
    for k in FEE:
        m = mrv_pub(k) / .97
        p(f"  added uptake needed with cheapest practice and {k} fee: {PRACTICE['low']*load*1.15/.97/(5-m):.1f} kg/m2/y")
    p("== Added check: water and hydromagnesite")
    for r in rows:
        if r["site"].startswith("Generic") and r["scheme"].startswith("A") and r["case"] == "low":
            p(f"  {r['brucite_pct']}% favorable before MRV with extra water 0 / 0.05 / 0.18 m3/t: " + " / ".join(
                f"${r['cost_before_mrv']*(PRACTICE['low']+w*WATER)/PRACTICE['low']:.1f}" for w in (0, .05, .18)))
    for c, (J, N0, tw, h) in PHYS.items():
        ra = rows[list(PHYS).index(c) * 3]
        p(f"  {c}: water lost at 10 mm per extra deposition event (A): {(ra['lifts_per_y']-N0)*0.01/(load/1000):.2f} m3/t")
    p(f"  hydromagnesite (0.8 CO2/Mg): budget ${0.8*5*Q_MK*CO2_PER_BRUCITE:.3f} per t; every gram in 121 Mt/y {0.8*121*Q_MK*CO2_PER_BRUCITE:.1f} Mt CO2/y")
    p(f"  Gonzalez 2020 deposit per discharge cycle = max rate of rise x cycle: {100*6.1*7.5/365:.0f} and {100*10*6.7/365:.0f} cm")
    p("== Supply (Mt/y)")
    proj = {"Mount Keith (suspended, U)": 11, "Crawford surface phase (not built, S)": 624 / 17.5,
            "Baptiste years 11-17 (not built, S)": 59, "Dumont (not built, U)": 15}
    T = sum(proj.values())
    for r in rows:
        if r["site"] == "Mount Keith" and r["scheme"].startswith("A"):
            p(f"  {r['case']}: {T:.0f} Mt/y of named tailings x {r['added_t']/M_MK*1e6:.2f} kg/t added = {T*r['added_t']/M_MK*1e3:.3f} Mt CO2/y")
    p(f"  every gram of 2.5% brucite in {T:.0f} Mt/y: {T*Q_MK*CO2_PER_BRUCITE:.1f} Mt CO2/y")
    p(f"  chrysotile tailings from 1.2 Mt/y fibre at 2-5% yield (A): {1.2/.05:.0f}-{1.2/.02:.0f} Mt/y")

    def w(name, header, data):
        with open(os.path.join(HERE, name), "w", newline="") as f:
            x = csv.writer(f)
            x.writerow(header)
            x.writerows(data)

    fmt = lambda v: ("over 1000" if v > 1000 else round(v, 1)) if isinstance(v, float) and v > 5 or v == float("inf") else (round(v, 2) if isinstance(v, float) else v)
    w("schemes.csv", list(rows[0]), [[fmt(v) for v in r.values()] for r in rows])

    def rng(site, sch, key):
        x = [r for r in rows if r["site"] == site and r["scheme"].startswith(sch) and (site == "Mount Keith" or r["brucite_pct"] == 5.0)]
        f = lambda v: "over 1000" if v > 1000 else f"{v:.0f}"
        lo, ce, hi = x
        return f"{f(lo[key])}-{f(hi[key])}", f(ce[key]), f(lo[key]), lo["added_t"]

    led = []
    for site in ("Mount Keith", "Generic 10 Mt/y"):
        for s, name, bind in (("A", "thin lifts on the same area", "gas diffusion; thinnest placeable lift; practice cost per t tailings"),
                              ("B", "double the area", "capital per m2"),
                              ("C", "thin lifts plus one harrow pass per lift", "uptake gained per pass")):
            g = rng(site, s, "gross_with_mrv")
            t = rng(site, s, "total_one_site")
            led.append(["minerals/deposition", f"{site}{' 5% brucite' if site != 'Mount Keith' else ' 2.5% brucite (U)'}: {name}", "model calibrated to one measured rate",
                        2025, g[0], "0.93-0.98", t[0], t[2], "A", round(g[3] / 1e6, 3),
                        "distribution and cell operation; water; area capital (B); harrowing (C); 15% overhead; MRV for one site",
                        "closure; dust and asbestos control; dam-safety redesign; extra water in low case; published durable-registry fees",
                        bind, "gazz23 crawford23 scola07 gonzalez20 stubbs21 vanderzee20 mrvnote", "D on A"])
    w("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    O, X, D = "opened", "could_not_open", "2026-12-31"
    src = [
        ("gazz23", "https://papers.acg.uwa.edu.au/d/2315_094_Gazzetti/094_Gazzetti.pdf", "Table of rates: Mt Keith 2.4, Baptiste initially 3.5 before decreasing, Baptiste active-aeration simulation 19 kg CO2/m2/y; Dumont cells 1.4 kg/t/y", O),
        ("vanderzee20", "https://goldschmidtabstracts.info/2020/2661.pdf", "only the surface (~1-2 cm) can react before being buried by fresh tailings", O),
        ("stubbs21", "https://goldschmidtabstracts.info/2021/4858.pdf", "10 wt% brucite in quartz: 2,940 g CO2/m2/y at 14% saturation, lab", O),
        ("jones22", "https://goldschmidtabstracts.info/2022/9647.pdf", "Cassiar: undisturbed 0.17, reworked 0.64 g C/m2/d over ten days", O),
        ("harrison14", "https://agu.confex.com/agu/fm14/webprogram/Paper27486.html", "Conference abstract: passivation stops the reaction before completion; suggests ~20-60% saturation (10% CO2 columns)", O),
        ("harrison13_15", "https://boris.unibe.ch/176923/2/Harrison_et_al__in_press__minis.pdf", "Full text not read: repository returned 503 in the first session and a bot check in the second", X),
        ("wilson14", "https://researchcommons.waikato.ac.nz/handle/10289/8967", "Waikato offline in the first session and 403 in the second; ANU copy restricted", X),
        ("stubbs22", "https://doi.org/10.1016/j.ijggc.2021.103554", "Only a third-party copy was found; not opened. DOI inferred from the article number in a search result", X),
        ("epa812", "https://www.epa.wa.gov.au/sites/default/files/EPA_Report/776_B812.pdf", "Bot check. Search excerpt only: embankment about 4.6 km in diameter, nine risers, 3% cones", X),
        ("bhp20f", "https://www.sec.gov/Archives/edgar/data/0000811809/000119312526354647/bhp-20260630.htm", "Too large to load. Search excerpt only: suspension continues, review by February 2027", X),
        ("crawford23", "https://minedocs.com/25/Crawford-FS-10012023.pdf", "Table 21-22 TMF Operation line C$19M (excludes TMF earthworks opex C$23M and water treatment C$329M); Table 21-10 TMF capital C$197M; section 18.10: 624 Mt, 2,300 ha, central thickened cone; reserves 1,715 Mt at 1.61% brucite; 1 CAD = 0.76 USD; rate-of-rise limits 5 m/y (rock impoundment) and 2.5 m/y (other facilities)", O),
        ("baptiste23", "https://minedocs.com/25/Baptiste-PFS-10182023.pdf", "Table 18-4 tailings 39-59 Mt/y; Table 21-5 tailings facility capital US$565.6M", O),
        ("scola07", "https://papers.acg.uwa.edu.au/d/702_28_Scola/28_Scola.pdf", "Tables 1, 4, 5, 10-12: disposal costs per tonne for conventional, thickened, paste, filtered; cell deposition at high operating cost; water $0.60-1.40/m3; second check viewed the page image: Table 11 base case 19.3 is one merged cell spanning TMF and Earthmoving equipment", O),
        ("jansen24", "https://papers.acg.uwa.edu.au/d/2455_25_Jansen/25_Jansen.pdf", "Table 2: filtered tailings handling and placement opex $2.10-2.56/t", O),
        ("wsp26", "https://www.wsp.com/-/media/insights/latam/documents/paper-paste-2026_gerardo-gonzales_wsp.pdf", "Small filtered plants: $6.92-7.26/t including haulage", O),
        ("gonzalez20", "https://papers.acg.uwa.edu.au/d/2052_30_Gonzalez/30_Gonzalez.pdf", "Table 1, hypothetical designs: depth of the flowing sheet 7-8 cm (not deposit thickness), 4-5 sectors, 1.6-2.0 days on, 5.1-5.5 days off, maximum rate of rise 6.1-10 m/y", O),
        ("simms10", "https://papers.acg.uwa.edu.au/d/1063_25_Simms/25_Simms.pdf", "Modeled fresh layers 0.2 and 0.5 m; Bulyanhulu field layer averaged 50 cm", O),
        ("mizani15", "https://papers.acg.uwa.edu.au/d/1504_04_Mizani/04_Mizani.pdf", "Calls 30-35 cm quite thin; 'controlling lift thickness is not trivial'", O),
        ("wells11", "https://papers.acg.uwa.edu.au/d/1104_15_Wells/15_Wells.pdf", "Oil sands: 20 cm lifts dried in 6 days before the next lift", O),
        ("tinfo", "https://tailings.info/disposal/deposition.htm", "Cyclic discharge and drying is common; multiple spigots control layer thickness", O),
        ("engels18", "https://papers.acg.uwa.edu.au/d/1805_32_Engels/32_Engels.pdf", "Sierra Gorda, 2,300 ha facility: discharge near the centre, then distribution bars with 16 spigots", O),
        ("lpsdp16", "https://www.industry.gov.au/sites/default/files/2019-04/lpsdp-tailings-management-handbook-english.pdf", "Australian handbook, 403", X),
        ("usgs25", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-asbestos.pdf", "World asbestos fibre 1.2 Mt/y, Russia 600,000 t, Kazakhstan 210,000 t", O),
        ("mrvnote", "../../mrv/README.md", "mrv_by_scale.csv, tailings rows", O),
        ("harrison13abs", "https://doi.org/10.1021/es3012854", "Abstract via PubMed only: brucite carbonation at Mount Keith conditions formed nesquehonite, limited by CO2 supply; no grade read", O),
        ("wagov24", "https://www.wa.gov.au/government/media-statements/Cook-Labor-Government/Statement-on-BHP-Nickel-West-20240711", "Nickel West to be temporarily suspended; BHP to review by February 2027. Mount Keith not named", O),
        ("mrvfees", "../../mrv/registry_fees.csv", "Tailings at 1 Mt/y: model levy 3.01, Puro 3.86, Isometric 5.67", O),
        ("minnote", "../README.md", "Mount Keith tonnage and area, brucite 2.5% (U), harrow $46.5/ha", O),
    ]
    w("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [(a, b, c, D, s) for a, b, c, s in src])


if __name__ == "__main__":
    main()
