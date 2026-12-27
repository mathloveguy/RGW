"""Optional check of the pure CO2 work table. Requires CoolProp 7.2.0."""
import csv
from math import exp, log
from pathlib import Path

import CoolProp
from CoolProp.CoolProp import PropsSI

T = 303.15
OUT = 15.27e6


def integrated_work(low):
    # Isothermal dg = v dp. Split at coexistence to resolve the density jump.
    sat = PropsSI("P", "T", T, "Q", 0, "CO2")
    fluid = CoolProp.AbstractState("HEOS", "CO2")
    total = 0
    for a, b in [(low, sat), (sat, OUT)]:
        n = 4096
        step = log(b / a) / n
        for i in range(n):
            p = a * exp((i + 0.5) * step)
            fluid.update(CoolProp.PT_INPUTS, p, T)
            total += p * step / fluid.rhomass()
    return total / 3600  # J/kg -> kWh/t


def main():
    steam = PropsSI("T", "P", 71 * 6894.757293, "Q", 0, "Water") - 273.15
    print(f"71 psia saturated steam: {steam:.2f} C")
    fluid = CoolProp.AbstractState("HEOS", "CO2")
    fluid.update(CoolProp.PT_INPUTS, 1e5, 373.15)
    ref = fluid.fugacity(0)
    fluid.update(CoolProp.PT_INPUTS, 9e5, 413.15)
    local = 0.008314462618 * log(fluid.fugacity(0)/ref) / (1/373.15 - 1/413.15)
    print(f"9 bar pressure test, pure CO2 fugacity correction: {local:.2f} kJ/mol")
    final = PropsSI("G", "T", T, "P", OUT, "CO2")
    table = []
    for bar in range(1, 10):
        low = bar * 1e5
        work = (final - PropsSI("G", "T", T, "P", low, "CO2")) / 3600
        check = integrated_work(low)
        assert abs(check - work) < 0.0001, (bar, work, check)
        table.append([bar, f"{work:.8f}"])
    expected = [["bar_abs", "reversible_kWh_t"]] + [[str(k), v] for k, v in table]
    with Path(__file__).with_name("work.csv").open() as f:
        assert list(csv.reader(f)) == expected
    print("Verified 9 Gibbs differences and 9 specific-volume integrals.")


if __name__ == "__main__":
    main()
