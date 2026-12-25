#!/usr/bin/env python3
"""Compare China's two published 2030 goals for N2O with the plant-by-plant range in NATIONAL.md.

Goal 1 (action plan, 25 August 2025): N2O per tonne of adipic acid "reaches the internationally
leading level" by 2030. No number is given.
Goal 2 (climate plan for 2026-2030, July 2026, printed p. 5 and Box 1 on p. 7): build capacity to
cut 30 million tonnes of CO2e across all non-CO2 gases. "A year" is our reading; the text does not say.

Run in this folder:  python3 -I targets.py
Everything is arithmetic on national.py; nothing here is a measurement.
"""
import contextlib
import io
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # so that -I still finds national.py
with contextlib.redirect_stdout(io.StringIO()):                  # national.py prints its tables when imported
    from national import F, GWP, INV, OUTPUT, treated

TARGET = 30.0                    # Mt CO2e a year, all non-CO2 gases (goal 2)
LEADING = (1.3, 5.3, 30.0)       # kg N2O per tonne of acid taken as "leading": EU best tenth, EU benchmark,
#                                  and the least a catalytic unit records under Chongqing's guideline (TARGETS.md)
BUDGET_RISE = (234.5, 28.4)      # kt N2O, 2024 against the 2019-23 mean (Wang et al. 2026)
YEAR = 2025


def cases(reading):
    """(output kt, formed kt, released kt) for each corner of a reading"""
    out = []
    for q, f in product((OUTPUT[YEAR][0], OUTPUT[YEAR][2]), F):
        cq, oth = treated(reading, YEAR, f)
        for a, b in product(cq, oth):
            out.append((q, q * f, q * f - a - b))
    return out


def span(xs, d=0):
    return f"{min(xs):,.{d}f}-{max(xs):,.{d}f}"


def main():
    print(f"Goal 2: {TARGET:.0f} Mt CO2e a year for all non-CO2 gases = {TARGET * 1000 / GWP:,.0f} kt N2O at {GWP}")
    lo, hi = BUDGET_RISE[0] - BUDGET_RISE[1], BUDGET_RISE[0] + BUDGET_RISE[1]
    print(f"Budget's 2024 rise: {BUDGET_RISE[0]} kt = {BUDGET_RISE[0] * GWP / 1000:.1f} Mt "
          f"({lo * GWP / 1000:.1f}-{hi * GWP / 1000:.1f}); {BUDGET_RISE[0] * GWP / 1000 / TARGET:.1f} "
          f"({lo * GWP / 1000 / TARGET:.1f}-{hi * GWP / 1000 / TARGET:.1f}) times goal 2")
    inv_mt, inv_q = INV[2021]
    kg = inv_mt * 1e6 / GWP / inv_q
    print(f"Official inventory, 2021: {inv_mt:.1f} Mt from adipic acid = {inv_mt / TARGET:.1f} times goal 2;"
          f" {kg:.0f} kg/t; kept out {100 * (1 - kg / 1000 / F[1]):.0f}-{100 * (1 - kg / 1000 / F[0]):.0f}%"
          f" if 300-270 kg/t forms (19% at the 300 default)")
    at25 = [q * kg / 1000 * GWP / 1000 for q in (OUTPUT[YEAR][0], OUTPUT[YEAR][2])]
    print(f"  the same factor at {YEAR} output: {span(at25)} Mt, {at25[0] / TARGET:.1f}-{at25[1] / TARGET:.1f} times goal 2")
    print()
    print(f"{YEAR}: cut needed to reach a given intensity at that year's output, Mt CO2e (multiple of goal 2)")
    for reading in "ABC":
        cs = cases(reading)
        print(f"  {reading}: released {span([c[2] for c in cs])} kt; average {span([1000 * c[2] / c[0] for c in cs])} kg/t")
        for L in LEADING:
            cut = [(c[2] - L * c[0] / 1000) * GWP / 1000 for c in cs]
            print(f"     to {L:>4} kg/t: {span(cut)} Mt ({min(cut) / TARGET:.1f}-{max(cut) / TARGET:.1f} times)")
    ab = [c for r in "AB" for c in cases(r)]
    allc = ab + cases("C")
    for name, cs in (("A and B", ab), ("A to C", allc)):
        for L in (5.3, 30.0):
            cut = [(c[2] - L * c[0] / 1000) * GWP / 1000 for c in cs]
            print(f"  {name}, to {L} kg/t: {span(cut)} Mt ({min(cut) / TARGET:.1f}-{max(cut) / TARGET:.1f} times)")
    print()
    print("Share of the gas that must already be destroyed for the adipic cut alone to fit inside goal 2")
    for L in LEADING:
        need = []
        for q, f in product((OUTPUT[YEAR][0], OUTPUT[YEAR][2]), F):
            rel_max = TARGET * 1000 / GWP + L * q / 1000        # kt released at most
            need.append(100 * (1 - rel_max / (q * f)))
        print(f"  to {L:>4} kg/t: at least {span(need)}% (release at most "
              f"{span([TARGET * 1000 / GWP + L * q / 1000 for q in (OUTPUT[YEAR][0], OUTPUT[YEAR][2])])} kt)")
    kept = {r: span([100 * (1 - c[2] / c[1]) for c in cases(r)]) for r in "ABC"}
    print("  kept out in NATIONAL.md:", ", ".join(f"{r} {v}%" for r, v in kept.items()))
    # checks against NATIONAL.md
    a, c = cases("A"), cases("C")
    assert round(max(x[2] for x in a)) == 715 and round(min(x[2] for x in c)) == 213
    assert abs(TARGET * 1000 / GWP - 113.2) < 0.1
    print("checks passed")


if __name__ == "__main__":
    main()
