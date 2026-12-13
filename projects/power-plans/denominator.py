"""PacifiCorp 2027 IRP draft, Vol I, Table 9.1 and p. 187 note 8.

All intervals allow half of the last displayed unit. Use closed endpoints
to cover both rounding ties. Interval calculations use exact fractions.
"""

from fractions import Fraction as F


# Name, CO2 (thousand tons), ST Value change ($m), approximate $/ton, percent.
MN = 484480
ROWS = (
    ("HH", 334750, 3226, 43, 27),
    ("SC", 341241, 2222, 31, 26),
    ("BDG GCV", 453173, 1345, 92, 5),
)


def quotient(numer, denom):
    """Outer bounds for a ratio of positive intervals."""
    a, b = numer
    c, d = denom
    if not (0 < a <= b and 0 < c <= d):
        raise ValueError("expected positive intervals")
    return F(a, d), F(b, c)


def rounded(n):
    return F(2 * n - 1, 2), F(2 * n + 1, 2)


def intersection(intervals):
    return max(lo for lo, hi in intervals), min(hi for lo, hi in intervals)


def show(interval):
    return " to ".join(f"{float(v):.4f}" for v in interval)


def example(total, weighted):
    """Solve for two synthetic annual levels (million tons per year)."""
    discount = F(10000, 10633)
    first = sum(discount**t for t in range(1, 11))
    last = first * discount**10
    a = (weighted - last * total / 10) / (first - last)
    b = total / 10 - a
    assert 10 * (a + b) == total and first * a + last * b == weighted
    return a, b


def service_screen():
    """Among ranked rows with less total CO2, compare ENS changes against MN."""
    # Table 9.1. Total CO2 in thousand tons and delta to lowest ENS in $10,000.
    rows = {
        "MN": (484480, 10), "No KU1": (498529, 492), "BDG GCV": (453173, 997),
        "HH": (334750, 1214), "BDG Retire": (458476, 690), "No Future Tech": (504685, 0),
        "No New Gas": (491081, 81), "SC": (341241, 106), "LN": (498004, 92),
        "MM-CA": (488799, 71), "MN Hunter Retire": (459730, 473),
    }
    base, ens = rows["MN"]
    if base != MN or any(rows[n][0] != v for n, v, *_ in ROWS):
        raise ValueError("Conflicting totals")
    lower = sorted((gap-ens, name) for name, (tons, gap) in rows.items() if tons < base)
    if lower[:2] != [(96, "SC"), (463, "MN Hunter Retire")] or len(lower) != 5:
        raise ArithmeticError("Recheck the lower-CO2 set")
    for delta, name in lower:
        print(f"{name}: ENS increase over MN ${delta/100:.2f}m, "
              f"rounding interval [{(delta-1)/100:.2f}, {(delta+1)/100:.2f}]")
    if not all(abs(tons-base) > 1 for name, (tons, _) in rows.items() if name != "MN"):
        raise ArithmeticError("Review CO2 rounding")


def main():
    service_screen()
    simple, discounted, drops = [], [], {}
    # An arbitrary test point, never read from the filing.
    base = F(277)
    mn = example(F(MN, 1000), base)
    print("Synthetic MN annual levels (first, last decade):", *(round(float(x), 5) for x in mn))
    for name, co2, cost, unit, pct in ROWS:
        raw = MN - co2
        # Difference of two numbers reported to the nearest thousand tons.
        delta = (F(raw - 1, 1000), F(raw + 1, 1000))
        share = tuple(p / 100 for p in rounded(pct))
        simple.append(quotient(delta, share))
        drops[name] = quotient(rounded(cost), rounded(unit))
        discounted.append(quotient(drops[name], share))
        pv_drop = F(cost, unit)
        levels = example(F(raw, 1000), pv_drop)
        assert all(0 <= drop <= original for drop, original in zip(levels, mn))
        assert share[0] < pv_drop / base < share[1]
        print(f"{name}: {100 * raw / MN:.3f}% from totals, text ~{pct}%")
        print("  common base required with raw difference (million tons):", show(simple[-1]))
        print("  PV drop implied by note 8 (million weighted tons):", show(drops[name]))
        print("  synthetic annual drops (first, last decade):", *(round(float(x), 5) for x in levels))
    lo, hi = intersection(simple)
    assert lo > hi
    print(f"Raw differences: empty intersection ({float(lo):.4f} > {float(hi):.4f})")
    print("Possible PV base, outer interval:", show(intersection(discounted)))
    ratio = quotient(drops["SC"], drops["HH"])
    print("SC / HH implied PV drop (%):", show([r * 100 for r in ratio]))
    assert F(92, 100) < ratio[0] <= ratio[1] < F(99, 100)


if __name__ == "__main__":
    main()
