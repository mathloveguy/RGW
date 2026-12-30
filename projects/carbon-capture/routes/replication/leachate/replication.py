#!/usr/bin/env python3
"""Blind rebuild: recirculating alkaline leachate over a mineral waste heap. Stdlib only.
2025 USD per net tonne CO2; capital charged at 7.5 % a year. AI desk calculation."""
import csv, math, os

CRF = 0.075
MOL_PER_T = 1e6 / 44.01          # mol CO2 in one tonne
EUR = 1.17                       # [A] USD per euro
CASES = ("documented_worst", "central", "best_defensible")

# name: (worst, central, best, unit, tag, basis)
P = {
 "ca_mmol_l":      (1, 3, 18, "mmol/L", "S/A", "Consett slag drainage Ca about 1-5 [S mayes2018]; best is lime waste near Ca(OH)2 saturation, about 20 [S mayes2018, harpur]"),
 "precip_frac":    (0.6, 0.8, 0.85, "-", "A", "share of dissolved Ca dropped as calcite per pass"),
 "flux_g_m2_d":    (2.2, 13.6, 64.7, "g CO2/m2/d", "D", "0.44 x CaCO3 rate 5 (wetland), 31 (Dene Burn), 147 (Howden cascade) [S mayes2018]"),
 "availability":   (0.7, 0.85, 0.95, "-", "A", "frost, storm, repair"),
 "head_m":         (45, 20, 5, "m", "A", "Consett deposit up to 45 m deep [S mayes2018]; best is a low waste bed"),
 "pump_eff":       (0.45, 0.6, 0.7, "-", "A", "wire to water"),
 "power_usd_kwh":  (0.15, 0.10, 0.06, "USD/kWh", "A", "delivered industrial power"),
 "grid_kg_kwh":    (0.7, 0.4, 0.05, "kg/kWh", "A", "best is near zero-carbon supply"),
 "pond_usd_m2":    (60, 20, 3, "USD/m2", "A", "lined pond; shallow lined channel; unlined cascade on the waste itself (liner installed 5-27, snippet [U])"),
 "pumps_usd_m3yr": (0.6, 0.25, 0.10, "USD per m3/yr", "A", "pumps, pipes, sump, drains, power connection"),
 "upkeep":         (0.05, 0.03, 0.02, "of capital/yr", "A", "civil and mechanical"),
 "scaling_upkeep": (0.15, 0.08, 0.04, "of pump capital/yr", "A", "carbonate fouling of pumps, pipes, emitters"),
 "closure":        (0.10, 0.05, 0.05, "of capital", "A", "removal and restoration, added to capital"),
 "overhead":       (0.20, 0.15, 0.10, "of O&M and fixed", "A", "overhead and insurance"),
 "fixed_usd_yr":   (300000, 180000, 100000, "USD/yr", "A", "staff, sampling and carbon assay, audit, discharge permit"),
 "site_t_yr":      (100, 1000, 10000, "gross t/yr", "A", "Consett natural uptake is 8-78 t/yr [S mayes2018]"),
 "fee_eur_t":      (120, 10, 7.5, "EUR/CORC", "S", "Puro: EUR 12000 flat to 1000, 10 at 1001-2000, 7.5 at 10001-20000 [S puro]; +6 % carbonated materials"),
 "evap_m_yr":      (2.0, 0.5, 0.0, "m/yr", "A", "net make-up after rain"),
 "water_usd_m3":   (1.0, 0.3, 0.0, "USD/m3", "A", "make-up water"),
 "constr_t_t":     (0.15, 0.05, 0.02, "t CO2/gross t", "A", "liners, pipe, earthworks, materials"),
 "baseline_frac":  (0.8, 0.4, 0.1, "-", "A", "would be taken up anyway where leachate emerges or waste weathers"),
}

def params(case):
    i = CASES.index(case)
    return {k: v[i] for k, v in P.items()}

def model(p):
    m3 = MOL_PER_T / (p["ca_mmol_l"] * p["precip_frac"])        # m3 per gross t
    area = 1e6 / (p["flux_g_m2_d"] * 365 * p["availability"])   # m2 per t/yr
    kwh = m3 * 1000 * 9.81 * p["head_m"] / 3.6e6 / p["pump_eff"]
    cap_pond = area * p["pond_usd_m2"]
    cap_pump = m3 * p["pumps_usd_m3yr"]
    cap = (cap_pond + cap_pump) * (1 + p["closure"])
    lines = {
     "capital_contactor": CRF * cap_pond * (1 + p["closure"]),
     "capital_pumping": CRF * cap_pump * (1 + p["closure"]),
     "electricity": kwh * p["power_usd_kwh"],
     "upkeep_and_scaling": p["upkeep"] * cap + p["scaling_upkeep"] * cap_pump,
     "makeup_water": area * p["evap_m_yr"] * p["water_usd_m3"],
     "staff_mrv_permit": p["fixed_usd_yr"] / p["site_t_yr"],
     "registry_fee": p["fee_eur_t"] * EUR * 1.06,
    }
    lines["overhead_insurance"] = p["overhead"] * (lines["upkeep_and_scaling"] + lines["staff_mrv_permit"])
    gross = sum(lines.values())
    nf = 1 - p["baseline_frac"] - kwh * p["grid_kg_kwh"] / 1000 - p["constr_t_t"]
    return dict(m3=m3, area=area, kwh=kwh, lines=lines, gross=gross, nf=nf,
                net=gross / nf if nf > 0 else math.inf)

def fee_for(size):   # as frozen; several tiers are wrong, see puro() below. Kept so results.csv stays blind.
    for lim, fee in ((1000, 12000 / max(size, 1)), (2000, 10), (20000, 7.5), (125000, 3.5), (2000000, 0.75)):
        if size <= lim:
            return fee
    return 0.4

def alk_needed(p, size, target=5.0):
    """Lowest dissolved Ca (mmol/L) giving target USD per net t at this size; inf if none."""
    q = dict(p, site_t_yr=size, fee_eur_t=fee_for(size))
    if model(dict(q, ca_mmol_l=1e7))["net"] > target:
        return math.inf
    lo, hi = 0.01, 1e7
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if model(dict(q, ca_mmol_l=mid))["net"] > target: lo = mid
        else: hi = mid
    return hi

def fmt(x):
    return "none" if math.isinf(x) else f"{x:.4g}"

def results():
    rows = []
    def add(q, case, v, unit, tag): rows.append([q, case, fmt(v), unit, tag])
    for c in CASES:
        r = model(params(c))
        add("water_per_gross_t", c, r["m3"], "m3/t", "D")
        add("contactor_area_per_t_yr", c, r["area"], "m2", "D")
        add("pump_energy_per_gross_t", c, r["kwh"], "kWh/t", "D")
        for k, v in r["lines"].items():
            add("line_" + k, c, v, "USD/gross t", "D")
        add("gross_cost", c, r["gross"], "USD/gross t", "D")
        add("net_factor", c, r["nf"], "net t per gross t", "D")
        add("net_cost", c, r["net"], "USD/net t", "D")
    b = params("best_defensible")
    for name, q in (("as_is", b), ("free_contactor", dict(b, pond_usd_m2=0)),
                    ("free_contactor_no_registry", dict(b, pond_usd_m2=0))):
        for size in (1e4, 1e5, 1e6):
            if name.endswith("no_registry"):
                z = dict(q, site_t_yr=size, fee_eur_t=0)
                lo, hi = 0.01, 1e7
                for _ in range(200):
                    mid = math.sqrt(lo * hi)
                    if model(dict(z, ca_mmol_l=mid))["net"] > 5: lo = mid
                    else: hi = mid
                v = hi if hi < 9e6 else math.inf
            else:
                v = alk_needed(q, size)
            add(f"ca_needed_for_5usd_{name}", f"{int(size)} t/yr", v, "mmol/L", "D")
    add("floor_cost_infinite_alkalinity_10kt", "best_defensible", model(dict(b, ca_mmol_l=1e7))["net"], "USD/net t", "D")
    # one-at-a-time swing on the central case
    base = params("central")
    for k in P:
        lo = model(dict(base, **{k: P[k][2]}))["net"]
        add("central_net_cost_with_best_value_of", k, lo, "USD/net t", "D")
    return rows

LEDGER = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
          "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
          "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
          "source_keys", "tag"]

def write(name, header, rows):
    with open(name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header); w.writerows(rows)

# ---- added after the freeze: study figures and a reconciled set (frozen.csv is not touched)
def pump_capex(head, eff, avail, usd_kw):   # USD per (m3/yr) from USD per kW
    return usd_kw * (9.81 * head / 3.6 / 1000 / eff) / (8760 * avail)

PURO = ((2000, 10), (5000, 8), (10000, 7.75), (20000, 7.5), (30000, 7), (40000, 6.66), (50000, 6.33), (60000, 6),
        (70000, 5.5), (80000, 5), (90000, 4.5), (100000, 4), (125000, 3.5), (150000, 3.25), (175000, 3), (200000, 2.75),
        (250000, 2.5), (300000, 2.25), (350000, 2.2), (400000, 2.1), (450000, 2), (500000, 1.75), (600000, 1.5),
        (700000, 1.35), (800000, 1.2), (900000, 1.05), (1000000, 0.9))      # EUR per credit [S puro], read by the checker
def puro(size):
    return next(fee for lim, fee in PURO if size <= lim)

def reconciled():
    c = dict(params("central"), flux_g_m2_d=13.7, head_m=13, pond_usd_m2=1.92, upkeep=0.08, scaling_upkeep=0.08,
             pumps_usd_m3yr=pump_capex(13, 0.6, 0.85, 1500), grid_kg_kwh=0.35, baseline_frac=0.04,
             site_t_yr=5000, fixed_usd_yr=100000, fee_eur_t=puro(5000), evap_m_yr=0, constr_t_t=0.03)
    b = dict(params("best_defensible"), flux_g_m2_d=51.8, head_m=6, pond_usd_m2=0.5, upkeep=0.04,
             pumps_usd_m3yr=pump_capex(6, 0.7, 0.95, 1000), power_usd_kwh=0.03, baseline_frac=0.01,
             site_t_yr=50000, fixed_usd_yr=50000, fee_eur_t=puro(50000), closure=0.05)
    return c, b

def ca_for(p, target):
    if model(dict(p, ca_mmol_l=1e7))["net"] > target: return math.inf
    lo, hi = 0.01, 1e7
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if model(dict(p, ca_mmol_l=mid))["net"] > target: lo = mid
        else: hi = mid
    return hi

def recon_rows():
    c, b = reconciled()
    big = dict(b, site_t_yr=1e6, fixed_usd_yr=50000 * 20, fee_eur_t=puro(1e6))   # 1 Mt/y programme, 20 such sites
    ca20 = 20 * 0.75 / b["precip_frac"]                                      # study's 20 -> 5 mmol/L
    out = {"central": model(c)["net"], "best": model(b)["net"], "best_1Mt_fee": model(big)["net"],
           "best_study_drop": model(dict(b, ca_mmol_l=ca20))["net"],
           "ca5": ca_for(b, 5), "ca7": ca_for(b, 7.3), "ca10": ca_for(b, 10), "ca5_big": ca_for(big, 5),
           "central_nf": model(c)["nf"], "central_water": model(c)["m3"], "best_water": model(b)["m3"]}
    return out

def compare():
    r = recon_rows()
    with open("frozen.csv", newline="") as f:
        fz = {x["key"]: x["value"] for x in csv.DictReader(f)}
    rows = [
     ["central USD/net t", fz["net_central"], 102.3, fmt(r["central"]), "Blind central overbuilt: lined channel at 20 USD/m2 and pump-and-pipe capital about 20 times the study's; blind baseline taken as 40 % of uptake. Study better supported (irrigation cost read)."],
     ["favourable or best USD/net t", fz["net_best"], 7.3, fmt(r["best"]), "Same capital difference. Study uptake (34 kg/m2/y) is higher than the measured cascade supports (about 19); study fee and monitoring assume a 1 Mt/y programme."],
     ["same, 1 Mt/y programme fee", "", 7.3, fmt(r["best_1Mt_fee"]), "Puro fee and audit spread over 1 Mt/y."],
     ["central net factor", fz["nf_central"], 0.88, fmt(r["central_nf"]), "Blind used 20 m lift, 0.4 kg/kWh and a 40 % baseline."],
     ["central water m3 per gross t", fz["water_central"], 5700, fmt(r["central_water"]), "Study drop 5 to 1 mmol/L; blind 2.4 net. Consett medians 1.4 and 3.7 (study's reading; 3.7 also cited in Hobson 2017) favour the smaller drop. Checker: Howden alkalinity caps the drop at 2.6-3.3."],
     ["best water m3 per gross t", fz["water_best"], 1500, fmt(r["best_water"]), "Agree."],
     ["Ca mmol/L needed for 5 USD", fz["ca_for_5_free_contactor_1Mt"], "none reached", fmt(r["ca5"]), "Blind figure was with a free contactor at 1 Mt/y; lime saturation is about 20. Reconciled figure is at a 50 kt/y site."],
     ["Ca mmol/L needed for 5 USD, 1 Mt/y programme", "", "none reached", fmt(r["ca5_big"]), "Above saturation or unreachable."],
     ["Ca mmol/L needed for 7.3 USD (reconciled best)", "", 20, fmt(r["ca7"]), "Net precipitable Ca times 0.85; study asks 20 mmol/L at the outlet with 5 at the inlet."],
     ["Ca mmol/L needed for 10 USD (reconciled best)", "", "", fmt(r["ca10"]), ""],
     ["any case at or below 5 USD", fz["any_case_at_or_below_5"], "no (charged, published fee)", "no", "Agree."],
    ]
    write("comparison.csv", ["quantity", "blind_frozen", "study", "reconciled", "why"], rows)
    for k, v in r.items(): print("reconciled", k, fmt(v))

# ---- added by the independent checker (second AI session); writes check.csv
def mrv(size):
    """USD/gross t. Monitoring a + b/size through the ancillary note's low case (1.0 at 1 Mt, 3.5 at 0.1 Mt), plus Puro fee."""
    b = (3.5 - 1.0) / (1 / 0.1 - 1 / 1.0)
    return 1.0 - b + b / (size / 1e6) + puro(size) * EUR * 1.06

# drop: mmol/L calcite dropped per pass (= mmol/L CO2); up: kg CO2/m2/y incl. downtime; spread, drain: USD/m2; site, ha; per-ha labor and crust
CHECK = {
 "worst":   dict(drop=1.0, head=30, eff=0.6, pw=0.10, ef=0.5, up=2.0, spread=2.47, drain=3.0, om=0.15, kw=1500, fixed=200e3, ha=30, labor=800, crust=1200, oh=0.20, base=5, emb=0.04, mrv=17.0),
 "central": dict(drop=2.4, head=13, eff=0.7, pw=0.08, ef=0.35, up=5.0, spread=0.92, drain=1.0, om=0.08, kw=1200, fixed=100e3, ha=100, labor=268, crust=400, oh=0.15, base=2, emb=0.02, mrv=14.4),
 "favorable": dict(drop=15.0, head=6, eff=0.8, pw=0.03, ef=0.05, up=19.0, spread=0.30, drain=0.20, om=0.04, kw=1000, fixed=50e3, ha=300, labor=268, crust=200, oh=0.10, base=0.5, emb=0.01, mrv=mrv(1e5)),
}
def check(p):
    m3 = MOL_PER_T / p["drop"] if p["drop"] < 1e6 else 0.0      # drop in mmol/L = mol/m3
    kwh = m3 * 9.81 * p["head"] / 3600 / p["eff"]
    t = p["up"] * 10                                             # gross t/ha/y
    L = dict(power=kwh * p["pw"], pumps=kwh / (8760 * 0.85) * p["kw"] * (CRF + p["om"]),
             spreading=p["spread"] * 1e4 / t * (CRF + p["om"]), drain=p["drain"] * 1e4 / t * (CRF + p["om"]),
             site_staff=p["fixed"] / p["ha"] / t, labor=p["labor"] / t, crust=p["crust"] / t)
    L["overhead"] = p["oh"] * sum(L.values())
    L["mrv_and_fee"] = p["mrv"]
    nf = 1 - p["base"] / t - kwh * p["ef"] / 1000 - p["emb"]
    g = sum(L.values())
    return dict(m3=m3, kwh=kwh, lines=L, gross=g, nf=nf, net=g / nf if nf > 0 else math.inf)

def check_rows():
    out = []
    add = lambda q, c, v, u: out.append([q, c, fmt(v), u, "D"])
    for c, p in CHECK.items():
        r = check(p)
        for k, v in r["lines"].items(): add("line_" + k, c, v, "USD/gross t")
        for k, u in (("m3", "m3/gross t"), ("kwh", "kWh/gross t"), ("gross", "USD/gross t"), ("nf", "net t per gross t"), ("net", "USD/net t")):
            add(k, c, r[k], u)
    ce, fa = CHECK["central"], CHECK["favorable"]
    for n, q in (("central, uptake 8", dict(ce, up=8.0)), ("central, uptake 8 and drop 4 (study)", dict(ce, up=8.0, drop=4.0)),
                 ("central, uptake 3.2 (Dene)", dict(ce, up=3.2)), ("central, drop 1.4", dict(ce, drop=1.4)),
                 ("central, drop 15", dict(ce, drop=15.0)),
                 ("favorable, programme 0.4 Mt/y", dict(fa, mrv=mrv(4e5))), ("favorable, programme 1 Mt/y", dict(fa, mrv=mrv(1e6))),
                 ("favorable, uptake 34 (study), 0.1 Mt/y", dict(fa, up=34.0)), ("favorable, uptake 34, 0.4 Mt/y", dict(fa, up=34.0, mrv=mrv(4e5))),
                 ("favorable, spreading at read gravity-channel price 0.74", dict(fa, spread=0.74)),
                 ("favorable, column fails to 10 mmol/L (drop 5)", dict(fa, drop=5.0)),
                 ("favorable, unlimited alkalinity, 0.1 Mt/y", dict(fa, drop=1e9)),
                 ("favorable, unlimited alkalinity, 1 Mt/y", dict(fa, drop=1e9, mrv=mrv(1e6))),
                 ("favorable, unlimited alkalinity, uptake 34, 0.4 Mt/y", dict(fa, drop=1e9, up=34.0, mrv=mrv(4e5)))):
        add("net", n, check(q)["net"], "USD/net t")
    for s in (1e5, 4e5, 1e6): add("mrv_and_fee", f"{int(s)} t/y", mrv(s), "USD/gross t")
    for d in (0.6, 1.4, 2.4, 3.3, 3.7, 4, 15, 20, 21):
        v = MOL_PER_T / d
        add("water_at_drop", f"{d} mmol/L", v, "m3/t")
        add("energy_13m_70pct", f"{d} mmol/L", v * 9.81 * 13 / 3600 / 0.7, "kWh/t")
    for n, g in (("Howden 147, 80 % air", 147 * .8), ("Dene 31, 64 % air", 31 * .64), ("Hownsgill 5, 79 % air", 5 * .79),
                 ("Howden highest single 259, 80 % air", 259 * .8), ("Howden, Ca deposition 14.0 (Hobson), 80 % air", 14.0 * 100.09 / 40.08 * .8),
                 ("Howden, Ca deposition 48.2 (Hobson), 80 % air", 48.2 * 100.09 / 40.08 * .8),
                 ("Howden, Table 2 mass / Table 1 area", 13.0e6 / 525 / 365 * .8), ("Dene, Table 2 mass / Table 1 area", 17.6e6 / 2310 / 365 * .64)):
        add("uptake", n, g * 44.01 / 100.09 * 365 / 1000, "kg CO2/m2/y")
    for n, ca, alk, ohm in (("Howden 3CON6", 161.22, 264, 20.6), ("Howden 3CON7", 239.82, 332, 28.8)):
        add("calcium", n, ca / 40.08, "mmol/L"); add("calcite_limit_from_alkalinity", n, alk / 100.09, "mmol/L")
        add("CO2_still_to_absorb_from_hydroxide", n, ohm / 17.007 / 2, "mmol/L")
    b = model(params("central")); kw = b["kwh"] / (8760 * 0.85)
    add("blind_central_pump_capital", "implied", b["m3"] * 0.25 / kw, "USD/kW")
    add("gap_gross_ratio", "blind / study", b["gross"] / (102.3 * 0.88), "x")
    add("gap_net_factor_ratio", "study / blind", 0.88 / b["nf"], "x")
    return out

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    res = results()
    write("results.csv", ["quantity", "case", "value", "unit", "tag"], res)
    write("inputs.csv", ["input", *CASES, "unit", "tag", "basis"], [[k, *v] for k, v in P.items()])
    led = []
    best = model(params("best_defensible"))["net"]
    for c in CASES:
        r = model(params(c))
        miss = "site measurement; site engineering; land; sustained resupply of alkalinity; expert review"
        if r["net"] <= 5: miss = "PAPER CASE; " + miss
        led.append(["replication/leachate", c, "AI calculation", 2025, fmt(r["gross"]), fmt(r["nf"]), fmt(r["net"]),
                    fmt(best), "A", "" if c != "best_defensible" else "0.01",
                    "contactor and pumping capital; power; upkeep and scaling; water; staff, MRV, permit; registry fee; overhead; closure; baseline; power and construction emissions",
                    miss, "cubic metres pumped and contactor area per tonne",
                    "mayes2018; pullin2019; harpur; puro", "D"])
    for name, q in zip(("reconciled_central", "reconciled_best"), reconciled()):
        r = model(q)
        miss = "land; liner; surplus-water and metals treatment; sustained resupply of alkalinity; site measurement; expert review"
        if r["net"] <= 5: miss = "PAPER CASE; " + miss
        led.append(["replication/leachate", name, "AI calculation; set after reading the study", 2025, fmt(r["gross"]), fmt(r["nf"]), fmt(r["net"]),
                    fmt(model(reconciled()[1])["net"]), "A", "", "wetted-face spreading and toe drain; pumps; power; upkeep; staff, MRV, permit; registry fee; overhead; closure; baseline",
                    miss, "cubic metres pumped and wetted area per tonne", "mayes2018; puro; study", "D"])
    for name, p in CHECK.items():
        r = check(p)
        miss = "land; liner; surplus-water and metals treatment; make-up water; closure; sustained resupply of alkalinity; site measurement; expert review"
        if r["net"] <= 5: miss = "PAPER CASE; " + miss
        led.append(["replication/leachate", "checker_" + name, "AI calculation; independent check", 2025, fmt(r["gross"]), fmt(r["nf"]), fmt(r["net"]),
                    fmt(check(CHECK["favorable"])["net"]), "A", "0.1" if name == "favorable" else "", "power; pumps; spreading; toe drain; site staff; labor; crust breaking; overhead; MRV and registry fee; baseline",
                    miss, "alkalinity dropped per cubic metre; uptake per square metre", "mayes2018; bastianini2019; roadcap2005; gbcma; puro; study", "D"])
    write("check.csv", ["quantity", "case", "value", "unit", "tag"], check_rows())
    write("ledger.csv", LEDGER, led)
    compare()
    for row in res:
        if row[0] in ("net_cost", "gross_cost", "net_factor", "water_per_gross_t", "contactor_area_per_t_yr", "pump_energy_per_gross_t") or "ca_needed" in row[0] or "floor" in row[0] or "central_net" in row[0] or row[0].startswith("line_"):
            print(*row)

if __name__ == "__main__":
    main()
