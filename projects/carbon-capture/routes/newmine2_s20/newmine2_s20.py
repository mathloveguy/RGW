#!/usr/bin/env python3
"""Designed-in tailings carbonation at Midlothian (Ontario) and Ronnbacken (Sweden).
Standard library, deterministic (random.Random, seed base 20261231, 200,000 draws). Imports newmine_s20 (and through it mineral_s20) by relative path.
The thin-layer gain per hectare is held at Mount Keith's (air supply limits it), not scaled by tonnes and brucite; since the third source audit
the imported notes do the same, so the stated case is now their method unchanged and the old scaling is added back for comparison only."""
import csv, os, sys
from multiprocessing import Pool
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("..", "../../../../projects/carbon-capture/routes"):
    R = os.path.join(HERE, p)
    if os.path.isdir(os.path.join(R, "newmine_s20")):
        break
sys.path.insert(0, os.path.join(R, "newmine_s20"))
import newmine_s20 as nm
m, tw, s20 = nm.m, nm.tw, nm.s20
g = lambda x, n=0: f"{x:.{n}f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

MK_HA, MK_MT, MK_B = 1660.0, 11.0, 2.5           # Mount Keith area, Mt of tailings a year, brucite %
CASES = ("s", "i", "t", "w", "w2")
CASE_NAME = {"s": "stated: same area, thin-layer gain per hectare as at Mount Keith, and turning",
             "i": "WITHDRAWN scaling: same-area gain scaled by tonnes and brucite (the mine notes' earlier method)",
             "t": "turning only, no thin layers",
             "w": "WITHDRAWN: 18,100 t gain on the same area, scaled by tonnes and brucite",
             "w2": "withdrawn gain and scaling with a second tailings area paid for"}
# name: (tailings Mt/y, hectares, brucite %, winters, machine cost here, chance of a mine)
SITES = {"Midlothian": (43.8, 2300, 5.6, (.59, .50), 1010, .15), "Ronnbacken": (30.0, round(2090 * 30.0 / 38.3), 2.0, (.50, .42), 799, .25)}
STATED, DERIVED = (1.5, 1.2, 1.09), (2.5,)
SHARE = {2.5: "0.25", 1.5: "0.40", 1.2: "0.50", 1.09: "0.55"}

def put(site, b, cold):
    row = (site, "new", "east", SITES[site][0], SITES[site][1], b, cold, 1.2, .30, .35, 1.0, "A")
    s20.COLD.add(site)
    if tw.W[-1][1] == "new": tw.W[-1] = row
    else: tw.W.append(row)
    return len(tw.W) - 1

def options(site, case, b):
    mt, ha = SITES[site][0], SITES[site][1]
    old = dict(lscale=(mt / MK_MT) / (ha / MK_HA) * max(1.0, b / MK_B))      # the mine notes' withdrawn scaling over the carried one
    if case == "t": return dict(lifts=False)
    if case == "i": return old
    if case == "w": return dict(old, lift=nm.OLD)
    if case == "w2": return dict(old, lift=nm.OLD, land=ha * 1e4 * nm.AREA_USD_M2 * 0.075)
    return {}

def works(site, case, ref, gain, cold, b, floor=False):
    """(b): every input at its central value; (a): at the note's floor values."""
    i = put(site, b, cold); tw.REF = ref; kw = options(site, case, b)
    d = dict(m.T_FLOOR if floor else m.T_WORKS)
    if not floor: d.update(gain_till=gain, pass_usd=nm.DESIGN["pu"][1], mrv=0.5e6 * nm.DESIGN["mrv"], oneoff=nm.DESIGN["oneoff"])
    if case in ("w", "w2"): d["gain_lift"] = nm.OLD[1]
    fg, fl, fp, pf = tw.setup(tw.W[i]); fl *= kw.get("lscale", 1.0)
    d.update(gain_till=d["gain_till"] * fg, gain_lift=tw.lift(d["gain_lift"] * fl), passes=d["passes"] * fp, pass_usd=d["pass_usd"] * pf)
    if case == "t": d.update(gain_lift=0.0, dep_t=0.0, dep_fix=0.0)
    ln, net, _ = m.tail(**d)
    if "land" in kw: ln["more tailings area"] = kw["land"] * (0.13 if floor else 1.0)     # floor: $1 instead of $7.7 a square metre
    tw.REF = 2.5
    return sum(ln.values()) / net

def job(a):
    site, case, ref, gain, cold, b, n = a
    i = put(site, b, cold)
    c, cn, ln, Ct, Xt = nm.steady(i, ref, gain, n=n, **options(site, case, b))
    return a, (c, cn, ln, Ct, Xt)

def road(site, ref, Ct, Xt, cold, b, built=None):
    i = put(site, b, cold)
    return nm.road(i, ref, Ct, Xt, built=SITES[site][5] if built is None else built)

def grades(site): return (5.6, 2.8, 2.0) if site == "Midlothian" else (1.0, 2.0, 4.0)

def main():
    jobs = [(site, case, ref, gain, cold, b, nm.N) for site, s in SITES.items() for b in grades(site) for case in CASES
            for cold in s[3] for ref in STATED + DERIVED for gain in (7.9, 3.2, 15.0)]
    with Pool() as pool:
        raw = dict(pool.map(job, jobs, chunksize=1))
    res = {}
    for k, (c, cn, ln, Ct, Xt) in raw.items():
        site, case, ref, gain, cold, b, _ = k
        d, never = road(site, ref, Ct, Xt, cold, b)
        res[k[:6]] = dict(c=c, cn=cn, ln=ln, d=d, never=never, b=works(site, case, ref, gain, cold, b), a=works(site, case, ref, gain, cold, b, True), Ct=Ct, Xt=Xt)
    write("readings.csv", "site,case,reacted_share,gain_t_per_ha,cold_factor,brucite_pct,floor_a,if_works_b,steady_c,with_road_d,steady_pct,target20,passes_c,net_t_per_yr".split(","),
          [[k[0], k[1], SHARE[k[2]], f"{k[3]:g}", f"{k[4]:.2f}", f"{k[5]:g}", g(v["a"]), g(v["b"]), g(v["c"]), g(v["d"]), g(100 * v["c"] / SITES[k[0]][4], 1),
            g(.2 * SITES[k[0]][4]), "yes" if v["c"] <= .2 * SITES[k[0]][4] else "no", g(v["cn"])] for k, v in res.items()])
    def rng(vals, f=g):
        lo, hi = f(min(vals)), f(max(vals))
        return lo if lo == hi else f"{lo}-{hi}"
    def sel(site, case, b, refs, gains):
        return [res[(site, case, ref, gain, cold, b)] for cold in SITES[site][3] for ref in refs for gain in gains]
    summary, ratios, ledger, lines, rd = [], [], [], [], []
    for site, (mt, ha, b0, winters, c0, built) in SITES.items():
        t20 = .2 * c0
        for b in grades(site):
            for case in CASES:
                for lab, refs, gains in (("carried", STATED, (7.9, 3.2)), ("derived share 0.25", DERIVED, (7.9, 3.2)), ("assumed gain 15 t", STATED, (15.0,))):
                    v = sel(site, case, b, refs, gains)
                    r = lambda j: rng([x[j] for x in v])
                    def meets(j):
                        out = "yes" if max(x[j] for x in v) <= t20 else "in part" if min(x[j] for x in v) <= t20 else "no"
                        if case == "s" or out == "no": return out
                        return {"i": "not counted: withdrawn scaling", "t": out, "w": "not counted: withdrawn gain", "w2": "not counted: withdrawn gain"}[case]
                    summary.append([site, f"{b:g}", case, CASE_NAME[case], lab, c0, g(t20), r("a"), r("b"), r("c"), r("d"), rng([x["c"] / c0 for x in v], lambda z: g(100 * z)), meets("c"), meets("d"), r("cn")])
                    if lab == "carried" and b == b0:
                        ratios.append([f"{site}: designed-in tailings, case {case}", site, "A", c0, g(t20), CASE_NAME[case], "1 (tailings assays and plots, then 1 operation for 3+ years)",
                                       r("a"), r("b"), r("c"), r("d"), g(v[0]["never"], 2), "not computed", rng([x["a"] / c0 for x in v], lambda z: g(z, 3)), rng([x["b"] / c0 for x in v], lambda z: g(z, 3)),
                                       rng([x["c"] / c0 for x in v], lambda z: g(z, 3)), rng([x["d"] / c0 for x in v], lambda z: g(z, 3)), meets("c"), meets("d"), "0 until a mine exists; " + r("cn") + " then",
                                       "no mine; uptake per hectare and brucite in tailings unmeasured"])
                        for variant, key in (("floor (T3)", "a"), ("if it works (T3)", "b"), ("steady expected (S20)", "c"), ("expected (E20)", "d")):
                            lo = min(x[key] for x in v)
                            ledger.append([f"designed-in turned tailings, {site}, case {case}", f"{variant}: {site}", "AI model " + ("floor" if key == "a" else "design"), 2025, "", "",
                                           g(lo), g(min(x["a"] for x in v)), "A", g(min(x["cn"] for x in v) / 1e6, 4) if key in "cd" else "", "turning, measuring, overhead, fee, one-off, steady risks; thin layers or area by case",
                                           ("PAPER CASE: " if lo <= 100 else "") + "no mine; no uptake measured", "uptake per hectare; brucite in tailings", "sources.csv", "D on A, S"])
            for case in CASES:
                x = res[(site, case, 1.5, 7.9, winters[0], b)]
                for k, val in x["ln"].items(): lines.append([site, f"{b:g}", case, k, g(val, 1), g(t20)])
        for case in CASES:
            for chance in (.05, built, .35, 1.0):
                v = [road(site, ref, res[(site, case, ref, gain, cold, b0)]["Ct"], res[(site, case, ref, gain, cold, b0)]["Xt"], cold, b0, chance)[0] for cold in winters for ref in STATED for gain in (7.9, 3.2)]
                rd.append([site, case, g(chance, 2), rng(v)])
    write("summary.csv", "site,brucite_pct,case,case_meaning,readings,machine_c0,target20,floor_a,if_works_b,steady_c,with_road_d,steady_pct,pass_c,pass_d,net_t_per_yr_if_built".split(","), summary)
    write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","), ratios)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), ledger)
    write("cost_lines.csv", "site,brucite_pct,case,line,usd_per_net_t,target20".split(","), lines)
    write("road.csv", "site,case,chance_a_mine_is_built,with_road_d_carried".split(","), rd)
    # what would be needed: turning gain per hectare in the stated case; share of each year's brucite that the model lets react
    need = []
    for site, (mt, ha, b0, winters, c0, built) in SITES.items():
        for case in ("s", "t"):
            for cold in winters:
                lo, hi = 3.0, 200.0
                for _ in range(11):
                    mid = (lo + hi) / 2
                    if job((site, case, 1.5, mid, cold, b0, 20000))[1][0] > .2 * c0: lo = mid
                    else: hi = mid
                need.append([site, f"turning gain needed, t per hectare a year, case {case}, share 0.40, winter {cold:.2f}", g(hi, 1) if hi < 199 else "none up to 200"])
        full = mt * 1e6 * b0 / 100 * 44.01 / 58.32
        need.append([site, "CO2 the year's brucite could hold, t per hectare of facility", g(full / ha)])
        for case in ("s", "i", "w"):
            i = put(site, b0, winters[0]); tw.REF = 1.5; fg, fl, fp, pf = tw.setup(tw.W[i]); passive = m.PASSIVE
            fl *= options(site, case, b0).get("lscale", 1.0); gl = tw.lift((18100.0 if case == "w" else s20.LIFT[1]) * fl); turn = 7.9 * fg * ha * 0.5
            need.append([site, f"share of each year's brucite reacted, case {case}, central, before winter on the gain, %", g(100 * (passive + gl + turn) / full, 1)])
            need.append([site, f"thin-layer gain, case {case}, t per hectare of facility", g(gl / ha, 1)]); tw.REF = 2.5
    write("needed.csv", "site,quantity,value".split(","), need)
    for x in need: print(x)
    for x in summary: print(x)
    for x in rd: print(x)

if __name__ == "__main__":
    main()
