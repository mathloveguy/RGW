"""Korea's rule for cancelling free allowances when a site's emissions fall.

Run: python3 -I cancellation.py   (standard library only; prints the calculated numbers in CANCELLATION.md)

All quantities are shares of the site's allocation A for the year (A = 1), unless stated.
  e    verified emissions / A                      R    recognised reductions / A
  k    allocation coefficient x adjustment coefficient (AAF x AF, at most 1)
  phi  share of the allocation given free (1 for trade-exposed sectors, 0.85 for other industry)
  CF   0, 0.5, 0.75 or 1, set by (e + R)
Annex 3 formula: cancelled = phi * CF * (1 - (e + R) * k)
Net position:    N = phi - cancelled - e
"""

PRICE = 29750      # won per allowance, early December 2026 (two search results: 4 December close, 7 December broker report)


def cf(x):
    return 0.0 if x > 0.85 else 0.5 if x > 0.75 else 0.75 if x > 0.50 else 1.0


def cancelled(e, R=0.0, k=1.0, phi=1.0):
    return phi * cf(e + R) * (1 - (e + R) * k)


def N(e, R=0.0, k=1.0, phi=1.0):
    return phi - cancelled(e, R, k, phi) - e


def graduated(e):
    """Alternative: each rate applies only to its own slice of the shortfall (k = phi = 1)."""
    s = 1 - e
    return (0.5 * max(0, min(s, 0.25) - 0.15) + 0.75 * max(0, min(s, 0.50) - 0.25)
            + max(0, s - 0.50))


H = 1e-9
print("1. Grandfathered site, cut not recognised, k = phi = 1")
print("   e      surplus  before cancel  marginal reward  average reward from e=1")
for e in (0.90, 0.86, 0.85, 0.80, 0.76, 0.75, 0.60, 0.51, 0.50, 0.30, 0.10):
    d = 1e-6
    m = round((N(e - d) - N(e)) / d, 4) + 0.0
    print(f"   {e:.2f}   {round(N(e), 6) + 0.0:6.4f}   {1-e:6.4f}        {m:5.2f}            {round(N(e)/(1-e), 6) + 0.0:.3f}")

print("2. Jump in cancelled allowances at each line, share of A")
for k, phi in ((1, 1), (0.96, 1), (1, 0.85), (0.96, 0.85)):
    j = [cancelled(t, 0, k, phi) - cancelled(t + H, 0, k, phi) for t in (0.85, 0.75, 0.50)]
    r = [1 - phi * c * k for c in (0.5, 0.75, 1.0)]
    print(f"   k={k} phi={phi}: jumps", [round(x, 4) for x in j], "marginal rewards", [round(x, 3) for x in r])
    top = N(0.85 + H, 0, k, phi)
    better = [i / 10000 for i in range(1, 8501) if N(i / 10000, 0, k, phi) > top + 1e-9]
    if better:
        gaps = f"ends above the pre-line position for e from {better[0]:.4f} to {better[-1]:.4f} ({len(better)/8500:.1%} of the range)"
    else:
        gaps = "never does better than just above 85%, at any depth of cut"
    print("      position just above 85%:", round(top, 4) + 0.0, "->", gaps)

print("3. Recognition: BAU e = 1, cut 0.30")
for share in (1.0, 0.5, 0.0):
    R = 0.30 * share
    print(f"   recognised {share:.0%}: surplus {N(0.70, R):.4f}, reward per tonne {N(0.70, R)/0.30:.3f}")

print("4. Mild output fall plus unrecognised efficiency")
e0, e1 = 0.90, 0.90 * 0.94
print(f"   output -10%: e={e0:.3f}, surplus {N(e0):.3f}; also 6% better intensity: e={e1:.3f}, surplus {N(e1):.3f}")

print("5. A 100,000-allowance site cutting from 86% to 84%")
dn = (N(0.84) - N(0.86)) * 1e5
print(f"   surplus changes by {dn:,.0f} allowances for 2,000 t cut ({dn/2000:.1f} per tonne), {dn*PRICE/1e6:,.0f} million won")
print(f"   jump at 85% alone: {0.075*1e5:,.0f} allowances, {0.075*1e5*PRICE/1e6:,.0f} million won")

print("6. Early project: baseline 2022-2024 emissions 80 of BAU 100, top-up 20, k = 1")
A = 100.0
print(f"   A = 80 + 20 = {A:.0f}; e = 0.80; cancelled if the early cut is not counted: {A*cancelled(0.80):.0f} of 20")
for k in (1.0, 0.96):
    print(f"   smallest early cut (share of BAU) that trips the test at k={k}: {1-0.85*k:.3f}")

print("7. Mirror at 115% (shares of expected emissions B; k = 1, all free)")


def cfup(x):
    return 0.0 if x < 1.15 else 0.5 if x < 1.25 else 0.75 if x < 1.50 else 1.0


def Nup(x, k=1.0):
    return k + k * cfup(x) * (x - 1) - x


for q, i in ((1.20, 1.00), (1.20, 0.95)):
    x = q * i
    print(f"   output {q:.2f}, intensity {i:.2f}: ratio {x:.2f}, extra {cfup(x)*(x-1):.3f}, net {Nup(x):.3f}")
for t, lo in ((1.15, 1.0), (1.25, 1.15), (1.50, 1.25)):
    print(f"   jump in extra allocation at {t}: {Nup(t) - Nup(t - H):.4f}; "
          f"below the line, worse off than at the line from {next(x/10000 for x in range(int(lo*10000), int(t*10000)) if Nup(x/10000) < Nup(t)-1e-9):.4f}")

print("8. One published case: 13,968 t recognised removed a planned cancellation of 19,438")
s, c = 13968, 19438
print(f"   {c/s:.2f} allowances kept per tonne recognised; without jumps the most is 1 (k = 1)")
for band, C in (("75-85%", 0.5), ("50-75%", 0.75), ("<=50%", 1.0)):
    gap = c / C                       # A - E when k = phi = 1
    lo_hi = {"75-85%": (0.15, 0.25), "50-75%": (0.25, 0.50), "<=50%": (0.50, 1.0)}[band]
    Amin, Amax = gap / lo_hi[1], gap / lo_hi[0]
    need = (gap - s) / 0.15           # A must exceed this for (e + R) > 0.85
    print(f"   if in band {band}: gap {gap:,.0f}, A {Amin:,.0f} to {Amax:,.0f}, needs A > {need:,.0f}:",
          "possible" if need < Amax else "impossible")
print(f"   six firms together: {50084/39477:.2f} per tonne")

print("9. Decree wording against annex wording, 100% band, e -> 0.5, k = 0.96")
print(f"   decree (A-E) x CF x k = {(1-0.5)*0.96:.3f}; annex A - E x k = {1-0.5*0.96:.3f}")

print("10. Fix A, graduated rates: cancelled share of A now and then (k = phi = 1)")
for e in (0.849, 0.80, 0.749, 0.60, 0.499, 0.20):
    print(f"   e={e}: now {cancelled(e):.3f}, graduated {graduated(e):.3f}")
g = [graduated(i / 100000) for i in range(100001)]
print("   largest step per 0.00001 of e:", round(max(abs(a - b) for a, b in zip(g, g[1:])), 6), "(continuous)")

print("11. Fix B, test on activity x baseline intensity: output -10%, intensity -6% ->",
      f"test value 0.90, cancelled {cancelled(0.90):.3f}, surplus {1-0.846:.3f}")

print("12. Size: 2,362.99 Mt / 5 x (1 - 0.77) =", round(2362.99 / 5 * 0.23, 0), "Mt a year")
print("    cancelled in 2024 as share of final allocation:", round(34.0 / 581.6 * 100, 1), "%")

print("13. Old rule (before 7 February 2025): whole gap cancelled at 50% or less, nothing above")
print(f"    one jump of {1-0.50:.2f} of A at 50%; the three jumps now add up to {0.075+0.0625+0.125:.4f}")

# self-checks against closed forms
assert abs((cancelled(0.85) - cancelled(0.85 + H)) - 0.075) < 1e-6
assert abs((cancelled(0.75) - cancelled(0.75 + H)) - 0.0625) < 1e-6
assert abs((cancelled(0.50) - cancelled(0.50 + H)) - 0.125) < 1e-6
for k in (0.80, 0.90, 0.96, 1.0):
    assert all(N(i / 1000, 0, k) < N(0.85 + H, 0, k) for i in range(1, 851))
for i in range(1, 100):            # full recognition: one allowance per tonne at BAU e = 1
    assert abs(N(1 - i / 100, i / 100) - i / 100) < 1e-12
print("checks passed")
