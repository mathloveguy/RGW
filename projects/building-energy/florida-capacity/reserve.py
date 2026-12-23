"""Check Florida's 2026 plans and solve for minimum seasonal load response."""

import csv
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path

TARGET = Q(6, 5)  # capacity / demand at 20% reserves


def require(valid, message):
    if not valid:
        raise ValueError(message)


def screen():
    groups = defaultdict(list)
    seen = set()
    errors = []
    with Path(__file__).with_name("plans.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            u, season, year = r["utility"], r["season"], int(r["year"])
            key = u, season, year
            require(key not in seen, key)
            seen.add(key)
            a = int(r["available_mw"])
            firm = int(r["firm_s7"])
            h = sum(int(r[k]) for k in ("interruptible_s3", "residential_lm_s3", "ci_lm_s3"))
            other = int(r["other_reductions_s3"])
            gross = int(r["peak_s3"])
            net = int(r["firm_s3"])
            require(abs(gross - h - other - net) <= 2, ("Schedule 3", key))
            require(abs(a - firm - int(r["reserve_s7"])) <= 1, ("reserves", key))
            diff = -44 if key == ("FPL", "winter", 2035) else 0
            require(abs(net - firm - diff) <= 1, ("firm peaks", key))
            if u != "DEF":
                peak, dsm = int(r["peak_s7"]), int(r["dsm_s7"])
                require(abs(peak - dsm - firm) <= 1, ("Schedule 7", key))
                require(abs(dsm - h - (other if u == "FPL" else 0)) <= 2, ("DSM scope", key))
                expected = gross - (other if u == "TEC" else 0) + (45 if diff else 0)
                require(abs(peak - expected) <= 1, ("gross peaks", key))
            full = 100 * (Q(a, firm) - 1)
            off = 100 * (Q(a, firm + h) - 1)
            require(abs(full - Q(r["percent_s7"])) <= (Q(6, 100) if u == "FPL" else Q(51, 100)),
                    ("published reserve percentage", key))
            errors.append((abs(off - Q(r["psc_without_pct"])), abs(full - Q(r["psc_with_pct"]))))
            needed = max(0, firm + h - a / TARGET)
            require(0 <= needed <= h and a >= TARGET * (firm + h - needed), key)
            groups[u, season].append((year, a, firm, h, needed))
    require(seen == {(u, s, y) for u in ("FPL", "TEC", "DEF")
                     for s in ("summer", "winter") for y in range(2026, 2036)}, "coverage")
    maximum = [max(values) for values in zip(*errors)]
    print("Max absolute PSC differences (pp), without / with:", *[f"{float(x):.5f}" for x in maximum])
    require(max(maximum) < Q(7, 100), "review mismatch")
    return groups


def tampa_scenarios(groups):
    base = {(s, y): (a, f) for (u, s), rows in groups.items() if u == "TEC"
            for y, a, f, h, _ in rows}
    with Path(__file__).with_name("plans.csv").open(newline="") as f:
        reductions = {(r["season"], int(r["year"])): int(r["peak_s3"]) - int(r["firm_s3"])
                      for r in csv.DictReader(f) if r["utility"] == "TEC"}
    print("Tampa full response | below 20% with base supply | extra capacity needed (MW)")
    with Path(__file__).with_name("tampa.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            key = r["season"], int(r["year"])
            a, firm = base.pop(key)
            low, high = (int(r[k + "_firm_s3"]) for k in ("low", "high"))
            require(low < firm < high, key)
            for case, demand in (("low", low), ("base", firm), ("high", high)):
                if case != "base":
                    gross = int(r[case + "_peak_s3"])
                    require(abs(gross - demand - reductions[key]) <= 2, (key, case))
                gap = TARGET * demand - a
                require(abs(gap) > (1 + TARGET) / 2, ("rounding-sensitive", key, case))
                if gap > 0:
                    print(*key, case, f"{float(gap):.1f}")
    require(not base, "missing Tampa cases")


def main():
    groups = screen()
    print("Utility season | periods below 20% without response | highest required fraction")
    for (u, season), rows in sorted(groups.items()):
        periods = [y for y, a, f, h, need in rows if need > 0]
        y, a, f, h, need = max(rows, key=lambda t: t[4] / t[3])
        print(u, season, periods, f"{y}: {float(need):.2f} / {h} MW ({float(need / h):.2%})")

    print("Response % | below 20% | minimum / maximum under display rounding")
    for pct in (0, 50, 75, 90, 95, 100):
        lost = 1 - Q(pct, 100)
        residuals = [f + lost * h - a / TARGET
                     for rows in groups.values() for _, a, f, h, _ in rows]
        # Half a MW in each of firm, available and the three components of h.
        radius = (1 + 3 * lost + 1 / TARGET) / 2
        print(pct, *(sum(x > bound for x in residuals) for bound in (0, radius, -radius)))
    tampa_scenarios(groups)


if __name__ == "__main__":
    main()
