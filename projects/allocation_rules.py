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


def chongqing(QBP, K=100_000.0, c=0.20):
    """Surplus or shortfall counted only up to the smaller of K tonnes and c x emissions."""
    def N(E):
        lim = min(K, c * E)
        return max(-lim, min(lim, QBP - E))
    return N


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
print("Chongqing limits (tonnes): rho beyond the limit depends on which limit binds")
print("-" * 100)
for label, QBP_t, E, want in (("small firm, short (20% binds)", 100e3, 200e3, 0.2),
                              ("small firm, surplus (20% binds)", 300e3, 200e3, -0.2),
                              ("large firm, short (100,000 t binds)", 1e6, 2e6, 0.0),
                              ("large firm, surplus (100,000 t binds)", 3e6, 2e6, 0.0)):
    got = (chongqing(QBP_t)(E - 1) - chongqing(QBP_t)(E + 1)) / 2
    line(label, [got])
    assert abs(got - want) < 1e-6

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

# Sharpness: the straight line through E* = 2 E_lo E_hi / (E_lo + E_hi) pays c(2-f)/f on every
# tonne of [E_lo, E_hi] and touches both limits at the ends.
E_lo, E_hi = 0.8 * QBP, 1.2 * QBP
f = 1 - E_lo / E_hi
lam = c * (2 - f) / f
E_star = 2 * E_lo * E_hi / (E_lo + E_hi)
lin = lambda E: lam * (E_star - E)
assert abs(lam - 0.15) < 1e-12
assert abs(lin(E_lo) - c * E_lo) < 1e-9 and abs(lin(E_hi) + c * E_hi) < 1e-9
assert all(abs(lin(E_lo + i * (E_hi - E_lo) / 1000)) <= c * (E_lo + i * (E_hi - E_lo) / 1000) + 1e-9
           for i in range(1001))
print(f"  best uniform reward for plants within +-20% of the balance value: {lam:.3f} "
      f"(pivot at {E_star / QBP:.2f} of it); the present rule pays "
      f"{rho(Nn, 0.8 * QBP + 1e-3):.2f} to {rho(Nn, 1.2 * QBP - 1e-3):.2f}")

# Emission-weighted mean of rho when the balance value makes total allowances equal total
# emissions and every plant is inside the band.
random.seed(2)
plants = [(random.uniform(1, 10), random.uniform(0.9, 1.1)) for _ in range(50)]   # output, intensity
B = sum(q * e * e for q, e in plants) / sum(q * e for q, e in plants)
assert all(0.8 < e / B < 1.2 for _, e in plants)
assert abs(sum(0.15 * (1 - e / B) * q * e for q, e in plants)) < 1e-9             # allowances = emissions
mean_rho = sum(0.15 * (2 * e / B - 1) * q * e for q, e in plants) / sum(q * e for q, e in plants)
assert abs(mean_rho - 0.15) < 1e-12
print(f"  national rule, emission-weighted mean reward with a balancing value: {mean_rho:.3f}")

# The sector's average reward, each plant acting alone with the balancing value fixed. Benchmark
# allocation is spread over r = E / (benchmark x output) with density g. For one curve
# n(r) = N / (benchmark x output) with |n| <= c r applied to all plants,
#   W = integral of rho g dr = integral of n g' dr <= c * integral of r |g'| dr,
# which is 2 c g(1) for a symmetric single-peaked spread around r = 1: about 0.8 c / sigma for a bell curve.
import math


def bell(r, sigma):
    return math.exp(-((r - 1) / sigma) ** 2 / 2) / (sigma * math.sqrt(2 * math.pi))


def sector_average(n, sigma, lo=0.2, hi=1.8, steps=64000):
    h = (hi - lo) / steps
    return sum(-(n(lo + (i + 1) * h) - n(lo + i * h)) * bell(lo + (i + 0.5) * h, sigma) for i in range(steps))


def national_n(k, c=0.03):
    return lambda r: max(-c, min(c, k * (1 - r))) * r


step_n = lambda r: (c if r < 1 else -c) * r   # pass or fail at the balance value

print()
print("Sector-average reward under a +-3% limit, bell-shaped spread of plants around the balance value")
print("-" * 100)
print(f"{'spread (standard deviation)':<34}{'ceiling':>9}{'k=0.15':>9}{'k=0.30':>9}{'k=0.60':>9}{'pass/fail':>11}")
for sigma in (0.05, 0.10, 0.15, 0.20):
    ceiling = 2 * c * bell(1.0, sigma)
    row = [sector_average(national_n(k), sigma) for k in (0.15, 0.30, 0.60)]
    stp = sector_average(step_n, sigma)
    print(f"{sigma:<34.2f}{ceiling:>9.3f}" + "".join(f"{v:>9.3f}" for v in row) + f"{stp:>11.3f}")
    assert all(v <= ceiling + 1e-6 for v in row) and abs(stp - ceiling) < 2e-3 * ceiling + 1e-6
assert abs(2 * c * bell(1.0, 0.10) - 0.8 * c / 0.10) < 1e-3
assert abs(sector_average(national_n(0.15), 0.10) - 0.15 * (2 * 0.5 * (1 + math.erf(2 / math.sqrt(2))) - 1)) < 1e-4

# The shape matters, not only the spread: at the same 20% standard deviation, a flat and a Laplace spread.
half = 0.2 * math.sqrt(3)
flat_ceiling = c * ((1 - half) + (1 + half)) / (2 * half)      # also c(2-f)/f for that range
laplace_ceiling = 2 * c / (0.2 * math.sqrt(2))                 # 2 c g(1)
assert round(flat_ceiling, 2) == 0.09 and round(laplace_ceiling, 2) == 0.21
assert abs(c * (0.8 + 1.2) / 0.4 - 0.15) < 1e-12               # flat within +-20%: the per-plant bound
assert round(sector_average(national_n(0.30), 0.10), 2) == 0.20
print(f"  ceiling at 20% spread: flat {flat_ceiling:.3f}, Laplace {laplace_ceiling:.3f}")

# Random search over arbitrary shapes: piecewise-linear n(r) with |n| <= c r never beats the ceiling.
random.seed(2)
grid = [0.2 + 1.6 * j / 400 for j in range(401)]
excess = -1.0
for _ in range(4000):
    sigma = random.choice((0.05, 0.10, 0.20))
    vals = [random.uniform(-c * r, c * r) for r in grid]
    if random.random() < 0.5:                      # also try shapes that hug the limits
        cut = random.uniform(0.7, 1.3)
        vals = [(c if r < cut else -c) * r for r in grid]
    W = sum(-(vals[j + 1] - vals[j]) * bell((grid[j] + grid[j + 1]) / 2, sigma) for j in range(400))
    excess = max(excess, W - 2 * c * bell(1.0, sigma) * 1.002)
print(f"  random search over shapes, largest (average reward - ceiling): {excess:.2e}  (must be <= 0)")
assert excess <= 0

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
# Falsified reports: a plant cuts a (cost a^2/2alpha) or hides m (cost m^2/2mu) for a reward rho*p per
# reported tonne. Welfare D*a - a^2/2alpha - L*m - m^2/2mu peaks at rho* = (alpha*D - mu*L)/((alpha+mu)*p).
def best_reward(alpha, mu, D, L, p, hiding_cost_is_social=True):
    best, arg = -1e99, 0.0
    for i in range(0, 10001):
        r = i / 10000
        a, m = alpha * r * p, mu * r * p
        W = D * a - a * a / (2 * alpha) - L * m - (m * m / (2 * mu) if hiding_cost_is_social else 0.0)
        if W > best:
            best, arg = W, r
    return arg

for _ in range(300):
    al, mu = random.uniform(0.2, 3), random.uniform(0.02, 3)
    D, L, p = random.uniform(0.5, 2), random.uniform(0, 2), random.uniform(0.5, 2)
    f1 = min(1.0, max(0.0, (al * D - mu * L) / ((al + mu) * p)))
    f2 = min(1.0, max(0.0, (D - L * mu / al) / p))
    assert abs(best_reward(al, mu, D, L, p) - f1) < 2e-4
    assert abs(best_reward(al, mu, D, L, p, False) - f2) < 2e-4
print("\nFalsified reports, with D = L = p: best reward (1-k)/(1+k), k = ease of hiding / ease of cutting")
for k in (0.1, 0.25, 0.5, 0.739, 1.0):
    print(f"  k = {k:5.3f}: best reward {best_reward(1.0, k, 1, 1, 1):.2f};  if hiding costs are transfers {best_reward(1.0, k, 1, 1, 1, False):.2f}")
assert abs(best_reward(1.0, 0.85 / 1.15, 1, 1, 1) - 0.15) < 2e-4 and abs(best_reward(1.0, 0.85, 1, 1, 1, False) - 0.15) < 2e-4

# The same with enforcement. A share q of falsified reports is caught; the gain rho*p per hidden tonne is then
# lost and a fine of f times the gain is paid (China's regulation, article 22: f = 5 to 10 above a threshold).
# A hidden tonne is worth theta*rho*p to the plant, theta = 1 - q*(1+f), so m = mu*theta*rho*p (0 if theta <= 0)
# and welfare peaks at rho* = (alpha*D - mu*theta*L) / ((alpha + mu*theta^2)*p).
def plant_hides(mu, theta, r, p):
    """Brute-force best response: m >= 0 maximising theta*r*p*m - m^2/(2 mu)."""
    top = 3 * mu * max(abs(theta), 1e-9) * r * p + 1e-9
    return max((theta * r * p * m - m * m / (2 * mu), m) for m in (top * j / 3000 for j in range(3001)))[1]

def best_reward_enforced(alpha, mu, D, L, p, q, f):
    theta = 1 - q * (1 + f)
    best, arg = -1e99, 0.0
    for i in range(0, 10001):
        r = i / 10000
        a, m = alpha * r * p, max(0.0, mu * theta * r * p)
        W = D * a - a * a / (2 * alpha) - L * m - m * m / (2 * mu)
        if W > best:
            best, arg = W, r
    return arg

def closed_form_enforced(alpha, mu, D, L, p, q, f):
    theta = max(0.0, 1 - q * (1 + f))
    return min(1.0, max(0.0, (alpha * D - mu * theta * L) / ((alpha + mu * theta * theta) * p)))

for _ in range(300):
    al, mu = random.uniform(0.2, 3), random.uniform(0.02, 3)
    D, L, p = random.uniform(0.5, 2), random.uniform(0, 2), random.uniform(0.5, 2)
    q, f = random.uniform(0, 0.25), random.uniform(5, 10)
    assert abs(best_reward_enforced(al, mu, D, L, p, q, f) - closed_form_enforced(al, mu, D, L, p, q, f)) < 2e-4
    th, r = 1 - q * (1 + f), random.uniform(0.05, 1)
    assert abs(plant_hides(mu, th, r, p) - max(0.0, mu * th * r * p)) < 2e-3 * (mu * abs(th) * r * p + 1e-9) + 1e-9
# Smooth convex costs: at an interior optimum (necessary, not sufficient) (D - rho p) a'(rho) = (L + theta rho p) m'(rho).
for _ in range(60):
    n, s = random.uniform(1.5, 3.5), random.uniform(1.5, 3.5)          # C = a^n/(n c), e = m^s/(s d)
    c, d, th = random.uniform(0.5, 2), random.uniform(0.2, 2), random.uniform(0.1, 1)
    D, L, p = random.uniform(0.8, 1.5), random.uniform(0.2, 1.5), 1.0
    a_of = lambda r: (c * r * p) ** (1 / (n - 1))
    m_of = lambda r: (d * th * r * p) ** (1 / (s - 1))
    W = lambda r: D * a_of(r) - a_of(r) ** n / (n * c) - L * m_of(r) - m_of(r) ** s / (s * d)
    star = max((W(i / 20000), i / 20000) for i in range(1, 20001))[1]
    if 0.02 < star < 0.98:
        h = 1e-5
        da, dm = (a_of(star + h) - a_of(star - h)) / (2 * h), (m_of(star + h) - m_of(star - h)) / (2 * h)
        lhs, rhs = (D - star * p) * da, (L + th * star * p) * dm
        assert abs(lhs - rhs) < 2e-3 * max(abs(lhs), abs(rhs), 1e-6) + 2e-4, (lhs, rhs, star)
        kappa = dm / da                                               # ratio of the two responses
        assert abs(star - (D - kappa * L) / ((1 + kappa * th) * p)) < 2e-3
print("\nWith a share q of falsified reports caught and a fine of f times the gain (D = L = p):")
print("  above the fixed-fine line, no cheating pays at any reward once q >= 1/(1+f):", ", ".join(f"f = {f}: {100 / (1 + f):.1f}%" for f in (5, 10)))
print("  best reward              " + "".join(f"k = {k:<5}" for k in (0.5, 1, 2, 4)))
for f in (5, 10):
    for q in (0.0, 0.03, 0.05, 0.08, 0.10, 0.15):
        th = max(0.0, 1 - q * (1 + f))
        row = "".join(f"{closed_form_enforced(1.0, k, 1, 1, 1, q, f):<9.2f}" for k in (0.5, 1, 2, 4))
        need = "never best" if th == 0 else f"best only if k = {0.85 / (th * (1 + 0.15 * th)):.2f}"
        print(f"  f = {f:>2}, q = {q:4.0%}, theta {th:4.2f}:  {row} 0.15 is {need}")
assert abs(closed_form_enforced(1.0, 0.85 / (0.4 * 1.06), 1, 1, 1, 0.10, 5) - 0.15) < 1e-9
assert closed_form_enforced(1.0, 50, 1, 1, 1, 1 / 6, 5) == 1.0 and closed_form_enforced(1.0, 50, 1, 1, 1, 1 / 11, 10) == 1.0
print("  0.5 million yuan of gain, in tonnes hidden: full reward at 60-100 yuan:",
      f"{500000 / 100:,.0f}-{500000 / 60:,.0f}; reward 0.15: {500000 / 15:,.0f}-{500000 / 9:,.0f}")
# The fixed fine F replaces the multiple when the gain G is under 0.5 million yuan: break-even q = G/(G + F).
fixed_threshold = lambda G, F: G / (G + F)
assert abs(fixed_threshold(0.5, 0.5) - 1 / 2) < 1e-12 and abs(fixed_threshold(0.1, 0.5) - 1 / 6) < 1e-12
print("  fixed fine of 0.5-2 million yuan, share caught at which cheating stops paying:",
      "; ".join(f"gain {G} million: {100 * fixed_threshold(G, 2):.0f}-{100 * fixed_threshold(G, 0.5):.0f}%" for G in (0.1, 0.4, 0.5)))
print("  if the fine were counted on the full price of each hidden tonne: q needed = rho/(rho+f):",
      ", ".join(f"rho = {r}, f = {f}: {100 * r / (r + f):.1f}%" for r in (0.15, 1) for f in (5, 10)))

# A balance value computed after the year from the sector's own emissions moves with each plant's cut.
# (a) Any rule whose positions sum to zero: a plant's reward equals what the other plants lose.
# (b) Benchmark x output counted in full, benchmark = sector average intensity: rho_j = 1 - s_j
#     (s_j = share of output); the output-weighted mean is 1 - H, H = sum of squared shares.
# (c) The national formula without its limits, N_j = lam E_j (1 - e_j/B): balance needs
#     B = sum(E^2/q)/sum(E), and rho_j = lam (2 r_j - 1)(1 - tau_j), tau_j = share of sum(E^2/q).
def n_benchmark(E, q):
    B = sum(E) / sum(q)
    return [B * qi - Ei for qi, Ei in zip(q, E)]


def n_national_free(E, q, lam=0.15):
    B = sum(Ei * Ei / qi for Ei, qi in zip(E, q)) / sum(E)
    return [lam * Ei * (1 - (Ei / qi) / B) for Ei, qi in zip(E, q)]


def d_own_and_others(rule, E, q, j):
    h = 1e-6 * E[j]
    up, dn = list(E), list(E)
    up[j] += h
    dn[j] -= h
    d = [(u - v) / (2 * h) for u, v in zip(rule(up, q), rule(dn, q))]
    return -d[j], sum(d) - d[j]            # reward of plant j; loss of all the others per tonne j emits less


random.seed(11)
gap = 0.0
for _ in range(200):
    n = random.randint(2, 30)
    q = [random.uniform(1, 10) for _ in range(n)]
    E = [qi * random.uniform(0.2, 3.0) for qi in q]
    j = random.randrange(n)
    s = [qi / sum(q) for qi in q]
    S2 = sum(Ei * Ei / qi for Ei, qi in zip(E, q))
    B = S2 / sum(E)
    tau = [Ei * Ei / qi / S2 for Ei, qi in zip(E, q)]
    sig = [Ei / sum(E) for Ei in E]
    for rule, closed in ((n_benchmark, 1 - s[j]),
                         (n_national_free, 0.15 * (2 * E[j] / q[j] / B - 1) * (1 - tau[j]))):
        assert abs(sum(rule(E, q))) < 1e-9 * sum(E)                   # positions sum to zero
        own, others = d_own_and_others(rule, E, q, j)
        gap = max(gap, abs(own - closed), abs(own - others))          # (b), (c) and (a)
    mean_b = sum(si * (1 - si) for si in s)
    assert abs(mean_b - (1 - sum(si * si for si in s))) < 1e-12
    mean_c = sum(g * 0.15 * (2 * Ei / qi / B - 1) * (1 - tj) for g, Ei, qi, tj in zip(sig, E, q, tau))
    assert abs(mean_c - 0.15 * (1 - 2 * sum(x * x for x in tau) + sum(a * b for a, b in zip(sig, tau)))) < 1e-12
assert gap < 1e-6
print("\nA balance value computed from the sector's own emissions (200 random sectors of 2-30 plants):")
print(f"  largest gap between the numerical reward and 1 - s, lam(2r-1)(1-tau) or the others' loss: {gap:.1e}")

# Adipic acid, 2025 output in thousand tonnes: Chongqing 1,355 x 100.76%, Dezhou 526.6 x 89.96%,
# China 2,570-2,650 (industrial-n2o/NATIONAL.md). The other plants' split is unknown, so H is bounded:
# at least the two known squares, at most those plus the square of all the rest as one plant.
cq, dz = 1355 * 1.0076, 526.6 * 0.8996
keep, mean_lo, mean_hi = [], [], []
for total in (2570, 2650):
    s1, s2 = cq / total, dz / total
    rest = 1 - s1 - s2
    keep.append(1 - s1)
    mean_lo.append(1 - s1 * s1 - s2 * s2 - rest * rest)
    mean_hi.append(1 - s1 * s1 - s2 * s2)
print(f"  adipic acid, 2025 output: largest plant's share {100 * cq / 2650:.1f}-{100 * cq / 2570:.1f}%, "
      f"so it would keep {min(keep):.2f}-{max(keep):.2f}; output-weighted mean between "
      f"{min(mean_lo):.2f} and {max(mean_hi):.2f}")
assert 0.46 < min(keep) and max(keep) < 0.49 and 0.59 < min(mean_lo) and max(mean_hi) < 0.71
cap_lo, cap_hi = 1355 / 4425, 1355 / 4082                              # share of all listed capacity
print(f"  by listed capacity instead: share {100 * cap_lo:.0f}-{100 * cap_hi:.0f}%, keeps "
      f"{1 - cap_hi:.2f}-{1 - cap_lo:.2f}")


# Can a rule balance exactly and still pay every plant the full price? Share each plant's emissions out in
# full among the OTHER plants: N_j = -E_j + sum_{i != j} (F_ji / q_i) E_i, F >= 0, zero diagonal, column
# sums q. Then positions sum to zero and rho_j = 1. Zero positions at equal intensity need row sums q too,
# which is possible with F >= 0 if and only if no plant makes more than half the output.
def opposite_arcs(q):
    """F_ji = length of arc i lying opposite arc j when outputs are laid around a circle of length sum(q)."""
    Q, n = sum(q), len(q)
    edge = [0.0]
    for x in q:
        edge.append(edge[-1] + x)

    def overlap(a0, a1, b0, b1):
        return max(0.0, min(a1, b1) - max(a0, b0))

    F = [[0.0] * n for _ in range(n)]
    for i in range(n):
        lo, hi = edge[i] + Q / 2, edge[i + 1] + Q / 2          # arc i moved half-way round
        for j in range(n):
            F[j][i] = sum(overlap(lo - k * Q, hi - k * Q, edge[j], edge[j + 1]) for k in (0, 1))
    return F


def positions_shared(E, q, F):
    return [-E[j] + sum(F[j][i] / q[i] * E[i] for i in range(len(q)) if i != j) for j in range(len(q))]


random.seed(12)
worst = 0.0
for _ in range(200):
    n = random.randint(3, 12)
    q = [random.uniform(1, 10) for _ in range(n)]
    while max(q) > sum(q) / 2:
        q[q.index(max(q))] *= 0.9
    F = opposite_arcs(q)
    worst = max(worst, max(abs(F[j][j]) for j in range(n)),
                max(abs(sum(F[j][i] for j in range(n)) - q[i]) for i in range(n)),
                max(abs(sum(F[j][i] for i in range(n)) - q[j]) for j in range(n)))
    E = [qi * random.uniform(0.2, 3.0) for qi in q]
    N = positions_shared(E, q, F)
    j, h = random.randrange(n), 1e-6
    up = list(E)
    up[j] += h
    worst = max(worst, abs(sum(N)) / sum(E), abs((N[j] - positions_shared(up, q, F)[j]) / h - 1),
                max(abs(x) for x in positions_shared([1.7 * qi for qi in q], q, F)))
assert worst < 1e-6
print(f"  balanced rule with the full reward, no plant above half the output: largest error {worst:.1e}")

# Edge cases: two equal plants, a share of exactly one half (first, last or in the middle).
for q in ([5, 5], [5, 2, 3], [2, 3, 5], [1, 5, 4], [3, 3, 3]):
    F = opposite_arcs(q)
    assert all(F[j][j] == 0 and abs(sum(F[j]) - q[j]) < 1e-9 and abs(sum(row[j] for row in F) - q[j]) < 1e-9
               for j in range(len(q)))
# Negative weights escape the bound: a plant with 60% of output, all positions zero at equal intensity.
q, F = [6, 2, 2], [[0, 3, 3], [3, 0, -1], [3, -1, 0]]
assert max(abs(x) for x in positions_shared(q, q, F)) < 1e-12
E = [1, 5, 9]
N = positions_shared(E, q, F)
assert abs(sum(N)) < 1e-12 and N[1] + E[1] < 0                          # balanced, but plant 2's allocation is negative
print("  edge cases hold; with negative allocations allowed, a plant at 60% can have a zero position")

# Sharing by output instead, F_ji = q_j q_i / (Q - q_i): balanced and rho = 1, but at equal intensity
# plant j's position per tonne it emits is sum_{i != j} s_i / (1 - s_i) - 1, lower for larger plants.
s = [0.52, 0.18] + [0.03] * 10
q = [100 * x for x in s]
F = [[0.0 if i == j else q[j] * q[i] / (sum(q) - q[i]) for i in range(len(q))] for j in range(len(q))]
N = positions_shared(q, q, F)                                          # equal intensity of 1
bias = [sum(x / (1 - x) for k, x in enumerate(s) if k != j) - 1 for j in range(len(s))]
assert abs(sum(N)) < 1e-9 and all(abs(N[j] / q[j] - bias[j]) < 1e-12 for j in range(len(q)))
print(f"  sharing by output, one plant at 52%: its position at equal intensity {bias[0]:+.2f} of its emissions")
lo = [(2 * x - 1) / x for x in (cq / 2650, cq / 2570)]
print(f"  least shortfall of a plant above half, (2s - 1)/s of its emissions: {100 * lo[0]:.0f}-{100 * lo[1]:.0f}%")
rest = [(1 - cq / T - dz / T, dz / T) for T in (2570, 2650)]
ends = [f(r, h) for r, h in rest for f in (lambda r, h: h / (1 - h) + r - 1, lambda r, h: h / (1 - h) + r / (1 - r) - 1)]
print(f"  sharing by output, 2025 shares: largest plant short by {-100 * max(ends):.0f}-{-100 * min(ends):.0f}% "
      "of its emissions at equal intensity (split of the smaller plants unknown)")
assert 0.05 < lo[0] < lo[1] < 0.12 and -0.50 < min(ends) and max(ends) < -0.33


print("\nall checks passed")
