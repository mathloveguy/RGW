#!/usr/bin/env python3
"""Blind rebuild: steel slag placed on a shore. Standard library only, deterministic.
Writes results.csv (own model) and comparison.csv (needs frozen.csv).
2025 USD per net tonne CO2. frozen.csv is read, never written."""
import csv, math, os

RATE = 0.075          # yearly charge on money tied up
TARGET = 1.0e6        # net t CO2 per year of placement
TRUCK = 2.336 / 1.609344 / 22.0 * 2   # USD/t-km: ATRI USD/mile, 22 t load, empty return

# name: (worst, central, favorable, evidence tag, note)
P = {
 "ta":       (8.0, 10.0, 12.7, "S/A", "mol alkalinity per kg if fully dissolved; Moras 2024: 12.0+-1.1 mean, 12.7 BOF"),
 "eta":      (0.70, 0.80, 0.85, "S/A", "mol CO2 per mol alkalinity; Moras 2024 uses about 0.8"),
 "precip":   (0.75, 0.90, 1.00, "A", "share kept after carbonate crust/precipitation"),
 "D_mm":     (20.0, 5.0, 2.0, "A", "grain diameter: gravel / crushed 0-10 mm / coarse sand"),
 "k_um":     (10.0, 30.0, 50.0, "A", "surface retreat per year on a shore; no multi-year measurement found"),
 "cap":      (0.60, 0.75, 0.90, "A", "largest share that can ever dissolve"),
 "slag":     (20.0, 5.0, 0.0, "S/A", "USD/t; USGS: cents to far more; all-slag mean 40 USD/t"),
 "process":  (2.0, 3.0, 3.5, "A", "screening/crushing USD/t incl. plant capital"),
 "load":     (4.0, 3.0, 2.0, "A", "loading and unloading USD/t"),
 "km":       (100.0, 150.0, 30.0, "A", "haul distance"),
 "tkm":      (TRUCK, 0.030, 0.030, "D/A", "USD per t-km: truck (worst), barge or rail"),
 "place":    (8.0, 3.0, 1.5, "A", "placing on shore USD/t"),
 "rework":   (2.0, 1.0, 0.0, "A", "re-working USD/t"),
 "ovh":      (0.25, 0.15, 0.10, "A", "staff, overhead, insurance, permits, lease as share of operations"),
 "ef_tkm":   (0.100, 0.020, 0.015, "U/A", "kg CO2e per t-km; GLEC road 0.100, rail 0.018, barge 0.010"),
 "ef_hand":  (6.0, 4.0, 2.5, "A", "kg CO2e per t slag: loading, crushing, placing"),
 "baseline": (0.030, 0.012, 0.005, "A", "t CO2/t the slag would take up anyway (Pullin 2019: about 3% in a heap)"),
 "displace": (0.030, 0.005, 0.000, "A", "t CO2/t from replacing the slag's present use"),
 "mrv_fix":  (10.0e6, 4.0e6, 2.0e6, "A", "USD/yr monitoring, modelling, ecology, permitting"),
 "registry": (10.0, 3.0, 1.0, "U", "USD per net t verification and issuance"),
}
CASES = ("documented_worst", "central", "favorable")

def case(i):
    return {k: v[i] for k, v in P.items()}

def frac(c, t):
    """Shrinking sphere, capped."""
    r = c["D_mm"] * 500.0
    x = max(0.0, 1 - c["k_um"] * t / r)
    return min(c["cap"], 1 - x ** 3)

def solve(c, years=10):
    ops = c["slag"] + c["process"] + c["load"] + c["km"] * c["tkm"] + c["place"] + c["rework"]
    cost = ops * (1 + c["ovh"])
    pot = c["ta"] * c["eta"] * c["precip"] * 0.044
    emis = (c["km"] * c["ef_tkm"] + c["ef_hand"]) / 1000.0
    fixed = emis + c["baseline"] + c["displace"]
    net = pot * frac(c, years) - fixed
    pv = sum(pot * (frac(c, t) - frac(c, t - 1)) / (1 + RATE) ** t for t in range(1, years + 1)) - fixed
    mrv = c["mrv_fix"] / TARGET + c["registry"]
    plain = cost / net + mrv if net > 0 else None
    timed = cost / pv + mrv if pv > 0 else None
    return dict(cost_per_t_slag=cost, potential=pot, fraction=frac(c, years), net_t_per_t=net,
                net_factor=net / (pot * frac(c, years)), slag_Mt=(TARGET / net / 1e6 if net > 0 else None),
                plain=plain, timed=timed, mrv=mrv)

def f(x, n=2):
    return "no removal" if x is None else f"{x:.{n}f}"

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    rows = []
    def add(item, case_name, value, unit, tag):
        rows.append([item, case_name, value, unit, tag])
    for i, name in enumerate(CASES):
        c = case(i)
        for k, v in P.items():
            add("input_" + k, name, f"{v[i]:.6g}", v[4], v[3])
        for y in (1, 10, 30):
            r = solve(c, y)
            add(f"fraction_dissolved_{y}y", name, f(r["fraction"], 4), "share", "D from A")
            add(f"cost_time_charged_{y}y", name, f(r["timed"]), "USD/net t", "D")
            add(f"cost_uncharged_{y}y", name, f(r["plain"]), "USD/net t", "D")
        r = solve(c)
        for k in ("cost_per_t_slag", "potential", "net_t_per_t", "net_factor", "slag_Mt", "mrv"):
            add(k + "_10y", name, f(r[k], 4), "", "D")
        if r["slag_Mt"]:
            # 0.1 m layer at 2 t/m3 on a 50 m wide shore strip = 10,000 t per km
            add("shore_km_per_year", name, f(r["slag_Mt"] * 1e6 / 1e4, 0), "km", "D from A")
            add("hectares_per_year", name, f(r["slag_Mt"] * 1e6 / 2000, 0), "ha", "D from A")
    # one-at-a-time swings around central
    base = solve(case(1))["timed"]
    for k in P:
        out = []
        for i in (0, 2):
            c = case(1); c[k] = P[k][i]
            out.append(solve(c)["timed"])
        add("swing_" + k, "central", f(out[0]) + " / " + f(out[1]), f"worst/favorable value; base {base:.2f}", "D")
    # grain size at central prices and rate
    for d, extra, kwh in ((20, 2.0, 1), (5, 3.0, 3), (2, 3.5, 5), (0.1, 8.0, 20)):
        for kum in (10, 30, 100):
            c = case(1); c.update(D_mm=d, k_um=kum, process=extra, ef_hand=3 + 0.4 * kwh)
            r = solve(c)
            add(f"grain_{d}mm_k{kum}um", "central", f(r["timed"]), f"fraction10y {r['fraction']:.3f}", "D from A")
    # $5 requirement: favorable case with everything reacting at once
    c = case(2); c.update(cap=1.0, k_um=1e9)
    r = solve(c)
    add("favorable_all_reacts_at_once", "favorable", f(r["plain"]), "USD/net t", "D")
    add("max_cost_per_t_slag_for_5usd", "favorable", f((5 - r["mrv"]) * r["net_t_per_t"]), "USD/t slag", "D")
    c.update(km=0, load=0)
    add("favorable_all_reacts_free_haul_loading", "favorable", f(solve(c)["plain"]), "USD/net t", "D")
    with open(os.path.join(here, "results.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["item", "case", "value", "unit_or_note", "tag"])
        w.writerows(rows)
    compare(here)
    for name in CASES:
        r = solve(case(CASES.index(name)))
        print(name, f(r["timed"]), f(r["plain"]), f(r["fraction"], 3), f(r["net_t_per_t"], 4), f(r["slag_Mt"]))

# Study figures, typed from routes/challenge and routes/evidence/slag_seawater (opened after the freeze)
STUDY = {"documented_worst": dict(share=.036, first=1/3, up=.7, usd=131.53, disc=163.29),
         "central": dict(share=.15, first=1/3, up=.7, usd=34.39, disc=42.01),
         "favorable": dict(share=.50, first=.4, up=.8, usd=11.77, disc=13.61)}
RECON_SLAG = (10.0, 5.0, 0.0)
RECON_BASE = (0.009, 0.009, 0.0)   # study's slag note: 9 kg/t low end after about 30 years in lumps
RECON_DISP = (0.030, 0.005, 0.0)

def reconciled(i, name, **over):
    """Own cost lines; study's gravel shares, uptake, yardstick and time profile."""
    st = STUDY[name]
    c = case(i)
    c.update(ta=10.7, eta=st["up"], precip=1.0, slag=RECON_SLAG[i], baseline=RECON_BASE[i], displace=RECON_DISP[i])
    c.update(over)
    ops = c["slag"] + c["process"] + c["load"] + c["km"] * c["tkm"] + c["place"] + c["rework"]
    cost = ops * (1 + c["ovh"])
    pot = 10.7 * st["up"] * 0.044
    fixed = (c["km"] * c["ef_tkm"] + c["ef_hand"]) / 1000 + c["baseline"] + c["displace"]
    net = pot * st["share"] - fixed
    cum = [0] + [st["first"] + (1 - st["first"]) * math.log10(t) for t in range(1, 11)]
    pv = pot * st["share"] * sum((cum[t] - cum[t-1]) / (1 + RATE) ** t for t in range(1, 11)) - fixed
    mrv = c["mrv_fix"] / TARGET + c["registry"]
    return dict(cost=cost, net=net, plain=cost / net + mrv if net > 0 else None,
                timed=cost / pv + mrv if pv > 0 else None)

def compare(here):
    with open(os.path.join(here, "frozen.csv"), newline="") as fh:
        frozen = {(r["item"], r["case"]): r["value"] for r in csv.DictReader(fh)}
    rows = []
    def add(item, case_name, blind, study, recon, note):
        rows.append([item, case_name, blind, study, recon, note])
    for i, name in enumerate(CASES):
        st, c, r = STUDY[name], case(i), reconciled(i, name)
        add("usd_per_net_t_uncharged", name, frozen[("cost_uncharged_10y", name)], f"{st['usd']:.2f}", f(r["plain"]), "ten-year count")
        add("usd_per_net_t_time_charged", name, frozen[("cost_time_charged_10y", name)], f"{st['disc']:.2f}", f(r["timed"]), "7.5% per year")
        add("share_dissolved_10y", name, frozen[("fraction_dissolved_10y", name)], f"{st['share']}", f"{st['share']}", "study's gravel judgment adopted")
        add("uptake_mol_per_eq", name, f"{c['eta']}", f"{st['up']}", f"{st['up']}", "study's modeled range adopted")
        add("alkalinity_eq_per_kg", name, f"{c['ta']}", "10.7", "10.7", "")
        add("slag_price_usd_per_t", name, f"{c['slag']:.0f}", "0", f"{RECON_SLAG[i]:.0f}", "study charges none")
        add("load_and_haul_usd_per_t", name, f"{c['load'] + c['km'] * c['tkm']:.2f}", "1.31", f"{c['load'] + c['km'] * c['tkm']:.2f}", "study's figure is an in-pit mine haul")
        add("process_place_rework_usd_per_t", name, f"{c['process'] + c['place'] + c['rework']:.2f}", "0", f"{c['process'] + c['place'] + c['rework']:.2f}", "not priced in the study")
        add("baseline_plus_displaced_t_per_t", name, f"{c['baseline'] + c['displace']:.3f}", "0", f"{RECON_BASE[i] + RECON_DISP[i]:.3f}", "")
        add("registry_and_monitoring_usd_per_net_t", name, f"{c['mrv_fix'] / TARGET + c['registry']:.2f}", "3.21", f"{c['mrv_fix'] / TARGET + c['registry']:.2f}", "")
    # bridge from the study's 34 (15 % share), changing one group of lines at a time
    y = 10.7 * .15 * .7 * .044
    def study_form(usd):
        return (usd / y + 3.21) * 1.1 / .95
    c = case(1)
    haul = c["load"] + c["km"] * c["tkm"]
    steps = [("study as published", 1.31), ("coast haul and loading instead of mine haul", haul),
             ("plus crushing, placing, re-working", haul + c["process"] + c["place"] + c["rework"]),
             ("plus slag price 5 USD/t", haul + c["process"] + c["place"] + c["rework"] + 5)]
    for label, usd in steps:
        add("bridge_central", label, "", f(study_form(usd)), "", "study's other inputs unchanged")
    add("bridge_central", "plus own overhead, monitoring, emissions, baseline (reconciled)", "", "", f(reconciled(1, "central")["plain"]), "")
    add("favorable_without_slag_price_or_baseline_change_free_place_process", "favorable", "", f"{STUDY['favorable']['usd']:.2f}",
        f(reconciled(2, "favorable", process=0, place=0)["plain"]), "reconciled favorable with the study's zero for placing and processing")
    with open(os.path.join(here, "comparison.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["item", "case", "blind_frozen", "study", "reconciled", "note"])
        w.writerows(rows)

if __name__ == "__main__":
    main()
