"""Standalone reproducer for OCHRE-07: ASHPHeater.parse_duty_cycles() sign error and crash.

When er_duty_cycle + hp_duty_cycle > 1 (ochre/Equipment/HVAC.py:1225-1232),
combo_duty_cycle is computed as (1 - er - hp) < 0 and subtracted from both,
pushing sum(duty_cycles) above 1 and crashing `assert sum(duty_cycles) == 1`.
"""

import datetime as dt
import math
import sys

import pandas as pd

from ochre.Equipment.HVAC import ASHPHeater
from ochre.Models.Envelope import Envelope


def main() -> int:
    start = dt.datetime(2019, 4, 1)
    dur = dt.timedelta(hours=1)
    res = dt.timedelta(minutes=5)
    times = pd.date_range(start, start + dur, freq=res, inclusive="left")
    sched = pd.DataFrame(
        {
            "Ambient Dry Bulb (C)": 0.0,
            "Ambient Humidity Ratio (-)": 0.005,
            "Ambient Pressure (kPa)": 101.325,
            "HVAC Heating Setpoint (C)": 20.0,
            "HVAC Cooling Setpoint (C)": 24.0,
            "HVAC Heating Deadband (C)": 1.0,
            "HVAC Cooling Deadband (C)": 1.0,
        },
        index=times,
    )
    env = Envelope(
        capacitances={"LIV": 4e6},
        resistances={("EXT", "LIV"): 1e-3},
        zones={"Indoor": {"Volume (m^3)": 600, "enable_humidity": False}},
        ext_zone_labels=["EXT"],
        schedule=sched,
        initial_schedule=sched.iloc[0].to_dict(),
        initial_temp_setpoint=20.0,
        external_radiation_method=None,
        internal_radiation_method=None,
        main_sim_name="",
        start_time=start,
        duration=dur,
        time_res=res,
        verbosity=6,
        save_results=False,
    )
    ashp = ASHPHeater(
        start_time=start,
        duration=dur,
        time_res=res,
        verbosity=6,
        save_results=False,
        envelope_model=env,
        zone_name="Indoor",
        schedule=sched,
        initial_schedule=sched.iloc[0].to_dict(),
        **{
            "Capacity (W)": 5000.0,
            "EIR (-)": 0.35,
            "Duct DSE (-)": 1.0,
            "Rated Auxiliary Power (W)": 300.0,
            "Disable HVAC Biquadratics": True,
            "Backup Capacity (W)": 10000.0,
            "Backup EIR (-)": 1.0,
        },
    )
    try:
        dc = ashp.parse_duty_cycles({"Duty Cycle": 0.6, "ER Duty Cycle": 0.7})
    except AssertionError:
        print("FAIL: parse_duty_cycles({'Duty Cycle': 0.6, 'ER Duty Cycle': 0.7}) raised AssertionError.")
        return 1
    expected = [0.3, 0.3, 0.4, 0.0]
    print(f"parse_duty_cycles returned: {dc}, expected: {expected}")
    if not all(math.isclose(a, b, abs_tol=1e-12) for a, b in zip(dc, expected)):
        print("FAIL: duty cycle allocation mismatch.")
        return 1
    print("PASS: overlapping HP+ER duty cycles partition cleanly to sum=1.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
