#!/usr/bin/env python3
"""Arithmetic behind ALUMINIUM_PFC.md. Run: python3 -I aluminium_pfc.py"""
AR5 = (6630, 11100)          # GWP100 used by the guideline (CF4, C2F6)
AR6 = (7380, 12400)
# kg CF4 and kg C2F6 per t Al
GUIDE = (0.02, 0.0011)       # CETS-AG-04.01-V01-2024, clause 6.2.2.2
FILL2023 = (0.034, 0.0034)   # 2023 reporting instructions, recommended values
INVENTORY = (0.26e4*1000/3683e4, 0.03e4*1000/3683e4)  # 2018 national inventory, metals (0.26, 0.03 x10^4 t) / 36.83 Mt
IAI_MEDIAN = (0.100, 0.0046) # IAI median of the 27 smelters, search result
SURVEY = (0.161, 0.013)      # mean of the same survey (2008-2013), as used by Kim et al. 2021
ROW = (0.057, 0.0068)        # non-Chinese smelters, 2007-2019, as quoted by Kim et al. 2021
OUT = {2021: 38.5, 2024: 44.005, 2025: 45.016}   # Mt primary Al (2021 from memory, others search results)
CF4_CN, C2F6_CN = 8.3, 1.32  # Gg, China 2021, all sources, An et al. 2024
AL_SHARE = (0.76, 0.37)      # aluminium share, 2008-2019 mean, Kim et al. 2021
PRICE = 89.09                # yuan/t, 18 Dec 2026, search result
K, CAP = 0.15, 0.03          # alpha = 0.15 X, held at +/-0.03 when |X| >= 20%
ANODE = 1.47                 # t CO2/t Al, from memory

def tpt(f, g=AR5):           # t CO2e per t Al
    return (f[0]*g[0] + f[1]*g[1]) / 1000

print("PFC per tonne Al (t CO2e, AR5 / AR6) and at 2025 output (Mt, AR5)")
for n, f in (("guideline default", GUIDE), ("2023 recommended", FILL2023), ("2018 national inventory", INVENTORY),
             ("IAI median", IAI_MEDIAN), ("survey mean", SURVEY), ("outside China", ROW)):
    print(f"  {n:24s} CF4 {f[0]:.3f} kg/t  {tpt(f):.2f} / {tpt(f, AR6):.2f}   {OUT[2025]*tpt(f):5.1f} Mt"
          f"   {tpt(f)/tpt(GUIDE):.1f} x default")
print("Guideline national total, Mt:", {y: round(p*tpt(GUIDE), 1) for y, p in OUT.items()})
print("2018 inventory CF4 factor allowing for rounding: "
      f"{0.255e7/3683e4:.3f}-{0.265e7/3683e4:.3f}; 2017 inventory {0.23e7/3329e4:.3f} kg/t")

print("\nAtmosphere, China 2021")
for g, n in ((AR5, "AR5"), (AR6, "AR6")):
    tot = (CF4_CN*g[0] + C2F6_CN*g[1]) / 1000
    al = (CF4_CN*AL_SHARE[0]*g[0] + C2F6_CN*AL_SHARE[1]*g[1]) / 1000
    print(f"  {n}: all sources {tot:.0f} Mt; with Kim's mean shares, aluminium {al:.0f} Mt; guideline {OUT[2021]*tpt(GUIDE, g):.1f} Mt")
print(f"  guideline CF4 is {OUT[2021]*GUIDE[0]/CF4_CN:.0%} of China's CF4")
print("  Kim et al.: aluminium CF4 up 42% = 1.6 Gg between 2012-14 and 2017-19, so the later share is "
      f"about {(1.6/0.42+1.6)/6.61:.0%} of 6.61 Gg")
print("  Own two-source split of the 2021 totals (aluminium C2F6/CF4 = ra, electronics = re):")
for ra in (0.055, 0.081, 0.10):
    print(f"    ra {ra:.3f}: " + ", ".join(
        f"re {re} -> {(C2F6_CN-re*CF4_CN)/(ra-re)/CF4_CN:.0%}" for re in (0.2, 0.3, 0.4, 0.6)))
lo, hi = 8.3*0.76*0.60, 8.9*0.85   # low: other inversions ~24% lower, 60% share; high: upper 68% bound, 85% share
for n, c in (("low", lo), ("high", hi)):
    print(f"  {n}: {c:.1f} Gg CF4 = {c/OUT[2021]:.2f} kg/t; with C2F6/CF4 = 0.081, "
          f"{c*(AR5[0]+0.081*AR5[1])/1000:.0f} Mt = {c*(AR5[0]+0.081*AR5[1])/1000/(OUT[2021]*tpt(GUIDE)):.0f} x guideline")

print("\nIllustrative cut at 2025 output, down to the average outside China:")
for n, f in (("from the inventory factor", INVENTORY), ("from the survey mean", SURVEY)):
    print(f"  {n}: {OUT[2025]*(tpt(f)-tpt(ROW)):.0f} Mt CO2e a year")

# --- allocation ---------------------------------------------------------------
def alpha(e, B):
    x = 1 - e/B
    return CAP if x >= 0.2 else (-CAP if x <= -0.2 else K*x)

def balance(q, e):           # B such that total allowances = total emissions
    a, b = min(e)*0.5, max(e)*2
    for _ in range(200):
        m = (a+b)/2
        if sum(qi*ei*alpha(ei, m) for qi, ei in zip(q, e)) < 0: a = m
        else: b = m
    return (a+b)/2

print("\nReward for cutting 1 t CO2e if PFCs were measured (balance value held fixed)")
print("  A - E = q e alpha(e/B); inside the band d/de = 0.15(1 - 2e/B), so the reward is 0.15(2e/B - 1)")
for r in (0.7, 0.81, 0.9, 1.0, 1.1, 1.19, 1.3):
    h = 1e-6
    m = ((r-h)*alpha(r-h, 1) - (r+h)*alpha(r+h, 1)) / (2*h)
    print(f"    intensity {r:.2f} x balance: {m:+.2f} t = {m*PRICE:+.1f} yuan")
q = [1.0]*50; e = [2.2 + 0.016*i for i in range(50)]
def net(e, i):
    B = balance(q, e); return q[i]*e[i]*alpha(e[i], B)
d = 1e-3; i = 25; e2 = e[:]; e2[i] -= d
print(f"  Balance value recalculated, one smelter with 2% of output: {(net(e2, i)-net(e, i))/d:+.3f} t per t")
e3 = [x*0.9 for x in e]; B3 = balance(q, e3)
print(f"  All smelters cut 10%: total surplus {sum(a*b*alpha(b, B3) for a, b in zip(q, e3)):+.6f} t (zero by construction)")
B = ANODE + tpt(SURVEY)
print(f"  If the average PFC were {tpt(SURVEY):.2f} t, balance about {B:.2f} t/t; the 20% band is +/-{0.2*B:.2f} t/t; "
      f"a smelter at 0.26 t PFC has X = {1-(ANODE+0.26)/B:.0%} (past the cap)")
