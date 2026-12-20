"""Standalone reproducer for ELZ-03:
LCOH.calc_stack_replacement_schedule() subtracts cumulative `8760 * y` from
already-decremented `time_until_replaced[y - 1]` and resets replaced stacks to
`t_eod - hrs_left` (adding the negative overshoot instead of subtracting it).
A 10-year stack over a 25-year plant life triggers 10 replacements instead of 2.

Target: NatLabRockies/electrolyzer @ e91e9198215ac3ee75cd9997159491d55073a17d
File: electrolyzer/tools/analysis/lcoh.py:250-251
Exits 1 on unpatched HEAD, 0 when patched.
"""
import sys
import numpy as np
from electrolyzer.tools.analysis.lcoh import LCOH


def main() -> int:
    lcoh = LCOH(
        plant_params={"plant_life": 25, "pem_location": "onshore", "grid_connected": True},
        feedstock={"water_per_kgH2": 10, "water_feedstock_cost": 0.001},
        opex={"var_OM": 0.001, "fixed_OM": 10},
        stack_replacement={"d_eol": 0.2, "stack_replacement_percent": 0.5},
        capex={"capex_learning_rate": 0.0, "ref_size_pem": 1000, "ref_cost_pem": 500, "ref_size_bop": 1000, "ref_cost_bop": 500},
        finances={"install_factor": 0.33, "discount_rate": 0.04},
        dt=3600,
        sim_length_hrs=8760,
        plant_rating_kW=1000,
        n_stacks=1,
        stack_rating_kW=1000,
        deg_state=np.array([0.2 / 10.0]),  # t_eod = 87,600 hr = 10.0 yr
        electrical_feedstock_cost=0.05,
        power_kW_avail=np.full(8760, 1000.0),
        power_kW_curtailed=np.zeros(8760),
        kg_produced=np.full(8760, 18.0),
    )
    sched = lcoh.calc_stack_replacement_schedule()
    total = int(sched.sum())
    yrs = (lcoh.stack_replacement_schedule["Hrs until Replacement"][0] / 8760.0).round(2).tolist()
    print(f"Replacements by year (t_eod=10 yr, plant_life=25 yr): {sched.astype(int).tolist()}")
    print(f"Total replacements: {total} (expected 2 at years 10 and 20)")
    print(f"Years until replacement (first 12): {yrs[:12]}")

    ok = (total == 2) and (sched[10] == 1) and (sched[20] == 1)
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
