"""Cement capture screen in November 2022 USD per metric tonne of CO2. See CEMENT.md."""
import csv
from dataclasses import dataclass
from itertools import combinations
from math import isclose, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_table(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


# NETL 2023, Exhibits 2-3, 5-3, 5-11, 5-15, 5-16, 5-53, 5-58, 8-11, A-15.
M = 44.0095  # g/mol CO2
CCF = 0.0884
KILN = 1_181_467 * 0.95  # t captured at 8,760 full-load hours
FLOW = KILN / 8760
ANNUAL = KILN * 0.85
GROSS = 98.8 / 20
BASE = 98.8 * 1_426_677 / KILN / 20
SERVICE = 98.9 * 1_325_543 / KILN / 20
ELEC = 67.28 / 1000  # $/kWh
HEAT = 4.61 / 1.055056  # $/GJ, ideal supplemental heat at fuel price
STEAM = 327628 * (1190 - 28) * 1.055056e-6 * (3 / 7) / FLOW  # GJ/t
HHV = 133.472 * 3.6 * (3 / 7) / FLOW
WORK = {int(r["bar_abs"]): float(r["reversible_kWh_t"]) for r in read_table("work.csv")}
CAPACITY = {t: {int(r["bar_abs"]): float(r[f"q{t}_mol_kg"]) for r in read_table("release.csv")}
            for t in (140, 150)}
SPECIFIC = 12490 / 162.862  # count water as product, favorable to compression
ETA = WORK[2] / SPECIFIC


@dataclass(frozen=True)
class Cycle:
    temp: int
    bars: tuple  # descending CO2 release pressures, bar absolute
    uptake: float  # mol/kg
    work: float  # reversible kWh/t

    @property
    def sensible(self):
        return 1.5 * (self.temp - 40) / (M * self.uptake)  # GJ/t before heat recovery

    def heat(self, recovery):
        return 1.5 + (1 - recovery) * self.sensible

    def cost(self, free, eta=ETA, recovery=0.75):
        return ELEC * self.work / eta + HEAT * max(0, self.heat(recovery) - free)


def cycle(temp, bars, q):
    released = energy = 0.0
    for p in bars:
        assert q[p] > released
        energy += (q[p] - released) * WORK[p]
        released = q[p]
    return Cycle(temp, bars, released, energy / released)


def choices():
    for temp, q in CAPACITY.items():
        for n in range(1, len(q) + 1):
            for bars in combinations(sorted(q, reverse=True), n):
                yield cycle(temp, bars, q)


def reading_band(c, free, eta):
    # Even maximum uptake still needs supplemental heat. At fixed final uptake
    # the highest earlier readings minimize work. Cost is then affine in
    # reciprocal final uptake, so we only need to test both ends.
    results = []
    for shift in (-0.02, 0.02):
        for last in (-0.02, 0.02):
            q = {p: v + (last if p == c.bars[-1] else shift)
                 for p, v in CAPACITY[c.temp].items()}
            alt = cycle(c.temp, c.bars, q)
            assert alt.heat(0.75) > free
            results.append(alt.cost(free, eta))
    return min(results), max(results)


def exchanger(c, free, target, reserve):
    """Highest affordable overnight USD per kW/K of balanced counterflow UA."""
    budget = target - reserve - ELEC * c.work / ETA
    y = (budget / HEAT + free - 1.5) / c.sensible
    if min(budget, y) <= 0:
        return None
    if y >= 1:
        raise ValueError("No heat exchanger needed for these inputs")
    # s is the unrecovered fraction. Stop at the point where paid heat vanishes.
    s = max(1 - sqrt(1 - y), (free - 1.5) / c.sensible)
    capacity_rate = FLOW * 1e6 * 1.5 / (3600 * M * c.uptake)  # kW/K
    ua = capacity_rate * (1 - s) / s
    cash = target - reserve - c.cost(free, recovery=1 - s)
    overnight = cash * ANNUAL / CCF
    return overnight / ua, 1 - s, ua, overnight


def write(name, header, rows):
    with (HERE / name).open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header.split())
        for row in rows:
            out.writerow([f"{x:.6f}" if isinstance(x, float) else x for x in row])


def labels(c):
    return c.temp, ">".join(map(str, c.bars))


def utility_rows(cycles):
    for source, free in [("steam", STEAM), ("fuel", HHV)]:
        for eta in (ETA, 1.0):
            bands = {c: reading_band(c, free, eta) for c in cycles}
            for n in (1, 2, 3, 9):
                options = [c for c in cycles if len(c.bars) <= n]
                best = min(options, key=lambda c: c.cost(free, eta))
                # Bounds enclose the minimum without requiring the same winner.
                limits = [min(bands[c][i] for c in options) for i in range(2)]
                yield (source, free, eta, n, *labels(best), best.uptake, best.work / eta,
                       best.heat(0.75), best.cost(free, eta), *limits)


def exchanger_rows(cycles):
    for source, free in [("steam", STEAM), ("fuel", HHV)]:
        for basis, target in [("gross", GROSS), ("B6_service", SERVICE), ("B_service", BASE)]:
            for reserve in (0, 1):
                for n in (1, 2, 9):
                    viable = [(c, exchanger(c, free, target, reserve))
                              for c in cycles if len(c.bars) <= n]
                    best, values = max(((c, x) for c, x in viable if x), key=lambda pair: pair[1][0])
                    price, rec, ua, overnight = values
                    # Transfer the high end of Kim et al.'s bench coefficient as a scenario.
                    area = 1000 * ua / 10.5
                    yield (source, basis, target, reserve, n, *labels(best), rec,
                           ua, overnight, price, area, overnight / area)


def main():
    assert isclose(9966 * 0.3075 * M * 0.95 / 1000, FLOW, rel_tol=0.0001)
    assert isclose(162.862 * 8760, 1_426_677, rel_tol=0.0005)
    assert isclose(327628 / 133.472, 490805 / 199.949, rel_tol=0.0001)
    nonpower = (52889 + 470) / 518453 * (48.1 + 2.87 + 0.94 + 8.98 + 4.31) + 0.59 + 0.03
    assert round(nonpower, 1) == 7.3
    print(f"Gross, B6 service, B service targets $/t: {GROSS:.2f}, {SERVICE:.2f}, {BASE:.2f}")
    print(f"Existing compression group $/t: {nonpower:.3f} plus power {SPECIFIC*ELEC:.3f}")
    print(f"Kiln t/y {ANNUAL:.1f}, steam and fuel allowances GJ/t {STEAM:.4f}, {HHV:.4f}")
    cycles = list(choices())
    assert len(cycles) == 1022
    write("energy.csv", "heat_basis free_GJ_t efficiency max_outlets degC bar_abs mol_kg "
          "power_kWh_t heat_GJ_t USD_t lower_USD_t upper_USD_t", utility_rows(cycles))
    write("exchanger.csv", "heat_basis target_basis target_USD_t reserve_USD_t max_outlets "
          "degC bar_abs recovery UA_kW_K max_overnight_USD max_USD_per_kW_K "
          "area_at_10p5_m2 max_USD_m2", exchanger_rows(cycles))


if __name__ == "__main__":
    main()
