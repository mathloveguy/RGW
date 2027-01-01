#!/usr/bin/env python3
"""korea_sites_t3: extra air uptake by alkaline material already handled at Korean sites. Stdlib, deterministic."""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.environ.get("ROUTES", os.path.join(HERE, "..")), "niche_t3"))
import niche_t3 as nt   # point(), expected(), need_uptake(); 200,000 draws, seed 20261231

C0, C0LOW = 969, 859            # Korean machine, korea_t3
LAND, LIFT, MONTHS = 60.0, 0.2, 3   # $/m2 (Dangjin farmland listings, KRW 63,000-102,000), lift m, months held

STD = dict(admin=(0.2e6, 0.4e6, 0.9e6), study=(0.3e6, 1.0e6, 2.0e6), capex=(0.5e6, 1.5e6, 5.0e6), net=(0.80, 0.90, 0.96))

def case(key, name, place, M, dens, uptake, d_floor, h, h_floor, p_no, p_fail, named, basis):
    area = M * MONTHS / 12 / (LIFT * dens)
    rent = area * LAND * nt.R
    return dict(key=key, name=name, place=place, M=M, uptake=uptake, d_floor=d_floor, d_work=uptake[1], h=h,
                h_floor=h_floor, fixed=tuple(a + rent for a in STD["admin"]), fixed_floor=0.1e6, study=STD["study"],
                capex=STD["capex"], net=STD["net"], net_floor=0.98, life=(5, 10, 15), p_no=p_no, p_fail=p_fail,
                named=named, basis=basis, c0=C0, area_ha=area / 1e4, rent=rent)

CASES = [
 case("F", "CFBC boiler ash in turned lifts", "Samcheok power station", 0.3e6, 1.1, (0.005, 0.015, 0.05), 0.085,
      (2, 4, 10), 1.0, 0.7, 0.3, "yes", "central = Estonian ash weekly-mixing gain; floor = top Korean free CaO 10.8 % fully carbonated"),
 case("P", "Pulverised-coal pond ash in turned lifts", "Yeongheung ash ponds", 0.2e6, 1.2, (0.001, 0.004, 0.008), 0.02,
      (1.5, 3, 8), 1.0, 0.7, 0.4, "yes", "high = weathered coal fly ash 8 kg/t at ambient; floor = stirred lab test 20 kg/t"),
 case("S", "Unplaced steelmaking slag, turned beyond ordinary ageing", "Pohang, Gwangyang or Dangjin yards", 0.3e6, 2.0,
      (0.003, 0.015, 0.04), 0.08, (3, 6, 12), 1.5, 0.6, 0.4, "partly", "outdoor ageing 37-82 kg/t (review, unverified); only a part counted as extra"),
 case("L", "Electric-furnace reducing slag fines, turned", "Pohang (idle lot not located)", 0.05e6, 1.6,
      (0.005, 0.02, 0.05), 0.10, (3, 7, 14), 1.5, 0.6, 0.3, "partly", "about 30 kg/t natural uptake of ladle slag (2026 paper, via search summary)"),
 case("B", "Incinerator bottom ash aged in turned lifts before burial", "Sudokwon landfill, Incheon (tonnage assumed)", 0.1e6, 1.3,
      (0.003, 0.012, 0.025), 0.04, (3, 6, 12), 1.5, 0.6, 0.3, "partly", "about 25 kg/t still open after 7 months weathering; half counted"),
 case("C", "Waste-concrete fines in turned lifts", "large recycling yard (none named)", 0.1e6, 1.4, (0.002, 0.008, 0.02), 0.04,
      (2, 4, 9), 1.0, 0.5, 0.4, "no", "stockpiles carbonate anyway, mainly the outer layer; only the speed-up counted"),
 case("A", "Serpentinite quarry fines in turned lifts", "Andong serpentinite mine (tonnage assumed)", 0.02e6, 1.5,
      (0.0005, 0.002, 0.006), 0.01, (2, 4, 10), 1.0, 0.95, 0.5, "yes", "no brucite documented; asbestos reported in 2011 samples"),
]
# carried, not recomputed: outfall slag (korea_t3, pruned_e20)
CARRIED = dict(name="Steel slag in station cooling water (carried)", place="Dangjin", floor=39, works=168, expected=604,
               lo=30000, hi=80000)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def check_tables():
    """Check, 2 January 2027: cost by line, why expected can be below if-it-works, and the cases on a cheaper site's terms."""
    import random
    from itertools import product
    br, why, soft = [], [], []
    for c in CASES[:1] + CASES[2:3]:
        a = nt.annuity(c["life"][1]); t = c["M"] * c["d_work"] * c["net"][1]
        lines = (("handling", c["h"][1] * c["M"]), ("pad rent", c["rent"]), ("staff, measuring, administration", STD["admin"][1]),
                 ("study, trial, equipment", (c["study"][1] + nt.TRIAL + c["capex"][1]) / a), ("registry fee", nt.FEE * t))
        for k, v in lines:
            br.append([c["key"], k, round(v / t, 1)])
        br.append([c["key"], "total", round(sum(v for _, v in lines) / t, 1)])
        # expected, step by step
        rng = random.Random(nt.SEED); n = 50000
        S = T = S2 = T2 = 0.0
        for _ in range(n):
            d, h, fx = nt.tri(rng, c["uptake"]), nt.tri(rng, c["h"]), nt.tri(rng, c["fixed"])
            st, cx, net, life = nt.tri(rng, c["study"]), nt.tri(rng, c["capex"]), nt.tri(rng, c["net"]), nt.tri(rng, c["life"])
            x, y = nt.cost(c, c["M"], d, h, fx, st + nt.TRIAL, cx, net, life)
            S += x; T += y
            if (h * c["M"] + fx) / (c["M"] * d * net) <= 400:
                S2 += x; T2 += y
            else:
                S2 += st + nt.TRIAL
        mean = sum(c["uptake"]) / 3
        ex, stop, ran = nt.expected(c)
        why += [[c["key"], "if it works, central uptake %.3f" % c["d_work"], round(nt.point(c, "works")[0])],
                [c["key"], "if it works, mean uptake %.4f" % mean, round(nt.point(dict(c, d_work=mean), "works")[0])],
                [c["key"], "all draws run, no refusal, failure or stopping", round(S / T + nt.FEE)],
                [c["key"], "same, but a perfect trial stops draws whose running cost is above $400", round(S2 / T2 + nt.FEE)],
                [c["key"], "expected as reported (refusal, failure, stop above $%s)" % ("%d" % stop if stop < 1e8 else "none"), round(ex)]]
        for months, rent_on, h in product((3, 1), (True, False), (None, (0.8, 1.5, 5.0))):
            if months == 1 and not rent_on:
                continue
            rent = c["rent"] * months / 3 if rent_on else 0.0
            q = dict(c, fixed=tuple(x + rent for x in STD["admin"]), h=h or c["h"])
            w, wt = nt.point(q, "works"); e = nt.expected(q)[0]
            soft.append([c["key"], months if rent_on else "3", "farmland price at 7.5 %" if rent_on else "none", q["h"][1], round(w), round(e),
                         round(100 * w / C0, 1), round(100 * e / C0, 1), round(wt)])
    write("cost_lines.csv", ["case", "line", "usd_per_net_t_if_it_works"], br)
    write("expected_bridge.csv", ["case", "step", "usd_per_net_t"], why)
    write("softer_terms.csv", ["case", "months_on_pad", "pad_rent", "handling_usd_per_t", "works_usd", "expected_usd", "works_pct", "expected_pct",
          "works_net_t_per_yr"], soft)
    for x in br + why + soft:
        print(x)

def main():
    res = []
    for c in CASES:
        fl, flt = nt.point(c, "floor")
        wk, wkt = nt.point(c, "works")
        ex, stop, ran = nt.expected(c)
        inside = nt.point(dict(c, fixed=tuple(x - c["rent"] for x in c["fixed"])), "works")[0]
        res.append(dict(c=c, fl=fl, flt=flt, wk=wk, wkt=wkt, ex=ex, ext=wkt * ran, ran=ran, stop=stop,
                        need=nt.need_uptake(c), inside=inside))
    res.sort(key=lambda r: r["ex"])
    rows = [[i + 1, r["c"]["key"], r["c"]["name"], r["c"]["place"], r["c"]["named"], round(r["fl"], 1), round(r["wk"], 1),
             round(r["ex"], 1), round(100 * r["fl"] / C0, 1), round(100 * r["wk"] / C0, 1), round(100 * r["ex"] / C0, 1),
             round(r["wkt"]), round(r["ext"]), round(r["ran"], 3), r["stop"] if r["stop"] < 1e8 else "none",
             round(r["inside"], 1), round(r["c"]["area_ha"], 1), round(r["c"]["M"]), r["c"]["d_work"], round(r["need"], 3),
             r["c"]["basis"]] for i, r in enumerate(res)]
    rows.append(["carried", "O", CARRIED["name"], CARRIED["place"], "yes", CARRIED["floor"], CARRIED["works"], CARRIED["expected"],
                 round(100 * CARRIED["floor"] / C0, 1), round(100 * CARRIED["works"] / C0, 1), round(100 * CARRIED["expected"] / C0, 1),
                 "30000-80000", "", "", "", "", "", "", "", "", "korea_t3 and pruned_e20; floor is a favorable case"])
    write("results.csv", ["rank_by_expected", "case", "design", "place", "named_site", "floor_usd", "works_usd", "expected_usd",
          "floor_pct", "works_pct", "expected_pct", "works_net_t_per_yr", "net_t_times_share_operating",
          "share_of_draws_operating", "stop_rule_usd", "works_usd_no_land_rent", "pad_ha", "material_t_per_yr",
          "uptake_central", "uptake_needed_for_3pct", "basis_of_uptake"], rows)
    write("ratios.csv", ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low", "current_cost_basis",
          "target_usd_per_net_t", "design", "maturity", "floor", "if_it_works", "expected", "ratio_floor", "ratio_works",
          "ratio_expected", "meets_if_it_works", "meets_expected", "main_limit"],
          [[r["c"]["key"], r["c"]["place"], "A (assumed)", C0, C0LOW, "model machine, korea_t3", round(0.03 * C0, 1),
            r["c"]["name"], "first project", round(r["fl"], 1), round(r["wk"], 1), round(r["ex"], 1), round(r["fl"] / C0, 4),
            round(r["wk"] / C0, 4), round(r["ex"] / C0, 4), "yes" if r["wk"] <= 0.03 * C0 else "no",
            "yes" if r["ex"] <= 0.03 * C0 else "no", "extra uptake per tonne handled"] for r in res])
    tot = []
    for p in (3, 10, 20, 30):
        lim = p / 100 * C0
        w = sum(r["wkt"] for r in res if r["wk"] <= lim)
        e = sum(r["ext"] for r in res if r["ex"] <= lim)
        o = CARRIED["works"] <= lim
        tot.append([p, round(lim, 1), round(w), CARRIED["lo"] if o else 0, CARRIED["hi"] if o else 0, round(e),
                    "yes" if CARRIED["expected"] <= lim else "no"])
    write("totals.csv", ["pct_of_969", "limit_usd", "turned_cases_net_t_if_works", "outfall_slag_low", "outfall_slag_high",
          "turned_cases_net_t_expected", "outfall_slag_passes_expected"], tot)
    f = next(r["c"] for r in res if r["c"]["key"] == "F")
    sens = []
    for d in (0.005, 0.015, 0.03, 0.05, 0.085):
        for h in (1.0, 4.0, 10.0):
            v = nt.point(dict(f, d_work=d, h=(h, h, h)), "works")[0]
            sens.append([d, h, round(v, 1), round(100 * v / C0, 1)])
    write("sensitivity.csv", ["cfbc_extra_uptake", "handling_usd_per_t", "works_usd", "pct_of_969"], sens)
    # added after the first result: one programme over the whole national flow (added post hoc, see README)
    var = []
    base = {r["c"]["key"]: r["c"] for r in res}
    for key, label, M, k_admin, k_study, k_capex in (
            ("F", "all CFBC ash counted in 2020 (9 plants), one programme", 2.0e6, 4, 2, 6),
            ("S", "all steelmaking slag reported without an outlet, one programme", 0.66e6, 2, 1.5, 2)):
        b = base[key]
        dens = {"F": 1.1, "S": 2.0}[key]
        rent = M * MONTHS / 12 / (LIFT * dens) * LAND * nt.R
        for land, extra in (("rented pad", rent), ("pad inside the owner's site, no rent", 0.0)):
            q = dict(b, M=M, fixed=tuple(k_admin * a + extra for a in STD["admin"]), study=tuple(k_study * x for x in STD["study"]),
                     capex=tuple(k_capex * x for x in STD["capex"]))
            wk, wkt = nt.point(q, "works")
            ex, stop, ran = nt.expected(q)
            var.append([key, label, land, round(wk, 1), round(ex, 1), round(100 * wk / C0, 1), round(100 * ex / C0, 1),
                        round(wkt), round(wkt * ran)])
        for d in (0.03, 0.05):
            q = dict(b, M=M, d_work=d, fixed=tuple(k_admin * a for a in STD["admin"]), study=tuple(k_study * x for x in STD["study"]),
                     capex=tuple(k_capex * x for x in STD["capex"]))
            wk, wkt = nt.point(q, "works")
            var.append([key, label, "no rent, IF %.2f t/t were measured (not a finding)" % d, round(wk, 1), "",
                        round(100 * wk / C0, 1), "", round(wkt), ""])
    write("variants.csv", ["case", "variant", "land", "works_usd", "expected_usd", "works_pct", "expected_pct",
          "works_net_t_per_yr", "net_t_times_share_operating"], var)
    for v in var:
        print(v)
    inp = [[c["key"], k, c[k], "U/A" if k == "uptake" else ("S" if (k, c["key"]) == ("M", "F") else "A")] for c in CASES
           for k in ("M", "uptake", "d_floor", "h", "h_floor", "fixed", "study", "capex", "net", "life", "p_no", "p_fail")]
    write("inputs.csv", ["case", "input", "value_or_low_mode_high", "tag"], inp)
    led = []
    for r in res:
        for variant, v, cls in (("floor (T3)", r["fl"], "AI model floor"), ("if it works (T3)", r["wk"], "AI model study estimate"),
                                ("expected (E20)", r["ex"], "AI model study estimate")):
            led.append([r["c"]["name"], variant + ": " + r["c"]["place"], cls, 2025, "", r["c"]["net"][1], round(v, 1),
                        round(r["fl"], 1), "A", round(r["wkt"] / 1e6, 5),
                        "handling; land rent; drainage and dust works; measuring; administration; study; trial; registry fee",
                        "PAPER CASE: no operation; no uptake measured at the site; no quotation, permit or owner consent",
                        "extra uptake above present practice", "see sources.csv", "D on A"])
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
          "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost",
          "items_included", "items_missing", "binding_constraint", "source_keys", "tag"], led)
    for r in rows:
        print(r[:20])
    for t in tot:
        print(t)
    for s in sens:
        print(s)

if __name__ == "__main__":
    main()
    check_tables()
