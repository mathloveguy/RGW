"""Standalone reproducer for OCHRE-06: ASHPHeater ER Capacity overwrites HP Capacity (W).

In ASHPHeater.update_external_control() (ochre/Equipment/HVAC.py:1214-1215),
handling the "ER Capacity" control signal checks and overwrites
f"{self.end_use} Capacity (W)" (heat-pump capacity) instead of
f"{self.end_use} ER Capacity (W)" (declared at line 1139).
"""

import datetime as dt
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
            "HVAC Heating Capacity (W)": 4000.0,
            "HVAC Heating ER Capacity (W)": 10000.0,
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
        use_ideal_capacity=True,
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
    ashp.current_schedule = sched.iloc[0].to_dict()
    ashp.update_external_control({"ER Capacity": 2500.0})
    hp_cap = ashp.current_schedule["HVAC Heating Capacity (W)"]
    er_cap = ashp.current_schedule["HVAC Heating ER Capacity (W)"]
    print(f"HP Capacity (W): {hp_cap} (expected 4000.0)")
    print(f"ER Capacity (W): {er_cap} (expected 2500.0)")
    if hp_cap != 4000.0 or er_cap != 2500.0:
        print("FAIL: 'ER Capacity' overwrote HP capacity instead of ER capacity.")
        return 1
    print("PASS: 'ER Capacity' updated ER capacity without altering HP capacity.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
