#!/usr/bin/env python3
"""Char kept from a boiler already burning surplus residue (class B).

Standard library, seed 20261231, 200,000 draws. Writes results.csv, inputs.csv,
supply.csv and ledger.csv beside itself. AI desk model; nothing measured.
Tags: [S] read in a source, [D] derived, [A] assumed, [U] unverified.
"""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
N = 200_000
SEED = 20261231
CO2_PER_C = 44.0 / 12.0
GWP_CH4 = 29.8            # [A] 100-year, fossil-type value
EUR = 1.17                # [A] dollars per euro

# name: (low, mode, high, unit, tag, basis)
TRI = {
 "c_fuel":   (0.45, 0.47, 0.49, "t C per dry t fuel", "A", "bagasse and husk-free biomass carbon"),
 "persist":  (0.66, 0.76, 0.85, "share at 100 y", "S/A", "study's Woolf 76 % at 25 C; upper end Puro formula at H/Corg 0.1 gives 84 %"),
 "f0":       (0.005, 0.02, 0.05, "share of fuel C", "A", "carbon the boiler already leaves in ash that is dumped or spread (bagasse ash about 2-4 % of dry fuel at 20-60 % C)"),
 "cchar":    (0.20, 0.40, 0.60, "t C per dry t char-ash", "S", "bagasse fly ash about 20 % (Brazil mills) to 60 % (review); husk gasifier char 35 %"),
 "ch4":      (0.0, 3.0, 15.0, "kg CH4 per t dry char-ash", "A", "extra methane in starved-air running; not measured"),
 "water":    (0.20, 0.35, 0.50, "share of wet mass", "A", "quenched char"),
 "km":       (3.0, 8.0, 25.0, "km one way", "A", "to the mill's own or grower fields"),
 "tkm":      (0.15, 0.30, 0.60, "$ per wet t km", "A", "tractor or truck, empty return included"),
 "spread":   (2.0, 5.0, 12.0, "$ per wet t", "A", "loading and spreading with filter cake"),
 "surplus":  (0.02, 0.15, 0.30, "share of bagasse", "A", "bagasse the mill burns only to be rid of it, where there is any"),
 "labour":   (10e3, 30e3, 80e3, "$ per year", "A", "extra operators over a season"),
 "maint":    (0.02, 0.04, 0.06, "share of capital per year", "A", "upkeep"),
 "overhead": (0.01, 0.02, 0.04, "share of capital per year", "A", "insurance and overhead"),
 "lab":      (3e3, 8e3, 20e3, "$ per year", "A", "H/Corg and carbon analyses by batch"),
 "audit":    (10e3, 25e3, 60e3, "$ per year", "A", "third-party verification support and life-cycle report"),
 "mrvstaff": (8e3, 20e3, 50e3, "$ per year", "A", "weighbridge records, field records"),
 "dev":      (50e3, 120e3, 300e3, "$ once", "A", "trial burns, permit, registration"),
 "fuel_gj":  (1.5, 3.0, 6.0, "$ per GJ", "U", "bought replacement fuel; a Pakistan bagasse price seen only in a search summary implies 2-4"),
 "fuel_co2": (0.0, 0.03, 0.095, "t CO2 per GJ", "A", "0 for another surplus residue, 0.095 for coal"),
 "power":    (40.0, 66.0, 100.0, "$ per MWh", "S/A", "WSU 2019 TEA uses 66"),
 "grid":     (0.30, 0.70, 1.00, "t CO2 per MWh", "A", "grid replaced when export falls"),
 "eff":      (0.12, 0.20, 0.28, "MWh_e per MWh fuel", "S/A", "WSU: 0.8 MWh per dry t"),
}
# design-specific: share of fuel carbon kept as char, and capital
DESIGNS = {
 "retune": {  # existing grate run fuel-rich, ash-char quenched, dust control upgraded
   "f": (0.01, 0.025, 0.037), "capex": (0.3e6, 1.2e6, 3.5e6), "p_fail": 0.30},
 "addon": {   # pyrolyser or gasifier beside the boiler, gas fed to the furnace
   "f": (0.12, 0.20, 0.25), "capex": (4.0e6, 8.0e6, 13.0e6), "p_fail": 0.15},
}
P_NO_SURPLUS = 0.25   # [A] surplus turns out not to exist: char mode is not run
P_REFUSED = 0.08      # [A] permit refused after development spend
P_COSTLY = 0.15       # [A] granted with conditions costing extra capital
COSTLY_X = (0.3e6, 1.0e6, 2.5e6)
P_NOT_ADD = 0.05      # [A] registry finds no additional carbon
P_LATE = 1.0 / 3      # [A] a failure or missing surplus shows only after the plant is built

CANE = 750_000        # t cane a season: 5,000 t/day x 150 days [A]
BAG_DRY = 0.30 * 0.5  # dry t bagasse per t cane: 0.30 wet [S], half water [A]
FUEL_DRY = CANE * BAG_DRY
GJ_PER_TC_FUEL = 18.0 / 0.47
CAP_EXP = 0.6         # [A] capital grows with mill size to this power
ENERGY_RATIO = 32.8 / GJ_PER_TC_FUEL  # share of fuel energy lost per share of carbon kept

def mode(k): return TRI[k][1]

def puro_fee(corcs):
    """Puro fee page: flat 12,000 EUR to 1,000 credits, then per credit, plus 1,400 a year."""
    tiers = [(1000, None), (2000, 10.0), (5000, 8.0), (10000, 7.75), (20000, 7.5),
             (30000, 7.0), (40000, 6.66), (50000, 6.33), (100000, 4.5)]
    if corcs <= 0: return 1400 * EUR
    if corcs <= 1000: return (12000 + 1400) * EUR
    for top, rate in tiers[1:]:
        if corcs <= top: break
    return (rate * corcs + 1400) * EUR

def run_state(p, design, fuel=FUEL_DRY, fail=False, nosurplus=False, refused=False,
              costly=0.0, notadd=False, exporter=False, crf=0.075, fee=True, early=False,
              buys=False):
    """One project-year. Returns (cost $, net t CO2, parts)."""
    capex = (p["capex"] + costly) * (fuel / FUEL_DRY) ** CAP_EXP
    # staged build: a trial burn, surplus metering and the permit come before the capital
    if refused or (early and (fail or (nosurplus and not (exporter or buys)))):
        return p["dev"] * crf, 0.0, {}
    fixed_cap = (capex + p["dev"]) * crf
    if fail or (nosurplus and not (exporter or buys)):
        return fixed_cap, 0.0, {}
    f = p["f"]
    if not (exporter or buys):  # operator throttles char to the surplus it has
        f = min(f, p["surplus"] / ENERGY_RATIO)
    carbon = fuel * p["c_fuel"]
    kept = carbon * f
    added = max(kept - carbon * p["f0"], 0.0)
    char_dry = kept / p["cchar"]
    char_wet = char_dry / (1 - p["water"])
    haul = char_wet * (p["km"] * p["tkm"] + p["spread"])
    haul_co2 = char_wet * p["km"] * 0.15e-3
    ch4_co2 = char_dry * p["ch4"] / 1000 * GWP_CH4
    build_co2 = capex * 0.0003 / 15          # [A] 0.3 kg CO2 per $ of plant, 15 years
    energy_cost = energy_co2 = 0.0
    if exporter:
        mwh = added * GJ_PER_TC_FUEL * ENERGY_RATIO / 3.6 * p["eff"]
        energy_cost = mwh * p["power"]
        energy_co2 = mwh * p["grid"]
    if buys:   # no spare fuel: heat given up is replaced with bought fuel
        gj = added * GJ_PER_TC_FUEL * ENERGY_RATIO
        energy_cost, energy_co2 = gj * p["fuel_gj"], gj * p["fuel_co2"]
    gross = added * CO2_PER_C * p["persist"]
    if notadd: gross = 0.0
    net = gross - haul_co2 - ch4_co2 - build_co2 - energy_co2
    if nosurplus and not buys: net = 0.0
    mrv = p["lab"] + p["audit"] + p["mrvstaff"] + (puro_fee(max(net, 0)) if fee else 0.0)
    parts = {"capital": fixed_cap, "upkeep_overhead": capex * (p["maint"] + p["overhead"]),
             "labour": p["labour"], "haul_spread": haul, "mrv_registry": mrv,
             "forgone_power": energy_cost}
    return sum(parts.values()), net, parts

def values(design, pick):
    """pick: 'mode', 'best' or 'worst' for each input."""
    low_good = {"f0", "ch4", "water", "km", "tkm", "spread", "labour", "maint", "overhead",
                "lab", "audit", "mrvstaff", "dev", "fuel_gj", "fuel_co2", "power", "grid",
                "eff", "cchar_bad", "capex"}
    out = {}
    items = {k: v[:3] for k, v in TRI.items()}
    items.update({"f": DESIGNS[design]["f"], "capex": DESIGNS[design]["capex"]})
    for k, (lo, md, hi) in items.items():
        if pick == "mode": out[k] = md
        elif pick == "best": out[k] = lo if k in low_good else hi
        else: out[k] = hi if k in low_good else lo
    return out

def tri(rng, lo, md, hi): return rng.triangular(lo, hi, md)

def simulate(design, fuel=FUEL_DRY, exporter=False, crf=0.075, fee=True, proven=False, buys=False):
    rng = random.Random(SEED)
    d = DESIGNS[design]
    costs = nets = 0.0
    running = 0
    per = []
    for _ in range(N):
        p = {k: tri(rng, *v[:3]) for k, v in TRI.items()}
        p["f"] = tri(rng, *d["f"])
        p["capex"] = tri(rng, *d["capex"])
        u_fail, u_sur, u_perm, u_add = (rng.random() for _ in range(4))
        x = tri(rng, *COSTLY_X)
        kw = dict(fail=u_fail < d["p_fail"], nosurplus=u_sur < P_NO_SURPLUS,
                  refused=u_perm < P_REFUSED,
                  costly=x if P_REFUSED <= u_perm < P_REFUSED + P_COSTLY else 0.0,
                  notadd=u_add < P_NOT_ADD)
        kw["early"] = rng.random() >= P_LATE
        if proven:  # a trial has shown it works on a metered surplus, permit in hand
            kw.update(fail=False, nosurplus=False, refused=False)
        c, n, _p = run_state(p, design, fuel=fuel, exporter=exporter, crf=crf, fee=fee, buys=buys, **kw)
        costs += c; nets += n; running += n > 0
        per.append(c / n if n > 0 else math.inf)
    per.sort()
    q = lambda s: per[int(s * (N - 1))]
    share = lambda t: sum(1 for v in per if v <= t) / N
    return {"expected": costs / nets if nets > 0 else math.inf,
            "p10": q(0.10), "median": q(0.5), "p90": q(0.9),
            "tonnes": nets / N, "tonnes_running": nets / running if running and nets > 0 else 0,
            "no_removal": sum(1 for v in per if v == math.inf) / N,
            "le20": share(20), "le50": share(50), "le100": share(100)}

def r3(x):
    if x == math.inf: return "no removal"
    if x == 0: return 0
    v = round(x, 2 - int(math.floor(math.log10(abs(x)))))
    return int(v) if abs(v) >= 100 or v == int(v) else v

def point(design, pick, **kw):
    c, n, parts = run_state(values(design, pick), design, **kw)
    return (c / n if n > 0 else math.inf), n, parts, c

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def main():
    res, sims = [], {}
    def add(key, label, sim=None, cost=None, tonnes=None, note=""):
        if sim is not None:
            sims[key] = sim
            res.append([key, label, r3(sim["expected"]), r3(sim["p10"]), r3(sim["median"]),
                        r3(sim["p90"]), r3(sim["tonnes"]), r3(sim["no_removal"]),
                        r3(sim["le20"]), r3(sim["le50"]), r3(sim["le100"]), r3(sim["tonnes_running"]), note])
        else:
            res.append([key, label, r3(cost), "", "", "", r3(tonnes) if tonnes else 0,
                        "", "", "", "", "", note])
    for d in ("retune", "addon"):
        add(d + "_expected", "expected (E20), sugar mill, " + d, simulate(d))
        for pick, lab in (("worst", "all inputs adverse"), ("mode", "central"), ("best", "paper floor, every input at its good end")):
            c, n, parts, total = point(d, pick)
            add(d + "_" + lab, lab + ", " + d, cost=c, tonnes=n)
            if pick == "mode":
                for k, v in parts.items():
                    add(d + "_part_" + k, "central $ per net t: " + k, cost=v / n if v else 0, tonnes=n)
        c, n, parts, total = point(d, "mode", fuel=FUEL_DRY * 2.4)
        q = values(d, "mode"); q["f"] = DESIGNS[d]["f"][2]; q["surplus"] = TRI["surplus"][2]
        c, n, parts = run_state(q, d, fuel=FUEL_DRY * 2.4)
        add(d + "_best_defensible", "best-defensible (12,000 t/day mill, high char retention, other inputs central), " + d, cost=c / n, tonnes=n)
        add(d + "_proven", "expected (E20), trial passed and permit held, " + d, simulate(d, proven=True))
        add(d + "_nofee", "expected (E20), no registry fee, " + d, simulate(d, fee=False))
        add(d + "_crf5", "expected (E20), capital 5 %, " + d, simulate(d, crf=0.05))
        add(d + "_crf125", "expected (E20), capital 12.5 %, " + d, simulate(d, crf=0.125))
        add(d + "_annuity15", "expected (E20), 15-year annuity 11.33 %, " + d, simulate(d, crf=0.1133))
        add(d + "_exporter", "expected (E20), mill that sells power, " + d, simulate(d, exporter=True))
        c, n, parts, total = point(d, "mode", exporter=True)
        add(d + "_exporter_central", "central, mill that sells power, " + d, cost=c, tonnes=n)
        add(d + "_buysfuel", "expected (E20), no surplus: heat replaced with bought fuel, " + d, simulate(d, buys=True))
        c, n, parts, total = point(d, "mode", buys=True)
        add(d + "_buysfuel_central", "central, no surplus: heat replaced with bought fuel, " + d, cost=c, tonnes=n)
        add(d + "_small", "expected (E20), 2,000 t/day mill, " + d, simulate(d, fuel=FUEL_DRY * 0.4))
        add(d + "_big", "expected (E20), 12,000 t/day mill, " + d, simulate(d, fuel=FUEL_DRY * 2.4))
        for fr, lab in ((0.4, "small"), (2.4, "big")):
            c, n, parts, total = point(d, "mode", fuel=FUEL_DRY * fr)
            add(d + "_central_" + lab, "central, " + lab + " mill, " + d, cost=c, tonnes=n)
    add("rice_expected", "expected (E20), rice mill burning 8,000 t husk a year, retune",
        simulate("retune", fuel=8000 * 0.9))
    p = values("retune", "mode"); p["f"] = p["f0"]
    c, n, parts = run_state(p, "retune")
    add("existing_ash", "carbon the boiler already leaves in ash, merely moved",
        cost=c / n if n > 0 else math.inf, tonnes=max(n, 0),
        note="already stored in the baseline")
    write("results.csv", ["key", "case", "usd_per_net_t", "p10", "median", "p90",
                          "net_t_per_year", "share_no_removal", "share_le20", "share_le50",
                          "share_le100", "net_t_per_year_if_running", "note"], res)

    # swings: central case, one input from its low to its high end
    swings = []
    for d in ("retune", "addon"):
        base = point(d, "mode")[0]
        items = {k: v[:3] for k, v in TRI.items() if k not in ("fuel_gj", "fuel_co2", "power", "grid", "eff")}
        items.update({"f": DESIGNS[d]["f"], "capex": DESIGNS[d]["capex"]})
        for k, (lo, md, hi) in items.items():
            out = []
            for v in (lo, hi):
                q = values(d, "mode"); q[k] = v
                c, n, _ = run_state(q, d)
                out.append(c / n if n > 0 else math.inf)
            swings.append((abs(out[1] - out[0]), d, k, base, out[0], out[1]))
    swings.sort(key=lambda s: (s[1], -s[0]))
    inputs = [[k, v[0], v[1], v[2], v[3], v[4], v[5]] for k, v in TRI.items()]
    for d, v in DESIGNS.items():
        inputs.append(["f_" + d, *v["f"], "share of fuel C kept as char", "A", "retune: three Cuban grate boilers left about 1-4 % of fuel carbon in fly ash as air was cut (Zaragoza/Matanzas tests, Figure 2: 0.07-0.30 kg C per kg ash, 4 % ash); less air than tested made combustion stop. addon: WSU 15 % mass yield on wood is about 25 % of carbon"])
        inputs.append(["capex_" + d, *v["capex"], "$", "A", "addon: Pacific Biochar material says 6-10 million a plant (search summary, U)"])
        inputs.append(["p_fail_" + d, "", v["p_fail"], "", "probability", "A", "char mode does not work or cannot meet dust rule"])
    for k, v, b in (("p_no_surplus", P_NO_SURPLUS, "conventional mills often burn all bagasse for their own steam"),
                    ("p_refused", P_REFUSED, "permit"), ("p_costly", P_COSTLY, "permit with conditions"),
                    ("p_not_additional", P_NOT_ADD, "registry finds nothing additional"),
                    ("p_late", P_LATE, "share of failures and missing surplus found only after building")):
        inputs.append([k, "", v, "", "probability", "A", b])
    inputs.append(["costly_extra", *COSTLY_X, "$", "A", "extra capital under costly conditions"])
    inputs.append(["cane", "", CANE, "", "t per season", "A", "5,000 t/day, 150 days"])
    inputs.append(["fuel_dry", "", FUEL_DRY, "", "dry t bagasse per season", "D", "0.30 wet t per t cane [S], half water [A]"])
    for _s, d, k, base, lo, hi in swings:
        inputs.append(["swing_%s_%s" % (d, k), r3(lo), r3(base), r3(hi), "$ per net t at low, central, high input", "D", "one input moved, central case"])
    write("inputs.csv", ["input", "low", "mode", "high", "unit", "tag", "basis"], inputs)

    # supply: documented production, assumed disposal shares
    cane = 1.94e9
    pools = [("bagasse", cane * BAG_DRY, (0.03, 0.10, 0.20), "U cane 1.94 Gt; S 0.30 t/t; A share burned only to be rid of it"),
             ("rice husk (boiler mills)", 120e6 * 0.9, (0.0, 0.05, 0.15), "S 120 Mt husk; A share burned in boilers with no use for the heat"),
             ("sawmill, pulp, palm, coffee, nut residues", 100e6, (0.0, 0.05, 0.15), "A pool; no world figure found")]
    f_lo, f_mid, f_hi = 0.08, 0.14, 0.20
    sup, tot = [], [0.0, 0.0, 0.0]
    for name, dry, sh, basis in pools:
        vals = []
        for s, f, per_ in zip(sh, (f_lo, f_mid, f_hi), (0.70, 0.76, 0.82)):
            vals.append(dry * s * 0.47 * max(f - 0.02, 0) * CO2_PER_C * per_ / 1e6)
        tot = [a + b for a, b in zip(tot, vals)]
        sup.append([name, r3(dry / 1e6), sh[0], sh[1], sh[2], r3(vals[0]), r3(vals[1]), r3(vals[2]), basis])
    sup.append(["all pools, technical", "", "", "", "", r3(tot[0]), r3(tot[1]), r3(tot[2]), "D"])
    for lab, share in (("at the central cost (assumed half the pool in mills large enough)", 0.5),
                       ("at up to twice it (assumed four fifths)", 0.8)):
        sup.append([lab, "", "", "", "", r3(tot[0] * share), r3(tot[1] * share), r3(tot[2] * share), "A"])
    write("supply.csv", ["pool", "dry_Mt_per_year", "share_low", "share_central", "share_high",
                         "Mt_CO2_low", "Mt_CO2_central", "Mt_CO2_high", "basis"], sup)

    header = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
              "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
              "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
              "binding_constraint", "source_keys", "tag"]
    led = []
    route = "char kept from a boiler already burning surplus residue (class B)"
    inc = "capital at 7.5 %; staged trial before build; dev; upkeep; labour; haul and spreading; lab; audit; Puro fees; CH4, haul and construction CO2; baseline ash carbon; failure, surplus, permit and additionality chances"
    miss = "no documented mill or site; char yield and methane on bagasse unmeasured; black carbon and N2O not priced; class B only; health and crop effects"
    def row(variant, key, lowest, scale_t, note, tag="A"):
        cost = next(r[2] for r in res if r[0] == key)
        led.append([route, variant, "AI model, assumed inputs, published fees", 2025, "", "", cost, lowest,
                    "B", scale_t, inc, note + miss, "true surplus; char retained on a boiler; 100-year share",
                    "shackley2012,unido2025,petersen2014,puro_fees,puro2025,wsu2019,cuban_boilers", tag])
    for d, lab in (("retune", "retuned grate"), ("addon", "pyrolyser beside the boiler")):
        s = sims[d + "_expected"]
        row("expected (E20), 5,000 t/day mill, " + lab, d + "_expected", r3(s["p10"]),
            r3(max(s["tonnes"], 0) / 1e6), "no site; ")
        for k, v in (("all inputs adverse", d + "_all inputs adverse"), ("central", d + "_central"),
                     ("best-defensible", d + "_best_defensible"),
                     ("paper floor", d + "_paper floor, every input at its good end")):
            n = next(r[6] for r in res if r[0] == v)
            row(k + ", " + lab, v, "", r3(max(float(n), 0) / 1e6),
                "PAPER CASE: every input at its good end, no site; " if k == "paper floor" else "no site; ")
        s = sims[d + "_exporter"]
        row("expected (E20), mill that sells power, " + lab, d + "_exporter", r3(s["p10"]),
            r3(max(s["tonnes"], 0) / 1e6), "no site; ")
    write("ledger.csv", header, led)

    for r in res: print(",".join(str(v) for v in r[:12]))
    for r in sup: print(r[:8])
    for _s, d, k, base, lo, hi in swings:
        if _s > 3: print("swing", d, k, r3(base), r3(lo), r3(hi))

if __name__ == "__main__":
    main()
