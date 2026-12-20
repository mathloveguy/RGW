"""Standalone reproducer for OCHRE-09: Zone.update_infiltration HRV/ERV forced_vent_heat mismatch.

For balanced ventilation with sensible heat recovery (ochre/Models/Envelope.py:460),
sensible_flow uses forced_vent_flow * (1 - sens_recovery_eff), but line 491 reports
forced_vent_heat = sensible_gain * forced_vent_flow / sensible_flow without
(1 - sens_recovery_eff), breaking heat-gain partition conservation.
"""

import datetime as dt
import sys

import pandas as pd

from ochre.Models.Envelope import Envelope


def main() -> int:
    start = dt.datetime(2019, 4, 1)
    dur = dt.timedelta(hours=1)
    res = dt.timedelta(minutes=5)
    times = pd.date_range(start, start + dur, freq=res, inclusive="left")
    sched = pd.DataFrame(
        {
            "Ambient Dry Bulb (C)": 0.0,
            "HVAC Heating Setpoint (C)": 20.0,
            "HVAC Cooling Setpoint (C)": 24.0,
            "HVAC Heating Deadband (C)": 1.0,
            "HVAC Cooling Deadband (C)": 1.0,
            "Ambient Humidity Ratio (-)": 0.005,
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
    z = env.indoor_zone
    z.temperature = 20.0
    z.infiltration_method = "ACH"
    z.infiltration_parameters = {"Air Changes (1/hour)": 0.35}
    z.balanced_ventilation = True
    z.sens_recovery_eff = 0.8
    z.lat_recovery_eff = 0.7
    sens_gain = z.update_infiltration(t_ext=0.0, t_zone=20.0, wind_speed=2.0, density=1.2, vent_cfm=200.0)
    parts_sum = z.inf_heat + z.nat_vent_heat + z.forced_vent_heat
    print(
        f"sens_gain={sens_gain:.2f} W, inf_heat={z.inf_heat:.2f} W, "
        f"nat_vent_heat={z.nat_vent_heat:.2f} W, forced_vent_heat={z.forced_vent_heat:.2f} W, "
        f"sum={parts_sum:.2f} W"
    )
    if abs(parts_sum - sens_gain) > 1e-6:
        print(f"FAIL: excess={parts_sum - sens_gain:.2f} W ({(parts_sum/sens_gain - 1)*100:+.1f}%)")
        return 1
    print("PASS: infiltration + ventilation heat gains sum exactly to sensible_gain.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
