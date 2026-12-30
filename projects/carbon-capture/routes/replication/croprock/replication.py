#!/usr/bin/env python3
"""Blind rebuild: crushed silicate rock on cropland. Standard library only.
Writes results.csv (rebuild as frozen), checked.csv, ledger.csv (checked figures) and comparison.csv.
Never writes frozen.csv. Tags: S read in a source, D derived, A assumed, U unverified."""
import csv, os

CASES = ("documented-worst", "central", "best-defensible")
# name: (worst, central, best, unit, tag, source keys / note)
IN = {
 "potential":   (0.27, 0.30, 0.32, "t CO2/t rock", "S", "mcbride2025 (34.48/126), li2024, beerling2024 (16.2/50)"),
 "f1":          (0.010, 0.10, 0.35, "share of potential after 1 y", "A", "worst ~mcbride2025 1.5 pct at 1.6 y; central below beerling2024; best below Lithos implied 64 pct"),
 "f10":         (0.06, 0.45, 0.70, "share after 10 y", "A", "no trial runs 10 y"),
 "f30":         (0.10, 0.70, 0.85, "share after 30 y", "A", "no trial runs 30 y"),
 "acid":        (0.50, 0.90, 0.95, "carbonic-acid factor", "A", "holden2024 mostly strong acids; beerling2024 -5.2 pct"),
 "soil":        (0.70, 0.85, 0.95, "cation retention/secondary minerals factor", "A", "not measured field to sea"),
 "river":       (0.85, 0.92, 0.97, "river degassing factor", "A", "beerling2025 qualitative"),
 "ocean":       (0.70, 0.85, 0.90, "ocean factor", "A", "beerling2025 outgassing 10-25 pct plus 5; kanzaki2023 ~0.9 (U)"),
 "rock":        (20.0, 14.0, 6.0, "USD/t gate (best: by-product fines)", "U", "usgs search snippet ~17.5 (page 403); beerling2020 US mining 6.99 (S)"),
 "grind":       (10.0, 5.0, 3.0, "USD/t incl mill capital and wear", "A", "li2024 power only 0.95 at 100 um, 5.81 at 10 um (S)"),
 "km":          (400, 100, 50, "km one way", "A", "beerling2020 US rail mean 473 km (S)"),
 "tkm":         (0.20, 0.13, 0.08, "USD per loaded t-km", "D", "ATRI 2.336 USD/mile (U) /1.609 x2 empty return /22 t = 0.132"),
 "spread":      (35.0, 16.0, 9.0, "USD/t", "S", "wisconsin2025 mean 31.71/short ton; beerling2020 15.18; iowa 8 (U)"),
 "farmer":      (3.0, 1.0, 0.0, "USD/t farmer/land access", "A", "before co-benefit revenue"),
 "overhead":    (0.20, 0.15, 0.10, "staff, overhead, insurance on direct", "A", ""),
 "mrv":         (150.0, 60.0, 15.0, "USD/net t incl verification, metals sampling", "A", "no disclosed cost opened"),
 "fee":         (15.0, 5.0, 2.0, "USD/net t registry", "A", ""),
 "e_quarry":    (8, 5, 4, "kg CO2/t rock mining and crushing", "A", ""),
 "e_grind":     (34.24, 5.60, 5.60, "kg CO2/t rock", "S", "li2024 national grid averages 10 um / 100 um"),
 "e_tkm":       (0.08, 0.062, 0.05, "kg CO2 per loaded t-km", "A", "diesel truck with empty return"),
 "e_spread":    (4, 3, 2, "kg CO2/t rock", "A", ""),
}

def v(name, i):
    return IN[name][i]

def disc_share(i, r):
    pts = [(0, 0.0), (1, v("f1", i)), (10, v("f10", i)), (30, v("f30", i))]
    total = 0.0
    for (a, fa), (b, fb) in zip(pts, pts[1:]):
        for t in range(a + 1, b + 1):
            total += (fb - fa) / (b - a) / (1 + r) ** t
    return total

def chain(i):
    return v("acid", i) * v("soil", i) * v("river", i) * v("ocean", i)

def emissions(i):
    return (v("e_quarry", i) + v("e_grind", i) + v("km", i) * v("e_tkm", i) + v("e_spread", i)) / 1000

def lines(i):
    d = {"rock": v("rock", i), "grinding": v("grind", i), "transport": v("km", i) * v("tkm", i),
         "spreading": v("spread", i), "farmer_access": v("farmer", i)}
    d["overhead"] = v("overhead", i) * sum(d.values())
    return d

def price(i, share, per_rock=None):
    """USD per net tonne; None when emissions exceed removal."""
    gross = v("potential", i) * share * chain(i)
    net = gross - emissions(i)
    cost = sum(lines(i).values()) if per_rock is None else per_rock
    if net <= 0:
        return None, gross, net
    return cost / net + v("mrv", i) + v("fee", i), gross, net

def fmt(x, n=1):
    return "no net removal" if x is None else f"{x:.{n}f}"

def write(name, rows):
    with open(name, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)

rows = [["quantity", "documented-worst", "central", "best-defensible", "unit", "tag", "sources_note"]]
for k, x in IN.items():
    rows.append([k, x[0], x[1], x[2], x[3], x[4], x[5]])
def add(q, vals, unit, tag="D", note=""):
    rows.append([q, *vals, unit, tag, note])
idx = range(3)
for k in ("rock", "grinding", "transport", "spreading", "farmer_access", "overhead"):
    add("cost_" + k, [f"{lines(i)[k]:.2f}" for i in idx], "USD/t rock")
add("cost_total_per_t_rock", [f"{sum(lines(i).values()):.2f}" for i in idx], "USD/t rock")
add("emissions", [f"{emissions(i):.4f}" for i in idx], "t CO2/t rock")
for H, share in (("1y", lambda i: v("f1", i)), ("10y", lambda i: v("f10", i)), ("30y", lambda i: v("f30", i))):
    add(f"net_per_t_rock_{H}", [f"{price(i, share(i))[2]:.4f}" for i in idx], "t/t")
    add(f"cost_per_net_t_undiscounted_{H}", [fmt(price(i, share(i))[0]) for i in idx], "USD/net t")
for r in (0.05, 0.075, 0.125):
    add(f"HEADLINE_cost_30y_charge_{r*100:g}pct" if r == 0.075 else f"cost_30y_charge_{r*100:g}pct",
        [fmt(price(i, disc_share(i, r))[0]) for i in idx], "USD/net t", note="removal discounted at the capital charge")
# scale, on 30-year undiscounted net per t rock (steady state)
nets = [price(i, v("f30", i))[2] for i in idx]
for mt in (1, 1000):
    add(f"rock_for_{mt}Mt_per_yr", [fmt(None if n <= 0 else mt / n, 1) for n in nets], "Mt rock/yr")
    add(f"land_for_{mt}Mt_per_yr_at_40t_ha", [fmt(None if n <= 0 else mt / n / 40, 3) for n in nets], "Mha treated/yr")
add("cost_with_cobenefit_30y_undisc", [fmt(price(i, v("f30", i), sum(lines(i).values()) - c)[0]) for i, c in zip(idx, (0, 5, 10))],
    "USD/net t", "A", "co-benefit 0/5/10 USD/t rock; NOT the test")
add("allowed_USD_per_t_rock_at_5_with_zero_mrv_fee", [fmt(None if n <= 0 else 5 * n, 2) for n in nets], "USD/t rock")
add("allowed_USD_per_t_rock_at_50_after_mrv_fee", [fmt(None if n <= 0 else max(0, 50 - v("mrv", i) - v("fee", i)) * n, 2) for i, n in zip(idx, nets)], "USD/t rock")
# one-at-a-time swing of central headline to worst/best value
base = price(1, disc_share(1, 0.075))[0]
for group in (("f1", "f10", "f30"), ("potential",), ("acid", "soil", "river", "ocean"), ("rock",), ("km", "tkm"), ("spread",), ("mrv",), ("grind",)):
    out = []
    for j in (0, 2):
        old = {k: IN[k] for k in group}
        for k in group:
            x = list(IN[k]); x[1] = x[j]; IN[k] = tuple(x)
        out.append(fmt(price(1, disc_share(1, 0.075))[0]))
        IN.update(old)
    add("swing_central_" + "+".join(group), [out[0], fmt(base), out[1]], "USD/net t", note="one group at worst / central / best")
# developer-claim cross-check: Lithos 2362 net credits from 15676.06 t basalt
add("lithos_net_per_t_rock_1y_claim", ["", "", f"{2362/15676.06:.3f}"], "t/t", "D", "carbonplan2026; developer claim, verified, not a measurement of export")
add("beerling2024_share_of_potential_4y", ["", f"{10.5/(4*16.2):.3f}", ""], "share", "D", "field cation loss, not stored carbon")
write("results.csv", rows)

# ---- Independent check, second AI session: corrected inputs. The rebuild above is left as frozen. ----
# river and ocean are merged into one factor, held in "ocean", with "river" set to 1.
CHK = {  # name: (central, best, tag, note)
 "river":  (1.0, 1.0, "D", "merged with ocean: beerling2025 says river and shallow-ocean losses are not necessarily additive"),
 "ocean":  (0.90, 0.95, "A", "river plus ocean; beerling2025 5 pct backflow (S). Its 10-25 pct is the rebound every removal route shares, not charged elsewhere in the study"),
 "tkm":    (0.10, 0.08, "D", "netl2024 35 USD/t over 250 miles = 0.087 in 2023 dollars"),
 "spread": (12.0, 9.0, "A", "between netl2024 6 and beerling2020 15.18, both S; published lime rates are for far lighter doses"),
 "mrv":    (25.0, 15.0, "A", "between this study's 1 Mt/y model (about 3) and its survey mean (about 55)"),
}
def with_inputs(over, fn):
    old = {k: IN[k] for k in over}
    IN.update(over)
    try:
        return fn()
    finally:
        IN.update(old)
def checked_inputs(**central):
    d = {k: (IN[k][0], c, b) for k, (c, b, _, _) in CHK.items()}
    for k, val in central.items():
        x = d.get(k, IN[k]); d[k] = (x[0], val, x[2])
    return d
# cumulative share of released alkalinity exported t years after release
LAG = {1: [(0, 0), (5, .25), (8, .50), (22, .75), (60, 1.0)],   # kanzaki2025 US cropland 5/8/22 y (S); tail A
       2: [(0, 0), (3, .50), (10, .90), (20, 1.0)]}              # kanzaki2025 Southeast 50 pct at 3 y (S); rest A
def lagged_share(i, r):
    pts = LAG[i]
    hold = sum((fb - fa) / (b - a) / (1 + r) ** t
               for (a, fa), (b, fb) in zip(pts, pts[1:]) for t in range(a + 1, b + 1))
    return disc_share(i, r) * hold
def summary(i, over):
    return with_inputs(over, lambda: (price(i, v("f30", i))[0], price(i, disc_share(i, 0.075))[0],
                                      price(i, lagged_share(i, 0.075))[0]))
base_in = checked_inputs()
cu, ct, cl = summary(1, base_in)
bu, bt, bl = summary(2, base_in)
# extrapolating the Illinois trial: 16 pct lost, grains aged 0.75-3.75 y, mean 2.25 y
import math
AGE, SH = 2.25, 0.16
fo = lambda t: 1 - (1 - SH) ** (t / AGE)
sq = lambda t: min(1.0, SH * math.sqrt(t / AGE))
chk = [["quantity", "value", "unit", "tag", "note"]]
def c(q, val, unit, tag, note=""):
    chk.append([q, val, unit, tag, note])
for k, (ce, be, tag, note) in CHK.items():
    c(f"input_{k}", f"{ce:g} / {be:g}", "central / best", tag, note)
c("illinois_first_order_share_10y_30y", f"{fo(10):.2f} / {fo(30):.2f}", "share", "D", "constant fractional rate; upper reading")
c("illinois_square_root_share_10y_30y", f"{sq(10):.2f} / {sq(30):.2f}", "share", "D", "rate slows as grains coat; lower reading")
for name, val in (("undiscounted", (cu, bu)), ("time_charged", (ct, bt)), ("time_charged_with_soil_lag", (cl, bl))):
    c("checked_" + name, " / ".join(fmt(x, 0) for x in val), "USD/net t central / best", "D")
per = lambda i, over: with_inputs(over, lambda: sum(lines(i).values()))
c("checked_cost_per_t_rock", f"{per(1, base_in):.1f} / {per(2, base_in):.1f}", "USD/t rock", "D")
c("checked_net_per_t_rock_30y", " / ".join(f"{with_inputs(base_in, lambda i=i: price(i, v('f30', i))[2]):.3f}" for i in (1, 2)), "t/t", "D")
def one(label, **kw):
    u, t, _ = summary(1, checked_inputs(**kw))
    c("central_if_" + label, f"{fmt(u, 0)} / {fmt(t, 0)}", "USD/net t undiscounted / time-charged", "D")
one("share_square_root", f1=sq(1), f10=sq(10), f30=sq(30))
one("share_first_order", f1=fo(1), f10=fo(10), f30=fo(30))
one("share_basalt_100um_model", f1=0.006, f10=0.06, f30=0.17)
one("half_lost_to_other_acids", acid=0.5)
one("spreading_16", spread=16.0)
one("rock_free_no_grinding", rock=0.0, grind=0.0)
one("monitoring_55", mrv=50.0)
c("high_trial_share_only", fmt(with_inputs(base_in, lambda: price(1, SH))[0], 0), "USD/net t", "D",
  "Illinois 16 pct counted and nothing after it; other trials show none")
c("cost_at_lithos_claimed_yield", f"{per(1, base_in)/(2362/15676.06) + 30:.0f}", "USD/net t", "D", "central cost per t rock at the 0.15 net t per t credited in one year; compare 362 average price")
free = with_inputs({**base_in, "rock": (0, 0, 0.0), "grind": (0, 0, 0.0), "spread": (0, 0, 6.0)}, lambda: price(2, v("f30", 2))[0])
c("paper_floor_free_fines", fmt(free, 0), "USD/net t undiscounted", "D", "best case plus fines free, no grinding, spreading 6; not defended at 1 Mt/y")
write("checked.csv", chk)

head = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
led = [head]
for i, name in enumerate(CASES):
    p, gross, net = with_inputs(base_in, lambda: price(i, v("f30", i)))
    led.append(["replication/croprock", name, "AI calculation on field, model and assumed inputs, checked", 2025,
        "" if p is None else fmt(p * net / gross),
        f"{net/gross:.2f}" if net > 0 else "", "" if p is None else fmt(p, 0), fmt(p, 0) if i == 2 else "",
        "A" if net > 0 else "", 1 if net > 0 else "",
        "rock; grinding; transport; spreading; farmer access; overhead; MRV; registry; emissions; undiscounted over 30 y",
        ("no net removal shown; " if net <= 0 else "") + "class A only if bicarbonate reaches the ocean (unmeasured); quoted MRV cost; metals limits" + ("" if net <= 0 else f"; time-charged {(ct, bt)[i-1]:.0f}, with soil lag {(cl, bl)[i-1]:.0f}"),
        "share of rock that weathers and can be proven", "beerling2024;beerling2025;netl2024;kanzaki2025;li2024;holden2024;mcbride2025", "D/A"])
write("ledger.csv", led)

S = [  # reconciled column = checked inputs. item, study, frozen key or None, frozen text, reconciled, why
 ("documented-worst USD/net t", "455", "worst_cost", "", "no net removal", "study takes the top of its field range; three null trials and a near-zero tropical one support no upper price"),
 ("central USD/net t, delay charged", "186.5", "central_cost", "", f"{ct:.0f}", "study: midpoint of a field range, no delay charge, no acid or ocean loss, spread 7, rock 5, monitoring 5.3"),
 ("central USD/net t, 30 y undiscounted", "186.5", "central_cost_undiscounted", "", f"{cu:.0f}", "same; study counts 20 years linear"),
 ("best USD/net t, delay charged", "130.3", "best_cost", "", f"{bt:.0f}", "study 130 comes from a national-model midpoint (108 in its older table, restated); modeled dissolution and different losses"),
 ("best USD/net t, 30 y undiscounted", "130.3", "best_cost_undiscounted", "", f"{bu:.0f}", "close"),
 ("lowest figure quoted anywhere, before MRV", "55", "best_cost_undiscounted", "", f"{bu:.0f}", "55 is the low end of 2020 national models with modeled weathering"),
 ("rock at gate USD/t", "5", "rock_price_central", "", "14", "study 5 is by-product fines bound; 14 is crushed stone (neither opened by me: USGS 403); by-product fines cannot be assumed at scale without a survey"),
 ("transport USD/t rock, 100 km", "5", "transport_central", "", "10", "study 0.05 per t-km is published (Strefler, old dollars); NETL 2024 implies 0.087; the rebuild used a search excerpt"),
 ("spreading USD/t", "7", "spread_central", "", "12", "study uses the lowest Kentucky charge; NETL 6, Beerling 15.18, Wisconsin mean 31.71 per short ton for light lime doses"),
 ("grinding USD/t", "2.8", "grind_central", "", "5", "study 2.8 is electricity only to 20 um; rebuild adds mill capital and wear (assumed); study cases mostly omit it"),
 ("MRV plus fees USD/net t", "5.3", "central_mrv_fee", "", "30", "5.3 is one survey answer, the same survey averages about 55; reconciled value assumed between"),
 ("5 USD reachable", "no", "reaches_5", "", "no", "agree; spreading alone exceeds it"),
 ("storage class", "A", "storage_class", "", "A conditional", "bicarbonate export to sea not measured"),
]
if os.path.exists("frozen.csv"):
    with open("frozen.csv", newline="") as f:
        fz = {r["key"]: r["value"] for r in csv.DictReader(f)}
    comp = [["item", "study", "replication_frozen", "reconciled", "differs_more_than_25pct", "why"]]
    for item, st, key, _, rec, why in S:
        b = fz[key]
        try:
            flag = "yes" if abs(float(st) - float(b)) > 0.25 * float(st) else "no"
        except ValueError:
            flag = "no" if st == b else "yes"
        comp.append([item, st, b, rec, flag, why])
    write("comparison.csv", comp)
for row in rows:
    if row[0].startswith(("HEAD", "cost", "net_", "swing", "rock_for", "land", "allow")):
        print(row[0], row[1], row[2], row[3])
for row in chk:
    print(*row[:3], sep=" | ")
