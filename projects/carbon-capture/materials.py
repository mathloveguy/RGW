"""Independent unit checks and design requirements. See MATERIALS.md and AIR.md."""
from math import ceil, isclose, log
from screen import (ANNUAL, CCF, ELEC, ETA, FLOW, GROSS, HEAT, KILN, M, SERVICE,
                    STEAM, WORK, choices)


def heat_supply():
    # B6 direct site penalty permitted per tonne of original kiln CO2 captured.
    allowance = 1 - (1_325_543 - 213_678) / KILN
    intensity = (213_678 / 8760) / (133.472 * 3.6)
    print(f"Extra direct CO2 allowance: {allowance*1000:.2f} kg/t")
    print(f"B6 gas proxy: {intensity*1000:.2f} kg/GJ HHV, {allowance/intensity:.3f} GJ/t max")
    for n in (9, 2):
        best = min((c for c in choices() if len(c.bars) <= n), key=lambda c: c.cost(STEAM))
        heat = best.heat(0.75)
        print(f"At {heat:.3f} GJ/t, uncaptured gas proxy {(heat-STEAM)*intensity*1000:.2f} kg/t")


def framework():
    q = 2.91 - 0.49  # mol CO2/kg sorbent
    mean = 71.5  # kJ/mol CO2
    heat = (88 / q + mean) / M
    assert isclose(heat, (88 + q * mean) / (q * M))
    print(f"SI check: {q*mean:.2f} kJ/kg sorbent, {heat:.3f} GJ/t CO2")
    print(f"Printed reaction conversion changes paid heat by {(q*mean-136)/(q*M)*HEAT:.3f} $/t")
    temp, bar, rec = 140, 9, 0.90
    # Ideal-gas isostere. This required local heat is distinct from the mean.
    local = 0.008314462618 * log(bar) / (1/373.15 - 1/(273.15 + temp))
    sensible = 1.5 * (temp - 40) / q
    power = WORK[bar] / ETA * ELEC
    print(f"9 bar, 140 C: required local heat {local:.2f} kJ/mol, compression {power:.3f} $/t")
    for r in (0.75, rec):
        duty = (mean + sensible * (1-r)) / M
        cost = power + max(0, duty - STEAM) * HEAT
        max_mean = (STEAM + (GROSS - power)/HEAT)*M - sensible*(1-r)
        print(f"{r:.0%} recovery: {duty:.3f} GJ/t, {cost:.3f} $/t, gross mean limit {max_mean:.2f} kJ/mol")
    capacity_rate = FLOW * 1e6 * 1.5 / (3600 * M * q)
    area = capacity_rate * rec / (1 - rec) * 1000 / 10.5
    for target in (GROSS, SERVICE):
        # Use the 90% case. Each alternative spends the whole margin once.
        margin = target - cost
        water = margin * M / (HEAT * 40)  # 40 kJ/mol net water cycling scenario
        print(f"Extra paid heat {margin/HEAT:.4f} GJ/t or {water:.4f} mol water/mol CO2, "
              f"{water*q*18.015/10:.3f} g/100 g solid")
        ceiling = margin * ANNUAL / CCF
        cycles = 1e6 / (M * q * margin)  # illustrative $1/kg undiminished sorbent
        print(f"{target:.2f} $/t: {margin:.3f} left, {ceiling/1e6:.3f} M$ or "
              f"{ceiling/area:.2f} $/m2 or {ceil(cycles):,} cycles at $1/kg")


def air():
    # Reversible dry separation at 20 C, before compression, binary ideal gas.
    x, recovery, purity = 400e-6, 0.745, 0.95
    feed = 1 / (recovery * x)  # mol per mol of captured CO2
    product = 1 / purity
    reject = feed - product
    y = (feed*x - 1) / reject

    def mixing(z):
        return z*log(z) + (1-z)*log(1-z)

    delta = product*mixing(purity) + reject*mixing(y) - feed*mixing(x)
    reversible = 8.314462618 * 293.15 * delta / (3.6 * M)
    per_volt = 96485.33212 / (3.6 * M)  # kWh/t at 1 mol electrons per mol CO2
    print(f"Dry separation at relaxed 95%: {reversible:.2f} kWh/t")
    for tariff, base in [(30, 113), (60, 124)]:
        budget = base / 20
        kwh = budget * 1000 / tariff
        print(f"{tariff} $/MWh: {budget:.2f} $/t, {kwh:.2f} kWh/t, "
              f"fan + compressor {(61+132)*tariff/1000:.2f} $/t, "
              f"2 V cell {2*per_volt*tariff/1000:.2f} $/t, {kwh/per_volt:.4f} V max")


if __name__ == "__main__":
    heat_supply()
    framework()
    air()
