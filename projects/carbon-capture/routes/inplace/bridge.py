#!/usr/bin/env python3
"""Bridge between ../minerals/minerals.py and inplace.py for tilled slag and tilled brucite tailings.

Stdlib only, no network, reads no file: every constant is written below. Rewrites bridge.csv and
decomposition.csv. Tags: S opened source, D derived, A assumed, N sibling note, U unverified.
"""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- 1. The two central cases, as each script prints them. $/ha/y before overhead; t CO2/ha/y
CENTRAL = {
 "steel_slag": dict(
   minerals=dict(gross=40.010, net=40.010 * .97, passes=1.7600 * 93.01, fixed=200e3 / 1600 + 1000 / 1660 * 120 / 2, other=0, ovh=.15, fee=0),
   inplace=dict(gross=4.263, net=4.143, passes=186.0, fixed=241.25 + 250.0 + 19.32, other=100 + 50 + 15 + 33.33, ovh=.15, fee=25)),
 "brucite_tailings": dict(
   minerals=dict(gross=29.835, net=29.835 * .97, passes=3.4847 * 93.01, fixed=200e3 / 1660 + 1000 / 1660 * 120 / 2, other=0, ovh=.15, fee=0),
   inplace=dict(gross=3.189, net=3.019, passes=279.0, fixed=232.53 + 15.06 + 15.74, other=100 + 50 + 15 + 71.43, ovh=.15, fee=25)),
}
PRINTED = {"steel_slag": (9.626, 273.395), "brucite_tailings": (19.104, 321.683)}

def total(c):
    return (c["passes"] + c["fixed"] + c["other"]) * (1 + c["ovh"]) / c["net"] + c["fee"]

def decompose(route):
    """Swap one group at a time from minerals to inplace; the ratios multiply to the total ratio."""
    m, i = (CENTRAL[route][k] for k in ("minerals", "inplace"))
    groups = [("uptake (gross additional)", ("gross",)), ("pass cost per ha", ("passes",)),
              ("staff, site and sampling per ha", ("fixed",)), ("everything else (hazard, access, capital, closure, fuel CO2)", ("other", "nf")),
              ("registry fee", ("fee",))]
    def run(order):
        s = dict(m); s["nf"] = m["net"] / m["gross"]; t = dict(i); t["nf"] = i["net"] / i["gross"]
        val = lambda: total({**s, "net": s["gross"] * s["nf"]})
        out, prev = {}, val()
        for name, keys in order:
            for k in keys: s[k] = t[k]
            out[name] = val() / prev; prev = val()
        return out
    a, b = run(groups), run(groups[::-1])
    return [(n, a[n], b[n]) for n, _ in groups], total(m), total(i)

# ---------- 2. Brucite uptake law read off the Baptiste outdoor cells (company release, S)
# 37 kg cells, 12 cm, 1-2 % brucite. Churned: 2 g/kg in 24 d (daily), 5.8 in 83 d (then weekly), 3.7 kg/m2/y.
# Undisturbed and aerated: 1 g/kg in 24 d, 2.5 in 83 d.
AREAL = 3.7 * 83 / 365 / 5.8e-3               # kg tailings per m2 (D)
F83 = 2.5e-3 * AREAL * 10                     # t CO2/ha in the first 83 d, undisturbed
expo = lambda c24, c83: math.log(c83 / c24) / math.log(83 / 24)
Q = expo(1, 2.5)
def fresh(days, q, scale=1): return scale * F83 * (days / 83) ** q
def treated(n, q, scale=1): return n * fresh(365 / n, q, scale)            # t/ha/y, every pass resets the surface
def passive(age, q, scale=1): return fresh(365 * (age + 1), q, scale) - fresh(365 * age, q, scale)
CEIL = 2.0e-3 * AREAL * 10 / 24 * 365         # daily churning, 24 d, held all year

# ---------- 3. Fees
ISO = [(5e3, 30), (1e4, 25), (1.5e4, 20), (2.5e4, 15), (5e4, 10), (7.5e4, 8), (1e5, 7), (9e99, 6)]            # S isometric, includes verifier
PURO = [(1e4, 7.75), (2e4, 7.5), (3e4, 7), (4e4, 6.66), (5e4, 6.33), (6e4, 6), (7e4, 5.5), (8e4, 5), (9e4, 4.5), (9e99, 4)]
def fee(kind, q):
    if kind == "iso": return next(p for l, p in ISO if q < l)
    return 1.13 * next(p for l, p in PURO if q <= l) + 104e3 / q           # Puro plus an auditor (N)

# staff: two engineers, 386k. The Isometric fee pays the verifier; inplace.py counted it twice (490k) until its fix.
COST = {
 "worst":   dict(pas=230, staff=386e3, site=50e3, core=250, haz=500, access=400, cap=500, close=1500, ovh=.25, fuel=.12, fee="iso"),
 "central": dict(pas=207, staff=386e3, site=25e3, core=120, haz=100, access=50, cap=200, close=500, ovh=.15, fuel=.05, fee="iso"),
 "best":    dict(pas=53.7, staff=195e3, site=15e3, core=60, haz=0, access=0, cap=50, close=100, ovh=.10, fuel=.03, fee="puro"),
}
def price(k, area, sites, cores, n, years, gross, **over):
    c = {**COST[k], **over}; net = gross - n * c["fuel"] - .02
    if net <= 0: return None
    ha = n * c["pas"] + c["staff"] / area + c["site"] * sites / area + cores * c["core"] / years / area \
        + c["haz"] + c["access"] + .075 * c["cap"] + c["close"] / years
    return dict(usd=ha * (1 + c["ovh"]) / net + fee(c["fee"], net * area), n=n, years=years, net=net, per_ha=ha * (1 + c["ovh"]))

# Tailings: exponent, brucite %, surface age y, share of ideal gain kept when a field machine mixes
TAIL = {"worst": dict(q=.90, g=1.0, age=2, eff=.35), "central": dict(q=Q, g=2.0, age=2, eff=.5), "best": dict(q=.5, g=2.5, age=10, eff=1.0)}
def tailings(k, over=None, area=1660, **cost):
    t = {**TAIL[k], **(over or {})}; sc = math.sqrt(t["g"] / 1.5); best = None
    stock = t["g"] / 100 * .7546 * .85 * 1600 * .3 * 10                   # t CO2/ha in the top 0.30 m
    for n in (1, 2, 3, 4, 6, 8, 12, 18, 26, 52):
        p = passive(t["age"], t["q"], sc); up = min(treated(n, t["q"], sc), CEIL * sc)
        gain = .86 * t["eff"] * (up - p)                                  # .86: mean rate while half the stock is used (N minerals)
        if gain <= 0: continue
        years = max(1.0, min(15, .5 * stock / (p + gain)))
        r = price(k, area, 1, 1464, n, years, gain, **cost)               # 732 cores a round, two rounds (N)
        if r and (best is None or r["usd"] < best["usd"]): best = {**r, "gross": gain, "passive": p}
    return best

# Slag: no rate exists, so uptake is a stock divided by years. Tilled layer 0.3 m x 1700 kg/m3.
# worst: the layer gains only what Ravenscraig lumps did at the low end (9 kg/t) and takes 30 years.
# central: geometric middle of 18-107 kg/t (outdoor simulation) less 19 already taken; half collected in 10 y.
# best: all of 107 kg/t still available, half collected in 10 y, no baseline.
MASS = .3 * 1700 * 10
SLAG = {"worst": (MASS * 9e-3 / 30, 30, 2), "central": (MASS * (math.sqrt(18 * 107) - 19) * 1e-3 * .5 / 10, 10, 2),
        "best": (MASS * 107e-3 * .5 / 10, 10, 2)}
def slag(k, gross=None, **cost):
    g, y, n = SLAG[k]
    r = price(k, 1600, 10, 2904, n, y, gross or g, **cost)                # ten heaps; 1,452 cores a round, two rounds (N)
    return r and {**r, "gross": gross or g}

# ---------- 4. Side-by-side table
B = [r.split("|") for r in """\
steel_slag|reactive capacity, kg CO2/t|95 (30 % of 317)|minerals.py: share assumed, 317 Pullin 2019|A on S|60 (18-107)|Purdue abstract range|A on S|inplace|outdoor storage simulation gave 18-107; lumps took 9-29 in 30 y
steel_slag|stock reachable in tilled layer, t CO2/ha|not limited|no depletion test for slag|missing|306 (0.30 m)|inplace.py|D on A|inplace|at 40 t/ha/y the 306 t/ha is gone in under 8 years
steel_slag|uptake without treatment, t CO2/ha/y|0.1, constant|Consett drainage|D|1.6 mean, falling as square root of age (surface 20 y old)|front model|D on A|inplace|exposed slag does carbonate; Consett is capped
steel_slag|first-year uptake of fresh surface, t CO2/ha|35|front law, always moist, De 1.6e-6|D on A|14 (fresh, 0.6 moist), 1.9 on the aged surface|front law|D on A|neither|no uptake-against-time measurement exists
steel_slag|gain against pass frequency|square root, full mixing, x0.86|law|A|square root with half the ideal gain kept|law plus mixing share|A|inplace|clods and cement; untested in both
steel_slag|gross additional uptake, t CO2/ha/y|40.0|minerals.py|D on A|4.3|inplace.py|D on A|inplace|9-29 kg/t in 30 y over 0.3 m is 1.5-4.9 t/ha/y
steel_slag|share still additional at 100 y|100 % (not tested)|-|missing|100 %|100-year rule tested|D on A|inplace|does not bind in either
steel_slag|passes per year; cost per pass|1.76; $93/ha|2 x farm rate|A on S|2; $93/ha|2 x farm rate|A on S|dozer proxy|$185-230 for a low-ground-pressure dozer; a drained heap may carry a tractor
steel_slag|water|none, not listed|-|missing|none, listed as missing|-|missing|neither|0.6 moist share needs rain
steel_slag|project length, y|unlimited|-|missing|15|cheapest schedule|D|inplace|stock is finite
steel_slag|area, ha; t/y|1600; 62,000|ten Consett-size heaps|A|1600; 6,600|sixteen 100 ha sites|A|minerals for heap size|Consett is 160 ha; tonnage follows uptake
steel_slag|staff, $/y|200,000 for all fixed cost|assumed|A|386,000 (two engineers)|mrv note|A|inplace|the Isometric fee carries the verifier; an earlier double count of 104,000 is removed
steel_slag|site cost, $/y|0|-|missing|25,000 x 16|mrv note|A|inplace, ten sites|every site needs access, weather and records
steel_slag|sampling, $/ha/y|36 ($120 a sample, 0.6/ha, every 2 y)|Stubbs density, unopened|U/A|19 (1,452 cores a round)|spread from Consett|D on A|inplace|sized to the signal
steel_slag|hazard, access, capital, closure, $/ha/y|0|-|missing|198|assumed|A|inplace|required by the $5 test; amounts have no source
steel_slag|registry fee, $/t|0|-|missing|25|Isometric price list|S|inplace|required by the $5 test
steel_slag|overhead; net factor|15 %; 0.97|assumed|A|15 %; 0.97 on the gain (0.70 on gross uptake)|fuel; baseline|D on A|same|net-factor definitions differ, values agree
brucite_tailings|reactive capacity, kg CO2/t|56.6 (7.5 % brucite)|King City grade|S|15 (about 2-2.5 % brucite)|Mount Keith|D on S|inplace|7.5 % exists on 14 ha, not on 1,660
brucite_tailings|stock reachable in tilled layer, t CO2/ha|170 (half of 0.40 m), stated, not enforced|minerals.py|D|72 (0.30 m)|inplace.py|D|inplace|sets project length
brucite_tailings|uptake without treatment, t CO2/ha/y|10.3, constant|King City chamber|S|1.9 mean, falling (surface 2 y old)|reaction-diffusion model|D on A|minerals|Baptiste control and King City are 2-9 times above the in-place model
brucite_tailings|first-year uptake of fresh surface, t CO2/ha|25|front law, no reaction limit|D on A|8.5|front with reaction film|D on S|between|Baptiste control extrapolates to about 11 at 1-2 % brucite
brucite_tailings|gain against pass frequency|square root, full mixing|law|A|near linear uptake, half the ideal gain kept|rate fitted to churned cells|D on S|between|cells imply uptake as time to the 0.74, so passes to the 0.26
brucite_tailings|gross additional uptake, t CO2/ha/y|29.8|minerals.py|D on A|3.2|inplace.py|D on A|between, nearer inplace|see decomposition.csv
brucite_tailings|share still additional at 100 y|100 % (not tested)|-|missing|100 %|100-year rule tested|D on A|inplace|does not bind over short projects
brucite_tailings|passes per year; cost per pass|3.48; $93/ha|2 x farm rate|A on S|3; $93/ha|2 x farm rate|A on S|dozer proxy|soft tailings need low ground pressure: $185-230
brucite_tailings|water|none, not listed|-|missing|none, listed as missing|-|missing|neither|Mount Keith is a desert and no longer receives slurry
brucite_tailings|project length, y|unlimited|-|missing|7|cheapest schedule|D|inplace|half the brucite goes in a few years
brucite_tailings|area, ha; t/y|1660; 48,000|Mount Keith area, King City grade|A|1660; 5,000|Mount Keith|S area|inplace|one real site
brucite_tailings|staff, $/y|200,000 for all fixed cost|assumed|A|386,000|mrv note|A|inplace|as for slag
brucite_tailings|site cost, $/y|0|-|missing|25,000|mrv note|A|inplace|-
brucite_tailings|sampling, $/ha/y|36|Stubbs density, unopened|U/A|16 (732 cores a round)|spread from Consett|D on A|inplace|-
brucite_tailings|hazard, access, capital, closure, $/ha/y|0|-|missing|236|assumed|A|inplace|fibres and dust; amounts have no source
brucite_tailings|registry fee, $/t|0|-|missing|25|Isometric price list|S|inplace|-
brucite_tailings|overhead; net factor|15 %; 0.97|assumed|A|15 %; 0.95 on the gain (0.59 on gross uptake)|fuel; baseline|D on A|same|-""".splitlines()]

def main():
    with open(os.path.join(HERE, "bridge.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("route,input,minerals_value,minerals_source,minerals_tag,inplace_value,inplace_source,inplace_tag,better_supported,reason".split(","))
        assert all(len(r) == 10 for r in B), [r for r in B if len(r) != 10]
        w.writerows(B)
    rows = []
    for r in CENTRAL:
        d, lo, hi = decompose(r)
        assert abs(lo / PRINTED[r][0] - 1) < .005 and abs(hi / PRINTED[r][1] - 1) < .005, (lo, hi)
        print(f"\n{r}: minerals ${lo:.2f}, inplace ${hi:.1f}, ratio {hi/lo:.1f}")
        p = q = 1
        for n, a, b in d:
            p *= a; q *= b; print(f"  {n:62s} x{a:.2f}   (reverse order x{b:.2f})")
            rows.append([r, n, round(a, 3), round(b, 3)])
        rows.append([r, "product", round(p, 2), round(q, 2)]); rows.append([r, "printed ratio", round(PRINTED[r][1] / PRINTED[r][0], 2), ""])
    with open(os.path.join(HERE, "decomposition.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["route", "factor", "ratio_inplace_over_minerals", "same_in_reverse_order"]); w.writerows(rows)

    print(f"\nBaptiste: {AREAL:.0f} kg/m2; undisturbed first 83 d {F83:.2f} t/ha; time exponent {Q:.2f}"
          f" (rounding of '1 g/kg' to 0.5-1.5 spans {expo(1.5,2.5):.2f}-{expo(.5,2.5):.2f}); implied pass exponent {1-Q:.2f}")
    print(f"  phase 1, daily: extra {1/24:.3f} g/kg/d; phase 2, about weekly: extra {(3.8-1.5)/59:.3f} g/kg/d")
    print(f"  phase 2 churned rate {3.8e-3*AREAL*10/59*365:.0f} t/ha/y; law at 52 passes {treated(52,Q):.0f}; phase 1 {CEIL:.0f}; law daily {treated(365,Q):.0f}")
    print("  treated t/ha/y at 1/4/12/52 passes:", [round(treated(n, Q), 1) for n in (1, 4, 12, 52)], "passive at age 0/2/10/50 y:", [round(passive(a, Q), 1) for a in (0, 2, 10, 50)])
    s = math.sqrt(2.5 / 1.5); k = math.sqrt(7.5 / 1.5)
    print(f"  checks: Mount Keith, 2-4 fresh lifts/y {treated(2,Q,s):.0f}-{treated(4,Q,s):.0f} (measured 24), idle 2 y {passive(2,Q,s):.0f}; "
          f"King City at 10-50 y {passive(10,Q,k):.0f}-{passive(50,Q,k):.0f} (measured 10-13)")
    print(f"  daily-churn ceiling at 2.5 % brucite {CEIL*s:.0f} t/ha/y; usable brucite in 0.30 m {.025*.7546*.85*4800:.0f} t/ha")
    print(f"Slag: Ravenscraig 9-29 kg/t over the tilled 0.3 m in 30 y = {MASS*9e-3/30:.1f}-{MASS*29e-3/30:.1f} t/ha/y; Consett 3.6 % of 317 kg/t = {.036*317:.0f} kg/t")
    print(f"Woodsreef 27 and 1,330 g C/m2/y = {27*44/12/1000:.2f} and {1330*44/12/1000:.1f} kg CO2/m2/y")
    show = lambda z: "no net removal" if not z else f"${z['usd']:.0f}  (n {z['n']}, {z['years']:.1f} y, gross {z['gross']:.1f}, net {z['net']:.1f} t/ha/y, ${z['per_ha']:.0f}/ha/y)"
    print("\nRECONCILED, $/net t")
    for k in COST: print(f"  tailings {k:8s}", show(tailings(k))); print(f"  slag     {k:8s}", show(slag(k)))
    print("  tailings central, one change:", {n: (lambda z: z and round(z["usd"]))(tailings("central", o, **c)) for n, o, c in (
        ("mixing 1", {"eff": 1}, {}), ("exponent .5", {"q": .5}, {}), ("exponent .9", {"q": .9}, {}), ("brucite 7.5 %", {"g": 7.5}, {}), ("farm pass 54", {}, {"pas": 53.7}), ("pass 93", {}, {"pas": 93}), ("fixed staff 195k", {}, {"staff": 195e3}))})
    print("  slag central, one change:", {n: round(z["usd"]) for n, z in (("uptake 4.3", slag("central", 4.263)), ("uptake 20", slag("central", 20)), ("uptake 40", slag("central", 40)), ("farm pass 54", slag("central", pas=53.7)), ("staff 195k", slag("central", staff=195e3)))})
    print(f"  minerals uptake at central costs: tailings (29.8) ${price('central', 1660, 1, 1464, 3, 2.9, 29.835)['usd']:.0f}, slag (40.0) ${slag('central', 40.01)['usd']:.0f}")
    print("  best cases with central uptake: tailings", show(tailings("best", TAIL["central"])), "| slag", show(slag("best", SLAG["central"][0])))

if __name__ == "__main__":
    main()
