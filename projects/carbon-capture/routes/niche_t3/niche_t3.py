#!/usr/bin/env python3
"""niche_t3: alkaline material already handled; cost of the extra air uptake. Stdlib, deterministic."""
import csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
R, N, SEED = 0.075, 200000, 20261231

def annuity(years):
    return (1 - (1 + R) ** -years) / R

# tuples: (low, mode, high) for triangular draws
CASES = [
 dict(key="K", name="Kosovo B and A lignite ash into thin turned lifts before burial", place="Obiliq, Kosovo",
      c0=659, c0low=433, c0note="Niederaussem, Germany, kept as the reference; Kosovo model in kosovo_c0.csv",
      # checker, 1 Jan 2027: M 1.1e6 -> 0.75e6 (later supply, cement sales taken out); uptake to the measured weekly-mixing gain
      # on Estonian ash (0.015) instead of all free lime; floor = all free lime; fixed adds paired sampling of ~750 ha-lifts a year
      M=0.75e6, uptake=(0.005, 0.015, 0.05), d_floor=0.05, d_work=0.015, h=(0.8, 1.5, 5.0), h_floor=0.5,
      fixed=(0.4e6, 0.75e6, 1.5e6), fixed_floor=0.15e6, study=(0.5e6, 1.5e6, 3.0e6), capex=(0.5e6, 1.5e6, 4.0e6),
      net=(0.85, 0.93, 0.97), net_floor=0.98, life=(5, 10, 15), p_no=0.7, p_fail=0.3, named="yes"),
 dict(key="M", name="Mae Moh unsold lignite fly ash in thin turned lifts", place="Mae Moh, Thailand",
      c0=566, c0low=566, c0note="humid-tropics model, low end (no Thai value)",
      M=0.5e6, uptake=(0.003, 0.01, 0.025), d_floor=0.03, d_work=0.012, h=(0.8, 1.5, 5.0), h_floor=0.5,
      fixed=(0.2e6, 0.35e6, 0.8e6), fixed_floor=0.1e6, study=(0.3e6, 1.0e6, 2.0e6), capex=(0.3e6, 1.0e6, 3.0e6),
      net=(0.80, 0.90, 0.96), net_floor=0.97, life=(5, 10, 15), p_no=0.6, p_fail=0.4, named="yes"),
 dict(key="R", name="Raglan filtered nickel tailings, surface turned", place="Raglan mine, Nunavik, Quebec",
      c0=1010, c0low=616, c0note="Quebec (Becancour) model; Arctic site not modeled",
      M=1.4e6, uptake=(0.0007, 0.0025, 0.006), d_floor=0.008, d_work=0.003, h=(0.3, 0.6, 2.0), h_floor=0.2,
      fixed=(0.3e6, 0.5e6, 1.2e6), fixed_floor=0.2e6, study=(0.5e6, 1.5e6, 3.0e6), capex=(0.5e6, 1.5e6, 4.0e6),
      net=(0.75, 0.88, 0.95), net_floor=0.95, life=(5, 10, 15), p_no=0.5, p_fail=0.4, named="yes"),
 dict(key="W", name="Ladle furnace (white) slag fines on a turned pad", place="no named site",
      c0=617, c0low=552, c0note="Ector County machine, for scale only",
      M=30000, uptake=(0.03, 0.08, 0.15), d_floor=0.20, d_work=0.10, h=(1.5, 3.0, 8.0), h_floor=1.0,
      fixed=(0.08e6, 0.2e6, 0.4e6), fixed_floor=0.05e6, study=(0.2e6, 0.5e6, 1.0e6), capex=(0.1e6, 0.5e6, 1.5e6),
      net=(0.85, 0.92, 0.97), net_floor=0.97, life=(5, 10, 15), p_no=0.5, p_fail=0.3, named="no"),
]
FEE, FEE_FLOOR = 4.0, 1.0   # registry fee, $ per net t, as in mineral_t3 (checker)
TRIAL = 0.5e6   # one year of paired test lifts or cores before full operation (judged)

def cost(c, M, d, h, fixed, study, capex, net, life):
    a = annuity(life)
    spend = study + capex + (h * M + fixed) * a
    tonnes = M * d * net * a
    return spend, tonnes

def point(c, mode):
    if mode == "floor":
        s, t = cost(c, c["M"], c["d_floor"], c["h_floor"], c["fixed_floor"], 0, 0, c["net_floor"], 15)
    else:
        s, t = cost(c, c["M"], c["d_work"], c["h"][1], c["fixed"][1], c["study"][1] + TRIAL,
                    c["capex"][1], c["net"][1], c["life"][1])
    return s / t + (FEE_FLOOR if mode == "floor" else FEE), c["M"] * (c["d_floor"] if mode == "floor" else c["d_work"]) * (c["net_floor"] if mode == "floor" else c["net"][1])

def tri(rng, x):
    return rng.triangular(x[0], x[2], x[1])

def expected(c):
    rng = random.Random(SEED)
    draws = []
    for _ in range(N):
        d, h, fx = tri(rng, c["uptake"]), tri(rng, c["h"]), tri(rng, c["fixed"])
        study, capex, net, life = tri(rng, c["study"]), tri(rng, c["capex"]), tri(rng, c["net"]), tri(rng, c["life"])
        u, v = rng.random(), rng.random()
        draws.append((u < c["p_no"], v < c["p_fail"], d, h, fx, study, capex, net, life))
    best = None
    # operator stops after the trial if the operating cost per tonne it measured exceeds a threshold
    for stop in (25, 50, 100, 200, 400, 800, 1e9):
        S = T = 0.0
        ran = 0
        for no, fail, d, h, fx, study, capex, net, life in draws:
            if no:
                S += study
                continue
            if fail or (h * c["M"] + fx) / (c["M"] * d * net) > stop:
                S += study + TRIAL
                continue
            s, t = cost(c, c["M"], d, h, fx, study + TRIAL, capex, net, life)
            S += s
            T += t
            ran += 1
        if ran and (best is None or S / T + FEE < best[0]):
            best = (S / T + FEE, stop, ran / N)
    return best

def need_uptake(c):
    """Extra t CO2 per t material needed to reach 3 % of C0, operating as designed."""
    a = annuity(c["life"][1])
    per_t = c["h"][1] + (c["fixed"][1] + (c["study"][1] + TRIAL + c["capex"][1]) / a) / c["M"]
    return per_t / ((0.03 * c["c0"] - FEE) * c["net"][1])

# figures carried from checked or sibling notes: (name, place, C0, floor, works, expected, source)
CARRIED = [
 ("Nickel tailings tilled (idle mine)", "Mount Keith, Australia", 607, 24.7, 83, 132, "mineral_t3; 47,300 t a year is the floor case, 25,400 if it works"),
 ("Crushed-basalt quarry fines on farms", "Sao Paulo state, Brazil", 623, 18.2, 150, 218, "mineral_t3; C0 is its machine in the same place"),
 ("Oil-shale ash worked in place", "Narva, Estonia", 659, 36, 370, 623, "replication/ash (36 best, 370 central); pruned_e20 (623 expected, coarse)"),
 ("Idle waste-lime heap spread once", "Qingzhen, China", 661, 17, 129, 352, "idle_lime_e20; C0 is Ordos as checked in china_t3 (788 in baseline_t3); no figure for Guizhou"),
 ("Steel slag in station cooling water", "Dangjin, Korea", 969, "", 168, 604, "replication/reconcile_slag; pruned_e20"),
 ("Steel slag turned while ageing", "Korean yards", 969, "", "", 1740, "pruned_e20"),
 ("Red mud farmed", "Yeongam, Korea", 969, "", "", 1790, "pruned_e20"),
]

# ---- added by the checker: a machine in Kosovo, and the ash case against its deciding inputs
CH = (1 + 1.0556 ** 1.5 - 1) * (R + 0.10 * 0.0556 / (1.0556 ** 25 - 1))      # yearly charge [baseline_t3]
DEFL19 = 128.893 / 103.979
H_KS = dict(K=(2900, 3600, 4300), loc=(0.75, 0.9, 1.1), u=(0.85, 0.90, 1.0), cf=(0.5, 0.7, 0.9), om=(0.02, 0.03, 0.04), staff=(60, 90, 140),
            wage=(15e3, 25e3, 40e3), gas=(9, 13, 20), power=(60, 85, 120), carbon=(0.02, 0.10, 0.37), chem=(0, 8, 32), store=(50, 80, 130),
            mrv=(2.0, 3.5, 7.0), water=(1, 3, 8))
S_KS = dict(K=(2800, 3300, 5500), loc=(0.75, 0.9, 1.1), u=(0.70, 0.85, 0.95), cf=(1.0, 1.04, 1.1), nf=(0.78, 0.86, 0.92), om=(0.02, 0.03, 0.04),
            staff=(15, 25, 45), wage=(15e3, 25e3, 40e3), el=(0.40, 0.65, 0.90), heat=(1.6, 2.0, 3.0), power=(60, 85, 120), ph=(24, 34, 48),
            carbon=(0.02, 0.05, 0.15), kg=(3, 5, 10), price=(15, 27, 50), store=(60, 110, 180), mrv=(3, 6, 12))

def machine(kind, d):
    cap, g = d["K"] * d["loc"], d["u"] * d["cf"]
    fixed = cap * (CH + d["om"])
    if kind == "H":
        net = g * (0.94 - 0.294 * d["carbon"])
        run = g * (5.25 * d["gas"] + 0.194 * d["power"] + d["chem"] + d["water"] + d["store"])
        lab = 1.25 * d["staff"] * d["wage"] / 500000
    else:
        net = g * (d["nf"] - d["el"] * d["carbon"])
        pr = d["price"] * DEFL19
        run = g * (d["el"] * d["power"] + d["heat"] * d["ph"] + d["kg"] * pr + d["store"]) + 2.37 * pr * R
        lab = 1.25 * d["staff"] * d["wage"] / 36000
    return (fixed + run + lab) / net + d["mrv"]

def kosovo_c0():
    rows = []
    for kind, spec, name in (("H", H_KS, "hydroxide, gas kiln, 500,000 t a year"), ("S", S_KS, "solid sorbent, 36,000 t a year")):
        rng = random.Random(SEED)
        v = sorted(machine(kind, {k: tri(rng, x) for k, x in spec.items()}) for _ in range(N))
        rows.append([name, round(v[N // 10]), round(v[N // 2]), round(v[9 * N // 10]),
                     "method and plant inputs of baseline_t3; local: building 0.9, wages $25,000, power $85/MWh, gas $13/GJ or heat-pump heat, storage chain $80-110 (no site identified); all local values judged"])
    return rows

def sensitivity():
    c, rows = CASES[0], []
    for d, why in ((0.015, "gain measured when Estonian ash was mixed weekly in the laboratory"), (0.025, "half the unverified free lime"),
                   (0.05, "all the unverified free lime, the first result's value"), (0.12, "first result's floor; beyond free lime, seen only under CO2 pressure")):
        for h in (0.5, 1.5, 3.0, 5.0):
            q = dict(c, d_work=d, h=(h, h, h))
            v = point(q, "works")[0]
            rows.append([d, why, h, round(v, 1), round(100 * v / c["c0"], 1)])
    return rows

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def main():
    res, rat, led, inp = [], [], [], []
    for c in CASES:
        fl, flt = point(c, "floor")
        wk, wkt = point(c, "works")
        ex, stop, ran = expected(c)
        need = need_uptake(c)
        res.append([c["key"], c["name"], c["place"], c["named"], round(fl, 1), round(wk, 1), round(ex, 1),
                    round(flt), round(wkt), round(c["M"] * c["d_work"] * c["net"][1] * ran / (1 - 0)),
                    c["c0"], round(0.03 * c["c0"], 1), round(100 * fl / c["c0"], 1), round(100 * wk / c["c0"], 1),
                    round(100 * ex / c["c0"], 1), round(100 * ex / c["c0low"], 1), round(need, 3), c["d_work"],
                    round(ran, 3), stop if stop < 1e8 else "none"])
        rat.append([c["key"], c["place"], "A", c["c0"], c["c0low"], c["c0note"], round(0.03 * c["c0"], 1), c["name"],
                    "first project", round(fl, 1), round(wk, 1), round(ex, 1), round(fl / c["c0"], 4),
                    round(wk / c["c0"], 4), round(ex / c["c0"], 4), "yes" if wk <= 0.03 * c["c0"] else "no",
                    "yes" if ex <= 0.03 * c["c0"] else "no", "extra uptake per tonne handled"])
        miss = "PAPER CASE: no built operation; uptake unmeasured; no quotation or permit"
        for variant, val, cls, tag in (("floor (T3)", fl, "AI model floor", "D on A"),
                                       ("if it works (T3)", wk, "AI model study estimate", "D on A"),
                                       ("expected (E20)", ex, "AI model study estimate", "D on A")):
            led.append([c["name"], variant + ": " + c["place"], cls, 2025, "", c["net"][1], round(val, 1),
                        round(fl, 1), "A", round(c["M"] * c["d_work"] * c["net"][1] / 1e6, 5),
                        "handling; registry fee; land inside existing site (nil); measuring and verification; administration; study; trial; capex",
                        miss, "extra uptake above present practice; owner consent", "see sources.csv", tag])
        for k in ("M", "d_floor", "uptake", "d_work", "h_floor", "h", "fixed_floor", "fixed", "study", "capex",
                  "net", "life", "p_no", "p_fail"):
            tag = "S/D" if (c["key"] == "R" and k == "M") else ("U" if k == "M" and c["key"] == "M" else "A")
            inp.append([c["key"], k, c[k], tag])
    for name, place, c0, fl, wk, ex, src in CARRIED:
        pct = lambda x: "" if x == "" else round(100 * x / c0, 1)
        res.append(["carried", name, place, "yes", fl, wk, ex, "", "", "", c0, round(0.03 * c0, 1),
                    pct(fl), pct(wk), pct(ex), "", "", "", "", src])
    write("results.csv", ["case", "design", "place", "named_site", "floor_usd", "works_usd", "expected_usd",
          "floor_net_t_per_yr", "works_net_t_per_yr", "works_net_t_times_share_operating", "c0_usd", "target_3pct_usd",
          "floor_pct_c0", "works_pct_c0", "expected_pct_c0", "expected_pct_c0_low", "uptake_needed_for_3pct",
          "uptake_assumed_works", "share_of_draws_operating", "stop_rule_or_source"], res)
    write("ratios.csv", ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low",
          "current_cost_basis", "target_usd_per_net_t", "design", "maturity", "floor", "if_it_works", "expected",
          "ratio_floor", "ratio_works", "ratio_expected", "meets_if_it_works", "meets_expected", "main_limit"], rat)
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
          "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
          "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys",
          "tag"], led)
    write("inputs.csv", ["case", "input", "value_or_low_mode_high", "tag"], inp)
    kc = kosovo_c0()
    write("kosovo_c0.csv", ["machine", "low_p10", "middle", "high_p90", "basis"], kc)
    write("sensitivity.csv", ["extra_uptake_t_per_t", "what_it_is", "handling_usd_per_t_ash", "works_usd", "pct_of_659"], sensitivity())
    k = res[0]
    alt = [[p, c0, src] + [round(100 * k[i] / c0, 1) for i in (4, 5, 6)] for p, c0, src in
           (("Germany", 659, "airstream_t3"), ("Kosovo, cheaper machine", min(r[2] for r in kc), "kosovo_c0.csv"), ("Korea (dear gas and storage)", 969, "baseline_t3"))]
    mk = CARRIED[0]
    alt += [["Mount Keith on " + n, c0, src] + [round(100 * mk[i] / c0, 1) for i in (3, 4, 5)] for n, c0, src in
            (("607", 607, "desert_t3: storage chain of Moomba"), ("662", 662, "redteam_t3: CO2 piped about 600 km, not final"))]
    write("against_other_c0.csv", ["reference", "c0_usd", "source", "floor_pct", "works_pct", "expected_pct"], alt)
    for r in res + kc + alt:
        print(r)

if __name__ == "__main__":
    main()
