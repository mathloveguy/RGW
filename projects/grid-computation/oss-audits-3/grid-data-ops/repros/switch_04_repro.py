"""Reproducer for switch_04: rps_simple exports TotalSalesInPeriodGWh in MWh.

In switch_model/policies/rps_simple.py:163-174, RPSFuelEnergyGWh,
RPSNonFuelEnergyGWh, and TotalGenerationInPeriodGWh divide by 1000 to convert
MWh to GWh, but TotalSalesInPeriodGWh writes total_demand_in_period(m, p)
directly in MWh (1000x too large).

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import csv
import os
import sys
import tempfile

import switch_model.policies.rps_simple as rps_simple
from pyomo.environ import ConcreteModel, Param, Set


def main() -> int:
    m = ConcreteModel()
    m.PERIODS = Set(initialize=[2025])
    m.RPS_PERIODS = Set(initialize=[2025])
    m.LOAD_ZONES = Set(initialize=["Z1"])
    m.GENERATION_PROJECTS = Set(initialize=["G1"])
    m.TIMEPOINTS = Set(initialize=[1])
    m.TPS_FOR_GEN_IN_PERIOD = Set(
        m.GENERATION_PROJECTS, m.PERIODS, initialize=lambda m, g, p: [1]
    )
    m.tp_weight = Param(m.TIMEPOINTS, initialize={1: 1000.0})
    m.DispatchGen = Param(m.GENERATION_PROJECTS, m.TIMEPOINTS, initialize={("G1", 1): 2.0})
    m.RPSFuelEnergy = Param(m.RPS_PERIODS, initialize={2025: 500.0})
    m.RPSNonFuelEnergy = Param(m.RPS_PERIODS, initialize={2025: 1500.0})
    m.zone_total_demand_in_period_mwh = Param(
        m.LOAD_ZONES, m.PERIODS, initialize={("Z1", 2025): 2000.0}
    )

    class _Opts:
        sorted_output = False

    m.options = _Opts()

    with tempfile.TemporaryDirectory() as tmp:
        rps_simple.post_solve(m, tmp)
        with open(os.path.join(tmp, "rps_energy.csv")) as fh:
            row = next(csv.DictReader(fh))

    sales_gwh = float(row["TotalSalesInPeriodGWh"])
    gen_gwh = float(row["TotalGenerationInPeriodGWh"])
    print(f"TotalGenerationInPeriodGWh={gen_gwh}, TotalSalesInPeriodGWh={sales_gwh}")
    if abs(sales_gwh - 2.0) > 1e-9:
        print(
            f"FAIL (unpatched): expected TotalSalesInPeriodGWh=2.0 (2000 MWh / 1000), "
            f"got {sales_gwh} ({sales_gwh / 2.0:.0f}x distortion)"
        )
        return 1
    print("PASS: TotalSalesInPeriodGWh exported in GWh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
