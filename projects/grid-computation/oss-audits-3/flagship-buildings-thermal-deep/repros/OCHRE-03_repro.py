"""Standalone reproducer for OCHRE-03: EBM Baseline Power (kW) unit/EIR error.

HVAC.make_equivalent_battery_model() (ochre/Equipment/HVAC.py:598) returns
self.capacity_ideal (thermal capacity in W) directly as
"{end_use} EBM Baseline Power (kW)" instead of converting to electric kW
(self.capacity_ideal * self.eir / 1000).
"""

import datetime as dt
import sys

import pandas as pd

from ochre.Equipment.HVAC import HeatPumpHeater
from ochre.Models.Envelope import Envelope


def make_env():
    start = dt.datetime(2019, 4, 1)
    dur = dt.timedelta(hours=1)
    res = dt.timedelta(minutes=5)
    times = pd.date_range(start, start + dur, freq=res, inclusive="left")
    sched = pd.DataFrame(
        {
            "Ambient Dry Bulb (C)": 10.0,
            "Ambient Humidity Ratio (-)": 0.005,
            "Ambient Pressure (kPa)": 101.325,
            "HVAC Heating Setpoint (C)": 20.0,
            "HVAC Cooling Setpoint (C)": 24.0,
            "HVAC Heating Deadband (C)": 1.0,
            "HVAC Cooling Deadband (C)": 1.0,
        },
        index=times,
    )
    return sched, Envelope(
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


def main() -> int:
    sched, env = make_env()
    hp = HeatPumpHeater(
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
            "Duct DSE (-)": 1.0,
            "Rated Auxiliary Power (W)": 300.0,
            "Disable HVAC Biquadratics": True,
            "use_ideal_capacity": True,
            "schedule": sched,
            "initial_schedule": sched.iloc[0].to_dict(),
        },
    )
    hp.capacity_ideal = 3000.0
    hp.capacity_max = 5000.0
    hp.eir = 0.3
    ebm = hp.make_equivalent_battery_model()
    got = ebm["HVAC Heating EBM Baseline Power (kW)"]
    expected = hp.capacity_ideal * hp.eir / 1000.0
    max_kw = ebm["HVAC Heating EBM Max Power (kW)"]
    print(f"EBM Baseline Power (kW): got={got}, expected={expected}, max_kw={max_kw}")
    if abs(got - expected) > 1e-9:
        print(f"FAIL: ratio got/expected = {got / expected:.1f}x")
        return 1
    print("PASS: EBM Baseline Power matches electric kW.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
