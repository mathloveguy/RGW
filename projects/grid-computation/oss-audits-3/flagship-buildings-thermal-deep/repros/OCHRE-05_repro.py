"""Standalone reproducer for OCHRE-05: Dead typo key 'eir_plf' instead of 'eir_plr'.

AirConditioner.__init__ (ochre/Equipment/HVAC.py:1023, SEER < 13) and
HeatPumpHeater.__init__ (ochre/Equipment/HVAC.py:1081, HSPF >= 7) write PLF
degradation coefficients to self.biquad_params[1]["eir_plf"], while
calculate_biquadratic_param() (line 921) reads params["eir_plr"].
"""

import datetime as dt
import sys

import numpy as np
import pandas as pd

from ochre.Equipment.HVAC import AirConditioner, HeatPumpHeater
from ochre.Models.Envelope import Envelope


def make_env():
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
    return sched, Envelope(
        capacitances={"LIV": 4e6},
        resistances={("EXT", "LIV"): 1e-3},
        zones={"Indoor": {"Volume (m^3)": 600, "enable_humidity": False}},
        ext_zone_labels=["EXT"],
        schedule=sched,
        initial_schedule=sched.iloc[0].to_dict(),
        initial_temp_setpoint=22.0,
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
    common = dict(
        start_time=dt.datetime(2019, 4, 1),
        duration=dt.timedelta(hours=1),
        time_res=dt.timedelta(minutes=5),
        verbosity=6,
        save_results=False,
        envelope_model=env,
        zone_name="Indoor",
        schedule=sched,
        initial_schedule=sched.iloc[0].to_dict(),
    )
    ac = AirConditioner(
        **common,
        **{
            "Capacity (W)": 5000.0,
            "EIR (-)": 0.35,  # SEER = 9.75 < 13
            "SHR (-)": 0.8,
            "Duct DSE (-)": 1.0,
            "Rated Auxiliary Power (W)": 300.0,
            "Disable HVAC Biquadratics": False,
        },
    )
    hp = HeatPumpHeater(
        **common,
        **{
            "Capacity (W)": 5000.0,
            "EIR (-)": 0.35,  # HSPF = 9.75 >= 7
            "Duct DSE (-)": 1.0,
            "Rated Auxiliary Power (W)": 300.0,
            "Disable HVAC Biquadratics": False,
        },
    )
    ac_got = ac.biquad_params[1]["eir_plr"]
    hp_got = hp.biquad_params[1]["eir_plr"]
    ac_exp = np.array([0.8, 0.2, 0.0])
    hp_exp = np.array([0.89, 0.11, 0.0])
    print(f"AC (SEER={3.412/ac.eir:.2f}) eir_plr={ac_got}, expected={ac_exp}, dead eir_plf={ac.biquad_params[1].get('eir_plf')}")
    print(f"HP (HSPF={3.412/hp.eir:.2f}) eir_plr={hp_got}, expected={hp_exp}, dead eir_plf={hp.biquad_params[1].get('eir_plf')}")
    if not np.allclose(ac_got, ac_exp) or not np.allclose(hp_got, hp_exp):
        ac_bug_mult = ac.calculate_biquadratic_param("eir", 1, part_load_ratio=0.2)
        hp_bug_mult = hp.calculate_biquadratic_param("eir", 1, part_load_ratio=0.2)
        ac.biquad_params[1]["eir_plr"] = ac_exp
        hp.biquad_params[1]["eir_plr"] = hp_exp
        ac_fix_mult = ac.calculate_biquadratic_param("eir", 1, part_load_ratio=0.2)
        hp_fix_mult = hp.calculate_biquadratic_param("eir", 1, part_load_ratio=0.2)
        print(f"FAIL: PLR=0.2 EIR mult AC bug={ac_bug_mult:.4f} vs fix={ac_fix_mult:.4f} ({(ac_bug_mult/ac_fix_mult-1)*100:+.2f}%)")
        print(f"FAIL: PLR=0.2 EIR mult HP bug={hp_bug_mult:.4f} vs fix={hp_fix_mult:.4f} ({(hp_bug_mult/hp_fix_mult-1)*100:+.2f}%)")
        return 1
    if "eir_plf" in ac.biquad_params[1] or "eir_plf" in hp.biquad_params[1]:
        print("FAIL: dead typo key 'eir_plf' still present")
        return 1
    print("PASS: PLF coefficients written to 'eir_plr' for both AC and HP.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
