#!/usr/bin/env python3
"""Turned ultramafic tailings at real sites: cost, tonnes, share of a machine's cost. Standard library, deterministic."""
import csv, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("../mineral_t3", "../../../../projects/carbon-capture/routes/mineral_t3"):
    if os.path.isdir(os.path.join(HERE, p)):
        sys.path.insert(0, os.path.join(HERE, p)); break
import mineral_t3 as m

CO2_PER_BRUCITE = 4 * 44.01 / (5 * 58.32)
g = lambda x, n=1: f"{x:.{n}f}"

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# machine C0 by country, common_c0.csv: (middle, low, row used)
C0 = {"aus": (607, 329, "australia"), "bc": (873, 552, "alberta"), "east": (1010, 616, "quebec"),
      "kz": (788, 639, "ordos"), "sa": (607, 329, "australia (no African row)")}

# working tailings: Mt/y, ha, brucite %, climate factor, pass-price factor, refusal, mineral failure, brucite share left
W = [
 ("Mount Keith, Western Australia", "Ni; idle; BHP", "aus", 11.0, 1660, 2.5, 1.0, 1.0, .30, .35, 1.0, "S area, tonnes, brucite; c is the reference"),
 ("Baptiste, British Columbia", "Ni; planned; FPX Nickel", "bc", 39.4, 1220, 1.8, .60, 1.2, .50, .35, 1.0, "S tonnes (108 kt/d), brucite, c (about 40 % lost to frost, Power 2020); D area: 1,403 Mt, 73 % above ground, 60 m thick as in the 2013 plan, 1.4 t/m3"),
 ("Crawford, Ontario", "Ni; planned; Canada Nickel", "east", 43.8, 2300, 1.61, .60, 1.2, .50, .35, 0.5, "S area, mill rate, brucite in reserves (minerals/deposition); A c as Baptiste, share left"),
 ("Dumont, Quebec", "Ni; planned, dormant", "east", 38.3, 2090, 2.0, .60, 1.2, .50, .50, 1.0, "S mill 105,000 t/d, 630 Mt facility; D area at Crawford's 21.5 m; A brucite, c as Baptiste"),
 ("Turnagain, British Columbia", "Ni; planned; Giga Metals", "bc", 32.9, 1800, 1.8, .35, 1.2, .50, .50, 1.0, "S feed, wet and cold; A area, brucite, c"),
 ("Kostanay (Zhitikara), Kazakhstan", "asbestos; operating when last read (2018)", "kz", 4.0, 600, 1.5, .60, 0.8, .50, .50, 1.0, "D tonnes from 0.2 Mt fibre; A area, brucite, c"),
 ("Venetia, South Africa", "kimberlite; paused; De Beers", "sa", 4.27, 640, 0.27, 1.0, 0.8, .30, .60, 1.0, "S tonnes, brucite-equivalent; A area"),
]
# heaps: tonnes in store Mt, brucite %, pass-price factor, refusal, failure
HEAPS = [
 ("Thetford and Black Lake, Quebec", "asbestos heaps; idle; Arca contract nearby", "east", 450.0, 1.5, 1.2, .50, .50, "S 450 Mt of waste rock; A brucite"),
 ("Baie Verte, Newfoundland", "asbestos heaps; idle", "east", 47.0, 1.0, 1.2, .50, .50, "S 47 Mt tailings; A brucite"),
 ("Woodsreef, New South Wales", "asbestos heaps; closed", "aus", 24.0, 2.2, 1.0, .50, .35, "S 24 Mt, brucite"),
]

# Mount Keith's grade, the reference for the other sites. Sources conflict: average brucite 2.5 % (then 39,800 t a year is 24 % of it),
# but "half" (Zeyen 2022) or "about 55 %" (MRIWA 2025) reacts before burial, which implies 1.2 or 1.1 %. Base 2.5; other reading in readings.csv.
REF = 2.5

def setup(s):
    _, _, _, mt, ha, b, c, pf, _, _, left, _ = s
    b = b * left                                       # check: brucite used by the mine's own CO2 is gone for every line, not only the cap
    full = mt * 1e6 * b / 100 * CO2_PER_BRUCITE
    m.HA, m.MT = float(ha), mt * 1e6
    m.PASSIVE = min(0.24 * full, 39800.0 / 1660.0 * ha * c * min(1.0, b / REF))
    m.FULL = full
    return c * min(1.0, b / 2.0), mt / 11.0 * b / REF * c, max(c, 0.6), pf

def lift(x):
    """Check: thinner lifts amount to more exposed area; doubling it can at most double the passive uptake."""
    return min(x, m.PASSIVE)

def scaled(s, d, lifts):
    fg, fl, fp, pf = setup(s)
    d = dict(d, gain_till=d["gain_till"] * fg, gain_lift=lift(d["gain_lift"] * fl), passes=d["passes"] * fp, pass_usd=d["pass_usd"] * pf)
    if not lifts:
        d.update(gain_lift=0.0, dep_t=0.0, dep_fix=0.0)
    lines, net, _ = m.tail(**d)
    return sum(lines.values()) / net, net

def best(s, d):
    a, b = scaled(s, d, True), scaled(s, d, False)
    return (a, True) if a[0] < b[0] else (b, False)

def draw_w(s, lifts):
    fg, fl, fp, pf = setup(s); p_ref, p_fail = s[8], s[9]
    r = random.Random(m.SEED + 1)
    C = X = 0.0
    t = lambda a, mid, b: r.triangular(a, b, mid)
    for _ in range(m.N):
        if r.random() < p_ref:
            C += 0.5e6; continue
        works = r.random() >= p_fail
        gt, gl, pa, pu, dt = t(0, 15, 30), t(0, 18100, 33000), t(10, 20, 50), t(10, 25, 80), t(.0245, .04, .09)
        mrv, ovh, cr = t(.3e6, .5e6, .9e6), t(.1, .15, .3), t(.7, .85, .9)
        lines, net, _ = m.tail(gt * fg, lift(gl * fl) if lifts else 0.0, pa * fp, pu * pf, dt if lifts else 0.0,
                               0.2e6 if lifts else 0.0, 0.5, mrv, ovh, 4.0, cr, 2e6)
        annual = sum(lines.values())
        if not works or net <= 0:
            C += 2 * (annual - lines["registry fee"])
        else:
            C += 15 * annual; X += 15 * net
    return C / X, X / m.N / 15

# heaps: $ per t of rock re-laid; y = brucite x CO2 ratio x share that reacts
H_FLOOR = {"lift and re-lay thin": 0.6, "turning": 0.15, "land, dust control": 0.1}
H_WORKS = {"lift and re-lay thin": 1.2, "turning": 0.35, "land, dust control": 0.5}
def heap(s, cost, share, mrv_fix, ovh, wait, fee):
    _, _, _, store, b, pf, _, _, _ = s
    q = min(store * 1e6 / 15, 2e6)
    y = b / 100 * CO2_PER_BRUCITE * share
    mrv = mrv_fix / (q * y) + fee
    return sum(m.rock({k: v * pf * wait for k, v in cost.items()}, y, mrv, ovh).values()), q * y

def draw_h(s):
    _, _, _, store, b, pf, p_ref, p_fail, _ = s
    r = random.Random(m.SEED + 2)
    t = lambda a, mid, hi: r.triangular(a, hi, mid)
    C = X = 0.0
    q = min(store * 1e6 / 15, 2e6)
    for _ in range(m.N):
        if r.random() < p_ref:
            C += 0.5e6; continue
        works = r.random() >= p_fail
        usd = (t(.6, 1.2, 3.0) + t(.15, .35, 1.0) + t(.1, .5, 1.5)) * pf * (1 + t(.1, .15, .3)) * t(*m.W)
        y = b / 100 * CO2_PER_BRUCITE * t(.2, .5, .8)
        if not works:
            C += 0.1 * q * usd + 1.0e6          # a tenth re-laid as a trial, then stop
        else:
            C += q * usd + t(.3e6, .5e6, .9e6) + 4 * q * y; X += q * y
    return C / X, X / m.N

def readings():
    """Both readings of the reference grade, and lower gains per turn at Mount Keith (aerate_t3). The thinner-lift gain of 18,100 t a year at
    Mount Keith was itself derived from 55 -> 80 % reacted [replication/tailings], so it must not be cut again for the lower grade."""
    global REF
    site, sup, mk = [], [], []
    for label, ref in (("average grade 2.5 % (24 % reacts untouched)", 2.5), ("half reacts untouched (grade 1.2 %)", 1.2)):
        REF = ref
        hits = []
        for i, s in enumerate(W):
            s = tuple(ref if (i == 0 and j == 5) else v for j, v in enumerate(s))
            (w, wn), lifts = best(s, m.T_WORKS)
            e, en = draw_w(s, lifts)
            c = C0[s[2]][0]
            hits.append((s[0], 100 * w / c, 100 * e / c, wn, en))
            site.append([label, s[0], g(w, 0), g(e, 0), g(100 * w / c), g(100 * e / c), g(wn, 0), g(en, 0)])
            if i == 0:
                for gain, why in ((15.0, "as designed"), (8.4, "0.42 t per turn, cells' slower reading"), (3.7, "0.18 t per turn, cells' average")):
                    scale = gain / 15.0
                    v, n = best(s, dict(m.T_WORKS, gain_till=gain))[0]
                    orig = m.tail
                    m.tail = lambda gt, *a, **k: orig(gt * scale, *a, **k)
                    x, xn = draw_w(s, True)
                    m.tail = orig
                    mk.append([label, gain, why, g(v, 0), g(x, 0), g(100 * v / 415), g(100 * x / 415), g(100 * v / 607), g(100 * x / 607), g(n, 0), g(xn, 0)])
                v, n = scaled(s, m.T_WORKS, False)
                x, xn = draw_w(s, False)
                mk.append([label, 15.0, "turning only, no new tailings (idle mine; lasts a year or two)", g(v, 0), g(x, 0), g(100 * v / 415), g(100 * x / 415), g(100 * v / 607), g(100 * x / 607), g(n, 0), g(xn, 0)])
        for lim in (20, 30):
            for what, k, n in (("if it works", 1, 3), ("expected", 2, 4)):
                hit = [h for h in hits if h[k] <= lim]
                sup.append([label, lim, what, g(sum(h[n] for h in hit), 0), "; ".join(h[0].split(",")[0] for h in hit) or "none"])
    REF = 2.5
    write("readings_sites.csv", ["reading", "site", "works_usd", "expected_usd", "works_pct", "expected_pct", "net_t_works", "net_t_expected"], site)
    write("readings_supply.csv", ["reading", "pct_of_machine", "case", "net_t_per_yr", "sites"], sup)
    write("mount_keith_range.csv", ["reading", "gain_t_per_ha_before_grade", "what", "works_usd", "expected_usd", "works_pct_of_415", "expected_pct_of_415",
          "works_pct_of_607", "expected_pct_of_607", "net_t_works", "net_t_expected"], mk)
    for r in site + sup + mk: print(r)

def main():
    res = []
    for s in W:
        (f, fn), _ = best(s, m.T_FLOOR)
        (w, wn), lifts = best(s, m.T_WORKS)
        e, en = draw_w(s, lifts)
        res.append((s[0], s[1], s[2], f, w, e, wn, en, "turn" + (" + thinner lifts" if lifts else " only"), s[11]))
    for s in HEAPS:
        f, _ = heap(s, H_FLOOR, .7, 0.2e6, .10, 1.0, 1.0)
        w, wn = heap(s, H_WORKS, .5, 0.5e6, .15, m.W[0], 4.0)
        e, en = draw_h(s)
        res.append((s[0], s[1], s[2], f, w, e, wn, en, "re-lay and turn", s[8]))
    res.sort(key=lambda x: x[4] / C0[x[2]][0])
    rows = []
    for name, st, k, f, w, e, wn, en, des, basis in res:
        c, lo, row = C0[k]
        rows.append([name, st, des, row, c, lo, g(f), g(w, 0), g(e, 0), g(100 * f / c), g(100 * w / c), g(100 * e / c),
                     g(100 * w / lo), g(100 * e / lo), g(wn, 0), g(en, 0), basis])
        print(rows[-1][:16])
    write("sites.csv", ["site", "what_and_status", "design", "c0_row", "c0_usd", "c0_low_usd", "floor_usd", "works_usd", "expected_usd",
          "floor_pct", "works_pct", "expected_pct", "works_pct_of_low_c0", "expected_pct_of_low_c0", "net_t_per_yr_works", "net_t_per_yr_expected", "input_basis"], rows)
    sup = []
    for lim in (3, 10, 20, 30):
        for label, i, n in (("if it works", 4, 6), ("expected", 5, 7)):
            for group in ("all, planned included", "mines that exist", "laying tailings today"):
                hit = [x for x in res if 100 * x[i] / C0[x[2]][0] <= lim]
                if group != "all, planned included":   # exclude mines not built
                    hit = [x for x in hit if "planned" not in x[1]]
                if group == "laying tailings today":
                    hit = [x for x in hit if "operating" in x[1]]
                sup.append([lim, label, group, g(sum(x[n] for x in hit), 0),
                            "; ".join(x[0].split(",")[0] for x in hit) or "none"])
    write("supply.csv", ["pct_of_machine", "case", "set", "net_t_per_yr", "sites"], sup)
    for r in sup: print(r)
    # check: where the tonnes go, site by site
    why = []
    for s in W:
        v, lifts = best(s, m.T_WORKS)
        setup(s); mt = s[3]
        raw = s[3] * 1e6 * s[5] / 100 * CO2_PER_BRUCITE
        till = m.T_WORKS["gain_till"] * setup(s)[0] * m.HA * m.T_WORKS["share"]
        lf = lift(m.T_WORKS["gain_lift"] * setup(s)[1]) if lifts else 0.0
        why.append([s[0], mt, s[5], g(raw, 0), g(m.FULL, 0), g(m.PASSIVE, 0), g(till, 0), g(lf, 0), g(v[1], 0),
                    g(raw / mt / 1e6 * 1000, 1), g(m.PASSIVE / mt / 1e6 * 1000, 2), g(v[1] / mt / 1e6 * 1000, 2), g(100 * v[1] / raw)])
    write("where_tonnes_go.csv", ["site", "tailings_mt_per_yr", "brucite_pct", "all_brucite_t_co2_per_yr", "left_after_own_co2_use", "happens_anyway_t_per_yr",
          "turning_gain_gross", "thinner_lift_gain_gross", "net_credited_t_per_yr", "capacity_kg_per_t", "anyway_kg_per_t", "credited_kg_per_t", "credited_pct_of_capacity"], why)
    for r in why: print(r)
    # sensitivity: one input at a time, if it works
    sens = []
    for s in W[:6]:
        base = best(s, m.T_WORKS)[0]
        for label, ch in (("extra uptake half", {"gain_till": 7.5}), ("extra uptake 28 t/ha (floor value)", {"gain_till": 28.0}),
                          ("pass price $10", {"pass_usd": 10.0}), ("pass price $80", {"pass_usd": 80.0}), ("no thinner-lift gain", {"gain_lift": 0.0, "dep_t": 0.0, "dep_fix": 0.0})):
            v, n = best(s, dict(m.T_WORKS, **ch))[0]
            sens.append([s[0], label, g(base[0], 0), g(v, 0), g(n, 0)])
        for label, i, mult in (("tailings area half", 4, .5), ("tailings area double", 4, 2), ("climate factor x 0.5", 6, .5), ("no cold penalty (factor 1)", 6, None)):
            t = list(s); t[i] = s[i] * mult if mult else 1.0
            v, n = best(tuple(t), m.T_WORKS)[0]
            sens.append([s[0], label, g(base[0], 0), g(v, 0), g(n, 0)])
    for lab, i, val in (("Crawford: none of its brucite used by injected CO2", 10, 1.0), ("Dumont: 15 Mt a year", 3, 15.0),
                        ("Crawford: first result's cold factor 0.45", 6, .45), ("Dumont: first result's cold factor 0.45", 6, .45),
                        ("Dumont: brucite 1.0 %", 5, 1.0)):
        s = W[2] if lab[0] == "C" else W[3]
        t = list(s); t[i] = val
        v, n = best(tuple(t), m.T_WORKS)[0]
        sens.append([s[0], lab, g(best(s, m.T_WORKS)[0][0], 0), g(v, 0), g(n, 0)])
    # published aeration model for Baptiste: 19 against 3.5 kg/m2/y, i.e. 155 t/ha/y more; taken with 100 passes a year [A]
    for s in W[:5]:
        v, n = scaled(s, dict(m.T_WORKS, gain_till=155.0, passes=100.0), False)
        sens.append([s[0], "published aeration model (+155 t/ha/y, never field-tested), 100 passes", g(best(s, m.T_WORKS)[0][0], 0), g(v, 0), g(n, 0)])
    write("sensitivity.csv", ["site", "change", "works_usd_base", "works_usd_changed", "net_t_changed"], sens)
    for r in sens: print(r)
    led = []
    for name, st, k, f, w, e, wn, en, des, basis in res:
        for variant, v, cls in (("floor (T3)", f, "floor"), ("if it works (T3)", w, "design"), ("expected (E20)", e, "design")):
            led.append([des, f"{variant}: {name}", "AI model " + cls, 2025, "", "", g(v), g(f), "A", g((en if "expected" in variant else wn) / 1e6, 4),
                        "design lines of mineral_t3; monitoring; overhead", ("PAPER CASE: " if v <= 100 else "") + "no built operation; no survey or quotation",
                        "extra uptake per hectare; passes; tillable area", "sites.csv", "D on A, N"])
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
          "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
          "binding_constraint", "source_keys", "tag"], led)

if __name__ == "__main__":
    main()
    readings()
