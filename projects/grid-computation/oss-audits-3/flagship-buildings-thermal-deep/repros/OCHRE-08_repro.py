"""Standalone reproducer for OCHRE-08: ElectricResistanceWaterHeater ideal duty cycle crash & negative d_lower.

In ochre/Equipment/WaterHeater.py:348-358, when use_ideal_capacity=True and a single
total duty cycle [d_er_total] is supplied:
1. self.duty_cycle_by_mode is mutated directly instead of updating duty_cycles, so
   super().run_duty_cycle_control([d_er_total]) raises OCHREException (expects 2 or 3 entries).
2. d_lower = d_er_total - d_upper is not clamped when d_upper > d_er_total, allowing
   a negative lower-element duty cycle.
"""

import datetime as dt
import sys

import numpy as np
import pandas as pd

from ochre.Equipment.WaterHeater import ElectricResistanceWaterHeater
from ochre.utils import OCHREException


def main() -> int:
    start = dt.datetime(2019, 4, 1)
    dur = dt.timedelta(hours=1)
    res = dt.timedelta(minutes=5)
    times = pd.date_range(start, start + dur, freq=res, inclusive="left")
    sched = pd.DataFrame(
        {
            "Mains Temperature (C)": 10.0,
            "Zone Temperature (C)": 20.0,
            "Indoor Wet Bulb Temperature (C)": 15.0,
            "Indoor Temperature (C)": 20.0,
            "Water Heating (L/min)": 0.0,
            "Clothes Washer (L/min)": 0.0,
            "Dishwasher (L/min)": 0.0,
        },
        index=times,
    )
    erwh = ElectricResistanceWaterHeater(
        start_time=start,
        duration=dur,
        time_res=res,
        verbosity=6,
        save_results=False,
        use_ideal_capacity=True,
        schedule=sched,
        initial_schedule=sched.iloc[0].to_dict(),
        **{
            "Heat Transfer Coefficient (W/m^2/K)": 1.0,
            "Tank Height (m)": 1.0,
            "Tank Volume (L)": float(np.pi * 0.04 * 1000.0),
            "rated input power (W)": 5000.0,
            "Capacity (W)": 4000.0,
            "eta_c": 0.8,
            "Setpoint Temperature (C)": 51.667,
            "Deadband Temperature (C)": 5.56,
            "number of bedrooms": 2,
        },
    )
    erwh.current_schedule = sched.iloc[0].to_dict()
    erwh.model.states = np.array([40.0, 50.0])  # cold upper tank -> d_upper > 0.1
    try:
        mode = erwh.run_duty_cycle_control([0.1])
    except OCHREException as exc:
        print(f"FAIL: raised OCHREException: {exc}")
        return 1

    dc = erwh.duty_cycle_by_mode
    print(f"mode={mode}, duty_cycle_by_mode={dc}")
    if any(v < -1e-12 for v in dc.values()) or abs(sum(dc.values()) - 1.0) > 1e-12:
        print("FAIL: invalid duty cycle allocation (negative or sum != 1).")
        return 1
    if abs(dc["Upper On"] + dc["Lower On"] - 0.1) > 1e-12:
        print("FAIL: total ER duty cycle does not match requested 0.1.")
        return 1
    print("PASS: ideal-capacity ER water heater allocates non-negative duty cycles summing to 1.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
