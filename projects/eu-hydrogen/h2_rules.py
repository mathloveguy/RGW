#!/usr/bin/env python3
"""Arithmetic behind README.md. Run: python3 -I h2_rules.py   (no network)

Optional recount of price hours from the two downloaded files:
  python3 -I h2_rules.py ember.zip RTMLZHBSPP_2025.csv
Tags: [R] read in the source; [S] read only in search results; [A] assumption;
[repo] from ../industrial-heat/marginal/DE_STROMNEV.md. Illustrations, not forecasts.
"""
import sys

KWH, LHV = 52.5, 120.0        # kWh and MJ per kg H2 [A]; 50-55 kWh tested below
COMP = 94.0                   # g CO2e/MJ, fossil comparator [R] 19515 annex, point 2
EUA = 73.43                   # EUR/t, 2025 [repo]
FOSSIL_KG = COMP * LHV / 1000 # kg CO2e per kg H2


def h2(g_per_kwh, kwh=KWH):
    return g_per_kwh * kwh / 1000


def old_thr(p):  return max(20.0, 0.36 * p)   # current Art 6, third paragraph [R]
def new_thr(p):  return 20.0 + 0.36 * p       # draft Art 4(1a) [R]


# non-carbon running cost EUR/MWh_el, t CO2/MWh_el [repo factors]; costs from fuel price / efficiency
PLANTS = {
    "lignite":   (12.0, 1.100),          # [A]
    "hard coal": (12.7 / 0.40, 0.870),   # 12.7 EUR/MWh_th [A]
    "gas CCGT":  (37.2 * 1.11 / 0.56, 0.385),  # THE 2025 37.2 EUR/MWh HHV [repo], 56% LHV [A]
}

# hours in 2025: <=0, <=max(20, .36P), <=20+.36P, at EUR 73.43 (Ember hourly file; UTC year)
HOURS = {"Germany": (647, 1229, 1468), "Netherlands": (650, 1209, 1451), "Poland": (352, 750, 926),
         "Italy": (10, 178, 264), "France": (735, 2550, 3731), "Spain": (800, 2497, 3408),
         "Sweden": (327, 3268, 5803), "Finland": (611, 5030, 6004)}
# Sweden and Italy are national series; the rule applies per bidding zone.
# ERCOT Houston hub REAL-TIME 2025 (15-min settlement prices averaged by hour), USD/MWh;
# USD per EUR -> hours <=EUR 20, of which >USD 0. The legal test is on the day-ahead price.
ERCOT_N, ERCOT = 8760, {1.05: (2134, 1986), 1.13: (2809, 2661), 1.18: (3284, 3136)}
# ERCOT Houston hub DAY-AHEAD 2025, USD/MWh: published summary only [R]
# github.com/YJDCB/ercot-houston-market-analysis, price_distribution_by_year.csv
DAM = dict(low=-0.10, p25=22.55, median=28.83, p75=39.79, p95=70.42)
TX_SHARE = 0.25               # day-ahead hours at or below EUR 20 = USD 22.60, from p25

# Table 5, draft 19515 annex, 2024, g CO2e/MJ electricity [R]
T5 = dict(Austria=35.5, Belgium=43.8, Bulgaria=84.4, Croatia=42.3, Cyprus=181.1, Czechia=117.1,
          Denmark=11.8, Estonia=77.2, Finland=10.1, France=11.4, Germany=92.8, Greece=90.8,
          Hungary=48.0, Ireland=81.1, Italy=73.5, Latvia=33.1, Lithuania=23.7, Luxembourg=61.7,
          Malta=107.0, Netherlands=73.1, Poland=164.7, Portugal=26.6, Romania=74.4, Slovakia=59.5,
          Slovenia=51.4, Spain=39.6, Sweden=2.8)
EU24 = 60.3


def recount(ember, ercot):
    import csv, io, zipfile
    z = zipfile.ZipFile(ember)
    for c in HOURS:
        p = [float(r["Price (EUR/MWhe)"]) for r in csv.DictReader(io.TextIOWrapper(z.open(c + ".csv")))
             if r["Datetime (UTC)"][:4] == "2025"]
        got = tuple(sum(x <= q for x in p) for q in (0, old_thr(EUA), new_thr(EUA)))
        print(c, len(p), got, "ok" if got == HOURS[c] else "DIFFERS")
    h = {}
    with open(ercot) as f:
        for r in csv.DictReader(f):
            if r["Settlement Point Name"] == "HB_HOUSTON":
                k = (r["Delivery Date"], r["Delivery Hour"], r["Repeated Hour Flag"])
                h.setdefault(k, []).append(float(r["Settlement Point Price"]))
    p = [sum(v) / len(v) for v in h.values()]
    for fx, want in ERCOT.items():
        got = (sum(x <= 20 * fx for x in p), sum(0 < x <= 20 * fx for x in p))
        print("ERCOT real-time", len(p), fx, got, "ok" if got == want else "DIFFERS")


def main():
    print(f"Fossil comparator {FOSSIL_KG:.2f} kg/kg; break-even grid factor {FOSSIL_KG/KWH*1000:.0f} g/kWh; "
          f"70% saving needs <= {0.3*FOSSIL_KG/KWH*1000:.1f} g/kWh")

    print("\n1. Price threshold, EUR/MWh")
    for p in (0, 20, EUA, 100, 150):
        s = ", ".join(f"{k} {f+e*p:.0f}" for k, (f, e) in PLANTS.items())
        print(f"  allowance {p:>6}: current {old_thr(p):5.1f}  draft {new_thr(p):5.1f}  | plant cost: {s}")
    for k, (f, e) in PLANTS.items():
        # threshold >= cost  <=>  20 + .36P >= f + eP  <=>  P <= (20-f)/(e-.36)
        x = (20 - f) / (e - 0.36)
        print(f"  {k}: covered by the threshold only if allowance <= {x:.1f} EUR/t" if x > 0
              else f"  {k}: never covered at any allowance price >= 0")
    print(f"  Gas price at which a 56% plant costs EUR 20 without carbon: {20*0.56:.1f} EUR/MWh LHV")
    for hh in (1.96, 3.52):       # Waha Jan-May 2025, Henry Hub 2025, USD/MMBtu [S]
        lo, hi = (hh * r / 1.13 for r in (6.4, 7.0))   # heat rate MMBtu/MWh, USD/EUR [A]
        print(f"  US gas at ${hh}/MMBtu: fuel cost {lo:.1f}-{hi:.1f} EUR/MWh against a threshold of 20 at zero carbon price")

    print("\n2. Qualifying hours, 2025")
    for c, (z, a, b) in HOURS.items():
        print(f"  {c:12s} <=0: {z:5d}  current band {a:5d}  draft band {b:5d}  (+{b-a}, {b/8760:.0%} of year)")
    for fx, (n, pos) in ERCOT.items():
        print(f"  ERCOT Houston REAL-TIME, USD/EUR {fx}: {n} of {ERCOT_N} ({n/ERCOT_N:.0%}) at or below EUR 20; {pos/n:.0%} above zero")

    print(f"  ERCOT Houston DAY-AHEAD, USD: {DAM}")
    for lim, why in ((20, "no carbon price"), (new_thr(EUA), "if the EU allowance price could be used")):
        print(f"    limit EUR {lim:.1f} = USD {lim*1.13:.2f} ({why})")

    print("\n3. Added emissions, kg CO2 per kg H2 (comparator 11.28); draft counts each as 0")
    for name, g in (("Germany, price <=0, domestic change per MWh of net load [repo]", 62),
                    ("Germany, EUR 0-50, same (imports counted as zero) [repo]", 160),
                    ("Germany, EUR 0-50, if all supplied by domestic fossil plant [repo]", 813),
                    ("Gas plant at the margin (385 g/kWh) [repo]", 385),
                    ("Texas fossil fleet, average hourly change [repo]", 514),
                    ("Method act fallback, 183 g/MJ [R]", 183 * 3.6)):
        v = h2(g)
        print(f"  {name:72s} {v:5.1f} ({h2(g,50):.1f}-{h2(g,55):.1f}); saving {1-v/FOSSIL_KG:+.0%}")

    print("\n4. The 18 and 61 g/MJ gates (average grid intensity, fuel g/MJ = grid / efficiency)")
    print(f"  break-even at 65% efficiency (LHV): 94 x 0.65 = {COMP*.65:.1f}; 70% saving: {.3*COMP*.65:.1f} g/MJ")
    for g in (18, EU24, 61, T5["Germany"], T5["Poland"]):
        for k in (50, KWH, 55):
            f = g * k * 3.6 / LHV
            print(f"  {g:6.1f} g/MJ at {k} kWh/kg -> {f:6.1f} g/MJ H2, saving {1-f/COMP:+.0%}", end=";")
        print()
    hi = sorted(c for c, v in T5.items() if v >= 61)
    print(f"  Member States at or above 61 in 2024: {len(hi)} of 27: {', '.join(hi)}")
    print(f"  EU value {EU24} is {1-EU24/61:.1%} below 61")

    print("\n5. Per GW and EU-wide, Mt CO2 a year (illustration)")
    def line(name, mt, kg):
        print(f"  {name:66s} {mt:.3f} Mt H2: added {mt*kg:5.1f}, replaced at most {mt*FOSSIL_KG:5.1f}, net {mt*(kg-FOSSIL_KG):+5.1f}")
    t = lambda gw, h: gw * h / KWH / 1000                      # Mt H2
    de = HOURS["Germany"][2]; tx = TX_SHARE * 8760
    line("Price rule, 4.2 GW [S] all in Germany, 160 g/kWh", t(4.2, de), h2(160))
    line("Price rule, same, 813 g/kWh (upper bound)", t(4.2, de), h2(813))
    line("Price rule, 1 GW in Texas, gas at margin", t(1, tx), h2(385))
    line("Existing plant diverted, 1 GW, 4000 h, gas replaces it", t(1, 4000), h2(385))
    for name, mt in (("4.2 GW committed [S], 4000 h [A]", t(4.2, 4000)), ("3.0 Mt demand estimate [S]", 3.0)):
        line(name + ", strict reading: 0 kg", mt, 0)
        for kg in (10, 30):      # Zeyen et al. as quoted by EDF Europe, Germany 2030, no temporal matching [S]
            line(name + f", lax reading: {kg} kg", mt, kg)

    print("\n6. Investment test for 'new' plant")
    for nb in (6000, 8000, 10000):   # USD/kW new nuclear: 6000 [S], others [A]
        print(f"  new build ${nb}/kW: 10% test ${nb*.1:.0f}, 30% test ${nb*.3:.0f}; life extension $500-1100/kW [S]")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        recount(*sys.argv[1:])
    main()
