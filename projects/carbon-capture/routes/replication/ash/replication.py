#!/usr/bin/env python3
"""Blind rebuild: cost of extra air-CO2 uptake by Ca-rich ash left in place.

Standard library only, deterministic, no network. Run: python3 -B replication.py
Writes results.csv, check.csv, ledger.csv and comparison.csv; never writes frozen.csv.
run() and P are the frozen model, left as they were (results.csv). check() was added by the
independent check: corrected inputs, plus the study's own model ../../inplace/inplace.py
(read, not modified) at other depths and areas. ledger.csv holds the reconciled cases.
Tags: S source opened, D derived, A assumed, U unverified.
USD 2025 (A: no further deflation applied; EUR 1 = USD 1.13, A).
"""
import csv
import os

CASES = ("documented_worst", "central", "best_defensible")
EUR = 1.13
CRF10 = 0.075 / (1 - 1.075 ** -10)

# name: (worst, central, best, tag, note)
P = {
    "ash_t_yr": (0.5e6, 1.5e6, 2.0e6, "A", "free-lime (power plant) ash per year, Estonia; plant nominal flows 0.9-1.5 Mt each (S Ummik 2025) but plants run far below nominal"),
    "density": (1.1, 1.1, 1.1, "A", "t dry ash per m3 of deposited layer"),
    "depth_m": (0.10, 0.15, 0.15, "S", "cultivated depth 10-15 cm (Kuusik 2012 p.394); 6-12 cm (Kuusik 2001)"),
    "lifts_yr": (1.0, 1.0, 1.0, "A", "worked layers per hectare per year"),
    "gain_kg_t": (5.0, 25.0, 54.0, "D", "extra kg CO2 per t ash over baseline: worst A; central near 30 (60 less 30, Kuusik 2012) with haircut; best 54 (108 less 54, Kuusik 2001 Table 3, itself an extrapolation from lab boxes)"),
    "passes": (12, 6, 3, "A", "loosening passes per layer"),
    "usd_pass_ha": (600, 250, 100, "A", "dozer plus cultivator on caustic cementing ash, per ha per pass; farm disking is about 50 USD/ha (U, snippet)"),
    "diesel_L": (40, 25, 12, "A", "litres diesel per ha per pass"),
    "water_ha": (900, 300, 0, "A", "moistening per ha-year"),
    "env_ha": (1000, 300, 100, "A", "dust and alkaline leachate control per ha-year"),
    "land_ha": (1000, 300, 100, "A", "land, permit, interference with the operating field per ha-year"),
    "capex_ha": (30000, 8000, 2000, "A", "extra pipework, bunds, drains per ha; 10 y at 7.5 percent"),
    "sample_ha": (1000, 400, 150, "A", "coring and carbon analysis against control plots per ha-year"),
    "fixed_yr": (900e3, 450e3, 200e3, "A", "staff, baseline, methodology, audit per site programme-year"),
    "reg_eur": (8.0, 5.0, 3.5, "S", "registry fee per credit; Puro tiers 10.00 at 1-2k, 7.50 at 10-20k, 3.50 at 100-125k (puro.earth/fees)"),
    "premium": (0.12, 0.06, 0.06, "S", "Puro complexity premium: carbonated materials 6 percent, weathering 12 percent"),
    "overhead": (0.20, 0.15, 0.10, "A", "overhead and insurance on direct costs"),
    "deduct": (0.30, 0.15, 0.05, "A", "uncertainty and reversal deduction on credited tonnes"),
}

# Independent check: corrected inputs to the frozen model, (central, best).
FIX = {
    "ash_t_yr": (0.5e6, 0.6e6, "D", "0.9 TWh oil-shale power in 2025 (S, annual report p.58) x 0.5-0.7 t ash/MWh (0.5 S Kuusik 2012; 0.7 D from Ummik 2025 nominal flows)"),
    "gain_kg_t": (15.0, 54.0, "D", "central: laboratory gain from weekly mixing, 31.0 less 15.7 (S Kuusik 2001 Table 3); best: the paper's own extrapolation, 108 less 54.2"),
    "passes": (9, 9, "D", "samples were mixed once a week, about nine weeks (S Kuusik 2001)"),
    "reg_eur": (7.75, 7.0, "S", "Puro tier for up to 10,000 t and for 20,001-30,000 t a year; frozen 3.50 needs 100,000 t"),
}

STUDY = [
    ("central_usd_per_net_t", 134.7, 159, "about 370 (200-420)", "laboratory gain 15 not 25 kg/t; nine weekly passes not six; ash flow 0.5 not 1.5 Mt"),
    ("best_usd_per_net_t", 17.8, 19.1, "about 36 (28-67)", "nine passes not three; registry tier for 30,000 t; ash flow 0.6 not 2.0 Mt"),
    ("worst_usd_per_net_t", None, 7630, "no useful removal", "study: no net removal"),
    ("best_net_t_per_yr_counted", 37000, 100400, "0 documented; up to 30000 hypothetical", "study averages a one-off stock over 10 y; frozen flow was above present firing"),
    ("central_net_t_per_yr", 16200, 30900, "about 6000", "present ash flow and laboratory gain"),
    ("till_depth_m_best", 0.30, 0.15, 0.15, "Kuusik 2001: 6-12 cm; Kuusik 2012: 10-15 cm; 0.15 is the top of both"),
    ("programme_area_ha_best", 2000, 1212, "860 or less", "upper fields 1260 ha less the closed 400 ha field (Kuusik 2012 Table 4); 608 ha of the rest is the wet disposal area"),
    ("annual_ash_Mt_with_free_lime", 5.0, 1.5, "0.45-0.65", "0.9 TWh in 2025; about 5 Mt/y is all industry ash, mostly at most 3 percent free CaO"),
]


def crf(rate, n=10):
    return rate / (1 - (1 + rate) ** -n)


def run(i, rate=0.075, **over):
    v = {k: x[i] for k, x in P.items()}
    v.update(over)
    t_ha = 10000 * v["depth_m"] * v["density"] * v["lifts_yr"]
    area = v["ash_t_yr"] / t_ha
    gross = t_ha * v["gain_kg_t"] / 1000.0
    diesel = v["passes"] * v["lifts_yr"] * v["diesel_L"] * 2.68 / 1000.0 * 1.1
    net = (gross - diesel - 0.02 * gross) * (1 - v["deduct"])
    cap = v["capex_ha"] * crf(rate) * 1.05  # 5 percent closure allowance
    lines = {
        "tilling": v["passes"] * v["lifts_yr"] * v["usd_pass_ha"],
        "water": v["water_ha"], "dust_leachate": v["env_ha"],
        "land_permit": v["land_ha"], "capital_closure": cap,
        "mrv_sampling": v["sample_ha"], "programme_fixed": v["fixed_yr"] / area,
    }
    lines["overhead_insurance"] = v["overhead"] * sum(lines.values())
    lines["registry"] = v["reg_eur"] * EUR * (1 + v["premium"]) * max(net, 0)
    cost = sum(lines.values())
    per = cost / net if net > 0 else float("inf")
    return dict(area_ha=area, gross_t_ha=gross, net_factor=net / gross,
                net_t_yr=net * area, usd_per_net_t=per,
                gross_usd_per_t=cost / gross, lines={k: x / net for k, x in lines.items()})


def handling(i, usd_t_ash, gain, extra_kg):
    """Variants that move ash: per-tonne-ash handling plus the programme costs."""
    base = run(i, passes=0, usd_pass_ha=0, gain_kg_t=gain)
    t_ha = 10000 * P["depth_m"][i] * P["density"][i]
    net_kg = (gain * 0.98 - extra_kg) * (1 - P["deduct"][i])
    if net_kg <= 0:
        return float("inf")
    nett_ha = net_kg * t_ha / 1000
    other = base["usd_per_net_t"] * base["net_t_yr"] / base["area_ha"]
    return (other + usd_t_ash * t_ha * (1 + P["overhead"][i])) / nett_ha


def w(path, head, rows):
    with open(path, "w", newline="") as f:
        c = csv.writer(f, lineterminator="\n")
        c.writerow(head)
        c.writerows(rows)


def f(x, n=1):
    return "" if x == float("inf") else f"{x:.{n}f}"


def study_model():
    """The study's own till-in-place model, loaded without running its main()."""
    path = os.path.join("..", "..", "inplace", "inplace.py")
    with open(path) as fh:
        src = fh.read().rstrip()
    assert src.endswith("main()")
    ns = {"__name__": "study_inplace", "__file__": os.path.abspath(path)}
    exec(compile(src[:-len("main()")], path, "exec"), ns)
    c = ns["CLASSES"]["oil_shale_and_calcic_ash"]

    def go(d, area, caps=(30, 60, 150), over=None):
        c.update(d=d, A=area, m=ns["tri"](1100, caps, .55, .1))
        return [ns["best"]("oil_shale_and_calcic_ash", k, over=(over or {}).get(k)) for k in ("central", "best")]
    return go


def check():
    rows = []

    def add(key, c, b, unit, note):
        rows.append([key, c if isinstance(c, str) else f(c), b if isinstance(b, str) else f(b), unit, note])
    fix = [{k: v[j] for k, v in FIX.items()} for j in (0, 1)]
    for k, v in FIX.items():
        add("input_" + k, v[0], v[1], v[2], v[3])
    rec = [run(j + 1, **fix[j]) for j in (0, 1)]
    add("reconciled_usd_per_net_t", rec[0]["usd_per_net_t"], rec[1]["usd_per_net_t"], "USD/net t", "frozen model, four corrected inputs")
    add("reconciled_net_t_yr", rec[0]["net_t_yr"], rec[1]["net_t_yr"], "t/y", "")
    add("reconciled_area_ha", rec[0]["area_ha"], rec[1]["area_ha"], "ha/y", "one 0.15 m layer a year")
    add("reconciled_net_t_per_ha", *(x["net_t_yr"] / x["area_ha"] for x in rec), "t/ha/y", "")
    for k in rec[0]["lines"]:
        add("line_" + k, rec[0]["lines"][k], rec[1]["lines"][k], "USD/net t", "")

    def sens(name, note, **over):
        z = [run(j + 1, **{**fix[j], **{k: v[j] for k, v in over.items()}}) for j in (0, 1)]
        add("sens_" + name, z[0]["usd_per_net_t"], z[1]["usd_per_net_t"], "USD/net t", note)
    sens("frozen_passes", "6 and 3 passes", passes=(6, 3))
    sens("gain_25_and_26", "central: authors' field average doubled; best: gap between top 1 cm and whole 6 cm bed after 8 weeks (Kuusik 2012 Table 6)", gain_kg_t=(25, 26))
    sens("gain_25_and_54_frozen_passes", "favorable end of both ranges", gain_kg_t=(25, 54), passes=(6, 3))
    sens("farm_rate_50_per_pass", "assumes ordinary disking works on hardening ash", usd_pass_ha=(50, 50))
    sens("dozer_200_per_pass", "tailings note: hired swamp dozer 185-230", usd_pass_ha=(200, 200))
    sens("no_registry_fee", "sensitivity only", reg_eur=(0, 0))
    go = study_model()
    extra = {"central": dict(haz=300, water=300, access=100, pas=230), "best": dict(haz=100, access=50, pas=100)}
    for name, d, area, caps, over, note in (
            ("study_as_published", .30, 2000, (30, 60, 150), None, "0.30 m, 2000 ha"),
            ("study_0.15m_1000ha", .15, 1000, (30, 60, 150), None, "tests the rebuild's 223 and 29"),
            ("study_0.15m_1000ha_low_capacity", .15, 1000, (20, 38, 100), None, "tests 307 and 36.5"),
            ("study_0.15m_860ha", .15, 860, (30, 60, 150), None, "without the closed field"),
            ("study_0.15m_860ha_costs_added", .15, 860, (30, 60, 150), extra, "plus this rebuild's dust, water, access and pass prices"),
            ("study_0.10m_1000ha", .10, 1000, (30, 60, 150), None, "")):
        z = go(d, area, caps, over)
        add(name, z[0]["usd"], z[1]["usd"], "USD/net t", note)
        add(name + "_t_yr", z[0]["q"], z[1]["q"], "t/y", f"only for {z[0]['Y']} and {z[1]['Y']} project years")
        add(name + "_t_yr_10y_mean", z[0]["q"] * z[0]["Y"] / 10, z[1]["q"] * z[1]["Y"] / 10, "t/y", "one-off stock spread over ten years, the study's convention")
    w("check.csv", ["key", "central", "best", "unit_or_tag", "note"], rows)
    return rec


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    R = [run(i) for i in range(3)]
    rows = []
    for k, x in P.items():
        rows.append(["input", k, x[0], x[1], x[2], x[3], x[4]])

    def out(name, vals, tag, note=""):
        rows.append(["output", name] + [f(v, 3 if "factor" in name else 1) for v in vals] + [tag, note])

    for key in ("area_ha", "gross_t_ha", "net_factor", "net_t_yr", "usd_per_net_t"):
        out(key, [r[key] for r in R], "D", "in-place cultivation")
    for key in R[0]["lines"]:
        out("line_" + key, [r["lines"][key] for r in R], "D", "USD per net t")
    out("usd_per_net_t_rate_5pc", [run(i, 0.05)["usd_per_net_t"] for i in range(3)], "D")
    out("usd_per_net_t_rate_12_5pc", [run(i, 0.125)["usd_per_net_t"] for i in range(3)], "D")
    out("best_without_registry_fee", [run(i, reg_eur=0)["usd_per_net_t"] for i in range(3)], "D", "sensitivity, not a case")
    for g in (10, 25, 54, 100):
        out(f"usd_at_gain_{g}_kg_t", [run(i, gain_kg_t=g)["usd_per_net_t"] for i in range(3)], "D", "gain sweep")
    paper = run(2, passes=1, usd_pass_ha=50, water_ha=0, env_ha=0, land_ha=0, capex_ha=0,
                sample_ha=0, fixed_yr=0, reg_eur=0, overhead=0, deduct=0, diesel_L=10)["usd_per_net_t"]
    out("paper_tillage_only", [float("inf"), float("inf"), paper], "D", "PAPER CASE: one farm-rate pass, nothing else")
    thin = [handling(i, c, g, e) for i, (c, g, e) in enumerate(((10, 15, 3.5), (5, 40, 2.8), (2.5, 80, 2.0)))]
    old = [handling(i, c, g, e) for i, (c, g, e) in enumerate(((15, 10, 5), (9, 25, 4), (5, 38, 3)))]
    out("thin_spread_rehandled", thin, "A", "USD 10/5/2.5 per t ash moved; gain 15/40/80 kg")
    out("rework_old_deposit", old, "A", "USD 15/9/5 per t ash to rip, crush, spread; gain 10/25/38 kg (38 = portlandite plus ettringite, D from Leben 2021)")
    tonnes_future = [run(i, ash_t_yr=a)["net_t_yr"] for i, a in enumerate((0.0, 1.0e6, 1.5e6)) if a]
    out("net_t_yr_around_2030", [0.0] + tonnes_future, "A", "ash flow 0 / 1.0 / 1.5 Mt")
    out("worldwide_net_t_yr", [R[0]["net_t_yr"], 0.2e6, 1.0e6], "A", "other Ca-rich ashes not surveyed; order of magnitude only")
    w("results.csv", ["kind", "name"] + list(CASES) + ["tag", "note"], rows)

    head = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
            "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
            "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
            "source_keys", "tag"]
    inc = "tilling;water;dust and leachate;land;capital;closure;sampling;programme;overhead;registry;diesel"
    miss = "field-measured gain;proof that machines can work hardening or wet ash;contractor quote;embodied emissions of pipework"
    led = []
    rec = check()
    for i, c in enumerate(CASES):
        r = R[0] if i == 0 else rec[i - 1]
        led.append(["replication/ash", "till_in_place_" + c, "AI calculation on lab-based gain", 2025,
                    f(r["gross_usd_per_t"]), f(r["net_factor"], 2), f(r["usd_per_net_t"]), f(rec[1]["usd_per_net_t"]),
                    "A", f(r["net_t_yr"] / 1e6, 3), inc, miss, "gain per tonne of ash never measured in the field",
                    "kuusik2001;kuusik2012;leben2021;puro", "D"])
    for name, vals, src in (("thin_spread_rehandled", thin, "kuusik2012;uibu2008"), ("rework_old_deposit", old, "leben2021")):
        led.append(["replication/ash", name + "_central", "AI calculation, assumed handling cost", 2025, "", "",
                    f(vals[1]), f(vals[2]), "A", "", "handling;programme;registry", miss,
                    "moving wet or cemented ash costs more than the uptake it adds", src, "A"])
    led.append(["replication/ash", "paper_tillage_only", "AI calculation", 2025, "", "", f(paper), "", "A", "",
                "one tillage pass;diesel", "PAPER CASE: leaves out the other eight weekly passes;water;dust and leachate control;land and permit;pipework, drains and closure;sampling;programme staff and audit;registry fee;overhead and insurance;uncertainty deduction;field proof of the 54 kg/t gain",
                "not a deliverable case", "kuusik2001", "A"])
    w("ledger.csv", head, led)

    comp = []
    for item, study, mine, reconciled, why in STUDY:
        ratio = "" if study is None or mine is None else f(mine / study, 2)
        flag = "" if not ratio else ("yes" if abs(mine / study - 1) > 0.25 else "no")
        comp.append([item, "" if study is None else study, "" if mine is None else mine, ratio, reconciled, flag, why])
    w("comparison.csv", ["item", "study", "replication_frozen", "ratio", "reconciled", "differs_over_25pc", "why"], comp)

    for i, c in enumerate(CASES):
        print(c, f(R[i]["usd_per_net_t"]), f(R[i]["net_t_yr"], 0), f(R[i]["net_factor"], 2), f(thin[i]), f(old[i]))
    print("reconciled central/best", [f(x["usd_per_net_t"]) for x in rec], [f(x["net_t_yr"], 0) for x in rec])
    print("paper", f(paper), "noreg", f(run(2, reg_eur=0)["usd_per_net_t"]))


main()
