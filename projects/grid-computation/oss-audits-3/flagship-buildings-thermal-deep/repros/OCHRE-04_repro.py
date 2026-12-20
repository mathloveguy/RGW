"""Standalone reproducer for OCHRE-04: DynamicHVAC.run_two_speed_control skips Stage 1 on startup.

super().run_thermostat_control() (ochre/Equipment/HVAC.py:361) mutates self.speed_idx from 0
to self.n_speeds (2) BEFORE run_two_speed_control() saves prev_speed_idx (line 823).
The minimum-on-time check at line 859 then sees time_in_speed (0) < min_time_in_speed[1]
and overwrites speed=1 back to prev_speed_idx=2 across Time, Time2, and Setpoint modes.
"""

import datetime as dt
import sys

import pandas as pd

from ochre.Equipment.HVAC import ASHPCooler
from ochre.Models.Envelope import Envelope


def make_env(t_indoor):
    start = dt.datetime(2019, 4, 1)
    dur = dt.timedelta(hours=1)
    res = dt.timedelta(minutes=5)
    times = pd.date_range(start, start + dur, freq=res, inclusive="left")
    sched = pd.DataFrame(
        {
            "Ambient Dry Bulb (C)": 30.0,
            "Ambient Humidity Ratio (-)": 0.01,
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
        initial_temp_setpoint=24.0,
        external_radiation_method=None,
        internal_radiation_method=None,
        main_sim_name="",
        start_time=start,
        duration=dur,
        time_res=res,
        verbosity=6,
        save_results=False,
    )
    env.indoor_zone.temperature = t_indoor
    return sched, env


def main() -> int:
    sched, env = make_env(26.0)
    ac = ASHPCooler(
        start_time=dt.datetime(2019, 4, 1),
        duration=dt.timedelta(hours=1),
        time_res=dt.timedelta(minutes=5),
        verbosity=6,
        save_results=False,
        envelope_model=env,
        zone_name="Indoor",
        **{
            "Capacity (W)": 5000.0,
            "EIR (-)": 0.3,
            "SHR (-)": 0.8,
            "Duct DSE (-)": 1.0,
            "Rated Auxiliary Power (W)": 300.0,
            "Number of Speeds (-)": 2,
            "Rated Efficiency": "16.0 SEER",
            "Disable HVAC Biquadratics": False,
            "control_type": "Time",
            "schedule": sched,
            "initial_schedule": sched.iloc[0].to_dict(),
        },
    )
    failures = []
    for ct, t_in in [("Time", 26.0), ("Time2", 26.0), ("Setpoint", 24.6)]:
        env.indoor_zone.temperature = t_in
        ac.control_type = ct
        ac.mode = "Off"
        ac.speed_idx = 0
        ac.time_in_speed = dt.timedelta(0)
        ac.temp_setpoint = 24.0
        ac.temp_deadband = 1.0
        ac.deadband_offset = 0.5
        ac.run_two_speed_control()
        print(f"control_type={ct!r} (T_in={t_in} C): speed_idx={ac.speed_idx} (expected 1)")
        if ac.speed_idx != 1:
            failures.append((ct, ac.speed_idx))

    if failures:
        print(f"FAIL: Stage 1 bypassed on startup for: {failures}")
        return 1
    print("PASS: Stage 1 selected on startup in all three control modes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
