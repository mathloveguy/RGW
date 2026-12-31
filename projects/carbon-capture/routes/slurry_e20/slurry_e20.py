#!/usr/bin/env python3
"""Organic waste slurry injected in deep wells or salt caverns: expected cost (E20).

Standard library only, deterministic. Writes batches.csv, inputs.csv, results.csv,
threshold.csv, fees.csv, levers.csv, class_odds.csv, gap.csv, items.csv and ledger.csv next to this file.
Tags: [S] read in an opened source, [N] sibling note, [D] derived, [A] assumed, [U] unverified.
Money: 2025 USD. Carbon: t CO2 per wet tonne of waste unless stated.
"""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
C2CO2 = 44 / 12
BBL = 0.158987                      # m3
CPI = {2006: 201.592, 2009: 214.537, 2025: 321.943}   # [S] BLS CUUR0000SA0 (2025: 11 months)
F09, F06 = CPI[2025] / CPI[2009], CPI[2025] / CPI[2006]
CRF = 0.075                         # capital charge per year, the study convention
OVER = 1.10                         # overhead and insurance [A, as in the sweep]
STRUCT_TOTAL_09 = 6_020_710         # [S] Los Angeles second fee: fixed total, paid as 47 x $128,100


def sig(x, n=3):
    if x is None:
        return ""
    if isinstance(x, str):
        return x
    if math.isinf(x):
        return "no removal"
    if x == 0:
        return 0
    v = round(x, -int(math.floor(math.log10(abs(x)))) + n - 1)
    return int(v) if abs(v) >= 100 else v


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- measured batches
# [S] Isometric registry GHG entries, Great Plains (Hutchinson), calculation view.
# id, month, wet t, gross t CO2e, project emissions, counterfactual, net t, haul km
BATCHES = [
    ("rmv_1J80MQQBS1S0BABQ", "2024-08", 5.579, 1.183, .256, .179, .749, 91.73),
    ("rmv_1J9A6X73E1S01BZG", "2024-09", 14.043, 5.336, .414, 0, 4.922, 85.30),
    ("rmv_1JVDG8Q721S0JS1N", "2025-04", 15.540, 2.109, .437, 0, 1.673, 94.95),
    ("rmv_1K56PJMWE1S00GPH", "2025-08", 20.212, 3.921, .471, 0, 3.449, 82.08),
    ("rmv_1KKVT4MV11S0BC9W", "2026-02", 21.600, 9.609, .919, 0, 8.690, 183.46),
    ("rmv_1KV96BHK11S027ZK", "2026-05", 20.185, 8.053, 1.278, 0, 6.775, 249.45),
    ("rmv_1M0A9WK281S08ZRS", "2026-07", 24.539, 9.789, .547, 0, 9.242, 59.55),
    ("rmv_1M55G085M1S0BABA", "2026-09", 20.775, 9.400, .567, 0, 8.833, 82.08),
    ("rmv_1M55H2AC91S0NPHX", "2026-09", 17.164, 7.478, .527, 0, 6.952, 82.08),
    ("rmv_1M7QH1H1P1S061FT", "2026-11", 18.361, 7.951, .781, 0, 7.171, 209.21),
]
brows = []
for i, m, w, g, e, cf, net, km in BATCHES:
    brows.append([i, m, w, g, e, cf, net, km, sig(g / w), sig(g / w / C2CO2), sig(e / w), sig(net / w)])
tw = sum(b[2] for b in BATCHES)
pooled_g = sum(b[3] for b in BATCHES) / tw
pooled_e = sum(b[4] for b in BATCHES) / tw
pooled_n = sum(b[6] for b in BATCHES) / tw
brows.append(["pooled (10 entries found by search, not a random sample)", "", sig(tw, 4), "", "", "", "", "",
              sig(pooled_g), sig(pooled_g / C2CO2), sig(pooled_e), sig(pooled_n)])
brows.append(["project aggregate: 79,000 t removed from 230,000 t of waste [N sweep, AP]", "2023-08 to 2026-08",
              230000, "", "", "", 79000, "", "", "", "", sig(79000 / 230000)])
write("batches.csv", ["entry", "month", "wet_t", "gross_tco2e", "project_emissions_tco2e",
                      "counterfactual_tco2e", "net_tco2e", "haul_km", "gross_per_wet_t",
                      "carbon_fraction_wet", "emissions_per_wet_t", "net_per_wet_t"], brows)


# ---------------------------------------------------------------- distributions
def tri(lo, mode, hi):
    return ("tri", lo, mode, hi)


def draw(rng, d):
    _, lo, mode, hi = d
    return rng.triangular(lo, hi, mode) if hi > lo else mode


# Each input: (distribution, favourable end, tag, note). "favourable" is "lo" or "hi".
COMMON_CARBON = {
    "cf_stored": (tri(0.0, 0.05, 0.15), "lo", "A on S",
                  "share of injected carbon that would have stayed stored anyway; manure retention 12% at 18 y (Maillard and Angers)"),
    "gas_loss": (tri(0.0, 0.02, 0.12), "lo", "A", "share of injected carbon returned as gas or with brine"),
}
MRV_SMALL = (tri(8.3, 14.4, 31.0), "lo", "N", "monitoring and registry, $/net t at 100 kt/y (replication/ancillary)")
MRV_BIG = (tri(2.1, 6.0, 20.0), "lo", "N", "the same at 1 Mt/y")

KANSAS = dict(COMMON_CARBON, **{
    "gross": (tri(0.25, 0.37, 0.44), "hi", "D on S", "t CO2 per wet t; 10 registry entries 0.14-0.45, pooled 0.34; project 0.34 net"),
    "emis": (tri(0.022, 0.033, 0.063), "lo", "S", "project emissions per wet t, registry entries"),
    "haul_km": (tri(60, 110, 250), "lo", "S", "registry entries 60-249 km"),
    "haul_rate": (tri(0.132, 0.20, 0.336), "lo", "N", "$/t-km"),
    "prep": (tri(1.0, 3.0, 8.0), "lo", "A", "grinding and pumping power and wear, $/wet t (registry 7-15 kWh/t)"),
    "capital_m": (tri(6.0, 12.5, 20.0), "lo", "A on S", "surface plant, wells and caverns, $M (Los Angeles about $12.5M)"),
    "crew_m": (tri(1.0, 2.0, 3.5), "lo", "A on S", "staff and site operation, $M/y (Los Angeles contract $3.0M/y with equipment)"),
    "brine_m3": (tri(0.2, 0.6, 1.0), "lo", "A", "excess displaced brine to a disposal well, m3 per wet t"),
    "brine_usd": (tri(3.8, 10.0, 40.0), "lo", "N/U", "$/m3; salt water $3.8, industrial Class I up to $47-66 (search summary)"),
    "closure": (tri(0.3, 1.0, 3.0), "lo", "A", "cavern plugging and post-closure, $/wet t"),
    "mrv": MRV_SMALL,
})

LA = dict(COMMON_CARBON, **{
    "ts": (tri(0.22, 0.26, 0.30), "hi", "A", "solids in dewatered cake"),
    "c_ts": (tri(0.27, 0.33, 0.37), "hi", "S", "carbon share of solids (Kleinman appendix 0.30-0.37)"),
    "sludge": (tri(0.08, 0.17, 0.21), "hi", "D on S", "extra CO2 per t cake from the liquid sludge; contract counts 200,000 gal as 53.6 wet tons of cake"),
    "emis": (tri(0.01, 0.02, 0.05), "lo", "A", "pumping power and site emissions per t cake"),
    "short_t_day": (tri(90, 100, 110), "hi", "S", "cake per operating day (EPA: about 100)"),
    "days": (tri(250, 261, 300), "hi", "A", "operating days a year"),
    "fee_month_09": (tri(165e3, 165e3, 165e3), "lo", "S", "contract injection fee, 2009 $/month"),
    "struct_month_09": (tri(100975, 128100, 128100), "lo", "S", "second contract fee, 2009 $/month over 47 months: well upkeep, logging, EPA monitoring, modeling (recur), also a licence and third-well engineering (one-off); low end without tiltmeters"),
    "one_off": (tri(0.0, 0.25, 0.6), "hi", "A", "share of the second fee taken as licence and engineering (no split in the source); that share of $6,020,710 is capital, the rest recurs"),
    "capital_m": (tri(10.0, 12.5, 16.0), "lo", "S", "wells and city construction, $M ($7.9M in 2008; $12.5M in 2026 $)"),
    "extra_m": (tri(0.05, 0.2, 0.5), "lo", "A", "city power, water, site work and staff outside the contract, $M/y"),
    "mrv": MRV_SMALL,
})
LA_BIG = dict(LA, **{
    "short_t_day": (tri(200, 250, 250), "hi", "S", "contract's expanded case, 250 wet tons a day (never shown sustained)"),
    "fee_month_09": (tri(215e3, 215e3, 215e3), "lo", "S", "contract fee with second equipment set, 2009 $/month"),
    "sludge": (tri(0.04, 0.07, 0.10), "hi", "D on S", "220,000 gal a day, about 59 wet tons of cake equivalent, over 250 tons"),
})

PAPER = dict(COMMON_CARBON, **{
    "gross": (tri(0.33, 0.40, 0.45), "hi", "D on S", "thick feedlot manure, top of the registry entries"),
    "emis": (tri(0.012, 0.02, 0.035), "lo", "A on S", "short haul"),
    "haul_km": (tri(5, 20, 50), "lo", "A", "no documented site"),
    "haul_rate": (tri(0.132, 0.20, 0.336), "lo", "N", "$/t-km"),
    "prep": (tri(1.0, 3.0, 8.0), "lo", "A", "$/wet t"),
    "capital_m": (tri(40.0, 70.0, 150.0), "lo", "A", "surface plants and wells for 1 Mt/y, $M"),
    "crew_m": (tri(3.0, 5.0, 10.0), "lo", "A", "$M/y"),
    "brine_m3": (tri(0.2, 0.6, 1.0), "lo", "A", "m3 per wet t"),
    "brine_usd": (tri(3.8, 6.0, 20.0), "lo", "A on N", "$/m3, own disposal wells"),
    "cavern": (tri(3.0, 12.0, 30.0), "lo", "A", "new cavern space, $/wet t (no source)"),
    "closure": (tri(0.3, 1.0, 3.0), "lo", "A", "$/wet t"),
    "mrv": MRV_BIG,
})

# permit refusal and class acceptance weights [A]
DEPLOY = {
    "kansas": dict(spec=KANSAS, p_permit=0.95, p_class=0.50, wet=77_000, study=0.5e6,
                   name="Kansas salt caverns (Great Plains, operating), 77,000 wet t/y"),
    "la": dict(spec=LA, p_permit=0.85, p_class=0.70, wet=None, study=0.5e6,
               name="Los Angeles deep sandstone (TIRE, operating), about 100 short tons of cake a day"),
    "la_big": dict(spec=LA_BIG, p_permit=0.75, p_class=0.70, wet=None, study=0.5e6,
                   name="Los Angeles expanded to 250 short tons a day (priced in contract, never reached)"),
    "paper": dict(spec=PAPER, p_permit=0.60, p_class=0.55, wet=1_000_000, study=2e6,
                  name="PAPER CASE: thick manure into new caverns beside disposal wells, 1 Mt/y"),
}


def evaluate(key, v, recovery=0.0):
    """Yearly cost ($) and net tonnes if built and the storage is accepted. Also wet t, gross per t, items."""
    d = DEPLOY[key]
    if key.startswith("la"):
        wet = v["short_t_day"] * 0.907185 * v["days"]
        gross = v["ts"] * v["c_ts"] * C2CO2 + v["sludge"]
        items = {"contract injection fee": v["fee_month_09"] * 12 * F09,
                 "well and construction capital": v["capital_m"] * 1e6 * CRF,
                 "well upkeep and required monitoring (recurring part of second fee)": (1 - v["one_off"]) * v["struct_month_09"] * 12 * F09,
                 "licence and third-well engineering (one-off part of second fee), capital": v["one_off"] * STRUCT_TOTAL_09 * F09 * CRF,
                 "power, water and staff outside contract": v["extra_m"] * 1e6,
                 "haul (replaces a longer farm trip)": 0.0}
    else:
        wet, gross = d["wet"], v["gross"]
        items = {"collection and haul": wet * (1.31 + v["haul_km"] * v["haul_rate"]),
                 "preparation and pumping": wet * v["prep"],
                 "capital": v["capital_m"] * 1e6 * CRF,
                 "upkeep 4% of capital": v["capital_m"] * 1e6 * 0.04,
                 "staff and site operation": v["crew_m"] * 1e6,
                 "displaced brine disposal": wet * v["brine_m3"] * v["brine_usd"],
                 "new cavern space": wet * v.get("cavern", 0.0),
                 "plugging and post-closure": wet * v["closure"]}
    kept = 1 - v["gas_loss"] - recovery
    net = wet * (gross * (kept - v["cf_stored"]) - v["emis"])
    items["monitoring and registry"] = max(net, 0.0) * v["mrv"]
    items["overhead and insurance 10%"] = sum(items.values()) * (OVER - 1)
    return sum(items.values()), net, wet, gross, items


def point(key, which):
    spec = DEPLOY[key]["spec"]
    out = {}
    for n, (dist, fav, _, _) in spec.items():
        _, lo, mode, hi = dist
        if which == "central":
            out[n] = mode
        elif which == "best":
            out[n] = lo if fav == "lo" else hi
        else:
            out[n] = hi if fav == "lo" else lo
    return out


def per_t(cost, net):
    return cost / net if net > 0 else math.inf


results, samples = [], {}
header = ["deployment", "case", "usd_per_net_t", "p10", "median", "p90", "share_no_removal",
          "share_le_20", "share_le_50", "share_le_100", "net_t_per_yr", "net_per_wet_t", "tag"]
for key, d in DEPLOY.items():
    for which in ("worst", "central", "best"):
        v = point(key, which)
        cost, net, wet, _, _ = evaluate(key, v)
        label = {"worst": "documented-worst (permit granted, class accepted)",
                 "central": "central (class accepted)", "best": "best-defensible (class accepted)"}[which]
        results.append([d["name"], label, sig(per_t(cost, net)), "", "", "", "", "", "", "", sig(net), sig(net / wet), "D"])
    rng = random.Random(SEED)
    cs, ns, per, cs2, ns2 = [], [], [], [], []
    gap = dict(c=0.0, n=0.0, nf=0.0)       # all inputs averaged; then with containment failure
    stop_new, stop_old = 0.0, 0.0          # cost if class is learned before building, or before further running
    wet_sum = 0.0
    for _ in range(N):
        v = {n: draw(rng, spec[0]) for n, spec in d["spec"].items()}
        u_p, u_c, u_fail, u_rec = rng.random(), rng.random(), rng.random(), rng.random()
        rec_amt = rng.triangular(0.10, 0.40, 0.25)
        fail_amt = rng.triangular(0.2, 1.0, 0.5)
        recovery = rec_amt if (key.startswith("la") and u_rec < 0.20) else 0.0
        cost, net, wet, gross, _ = evaluate(key, v, recovery)
        gap["c"] += cost
        gap["n"] += max(net, 0.0)
        if u_fail < 0.05:                      # containment failure: part of the carbon is lost
            net -= wet * gross * fail_amt
        gap["nf"] += max(net, 0.0)
        refused, rejected = u_p >= d["p_permit"], u_c >= d["p_class"]
        idle = v["capital_m"] * 1e6 * CRF * OVER       # sunk capital still charged after stopping
        stop_new += d["study"] * CRF if refused or rejected else cost
        stop_old += d["study"] * CRF if refused else (idle if rejected else cost)
        if refused:                            # refused or withdrawn: only the study money is spent
            cost, net, class_net = d["study"] * CRF, 0.0, 0.0
        else:
            class_net = max(net, 0.0)          # storage counted at whatever class is shown
            net = max(net, 0.0) if u_c < d["p_class"] else 0.0
        cs.append(cost)
        ns.append(net)
        ns2.append(class_net)
        per.append(per_t(cost, net))
    per.sort()
    q = lambda f: per[min(N - 1, int(f * N))]
    share = lambda x: sum(1 for c in per if c <= x) / N
    exp = sum(cs) / sum(ns)
    exp_b = sum(cs) / sum(ns2)
    nt = sum(ns) / N
    e0, n0, *_ = evaluate(key, point(key, "central"))
    TEST = 5e6 * CRF                           # test price [A]; none published
    samples[key] = dict(central=e0 / n0, mean=gap["c"] / gap["n"], fail=gap["c"] / gap["nf"],
                        new0=stop_new / sum(ns), new5=(stop_new + N * TEST) / sum(ns),
                        old0=stop_old / sum(ns), old5=(stop_old + N * TEST) / sum(ns), exp=exp, exp_b=exp_b, p10=q(0.1), nt=nt)
    results.append([d["name"], "expected (E20), class A as ruled", sig(exp), sig(q(0.1)), sig(q(0.5)), sig(q(0.9)),
                    sig(sum(1 for x in ns if x <= 0) / N), sig(share(20)), sig(share(50)), sig(share(100)),
                    sig(nt), "", "D"])
    results.append([d["name"], "expected (E20) if any durability class were accepted", sig(exp_b), "", "", "", "", "",
                    "", "", sig(sum(ns2) / N), "", "D"])
write("results.csv", header, results)

# what separates the central from the expected figure, and what learning the class first would do
write("gap.csv", ["deployment", "step", "usd_per_net_t", "tag"],
      [[d["name"], t, sig(samples[k][f]), "D" if "5M" not in t else "D on A"] for k, d in DEPLOY.items() for t, f in (
          ("central: every input at its most likely value, class accepted", "central"),
          ("all inputs averaged over their ranges", "mean"),
          ("plus 5% containment failure, learned after building", "fail"),
          ("plus permit refusal (any class counted)", "exp_b"),
          ("plus class A not accepted, full cost still spent (headline expected)", "exp"),
          ("NOT HEADLINE: class settled before building, test free", "new0"),
          ("NOT HEADLINE: class settled before building, test $5M", "new5"),
          ("NOT HEADLINE: plant exists, running stops if class A is rejected, test free", "old0"),
          ("NOT HEADLINE: plant exists, running stops if class A is rejected, test $5M", "old5"))])
crow = []
for k, d in DEPLOY.items():
    q0 = 1 - d["p_class"]
    for t, f in (("half", 0.5), ("as used", 1.0), ("double", 2.0)):
        q1 = min(1.0, q0 * f)
        crow.append([d["name"], t, sig(q1), sig(samples[k]["exp_b"] / (1 - q1)) if q1 < 0.9999 else "no removal", "D"])
write("class_odds.csv", ["deployment", "weight_on_not_accepted", "probability_not_accepted", "expected_usd_per_net_t", "tag"], crow)

# itemised central cost
items_rows = []
for key, d in DEPLOY.items():
    cost, net, wet, gross, items = evaluate(key, point(key, "central"))
    for k, val in items.items():
        items_rows.append([d["name"], k, sig(val), sig(val / wet), sig(val / net), "D"])
    items_rows.append([d["name"], "TOTAL (class accepted)", sig(cost), sig(cost / wet), sig(cost / net), "D"])
write("items.csv", ["deployment", "line", "usd_per_yr", "usd_per_wet_t", "usd_per_net_t", "tag"], items_rows)

write("inputs.csv", ["deployment", "input", "low", "mode", "high", "favourable", "tag", "note"],
      [[k, n, s[0][1], s[0][2], s[0][3], s[1], s[2], s[3]] for k, d in DEPLOY.items() for n, s in d["spec"].items()]
      + [[k, "permit kept or granted (probability)", "", d["p_permit"], "", "", "A", ""] for k, d in DEPLOY.items()]
      + [[k, "class A accepted (probability)", "", d["p_class"], "", "", "A", ""] for k, d in DEPLOY.items()]
      + [["all", "containment failure (probability; share of a year's carbon lost 0.2-1.0)", "", 0.05, "", "", "A", ""],
         ["la, la_big", "methane later recovered and burned (probability; 0.10-0.40 of carbon)", "", 0.20, "", "", "A on S", ""]])

# ---------------------------------------------------------------- levers
lever_rows = []
for key in ("kansas", "la", "paper"):
    d = DEPLOY[key]
    base = point(key, "central")
    c0, n0, *_ = evaluate(key, base)
    found = []
    for n, (dist, fav, _, _) in d["spec"].items():
        v = dict(base)
        v[n] = dist[1] if fav == "lo" else dist[3]
        c, nn, *_ = evaluate(key, v)
        found.append([d["name"], n + " at its favourable end", sig(per_t(c0, n0)), sig(per_t(c, nn)), sig(per_t(c0, n0) - per_t(c, nn)), "D"])
    found.sort(key=lambda r: -float(r[4]))
    lever_rows += found
    if key == "kansas":
        for w in (150_000, 300_000):
            keep = d["wet"]
            d["wet"] = w
            c, nn, *_ = evaluate(key, base)
            d["wet"] = keep
            lever_rows.append([d["name"], f"{w} wet t/y through the same plant and crew (assumed possible)",
                               sig(per_t(c0, n0)), sig(per_t(c, nn)), sig(per_t(c0, n0) - per_t(c, nn)), "D on A"])
    s = samples[key]
    lever_rows.append([d["name"], "class A ruled certain (expected)", sig(s["exp"]), sig(s["exp"] * d["p_class"]),
                       sig(s["exp"] * (1 - d["p_class"])), "D"])
write("levers.csv", ["deployment", "change", "before_usd_per_net_t", "after_usd_per_net_t", "saving", "tag"], lever_rows)

# ---------------------------------------------------------------- threshold
thr = []
C_TS, CF, LOSS, EMIS = 0.35, 0.05, 0.02, 0.025
for ts in (0.10, 0.20, 0.30, 0.45):
    gross = ts * C_TS * C2CO2
    net = gross * (1 - CF - LOSS) - EMIS
    for scale, m in (("1 Mt/y", 6.0), ("100 kt/y", 14.4)):
        allow = [net * (x / OVER - m) for x in (20, 50, 100)]
        thr.append([ts, sig(gross), sig(net), scale, m] + [sig(a) if a > 0 else "none" for a in allow]
                   + [sig(net * (20 * 0.55 / OVER - m)) if 20 * 0.55 / OVER > m else "none", "D"])
write("threshold.csv", ["solids_fraction", "gross_tco2_per_wet_t", "net_per_wet_t", "scale", "mrv_usd_per_net_t",
                        "max_haul_plus_injection_usd_per_wet_t_for_20", "for_50", "for_100",
                        "for_expected_20_at_class_odds_0.55", "tag"], thr)

fees = [
    ["salt-water disposal well, liquid only, no solids", "USD/bbl", 0.50, 2.50, 2025, 1.0, "N (sweep: Mercer)"],
    ["Texas commercial salt cavern, oilfield muds, soils and sludges", "USD/bbl", 2.00, 15.00, 2006, F06, "S (Argonne 2006)"],
    ["Texas and Louisiana commercial slurry injection (Newpark)", "USD/bbl", 5.00, 10.50, 2006, F06, "S (Argonne 2006)"],
]
frows = [[n, u, lo, hi, yr, sig(lo * f / BBL), sig(hi * f / BBL), tag] for n, u, lo, hi, yr, f, tag in fees]
GAL, DAYS, ST = 3.785412e-3, 261, 0.907185
for label, fee, t, gal, eq in (("88 wet short tons and 200,000 gallons a day", 165e3, 88, 200e3, 53.6),
                               ("250 wet short tons and 220,000 gallons a day", 215e3, 250, 220e3, 53.6 * 1.1)):
    for part, f in (("injection fee", fee), ("both fees during the 47 months of the second", fee + 128100)):
        yr = f * 12 * F09
        for per, q in (("wet tonne of cake only", t * ST), ("wet tonne of cake plus sludge as cake equivalent", (t + eq) * ST),
                       ("m3 of slurry, cake taken as 1 t/m3", t * ST + gal * GAL)):
            frows.append([f"Los Angeles contract, {label}: {part} per {per}", "USD/month", f, f, 2009,
                          sig(yr / (q * DAYS)), sig(yr / (q * DAYS)), "D on S"])
write("fees.csv", ["service", "unit_read", "low_read", "high_read", "price_year", "low_2025_usd_per_m3_or_t",
                   "high_2025_usd_per_m3_or_t", "tag"], frows)

# ---------------------------------------------------------------- ledger
ROUTE = "organic waste slurry injected in deep wells (plant-captured carbon in waste; class as ruled)"
INCL = ("collection and haul (or none where a longer trip is replaced), preparation, wells or caverns as capital at 7.5%, "
        "operation, brine disposal, plugging, monitoring and registry, 10% overhead; no tipping fee or credit sales")
led = []


def row(variant, ec, key, cost, low, scale, missing, tag, netf=""):
    led.append([ROUTE, variant, ec, 2025, "", netf, cost, low, "unproven", scale, INCL, missing,
                "storage class unproven; fixed site costs over little carbon", "pdd;entries;la_contract;cao14;epa;argonne;sweep;ancillary", tag])


def net_factor(key, label):
    _, net, wet, gross, _ = evaluate(key, point(key, {"doc": "worst", "cen": "central", "bes": "best"}[label[:3]]))
    return sig(net / (wet * gross))


res = {(r[0], r[1]): r for r in results}
for key, d in DEPLOY.items():
    paper = "PAPER CASE: no documented site. " if key == "paper" else ""
    miss = paper + "no measured carbon balance; 1,000-year storage not shown; operator's real costs not published"
    s = samples[key]
    for label in ("documented-worst (permit granted, class accepted)", "central (class accepted)", "best-defensible (class accepted)"):
        r = res[(d["name"], label)]
        row(f"{label}: {d['name']}", "AI calculation", key, r[2], "", sig(r[10] / 1e6),
            miss + "; assumes the storage class is accepted", "D on S, N, A", net_factor(key, label))
    row(f"expected (E20): {d['name']}", "AI simulation, 200,000 draws", key, sig(s["exp"]), sig(s["p10"]),
        sig(s["nt"] / 1e6), miss, "D on S, N, A")
    row(f"expected (E20), any durability class counted: {d['name']}", "AI simulation, 200,000 draws", key,
        sig(s["exp_b"]), "", "", miss + "; NOT class A", "D on S, N, A")
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
                     "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
                     "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
                     "source_keys", "tag"], led)

for r in results:
    print(" | ".join(str(x) for x in r[:11]))
