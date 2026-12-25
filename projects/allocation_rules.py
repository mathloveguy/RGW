"""One test for a free-allocation rule: what does a plant keep when it cuts a tonne?

Net position N(E) = A(E) - E, where A is free allowances and E is the plant's own
verified emissions at fixed output. The reward for cutting one tonne, in allowances,
is rho(E) = -dN/dE = 1 - dA/dE. This script evaluates rho by finite differences for
the rules described in ALLOCATION_RULES.md, prints the steps (notches) in N, and
tests the general bound on the average reward of a deep cut by random search.

Run: python3 -I allocation_rules.py      (no network, standard library only)
"""
import random

EPS = 1e-6


def rho(N, E):
    """Reward per tonne cut at emissions E: minus the slope of the net position."""
    return -(N(E + EPS) - N(E - EPS)) / (2 * EPS)


def avg_reward(N, E0, E1):
    """Average reward per tonne for a cut from E0 down to E1."""
    return (N(E1) - N(E0)) / (E0 - E1)


# ---------------------------------------------------------------- the rules
def benchmark(QBP):
    """Allowances = benchmark x output, fixed with respect to own emissions."""
    return lambda E: QBP - E


def equal_amount():
    """Allowances equal verified emissions (Chongqing non-CO2 gases; Mexico pilot)."""
    return lambda E: 0.0


def china_national(QBP, k=0.15, c=0.03):
    """A = E(1 + alpha), alpha = k(1 - r) held within +-c, r = E/(Q x balance value)."""
    def N(E):
        r = E / QBP
        alpha = max(-c, min(c, k * (1.0 - r)))
        return alpha * E
    return N


def percent_cap(QBP, c):
    """Benchmark x output, but allocation held between (1-c)E and (1+c)E."""
    def N(E):
        A = max((1 - c) * E, min((1 + c) * E, QBP))
        return A - E
    return N


def tonne_cap(QBP, K):
    """Benchmark x output, but surplus or shortfall counted only up to K tonnes."""
    return lambda E: max(-K, min(K, QBP - E))


def korea_cancel(A0):
    """Fixed past-emissions allocation A0; the whole gap is cancelled at 50/75/100%
    once emissions are at or below 85/75/50% of A0 (reductions not recognised)."""
    def N(E):
        s = E / A0
        if s > 0.85:
            kappa = 0.0
        elif s > 0.75:
            kappa = 0.5
        elif s > 0.50:
            kappa = 0.75
        else:
            kappa = 1.0
        return (1 - kappa) * (A0 - E)
    return N


def korea_marginal(A0):
    """Same rates applied only to the part of the gap beyond each line (the fix)."""
    def N(E):
        gap = A0 - E
        if gap <= 0:
            return gap
        keep = min(gap, 0.15 * A0)                               # no cancellation
        keep += 0.5 * max(0.0, min(gap, 0.25 * A0) - 0.15 * A0)   # 50% cancelled
        keep += 0.25 * max(0.0, min(gap, 0.50 * A0) - 0.25 * A0)  # 75% cancelled
        return keep                                               # beyond 50%: all cancelled
    return N


def weighted(QBP, lam):
    """A = (1 - lam) E + lam x benchmark x output."""
    return lambda E: lam * (QBP - E)


# ---------------------------------------------------------------- output
def line(label, values):
    print(f"{label:<58}" + "".join(f"{v:>8.3f}" for v in values))


print("Reward per tonne cut, rho = 1 - dA/dE (allowances per tonne)")
print("-" * 100)
QBP = 100.0
rs = [1.30, 1.10, 1.00, 0.90, 0.75, 0.50]
print(f"{'emissions as a multiple of benchmark x output':<58}" + "".join(f"{r:>8.2f}" for r in rs))
line("benchmark x output, or auction", [rho(benchmark(QBP), r * QBP) for r in rs])
line("equal amount (Chongqing N2O)", [rho(equal_amount(), r * QBP) for r in rs])
line("China national 2025-26, k=0.15, c=0.03", [rho(china_national(QBP), r * QBP) for r in rs])
line("benchmark held within +-20% of emissions", [rho(percent_cap(QBP, 0.20), r * QBP) for r in rs])
line("benchmark, surplus/shortfall capped at 15 (tonnes)", [rho(tonne_cap(QBP, 15.0), r * QBP) for r in rs])
line("weight 0.15 on a benchmark", [rho(weighted(QBP, 0.15), r * QBP) for r in rs])
line("weight 0.50 on a benchmark", [rho(weighted(QBP, 0.50), r * QBP) for r in rs])

print()
print("Korea, past-emissions site, reductions not recognised (allocation = 100)")
print("-" * 100)
A0 = 100.0
N = korea_cancel(A0)
Nf = korea_marginal(A0)
print(f"{'emissions':>10}{'surplus now':>14}{'reward now':>12}{'surplus, fix':>14}{'reward, fix':>13}")
for E in [95, 86, 85, 80, 76, 75, 60, 51, 50, 40]:
    print(f"{E:>10}{N(E):>14.2f}{rho(N, E - 1e-3):>12.2f}{Nf(E):>14.2f}{rho(Nf, E - 1e-3):>13.2f}")
for edge in (85.0, 75.0, 50.0):
    print(f"step in surplus at {edge:.0f}%: {N(edge + 1e-9) - N(edge):.2f} % of allocation")
best_below = max(N(e / 100.0) for e in range(0, 8501))
print(f"largest surplus anywhere at or below 85%: {best_below:.2f} (just above 85%: {N(85.0001):.2f})")
print("average reward for a cut from 100:  to 84: %.3f   to 60: %.3f   to 50: %.3f"
      % (avg_reward(N, 100, 84), avg_reward(N, 100, 60), avg_reward(N, 100, 50)))
print("same with the fix:                  to 84: %.3f   to 60: %.3f   to 50: %.3f"
      % (avg_reward(Nf, 100, 84), avg_reward(Nf, 100, 60), avg_reward(Nf, 100, 50)))

print()
print("The bound: if |N(E)| <= c E for every E, a cut of fraction f earns at most c(2-f)/f")
print("-" * 100)
c = 0.03
for f in (0.058, 0.10, 0.25, 0.50, 0.90):
    print(f"  f = {f:5.3f}: bound {c * (2 - f) / f:6.3f}")
for lam in (1.0, 0.5, 0.15):
    print(f"  a reward of {lam:4.2f} can hold only for cuts up to f = {2 * c / (lam + c):.3f}")

# The national rule attains the bound when the plant starts at alpha = -c and ends at +c.
Nn = china_national(QBP)
E0, E1 = 1.25 * QBP, 0.625 * QBP          # r = 1.25 -> 0.625, a cut of one half
print(f"  national rule, r 1.25 -> 0.625: {avg_reward(Nn, E0, E1):.3f} (bound {c * 1.5 / 0.5:.3f})")
print(f"  national rule, r 1.00 -> 0.50:  {avg_reward(Nn, QBP, 0.5 * QBP):.3f}")

# Random search: no rule with |N| <= cE can beat the bound, whatever its shape.
random.seed(1)
worst = -1.0
for _ in range(200000):
    E0 = random.uniform(1.0, 200.0)
    f = random.uniform(0.01, 0.99)
    E1 = E0 * (1 - f)
    N0 = random.uniform(-c * E0, c * E0)      # any admissible position before
    N1 = random.uniform(-c * E1, c * E1)      # and after the cut
    worst = max(worst, (N1 - N0) / (E0 - E1) - c * (2 - f) / f)
print(f"  random search, largest (average reward - bound): {worst:.2e}  (must be <= 0)")
assert worst <= 1e-12

# Tonne cap: average reward <= 2K / cut.
K = 0.1   # million tonnes (Chongqing's 100,000 t)
for cut in (1.0, 10.0, 80.0):
    print(f"  cap of 0.1 Mt on surplus and shortfall: a cut of {cut:4.0f} Mt earns at most {2 * K / cut:.4f} per tonne")

# Consistency checks used in the note.
assert abs(rho(china_national(QBP), QBP) - 0.15) < 1e-6
assert abs(rho(china_national(QBP), 0.9 * QBP) - 0.12) < 1e-6
assert abs(rho(china_national(QBP), 0.7 * QBP) + 0.03) < 1e-6
assert abs(avg_reward(Nn, QBP, 0.5 * QBP) - 0.03) < 1e-9
assert abs(N(85.0) - 7.5) < 1e-9 and abs(N(75.0) - 6.25) < 1e-9 and N(50.0) == 0.0
assert best_below <= 12.5 + 1e-9
print("\nall checks passed")
