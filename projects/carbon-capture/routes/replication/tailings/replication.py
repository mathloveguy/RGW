#!/usr/bin/env python3
"""Blind rebuild: passive-tailings carbonation add-ons. Stdlib only, no network.
Writes results.csv, check.csv, comparison.csv, ledger.csv. Never writes frozen.csv.
check() was added by the independent check; run() is the frozen model, left as it was.
Tags: [S] read in a source, [D] derived, [A] assumed, [U] unverified (see sources.csv)."""
import csv, os

CASES = ("worst", "central", "best")
CRF = 0.075                      # conventions
MINE_MT = 10.0                   # tailings, Mt/yr (generic large mine) [A]
F0 = 24.0                        # passive uptake t CO2/ha/yr: 2.4 kg/m2/yr, Mount Keith [S power2020]
AREA = 16.6e2 * MINE_MT / 11.0   # ha, scaled from 16.6 km2 at 11 Mt/yr [S,D]
PASSIVE = F0 * AREA              # t/yr, not additional [D]
HM = 4 * 44.01 / (5 * 58.32)     # t CO2 per t brucite, hydromagnesite (4 CO2 per 5 Mg) [D]

# v = (documented-worst, central, best-defensible)
COMMON = dict(
    brucite=(0.015, 0.020, 0.035),   # mass fraction [S power2020: 2.5 %, Baptiste mean 1.8 %; iea2022: 1-2.5 %]; best [A]
    access=(0.6, 0.7, 0.9),          # share of brucite reachable outdoors [A]
    mrv=(2.0e6, 0.8e6, 0.3e6),       # USD/yr sampling, assay, verification, staff, per mine [A]
    fee=(15.0, 8.0, 3.0),            # registry/verification USD per credited t [U isometric: 8 at 50-75 kt]
    ovh=(0.30, 0.20, 0.10),          # overhead+insurance on operating cost [A]
    oneoff=(5e6, 2e6, 0.5e6),        # permits, design review, baseline, closure USD [A]
    credit=(0.7, 0.8, 0.9),          # uncertainty deduction on measured gain [A]
)
A = dict(                            # (a) thinner lifts / more area / rotation
    m=(1.25, 1.5, 2.0),              # multiple of exposed fresh area [A]
    e=(0.3, 0.7, 1.0),               # uptake ~ area**e ; e=1 means CO2-supply limited [A]
    capex=(37.5e6, 30e6, 3e6),       # embankment, land, spigots, pipe USD (best: rotation only) [A]
    fte=(6, 3, 1.5), fte_usd=(150e3,)*3,
    maint=(0.03,)*3,
    kwh_t=(0.15, 0.08, 0.02),        # extra pumping kWh per t tailings [A]
    kwh_usd=(0.15, 0.10, 0.07), grid=(0.7, 0.6, 0.3),   # kg CO2/kWh [A]
    water_m3=(2.25e6, 4.5e6, 1.0e6), water_usd=(2.0, 0.5, 0.2),  # extra evaporation [A]
    embodied=(0.3, 0.3, 0.2),        # kg CO2 per USD capex, over 30 y [A]
)
B = dict(                            # (b) tilling / churning
    share=(0.3, 0.5, 0.7),           # tillable share of the area [A]
    g=(5.0, 20.0, 50.0),             # gain t CO2/ha/yr [A; model 190-24 S power2020; company 50 S cim2024]
    pass_usd=(300.0, 80.0, 25.0),    # USD/ha/pass incl. machine capital, soft ground [A]
    passes=(100, 50, 20),
    litres=(10.0, 6.0, 3.0),         # diesel L/ha/pass [A]; 3.2 kg CO2/L with upstream
    capex=(3e6, 1e6, 0.3e6),
)
C = dict(                            # (c) carbonic anhydrase or microbes
    share=(0.7,)*3,
    f=(0.05, 0.25, 1.0),             # gain as share of passive flux; no field measurement [A]
    kg=(10.0, 5.0, 1.0), usd_kg=(100.0, 40.0, 20.0), apps=(26, 12, 6),  # [A]
    spray=(100.0, 40.0, 10.0),       # USD/ha/application [A]
    ef=(8.0, 6.0, 5.0),              # kg CO2 per kg product [A]
)

def pick(d, i): return {k: v[i] for k, v in d.items()}

def run(variant, i, mine=MINE_MT, **over):
    c = pick(COMMON, i)
    s = mine / MINE_MT
    area, passive = AREA * s, PASSIVE * s
    p = pick({"a": A, "b": B, "c": C}[variant], i)
    c.update({k: v for k, v in over.items() if k in c}); p.update({k: v for k, v in over.items() if k in p})
    head = max(0.0, mine * 1e6 * c["brucite"] * HM * c["access"] - passive)
    lines = {}
    if variant == "a":
        gross = min(head, passive * (p["m"] ** p["e"] - 1))
        capex = p["capex"] * s
        lines["capital"] = CRF * capex
        lines["labour"] = p["fte"] * p["fte_usd"]
        lines["maintenance"] = p["maint"] * capex
        lines["pumping"] = p["kwh_t"] * mine * 1e6 * p["kwh_usd"]
        lines["water"] = p["water_m3"] * s * p["water_usd"]
        emis = p["kwh_t"] * mine * 1e6 * p["grid"] / 1000 + p["embodied"] * capex / 30 / 1000
    elif variant == "b":
        ha = area * p["share"]
        gross = min(head, ha * p["g"])
        lines["capital"] = CRF * p["capex"] * s
        lines["tilling"] = ha * p["passes"] * p["pass_usd"]
        emis = ha * p["passes"] * p["litres"] * 3.2 / 1000
    else:
        ha = area * p["share"]
        gross = min(head, passive * p["f"])
        lines["product"] = ha * p["apps"] * p["kg"] * p["usd_kg"]
        lines["application"] = ha * p["apps"] * p["spray"]
        emis = ha * p["apps"] * p["kg"] * p["ef"] / 1000
    opex = sum(v for k, v in lines.items() if k != "capital")
    lines["overhead"] = c["ovh"] * opex
    lines["mrv"] = c["mrv"]
    lines["permits_closure"] = CRF * c["oneoff"]
    total = sum(lines.values())
    net = max(0.0, gross - emis) * c["credit"]
    cost = total / net + c["fee"] if net > 0 else None
    return dict(gross=gross, net=net, total=total, fee=c["fee"], cost=cost,
                nf=net / gross if gross else 0.0, per_t_tail=total / (mine * 1e6), lines=lines, head=head)

def f(x, n=1): return "" if x is None else f"{x:.{n}f}"

def write(name, header, rows):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ---- independent check (31 Dec 2026): Mount Keith, 11 Mt/y, corrected inputs. Writes check.csv
MK_HA, MK_T, MK_PASSIVE = 1660.0, 11e6, 39800.0      # [S power2014, power2020]
def check():
    rows = []
    def add(key, value, unit, note): rows.append([key, value, unit, note])
    def price(gain, work, capital, best, emis=0.0):
        """gain t/y gross; work USD/y before overhead; capital USD/y. Returns (USD/net t, net t/y, monitoring + fee USD/t)."""
        fixed, sample, fee, ovh, credit, oneoff = ((0.3e6, 62, 6, .10, .9, .5e6) if best else (0.8e6, 100, 8, .20, .8, 2e6))
        net = (gain - emis) * credit                 # fixed programme [A]; one sample/ha/y at 62-150 USD, fee [ancillary note]
        mrv = fixed + sample * MK_HA
        return (work * (1 + ovh) + capital + mrv + CRF * oneoff) / net + fee, net, mrv / net + fee
    full = MK_T * 0.025 * HM                         # all brucite at 2.5 % as hydromagnesite
    add("mk_full_brucite", f(full, 0), "t CO2/y", "matches 166 kt/y in power2014")
    add("mk_full_brucite_per_ha", f(full / MK_HA, 0), "t CO2/ha/y", "ceiling, passive uptake included")
    add("mk_share_reacted_at_2.5pct", f(100 * MK_PASSIVE / full, 0), "%", "against about 55 % on the 2025 slides")
    add("mk_brucite_implied_by_55pct", f(100 * MK_PASSIVE / .55 / (MK_T * HM), 2), "wt%", "")
    w_low, w_high = MK_PASSIVE * (.80 / .55 - 1), MK_PASSIVE * (1 / .55 - 1)
    add("a_wilson_gain_at_80pct", f(w_low, 0), "t/y gross", "deposition 50 to 25 cm/y, second-hand model")
    add("a_wilson_gain_if_all", f(w_high, 0), "t/y gross", "same baseline, every gram reacted")
    # (a) same area: practice 0.024 (Crawford line) / 0.09 USD per t tailings, water, both from minerals/deposition or [A]
    lo, mid = 0.0245 * MK_T + 0.2e6, (0.09 + 0.05 * 0.93) * MK_T
    for key, gain in (("a_best", MK_PASSIVE), ("a_best_study_gain", 55000), ("a_best_wilson_gain", w_low)):
        c, n, m = price(gain, lo, 0, True, .02 * gain)
        add(key, f(c, 0), "USD/net t", f"net {n:.0f} t/y; monitoring and fee {m:.0f}")
    c, n, m = price(11000, mid, 0, False, .03 * 11000)
    add("a_central", f(c, 0), "USD/net t", f"net {n:.0f} t/y; monitoring and fee {m:.0f}")
    for label, gain in (("80pct", w_low), ("all", w_high)):
        for usd_ha in (40e3, 77e3):
            c, n, m = price(gain, 0, CRF * usd_ha * MK_HA, False)
            add(f"a_double_area_wilson_{label}_{usd_ha:.0f}", f(c, 0), "USD/net t", "area capital, monitoring and fee only")
    # (b) tilling
    kg_m2 = 0.12 * 1600                              # 12 cm at 1.6 t/m3 [A]
    fpx = (5.8 - 2.5) * kg_m2 / 1000 * 365 / 83 * 10
    add("b_fpx_gain_annualised", f(fpx, 0), "t/ha/y", "if 83 days lasted all year [D on A]")
    add("b_fpx_gain_company_rate", f(37 * (1 - 2.5 / 5.8), 0), "t/ha/y", "from the company's 3.7 kg/m2/y for churned cells")
    for key, g, n_p, usd, share, best in (("b_best", fpx, 20, 25, .7, True), ("b_best_farm_rate", fpx, 20, 46.5, .7, True),
            ("b_best_weekly_farm_rate", fpx, 52, 46.5, .7, True), ("b_central", 20, 50, 80, .5, False),
            ("b_central_hired_dozer", 20, 50, 185, .5, False), ("b_company_claim_best_cost", 148, 20, 25, .7, True)):
        ha = MK_HA * share
        c, n, m = price(g * ha, ha * n_p * usd, 0.0225e6 if best else 0.075e6, best, ha * n_p * (3 if best else 6) * 3.2 / 1000)
        add(key, f(c, 0), "USD/net t", f"net {n:.0f} t/y; monitoring and fee {m:.0f}")
    add("b_company_claim_plus_passive", f(148 + F0, 0), "t/ha/y", "exceeds the 2.5 % ceiling above")
    # (c) enzyme: the frozen model credited the whole area while treating 70 % of it
    ha = MK_HA * .7
    for key, fr, i in (("c_best", 1.0, 2), ("c_central_if_gain_real", .25, 1)):
        p = pick(C, i)
        c, n, m = price(F0 * fr * ha, ha * p["apps"] * (p["kg"] * p["usd_kg"] + p["spray"]), 0, i == 2, ha * p["apps"] * p["kg"] * p["ef"] / 1000)
        add(key, f(c, 0), "USD/net t", f"net {n:.0f} t/y; monitoring and fee {m:.0f}")
    for i, case in ((1, "central"), (2, "best")):
        r = run("c", i); e = r["gross"] - r["net"] / pick(COMMON, i)["credit"]
        n = (r["gross"] * .7 - e) * pick(COMMON, i)["credit"]
        add("c_frozen_inputs_area_fixed_" + case, f(r["total"] / n + r["fee"], 0), "USD/net t", "frozen inputs, gain on treated area only")
    add("c_best_dose_in_top_10cm", f(1e6 / (0.10 * 1e4 * 1.6 * 0.15 * 1000), 1), "mg/L", "1 kg/ha in pore water at 15 % moisture; bench capture used 2,500")
    write("check.csv", ["key", "value", "unit", "note"], rows)
    return {r[0]: r[1] for r in rows}

def main():
    res = []
    def add(key, case, value, unit, note=""): res.append([key, case, value, unit, note])
    for v in "abc":
        for i, case in enumerate(CASES):
            r = run(v, i)
            add(v + "_cost", case, f(r["cost"]), "USD/net t", "" if r["cost"] else "no net removal")
            add(v + "_net_gain", case, f(r["net"], 0), "t/yr")
            add(v + "_annual_cost", case, f(r["total"], 0), "USD/yr")
            add(v + "_per_t_tailings", case, f(r["per_t_tail"], 3), "USD/t tailings", "excludes per-credit fee")
            for k, x in r["lines"].items():
                add(v + "_line_" + k, case, f(x, 0), "USD/yr")
        big = run(v, 2, mine=40.0)
        add(v + "_cost_40Mt", "best", f(big["cost"]), "USD/net t", "MRV held at one-mine value")
        bare = run(v, 2, mrv=0.0, fee=0.0)
        add(v + "_cost_no_mrv_no_fee", "best", f(bare["cost"]), "USD/net t", "floor: operations only")
        b = run(v, 2)
        for target in (5, 10):
            allowed = (target - b["fee"]) * b["net"]
            add(f"{v}_allowed_total_at_{target}", "best", f(allowed, 0), "USD/yr", f"actual {b['total']:.0f}")
            add(f"{v}_allowed_ops_at_{target}", "best",
                f(allowed - b["lines"]["mrv"], 0), "USD/yr", "left after MRV; negative = impossible")
    add("b_cost_company_rate", "best", f(run("b", 2, g=148.0)["cost"]), "USD/net t", "148 t/ha/yr (60 t/acre company estimate)")
    add("b_cost_company_rate_central_cost", "central", f(run("b", 1, g=148.0, brucite=0.035)["cost"]), "USD/net t")
    add("a_passive", "central", f(PASSIVE, 0), "t/yr", "baseline, not additional")
    add("layer_stock_10cm", "central", f(1600 * 0.02 * HM, 1), "t CO2/ha", "brucite stock in one 10 cm layer")
    # family: brucite ceiling on ultramafic mine residues, gain beyond passive
    for i, case in enumerate(CASES):
        share, w, acc, gainfrac = [(0.3, 0.01, 0.5, 0.2), (0.5, 0.02, 0.7, 0.5), (0.7, 0.025, 0.8, 0.7)][i]
        ceil = 419 * share * w * HM * acc
        add("family_brucite_ceiling", case, f(ceil, 2), "Mt CO2/yr", "419 Mt/yr residues [S iea2022]")
        add("family_gain", case, f(ceil * gainfrac, 2), "Mt CO2/yr", "share of ceiling not already passive [A]")
    # added after the freeze, for reconciliation only: Wilson 2014 model as quoted second-hand in MRIWA slides
    # (deposition 50 -> 25 cm/yr carbonates over 80 % of brucite), at double the area
    for case, i, per_ha in (("best", 2, 10e3), ("central", 1, 40e3), ("central_crawford_area_cost", 1, 77e3)):
        r = run("a", i, m=2.0, e=2.0, brucite=0.025, access=0.8, capex=AREA * per_ha,
                **({"water_m3": 2.0e6} if i == 2 else {"water_m3": 9.0e6}))
        add("post_a_wilson_cost", case, f(r["cost"]), "USD/net t", f"SUPERSEDED by check.csv (wrong baseline); {per_ha:.0f} USD per extra ha")
        add("post_a_wilson_net_gain", case, f(r["net"], 0), "t/yr", "SUPERSEDED by check.csv")
    global CRF
    for rate in (0.05, 0.125):
        CRF = rate
        for v in "abc":
            for i, case in ((1, "central"), (2, "best")):
                add(f"{v}_cost_crf_{rate}", case, f(run(v, i)["cost"]), "USD/net t", "capital-charge sensitivity")
    CRF = 0.075
    write("results.csv", ["key", "case", "value", "unit", "note"], res)
    chk = check()

    hdr = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
           "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,"
           "items_missing,binding_constraint,source_keys,tag").split(",")
    names = {"a": "thinner lifts / rotation", "b": "tilling / churning", "c": "enzyme or microbes"}
    bind = {"a": "unmeasured response to exposed area", "b": "unmeasured gain per hectare; brucite resupply",
            "c": "no field gain measured; CO2 supply from air"}
    led = []                         # reconciled values from check(); the frozen ones stay in frozen.csv
    recon = {"a": (chk["a_central"], chk["a_best"], "0.035"), "b": (chk["b_central"], chk["b_best"], "0.029"),
             "c": ("", chk["c_best"], "0.025")}
    for v in "abc":
        r = run(v, 1)
        led.append(["replication/tailings", names[v], "AI calculation on assumed inputs", 2025, "", f(r["nf"], 2) if v != "c" else "",
                    recon[v][0], recon[v][1], "A", recon[v][2] + (" (best case, operating mine; zero while idle)" if v == "a" else " (best case, operating mine; only a one-off surface stock while idle)"),
                    "capital, operations, overhead, monitoring, registry fee, permits, closure allowance, emissions",
                    "field measurement of gain; dam safety engineering; dust and asbestos control; vendor quotes; financing of credit delay",
                    bind[v], "power2014;power2020;scola2007;fpx2021;mccutcheon2017;isometric_osem;isometric", "[A][D]"])
    write("ledger.csv", hdr, led)

    # comparison with the study (filled from study_values.csv after the freeze)
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "study_values.csv")
    if os.path.exists(path):
        with open(os.path.join(here, "frozen.csv")) as fh:
            frozen = {(x["key"], x["case"]): x["value"] for x in csv.DictReader(fh)}
        rows = []
        with open(path) as fh:
            for x in csv.DictReader(fh):
                mine = frozen.get((x["key"], x["case"]), "") or x.get("frozen_override", "")
                ratio = ""
                try: ratio = f(float(x["study"]) / float(mine), 2)
                except (ValueError, ZeroDivisionError): pass
                rows.append([x["item"], x["case"], mine, x["study"], ratio, x["reconciled"], x["why"]])
        write("comparison.csv", ["item", "case", "frozen", "study", "study_over_frozen", "reconciled", "why"], rows)

if __name__ == "__main__":
    main()
