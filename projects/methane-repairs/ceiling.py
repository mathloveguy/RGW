"""Checks for CEILING.md: the share of satellite-detected methane that notices could prevent.

Standard library only, no download. Inputs are counts and shares already published in
REFLIGHT.md, DURATION.md section 6 and RECORDS.md. Run: python3 -I ceiling.py
"""
from fractions import Fraction as F
import math
import random

passed = 0


def check(name, cond):
    global passed
    assert cond, name
    passed += 1
    print(f"  PASS {name}")


print("1. Repeat share by flux (RECORDS section 3.1; the range covers rounding of the inputs)")


def flux(tot, share, post, pshare, dt=0.5, ds=0.0005):
    lo = (post - dt) * (pshare - ds) / ((tot + dt) * (share + ds))
    hi = (post + dt) * (pshare + ds) / ((tot - dt) * (share - ds))
    return post * pshare / (tot * share), lo, hi


share = {}
for lbl, t, a, p, b in (
    ("U.S. oil and gas", 3017, .551, 1144, .392), ("U.S. coal vents", 3017, .159, 1144, .297),
    ("U.S. landfills", 3017, .262, 1144, .286), ("global oil and gas", 18932, .464, 10956, .416),
    ("global coal", 18932, .253, 10956, .323), ("global landfills", 18932, .262, 10956, .250)):
    share[lbl], lo, hi = flux(t, a, p, b)
    print(f"  {lbl:20s} {share[lbl]:.1%}  ({lo:.1%}-{hi:.1%})")
# triage.py: among 423 seven-basin sources with at least three later clear passes, sources not seen
# again hold 74.2% of first-day flux and 52.5% of first-day plus later clear-pass flux.
sub = [1 - y / x for x in (.7415, .7425) for y in (.5245, .5255)]
print(f"  423 seven-basin sources: {1-.525/.742:.1%}  ({min(sub):.1%}-{max(sub):.1%})")

print("2. Repeat share by detection day")
# triage.py section 3 counts by detection index; only days to 31 Aug 2026 with a later clear pass.
idx = (922, 220, 86, 80)
n = sum(idx)
check("index counts sum to the gap-bin total 123 + 1,185", n == 123 + 1185)
print(f"  seven basins, any cloud: {n-922}/{n} = {1-922/n:.1%}")
print(f"  without the 16 first detections that recurred within a week: {(n-922-16)/n:.1%}")
print(f"  seven basins, later clear passes only: 292/{292+922} = {292/(292+922):.1%}")
pn = 84 + 103 + 181 + 717
print(f"  Permian, live catalog: {pn-755}/{pn} = {1-755/pn:.1%}")
print(f"  coal mines, later clear passes: {30/47:.1%} (30 at 17 mines), {34/53:.1%} (34 at 19)")
print(f"  landfill facilities, later clear passes: {215/322:.1%} (215 at 107)")

print("3. K times the passes")
A = share["U.S. oil and gas"]
for k in (2, 3, 4, 10):
    print(f"  K={k:2d}: Poisson passes at most {1-(1-A)**k:.1%}; any random 1-in-K sample at most {min(1, k*A):.0%}")
print(f"  passes needed before the ceiling reaches 50%: {math.log(.5)/math.log(1-A):.1f}x; "
      f"80%: {math.log(.2)/math.log(1-A):.1f}x")

print("4. Tests of the theorems")
rng = random.Random(1)


def thin(sources, p):
    """Expected repeat share of flux, and share emitted after a detection, passes kept with prob. p."""
    rep = tot = pre = F(0)
    for w in sources:
        for mask in range(2 ** len(w)):
            pr, seen = F(1), False
            for j, x in enumerate(w):
                on = mask >> j & 1
                pr *= p if on else 1 - p
            for j, x in enumerate(w):
                on = mask >> j & 1
                tot += pr * x * on
                rep += pr * x * on * seen
                pre += pr * x * seen
                seen = seen or (on and x > 0)
    return rep / tot, pre / sum(map(sum, sources))


same = linear = True
for _ in range(60):
    k = rng.randint(2, 5)
    src = [[F(rng.choice((0, 0, 1, 3, 7))) for _ in range(rng.randint(1, 5))] + [F(2)] for _ in range(3)]
    a, b = thin(src, F(1, k))
    same &= a == b
    linear &= thin(src, F(1))[0] <= k * a
check("Theorem 1(b) by exact enumeration, 60 random cases", same)
check("Theorem 2(b), repeat share at most K times larger, exact, 60 random cases", linear)


def poisson_share(sources, lam):
    """Repeat share of flux for Poisson passes; a source is a list of (flux, detectable time)."""
    first = tot = 0.0
    for segs in sources:
        c = 0.0
        for w, t in segs:
            first += w * (math.exp(-lam * c) - math.exp(-lam * (c + t)))
            tot += lam * w * t
            c += t
    return 1 - first / tot


good = True
for _ in range(5000):
    src = [[(10 ** rng.uniform(-2, 2), 10 ** rng.uniform(-2, 1)) for _ in range(rng.randint(1, 6))]
           for _ in range(rng.randint(1, 8))]
    k = rng.uniform(1, 10)
    good &= poisson_share(src, k) <= 1 - (1 - poisson_share(src, 1)) ** k + 1e-9
check("Theorem 2(a) for Poisson passes, 5,000 random populations", good)


def void(lam, T, on, off):
    """Chance that Poisson passes miss a stationary on-off source during T."""
    pi, s = on / (on + off), 30
    P = [[1 - on * T / 2**s, on * T / 2**s], [off * T / 2**s, 1 - (off + lam) * T / 2**s]]
    for _ in range(s):
        P = [[sum(P[i][m] * P[m][j] for m in (0, 1)) for j in (0, 1)] for i in (0, 1)]
    return (1 - pi) * sum(P[0]) + pi * sum(P[1])


good = True
for _ in range(300):
    lam, T, on, off = (10 ** rng.uniform(-1.5, 1.5) for _ in range(4))
    k = rng.randint(2, 6)
    good &= void(lam, k * T, on, off) <= void(k * lam, T, on, off) + 1e-6
check("Theorem 3 on 300 on-off sources", good)

# Why Theorem 2(a) needs irregular passes: one 30-day leak at a random time, evenly spaced passes.
# At 100 days no pass repeats, so the measured share is 0; at 20 days the second pass can repeat.
gap = 20
first = sum(1 for u in range(gap) if u < 30) / gap
all_ = 30 / gap
print(f"  even spacing, 30-day leak: repeat share 0% at 100 days, {1-first/all_:.0%} at {gap} days")
print(f"{passed} checks passed")
