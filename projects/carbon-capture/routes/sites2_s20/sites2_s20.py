#!/usr/bin/env python3
"""Working operations missed by the ten tailings sites: Venetia costed, Mount Keith break-even, and what a working mine would need.
Standard library, deterministic (seeds inherited from mineral_s20, base 20261231; 200,000 draws). Imports sibling notes by relative path.
Second session (2 January 2027): how each place was examined; size-and-grade threshold on three readings (threshold.csv); Mount Keith
threshold for a gain that has been measured, and at weekly passes; Venetia against the African machine row and its break-even gain."""
import csv, math, os, random, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("..", "../../../../projects/carbon-capture/routes"):
    R = os.path.join(HERE, p)
    if os.path.isdir(os.path.join(R, "mineral_s20")):
        break
sys.path.insert(0, os.path.join(R, "mineral_s20"))
import mineral_s20 as s20
m, tw = s20.m, s20.tw
g = lambda x, n=0: f"{x:.{n}f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

C0V, C0VLO = 607, 329                       # common_c0.csv, australia row, used for southern Africa (no African row) [A]
VHA = 350.0                                 # impoundment area, Paulo et al. 2023 as quoted [S, search excerpt]

def venetia_lines(gain, pa, pu, mrv, ovh, cr, extra_cost=0.0, passes_on=True):
    m.HA, m.MT, m.PASSIVE, m.FULL = VHA, 4.27e6, 4.7 * VHA, 1e9   # capacity not binding at these rates [A]
    lines, net, _ = m.tail(gain, 0.0, pa, pu, 0.0, 0.0, 0.5, mrv, ovh, 4.0, cr, 2e6)
    lines["dust and dam rules"] = extra_cost
    return lines, net

def venetia_works(gain):
    d = m.T_WORKS
    lines, net = venetia_lines(gain, d["passes"], d["pass_usd"], d["mrv"], d["ovh"], d["credit"])
    return (sum(lines.values()) / net if net > 0 else float("inf")), net

def venetia_floor(gain):
    d = m.T_FLOOR
    lines, net = venetia_lines(gain, d["passes"], d["pass_usd"], d["mrv"], d["ovh"], d["credit"])
    return sum(lines.values()) / net if net > 0 else float("inf")

def venetia_steady(gain, n=s20.N):
    r = random.Random(s20.SEED + 21); t = lambda a, b, c: r.triangular(a, c, b); C = X = 0.0
    for _ in range(n):
        gn = gain * t(0, 1, 2); pa, pu = t(10, 20, 50), t(10, 25, 80)
        mrv, ovh, cr = t(.3e6, .5e6, .9e6), t(.1, .15, .3), t(.7, .85, .9)
        w = s20.weather(r, False) * (0.5 if r.random() < s20.STEADY["under"] else 1.0)
        dust = t(5e4, 1.5e5, 5e5) if r.random() < s20.STEADY["rule"] else 0.0
        lines, net = venetia_lines(gn * w, pa, pu, mrv, ovh, cr, dust)
        oneoff = lines.pop("permits, one-off"); L = s20.years(r, s20.STEADY["hazard"])
        C += L * sum(lines.values()) + oneoff * 15; X += L * max(net, 0.0)
    return C / X, X / n / 15.0, C / n, X / n

def add_site(name, mt, ha, b, clim=1.0, pf=1.0):
    tw.W.append((name, "synthetic", "aus", mt, ha, b, clim, pf, .30, .35, 1.0, "A"))
    return len(tw.W) - 1

def main():
    # 1. Venetia
    rows = []
    for lab, gain in (("A measured trial increment 0.8 t/ha", 0.8), ("B passive doubled 4.7 t/ha (judged)", 4.7)):
        fl = venetia_floor(gain); b, bn = venetia_works(gain); c, cn, Ct, Xt = venetia_steady(gain)
        # road: operator refusal 50 %, no measured gain 60 %, mine running 0.8 [A]; one USD 3M field test
        built, refuse, fail = 0.8, 0.5, 0.6
        d0 = m.T_WORKS; ann = sum(venetia_lines(0.0, d0["passes"], d0["pass_usd"], d0["mrv"], d0["ovh"], d0["credit"])[0].values())
        go = built * (1 - refuse)
        d = (3e6 + built * refuse * .5e6 + go * (fail * 2 * ann + (1 - fail) * Ct)) / (go * (1 - fail) * Xt)
        rows.append([lab, C0V, g(.2 * C0V), g(fl), g(b), g(100 * b / C0V), g(c), g(100 * c / C0V), g(d), g(100 * d / C0V), g(bn), g(cn), g(1 - go * (1 - fail), 2), "yes" if c <= .2 * C0V else "no"])
    vx = []
    for lab, c0 in (("Australia row (used)", 607), ("Kenya row, the only African one", 898)):
        lo, hi = 1.0, 2000.0
        for _ in range(13):
            mid = math.sqrt(lo * hi)
            if venetia_steady(mid, n=20000)[0] > .2 * c0: lo = mid
            else: hi = mid
        vx.append([lab, c0, g(.2 * c0)] + [g(100 * float(x[6]) / c0) for x in rows] + [g(hi)])
    write("venetia_machine.csv", "machine_cost_from,machine_c0,target20,steady_pct_measured_increment,steady_pct_passive_doubled,extra_uptake_needed_t_per_ha".split(","), vx)
    write("venetia.csv", "reading,machine_c0,target20,floor,if_works,if_works_pct,steady_expected,steady_pct,with_road,road_pct,net_t_works,net_t_steady_average,chance_never_stable,passes_steady".split(","), rows)
    # 2. Mount Keith break-even turning gain (thinner lifts as in mineral_s20)
    mk = []
    for lab, ref in (("a quarter of the brucite reacts anyway", 2.5), ("half reacts anyway", 1.2)):
        for gain in (3.7, 15.0):
            c, cn = s20.steady_tail(0, ref, gain)[:2]
            mk.append([lab, f"turning gain {gain} t/ha", g(c), g(cn)])
        lo, hi = 0.5, 200.0
        for _ in range(14):
            mid = (lo + hi) / 2
            if s20.steady_tail(0, ref, mid, n=40000)[0] > .2 * 607: lo = mid
            else: hi = mid
        c, cn = s20.steady_tail(0, ref, hi)[:2]
        mk.append([lab, "turning gain needed" if hi < 199 else "turning gain needed: not reached at 200 t/ha", g(c), g(cn)])
        mk.append([lab, "that gain, t/ha/yr", g(hi, 1), ""])
        mk.append([lab, "the same after the model's grade factor (1.0 or 0.6), t/ha/yr on turned ground", g(hi * min(1.0, ref / 2.0), 1), ""])
    # second session: once the gain is measured its spread is gone; gt is gain on the ground
    tail0 = m.tail
    for lab, pa_, kn in (("passes as drawn (10-50, mean 27)", None, ("gains",)), ("20 passes enough", None, ("gains", "passes")), ("weekly, 52 passes", 52.0, ("gains",))):
        if pa_: m.tail = lambda gt, gl, pa, *a, **k: tail0(gt, gl, pa_, *a, **k)
        lo, hi = 1.0, 200.0
        for _ in range(13):
            mid = math.sqrt(lo * hi)
            if s20.steady_tail(0, 2.5, mid, n=40000, known=kn)[0] > .2 * 607: lo = mid
            else: hi = mid
        c25, n25 = s20.steady_tail(0, 2.5, 25.0, known=kn)[:2]
        mk.append(["gain measured, either reading", "gain needed on turned ground, t/ha/yr: " + lab, g(hi, 1), ""])
        mk.append(["gain measured, either reading", "(c) if the gain were 25 t/ha/yr: " + lab, g(c25), g(n25)])
        m.tail = tail0
    mk.append(["company demonstration, if on 1 ha as a slide says (100 m scale)", "100 net t over 1 ha x 1.5 yr, t/ha/yr", g(100 / 1.5), ""])
    mk.append(["company demonstration, verified total", "100 net t over at most 16.2 ha x 1.5 yr, t/ha/yr", g(100 / (16.2 * 1.5), 1), ""])
    mk.append(["company spokesman estimate", "60 t per acre a year, t/ha/yr", g(60 / 0.4047, 0), ""])
    mk.append(["the two company figures", "ratio, estimate over verified total", g(60 / 0.4047 / (100 / (16.2 * 1.5))), ""])
    write("mount_keith.csv", ["reading", "case", "value", "net_t_average"], mk)
    # 3. specification of a working site: warm and dry, Mount Keith's area per tonne laid
    spec = []
    for mt in (2.0, 11.0, 40.0):
        for b in (1.0, 2.0, 4.0):
            i = add_site(f"spec{mt}-{b}", mt, 1660.0 * mt / 11.0, b)
            for lab, ref, gain in (("quarter, 15 t/ha", 2.5, 15.0), ("half, 3.7 t/ha", 1.2, 3.7)):
                c, cn = s20.steady_tail(i, ref, gain)[:2]
                spec.append([mt, b, lab, g(c), g(5 * c), g(cn), "yes" if c <= .2 * 607 else "no", "yes" if c <= .2 * 1010 else "no"])
    # cold Canadian case, and the same grid without the never-tested thinner-lift gain
    orig = m.tail
    def nolift(gt, gl, pa, pu, dt, df, *a, **k): return orig(gt, 0.0, pa, pu, 0.0, 0.0, *a, **k)
    extra = []
    for mt in (11.0, 40.0):
        for b in (2.0, 4.0):
            for clim, pf, cl in ((1.0, 1.0, "warm"), (0.6, 1.2, "cold")):
                i = add_site(f"{cl}{mt}-{b}", mt, 1660.0 * mt / 11.0, b, clim, pf)
                if cl == "cold": s20.COLD.add(f"{cl}{mt}-{b}")
                for lab, ref, gain in (("quarter, 15 t/ha", 2.5, 15.0), ("half, 3.7 t/ha", 1.2, 3.7)):
                    a = s20.steady_tail(i, ref, gain)[0]
                    m.tail = nolift; z = s20.steady_tail(i, ref, gain)[0]; m.tail = orig
                    extra.append([mt, b, cl, lab, g(a), g(z), g(5 * a), g(5 * z)])
    write("specification_checks.csv", "tailings_mt_per_yr,brucite_pct,climate,reading,steady_expected,without_thinner_lift_gain,machine_cost_needed_to_pass,machine_cost_needed_without_lifts".split(","), extra)
    for x in extra: print(x)
    write("specification.csv", "tailings_mt_per_yr,brucite_pct,reading,steady_expected,machine_cost_needed_to_pass,net_t_average,passes_where_machine_607,passes_where_machine_1010".split(","), spec)
    # smallest tailings flow that passes, by grade; third reading is the dearest one away from Mount Keith
    th = []
    def flow(b, cold, ref, gain, target):
        def c(mt):
            nm = f"{'thcold' if cold else 'th'}{mt}-{b}"
            i = add_site(nm, mt, 1660.0 * mt / 11.0, b, 0.6 if cold else 1.0, 1.2 if cold else 1.0)
            if cold: s20.COLD.add(s20.key(tw.W[i]))
            return s20.steady_tail(i, ref, gain, n=20000)[0]
        lo, hi = 1.0, 150.0
        if c(hi) > target: return "none up to 150"
        for _ in range(10):
            mid = math.sqrt(lo * hi)
            if c(mid) > target: lo = mid
            else: hi = mid
        return g(hi)
    for b in (2.0, 3.0, 4.0):
        for cold, c0, lab in ((False, 607, "warm and dry, machine $607"), (False, 898, "warm and dry, machine $898"), (True, 1010, "Canadian cold, machine $1,010")):
            th.append([b, lab] + [flow(b, cold, ref, gain, .2 * c0) for ref, gain in ((2.5, 15.0), (1.2, 3.7), (2.5, 3.7))])
    write("threshold.csv", "brucite_pct,place,smallest_mt_per_yr_quarter_15,smallest_mt_per_yr_half_3.7,smallest_mt_per_yr_quarter_3.7".split(","), th)
    for x in th + vx: print(x)
    # ratios and ledger
    rat = []
    head = "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(",")
    led = []
    for x in rows:
        _lab, c0, t, fl, b, _bp, c, _cp, d, _dp, bn, cn, never, ok = x
        rat.append([f"turned kimberlite residue, reading {_lab}", "Venetia, South Africa", "A", c0, t, "turning the fine residue deposit", "1 (field test, then 1 operation 3+ years)", fl, b, c, d, never, "not computed",
                    g(float(fl) / c0, 3), g(float(b) / c0, 3), g(float(c) / c0, 3), g(float(d) / c0, 3), ok, "yes" if float(d) <= float(t) else "no", cn, "measured extra uptake is small; no turning trial"])
        for variant, v, tn in (("current cost (T3)", c0, None), ("floor (T3)", fl, None), ("if it works (T3)", b, bn), ("steady expected (S20)", c, cn), ("expected (E20)", d, cn)):
            led.append(["turned kimberlite residue, Venetia", f"{variant}: {_lab}", "AI model design", 2025, "", "", v, fl, "A", "" if tn is None else g(float(tn) / 1e6, 4),
                        "passes; monitoring; overhead; permits; steady risks", "PAPER CASE: no operation; no quotation; dam access not priced", "extra uptake per hectare", "sources.csv", "D on S, A"])
    write("ratios.csv", head, rat)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)
    O, E, T, NO = "page or paper opened", "search excerpt only", "searched, nothing on the point found", "not looked at"
    write("candidates.csv", "place,state,what_was_found,how_examined,costed".split(","), [
        ["Mount Keith, Australia (Ni)", "suspended since 2024; owner's review due February 2027", "brucite 2.5 %, 11 Mt a year; 18-month turning demonstration, 100 net t claimed", O, "carried from mineral_s20; threshold here"],
        ["Dumont, Quebec (Ni)", "not built", "brucite grade assumed", O + " (earlier notes)", "carried from mineral_s20"],
        ["Venetia, South Africa (kimberlite)", "underground; two-year pause proposed or begun July 2026 (excerpts differ)", "1 m3 trial, 130 to 210 g/m2/yr dissolved; passive 470 modelled; no brucite reported", O + " (trial abstract, second session); mine status by excerpt", "yes"],
        ["Gahcho Kue, Canada (diamond)", "working", "its kimberlite on plots in Ontario, not at the mine: 1.3-1.4 t/ha over 3 years (air and soil CO2); below 0.3 % brucite in one sample [U]", O, "no: under 0.5 t/ha a year, below Venetia's"],
        ["Diavik, Canada (diamond)", "production ended 2026", "passive 375-510 g/m2/yr", O + " (uptake); closure by excerpt", "no: closed"],
        ["Bushveld platinum tailings, South Africa", "working", "one tailings sample: 66 % pyroxene, 12 % plagioclase, limited carbonation; no brucite share given", O + " (abstract, second session)", "no: no brucite, no field rate"],
        ["Bell Mine, Thetford, Quebec (old asbestos waste)", "closed mine; removal plant not built", "grinding, heating, then turning; USD 84M for 170,771 t (a price)", O, "no: no cost figures"],
        ["Raglan, Quebec (Ni)", "working; about 1.5 Mt ore a year", "serpentine 34 % in tailings; no brucite share", E, "no: too small on the grid"],
        ["Kevitsa, Finland (Ni, Cu, PGE)", "working; 10.2 Mt milled in 2025", "talc-carbonate alteration reported; no brucite share. Too small on the grid at any grade, on the corrected mine functions", E, "no: brucite unknown"],
        ["Santa Rita, Brazil (Ni)", "working", "no brucite or uptake figure", T, "no: brucite unknown"],
        ["Jinchuan, China (Ni, Cu)", "working", "one paper cites a storage capacity of 40,000 t of CO2 a year, basis not seen", E, "no: not an uptake rate"],
        ["Cana Brava, Brazil (chrysotile)", "asbestos mining reported halted in 2017", "no brucite share", E, "no"],
        ["Great Dyke, Zimbabwe (platinum, chrome)", "working", "nothing", T, "no: unknown"],
        ["Kemi, Finland (chromite)", "working", "nothing", T, "no: unknown"],
        ["Donskoy, Kazakhstan (chromite)", "working", "nothing", T, "no: unknown"],
        ["Mangnai, China (chrysotile)", "state not established", "nothing", T, "no: unknown"],
        ["Olivine quarries", "various; none named", "nothing", T, "no: unknown"],
        ["Nickel laterite operations", "various", "one search, no field rate", T, "no: unknown"],
        ["Orapa and Jwaneng, Botswana (diamond)", "state not checked", "nothing", T, "no: unknown"],
        ["Other Western Australian nickel mines (Cosmos, Forrestania, Kambalda, Nova)", "first three reported on care and maintenance; Nova near its end", "no tailings mineralogy", E, "no: not working or unknown"],
        ["Stillwater, USA (platinum group)", "state not checked", "nothing", T + " (named in one joint search)", "no: unknown"],
        ["Smelter slags from nickel and platinum", "various", "nothing", NO, "no"]])
    for x in rows + mk + spec: print(x)

if __name__ == "__main__":
    main()
