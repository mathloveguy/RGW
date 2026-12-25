"""Every calculated number in HFC23.md. Run: python3 -I hfc23.py (standard library only)."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "hfc23_reported.csv"), encoding="utf-8")))
num = lambda s: float(s) if s not in ("", "not published", "not obtained") else None

print("1. REPORTED TO THE OZONE TREATY (t, sum of parties, EU counted once)")
for y in range(2019, 2026):
    v = [num(r["emitted_t"]) for r in rows if r["year"] == str(y)
         and r["reporting_system"] == "Montreal Protocol Art. 7" and "(in EU)" not in r["party"]]
    v = [x for x in v if x is not None]
    print(f"   {y}: {sum(v):9.2f} t from {len(v)} parties")
eu = [num(r["emitted_t"]) for r in rows if r["year"] == "2022" and "(in EU)" in r["party"]
      and r["reporting_system"] == "Montreal Protocol Art. 7"]
print(f"   EU 2022: members sum to {sum(eu):.3f} t; published total 0.815 t")

print("\n2. CHINA")
G, E = 19200.0, 901.717              # generated and reported emitted, 2023, t
print(f"   reported emission / generation, 2023: {E/G:.1%}")
print(f"   20% of generation: {0.2*G:.0f} t = {0.2*G/E:.1f} times the reported emission")
GAP, TOP = 4700.0, 5600.0            # eastern China minus report; eastern China, t
print(f"   gap / generation: {GAP/G:.0%}; eastern China measured / generation: {TOP/G:.0%}")
print(f"   gap in CO2e: {GAP*14600/1e6:.0f} Mt at GWP 14,600; {GAP*12400/1e6:.0f} Mt at 12,400")
print(f"   under-reading of generation needed to hide 4.7 +/- 0.7 kt, disposal read right: "
      + ", ".join(f"{g/(G+g):.1%}" for g in (4000., 4700., 5400.)))
P24, P23 = 778000.0, 778000.0/1.028  # industry figure 2024 (+2.8%), search result only
INF = 0.79 * 1174751                 # China's share of generation x world HCFC-22 output
print(f"   HCFC-22 output: {P24/1e3:.0f} kt 2024 (industry), {P23/1e3:.0f} kt 2023 (derived), "
      f"{INF/1e3:.0f} kt 2023 (inferred from share of generation)")
print(f"   implied by-product rate 2023: {G/P23:.2%} and {G/INF:.2%}; "
      f"with the gap added: {(G+GAP)/P23:.2%} and {(G+GAP)/INF:.2%}")
quota = 149068 + 32779
feed = P24 - quota
print(f"   2024 quota for controlled uses {quota} t; feedstock output about {feed/1e3:.0f} kt")

print("\n3. PATHS, per 100 kt HCFC-22 (t HFC-23), by-product rate 2.4%, loss factor 1.015")
Q, R, LF = 100000.0, 0.024, 1.015
g = Q*LF*R
print(f"   generation: {g:.0f} t")
def path(name, t, scale=None):
    s = scale or (P24/Q, INF/Q)
    print(f"   {name}: {t:.0f} t per 100 kt; China {t*s[0]/1e3:.2f} to {t*s[1]/1e3:.2f} kt")
path("a. generation read 20% low, disposal right (share of true generation)", 0.2*g)
print(f"      same 20% bias on both: a true 5% emission ({0.05*g:.0f} t) is reported as {0.04*g:.0f} t")
w = (80000*0.026 + 20000*0.016)*LF
m = Q*LF*(0.026+0.016)/2
path("b. unweighted mean, lines of 80 kt at 2.6% and 20 kt at 1.6%", w-m)
print(f"      weighted {w:.0f} t, unweighted {m:.0f} t; swap the rates and the error is "
      f"{(80000*0.016+20000*0.026)*LF-m:.0f} t (over-count)")
chl = Q*119.5/86.5 + Q*R*119.5/70.0
one = 0.01*chl*70.0/119.5
path("c. mass balance, 1% error in chloroform", one)
print(f"      chloroform {chl:.0f} t; 1% = {0.01*chl:.0f} t; {one/(Q*R):.0%} of generation")
path("d. burner at 99% credited at a design 99.99% (breaches 6.2.2.3)", g*(0.9999-0.99))
print(f"      burner meeting 99.99%: {g*0.0001:.2f} t")
idle = g*0.01*0.9999
path("d2. gas passes the inlet meter of an idle burner for 1% of the time, credited at design rate", idle)
print(f"      undestroyed share of reported disposal needed to hide 4.7 kt: {GAP/(G-E):.0%}")
for r in (0.0004, 0.001, 0.0015):
    print(f"   e. TFE/HFP lines outside the boundary at {r:.2%}: {Q*r:.0f} t per 100 kt pyrolysed; "
          f"China {feed*r/1e3:.2f} kt")
print("   f. gas sold: 100% credited; China's 2024 production quota above 2,300 t")

print("\n4. DO THE UNWEIGHTED MEANS BIAS THE NATIONAL TOTAL? 11 producers, 2018 (TEAP 2023, Table 3.4)")
pl = [(207043.5, 4244.93), (91298.0, 2072.23), (101469.9, 2803.39), (39312.3, 1135.27),
      (34868.6, 890.6), (25750.2, 525.3), (37942.7, 724.7), (13977.2, 344.88),
      (24185.0, 496.37), (25551.5, 704.38), (9459.8, 210.0)]
q = sum(a for a, _ in pl); h = sum(b for _, b in pl)
um = sum(b/a for a, b in pl)/len(pl)
print(f"   totals {q:.1f} t and {h:.2f} t; weighted {h/q:.2%}, unweighted {um:.2%}; "
      f"plant rates {min(b/a for a,b in pl):.2%} to {max(b/a for a,b in pl):.2%}")

print("\n5. WORLD GAP, 2023 (kt)")
print(f"   eastern China excess 4.7 of 11.4-12.8: {4.7/12.8:.0%} to {4.7/11.4:.0%}")
print(f"   excess in CO2e: {4.7*14.6:.0f} +/- {0.7*14.6:.0f} Mt at GWP 14,600")
print(f"   seen by regional networks 6.1 of 14.2: {6.1/14.2:.0%}; unseen {14.2-6.1:.1f}")
print("\n6. PENALTY: 500,000 yuan at most for direct release; "
      f"per t CO2e on 100 t HFC-23: {500000/(100*14600):.2f} yuan")
