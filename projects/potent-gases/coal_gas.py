#!/usr/bin/env python3
"""Numbers used in COAL_GAS.md. Run: python3 -I coal_gas.py (standard library only).

Sources of inputs
 [STD]  GB 21522-2024 (final standard)
 [EXP]  Drafting explanation of the July 2024 draft, sections 6.5, 9.1, 9.2
 [CCER] CCER-10-001-V01 (credit method)
 [INT]  Ministry-published interview on the method, 12 January 2025
 [SRCH] read only in search results
"""
MIN_YR = 525_600
RHO0 = 0.717        # kg CH4/m3 at 0 C, 101.325 kPa (the standard's reference state)
RHO20 = 0.67        # kg CH4/m3 at 20 C, used in [CCER]
G_AR6, G_FULL, G_CCER = 27.9, 29.8, 28.0


def tch4(q):
    """t CH4 a year for q m3/min of pure methane at the standard's reference state."""
    return q * MIN_YR * RHO0 / 1000


def irr(capex, net, years):
    lo, hi = -0.5, 5.0
    for _ in range(200):
        r = (lo + hi) / 2
        npv = -capex + sum(net / (1 + r) ** y for y in range(1, years + 1))
        lo, hi = (r, hi) if npv > 0 else (lo, r)
    return r


print("1. What one drainage system may vent for a whole year")
for q in (2, 5, 9, 10, 11):
    t = tch4(q)
    print(f"  {q:>4} m3/min: {t:6.0f} t CH4 = {t*G_AR6/1e3:6.1f} kt CO2e (27.9)"
          f" = {t*G_FULL/1e3:6.1f} kt (29.8)")

print("\n2. Rebuilding the ministry's 50 Mt [EXP 9.1]")
drained, share, half, used20 = 12.8, 0.42, 0.5, 5.74       # bn m3 (use: [INT])
band = drained * share
banned = band * half
print(f"  8-30% gas: {band:.2f} bn m3; half of it: {banned:.2f} bn m3 (document: 53.7 and 26.85 x 0.1)")
for rho, g, lab in ((RHO20, 28, "0.67 kg/m3, GWP 28"), (RHO0, 28, "0.717, GWP 28"),
                    (RHO0, G_AR6, "0.717, GWP 27.9"), (RHO0, G_FULL, "0.717, GWP 29.8")):
    print(f"    {banned*rho:.2f} Mt CH4 = {banned*rho*g:.1f} Mt CO2e  ({lab})")
gross = banned * RHO0 * G_AR6
u = used20 / drained
print(f"  average use of drained gas, 2020: {u:.1%}")
print(f"  net of average use: {gross*(1-u):.1f} Mt; net of the document's own 30% of mines: {gross*0.7:.1f} Mt")
print(f"  2030 version: {14.5*share*half:.2f} bn m3 (document: 30.6 x 0.1)")

print("\n3. Gas at 8-30% but under 10 m3/min, by the same 50% assumption")
print(f"  gross {gross:.1f} Mt CO2e; net of average use {gross*(1-u):.1f} Mt")
for small in (0.1, 0.25, 0.5):
    g = band * small * RHO0 * G_AR6
    print(f"    if {small:.0%} of the band is under 10 m3/min: gross {g:.1f} Mt, net of average use {g*(1-u):.1f} Mt")
print(f"  share of band that gives 5 Mt net of average use: {5/(band*RHO0*G_AR6*(1-u)):.1%}")
print(f"  net if only 35% of the band was already used (RMI, [SRCH]): {gross*(1-0.35):.1f} Mt")
print(f"  mean pure flow per gassy mine, all concentrations: {drained/MIN_YR*1e9/(840+719):.1f} m3/min"
      " (crude: not per system, not 8-30% only)")
print(f"  all unused drained gas, 2020: {(drained-used20)*RHO0*G_AR6:.0f} Mt CO2e")
n = banned * 1e9 / (10 * MIN_YR)
mines = 840 + 719
print(f"  most streams of 10 m3/min that {banned:.2f} bn m3 can fill: {n:.0f};"
      f" half of the {mines} gassy mines: {mines/2:.0f}")
print(f"  mines said to need new equipment: {mines*0.7*0.5:.0f} (document: about 550)")

print("\n4. Economics of engines by flow, scaled from [EXP 9.2]")
print("   5 m3/min per MW; 5.4 M yuan/MW; labour 0.48 M a year (held fixed); upkeep 0.9 M/MW;"
      " 5.25 GWh/MW; 0.4 yuan/kWh")
eng = {}
for q in (2, 3, 5, 7.5, 9, 10, 11):
    mw = q / 5
    capex, net = 5.4 * mw, 5250 * 0.4 / 1000 * mw - 0.48 - 0.9 * mw
    eng[q] = (capex, net)
    pb = f"{capex/net:5.1f} years" if net > 0.01 else "never"
    print(f"  {q:>4} m3/min: {mw:.1f} MW, capex {capex:5.2f} M, net {net:5.2f} M/yr, payback {pb}")
print("  Smallest flow for one engine, scaling 9.9 m3/min for 3 MW [EXP 6.5]:"
      f" 1 MW {9.9/3:.1f}, 0.5 MW {9.9/6:.2f} m3/min")
for q in (5, 9, 10):
    print(f"  return on engines at {q} m3/min over 15 years, before tax: {irr(*eng[q],15):.0%}")

print("\n5. Credit per tonne of methane fed to the oxidiser [CCER eqs 2, 13, 14]")
cr = G_CCER - 0.9 * 2.75 - G_CCER * 0.1
print(f"  {cr:.2f} t CO2e per t CH4, before power and heat")
P = 90.0       # yuan/t, [SRCH] daily averages 86-93 in November 2026
print(f"  at {P:.0f} yuan: {cr*P:.0f} yuan per t CH4 = {cr*P/G_AR6:.0f} yuan per t CO2e vented (27.9)")
for q in (9, 11):
    t = tch4(q)
    print(f"  {q} m3/min: {t:.0f} t CH4, {t*G_AR6/1e3:.0f} kt CO2e, credits {t*cr/1e3:.0f} kt"
          f" = {t*cr*P/1e6:.1f} M yuan/yr if eligible")
print("  Oxidiser example [INT]: capex 110 M, income 20.19 M, running cost 10.8 M, credits 0.18 Mt")
print(f"    capex per yearly tonne of credit: {110/0.18:.0f} yuan;"
      f" engines, 10 m3/min: {10.8e6/(tch4(10)*(G_CCER-2.75)):.0f} yuan per yearly t CO2e")
print(f"    credits at 100 yuan: {0.18*100:.0f} M a year on {20.19-10.8:.2f} M of operating margin")
for q in (9, 11):
    c, nt = eng[q]
    t = tch4(q) * (G_CCER - 2.75)
    print(f"  engines at {q} m3/min: net {nt:.2f} M yuan/yr = {nt*1e6/t:.0f} yuan per t CO2e avoided,"
          f" capex {c:.1f} M; annualised at 10% over 15 y:"
          f" {(nt-c*0.10/(1-1.10**-15))*1e6/t:+.0f} yuan per t")

ann15 = 0.10 / (1 - 1.10 ** -15)
c, _ = eng[10]
print(f"  price at which engines at 10 m3/min return 10% over 15 y: {(c*ann15+0.48+0.9*2)/10.5:.2f} yuan/kWh")
print("  11 m3/min diluted to 7.9% and sold as credits at 90 yuan (barred by the method), after 10% capital cost:")
cap = tch4(11) * cr / 1e6 * 110 / 0.18
net = tch4(11) * cr / 1e6 * (9.39 / 0.18 + 90)
print(f"    capex {cap:.0f} M, net {net:.1f} M/yr, after capital {net-cap*ann15:+.1f} M/yr;"
      f" engines {eng[11][1]-eng[11][0]*ann15:+.1f} M/yr")
print(f"  oxidiser example return over 15 y: no credits {irr(110,9.39,15):.0%}, credits at 100 yuan"
      f" {irr(110,27.39,15):.0%} (interview says 4.55% and about 10%)")

print("\n6. Steps in the rule")
for q, c1, c2 in ((11, .09, .079), (10, .09, .079), (3, .31, .299)):
    m = q / c1
    air = q / c2 - m
    print(f"  {q} m3/min at {c1:.0%} = {m:.1f} m3/min of mixture; {air:.1f} m3/min of air ({air/m:.0%}) brings it to {c2:.1%}")
