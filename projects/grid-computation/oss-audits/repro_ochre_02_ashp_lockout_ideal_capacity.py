#!/usr/bin/env python3
"""
Reproduction script for OCHRE Bug 02: ASHPHeater.update_internal_control() in
ideal-capacity mode shuts off BOTH heat pump and backup electric resistance
whenever outdoor temperature is below hp_lockout_temp and heating load <=
phantom (locked-out) heat pump capacity.

Root cause in ochre/Equipment/HVAC.py (ASHPHeater.update_internal_control):
  In ideal-capacity mode (default for time_res >= 5 min and all 4-speed
  variable-speed heat pumps), update_internal_control() computes:
    hp_capacity = HeatPumpHeater.update_capacity(self)
    er_capacity = self.update_er_capacity(hp_capacity)  # capacity_ideal - hp_capacity
  BEFORE checking `t_ext_db < self.hp_lockout_temp` and forcing `hp_on = False`.
  When `0 < capacity_ideal <= hp_capacity_max`, `er_capacity` evaluates to 0
  (`er_on = False`), then `hp_on` is set to `False`, so the controller returns
  'Off'. On the next step, indoor temperature has fallen below setpoint and ER
  fires with a sharp overshoot spike, causing sawtooth cycling, inflated winter
  peak electric demand, and artificial unmet heating load.

Simulation parameters:
  - Case A (unmodified bundled example): BEopt_example.xml +
    BEopt_example_schedule.csv + USA_CO_Denver.Intl.AP.725650_TMY3.epw,
    start_time = 2018-12-30 00:00, time_res = 10 min, duration = 2 days,
    seed = 0, default hp_lockout_temp = 0 F (-17.78 C).
  - Case B (ResStock ASHP with OS-HPXML standard 30 F / -1.11 C switchover):
    bldg0112631-up11.xml + bldg0112631_schedule.csv +
    USA_CO_Denver.Intl.AP.725650_TMY3.epw, start_time = 2018-01-01 00:00,
    time_res = 10 min, duration = 14 days, seed = 0,
    Heat Pump Lockout Temperature (C) = -1.1111111111111112 (30 F).

Usage:
  python repro_ochre_02_ashp_lockout_ideal_capacity.py              # Exits 0 on unpatched HEAD
  python repro_ochre_02_ashp_lockout_ideal_capacity.py --verify-fix # Exits 0 ONLY after patch
"""

import argparse
import datetime as dt
import os
import sys

from ochre import Dwelling
from ochre.utils import default_input_path


def run_case_a_beopt_unmodified():
    hpxml = os.path.join(default_input_path, "Input Files", "BEopt_example.xml")
    sched = os.path.join(default_input_path, "Input Files", "BEopt_example_schedule.csv")
    weather = os.path.join(default_input_path, "Weather", "USA_CO_Denver.Intl.AP.725650_TMY3.epw")

    dw = Dwelling(
        start_time=dt.datetime(2018, 12, 30, 0, 0),
        time_res=dt.timedelta(minutes=10),
        duration=dt.timedelta(days=2),
        hpxml_file=hpxml,
        hpxml_schedule_file=sched,
        weather_file=weather,
        verbosity=7,
        metrics_verbosity=7,
        save_results=False,
        seed=0,
    )
    df, metrics, _ = dw.simulate()
    heater = dw.get_equipment_by_end_use("HVAC Heating")
    oat = dw.envelope.schedule.loc[df.index, "Ambient Dry Bulb (C)"]
    lockout_mask = oat < heater.hp_lockout_temp
    sub = df.loc[lockout_mask]
    # Steps where indoor temp is at/below setpoint (actually needing heat) yet HVAC is Off
    # Note: on Dec 31 23:00 setpoint drops from 21.67C to 18.33C so coasting down is legitimate;
    # at 22:30 & 22:50 setpoint is 21.67C and at 23:40-23:50 T_in <= 18.33C!
    spurious_off = int(
        (
            (sub["HVAC Heating Mode"] == "Off")
            & (sub["Temperature - Indoor (C)"] <= sub["HVAC Heating Setpoint (C)"] + 0.15)
        ).sum()
    )
    return {
        "lockout_temp_c": float(heater.hp_lockout_temp),
        "lockout_steps": int(lockout_mask.sum()),
        "spurious_off_steps": spurious_off,
        "er_on_steps": int((sub["HVAC Heating Mode"] == "ER On").sum()),
        "max_er_kw_lockout": float(sub["HVAC Heating ER Power (kW)"].max()),
        "min_t_lockout_22h": float(sub.loc[sub.index.hour == 22, "Temperature - Indoor (C)"].min()),
        "unmet_c_hr": float(metrics["Unmet Heating Load (C-hours)"]),
    }


def run_case_b_resstock_30f():
    hpxml = os.path.join(default_input_path, "Input Files", "bldg0112631-up11.xml")
    sched = os.path.join(default_input_path, "Input Files", "bldg0112631_schedule.csv")
    weather = os.path.join(default_input_path, "Weather", "USA_CO_Denver.Intl.AP.725650_TMY3.epw")
    lockout_c = -1.1111111111111112  # 30 F

    dw = Dwelling(
        start_time=dt.datetime(2018, 1, 1, 0, 0),
        time_res=dt.timedelta(minutes=10),
        duration=dt.timedelta(days=14),
        hpxml_file=hpxml,
        hpxml_schedule_file=sched,
        weather_file=weather,
        verbosity=7,
        metrics_verbosity=7,
        save_results=False,
        seed=0,
        Equipment={"HVAC Heating": {"Heat Pump Lockout Temperature (C)": lockout_c}},
    )
    df, metrics, _ = dw.simulate()
    oat = dw.envelope.schedule.loc[df.index, "Ambient Dry Bulb (C)"]
    lockout_mask = oat < lockout_c
    sub = df.loc[lockout_mask]
    return {
        "lockout_temp_c": lockout_c,
        "lockout_steps": int(lockout_mask.sum()),
        "off_steps": int((sub["HVAC Heating Mode"] == "Off").sum()),
        "er_on_steps": int((sub["HVAC Heating Mode"] == "ER On").sum()),
        "min_t_in_lockout": float(sub["Temperature - Indoor (C)"].min()),
        "setpoint_c": float(sub["HVAC Heating Setpoint (C)"].iloc[0]),
        "peak_total_kw": float(metrics["Peak Electric Power (kW)"]),
        "peak_hvac_kw": float(df["HVAC Heating Electric Power (kW)"].max()),
        "unmet_c_hr": float(metrics["Unmet Heating Load (C-hours)"]),
        "hvac_kwh": float(metrics["HVAC Heating Electric Energy (kWh)"]),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Verify that backup ER engages continuously below hp_lockout_temp without spurious Off steps.",
    )
    args = parser.parse_args()

    a = run_case_a_beopt_unmodified()
    b = run_case_b_resstock_30f()

    print("=== Case A: Unmodified BEopt_example.xml + Denver TMY3 (Dec 30-31, 10-min, default 0 F / -17.78 C lockout) ===")
    print(
        f"  Lockout steps (OAT < {a['lockout_temp_c']:.2f} C): {a['lockout_steps']}, "
        f"spurious Off steps needing heat: {a['spurious_off_steps']}, ER On steps: {a['er_on_steps']}"
    )
    print(
        f"  Min indoor temp during 22:00-23:00 (setpoint 21.67 C): {a['min_t_lockout_22h']:.3f} C, "
        f"Max ER spike: {a['max_er_kw_lockout']:.3f} kW, Unmet Heating: {a['unmet_c_hr']:.4f} C-hours"
    )

    print("\n=== Case B: bldg0112631-up11.xml + Denver TMY3 (Jan 1-14, 10-min, 30 F / -1.11 C lockout) ===")
    off_pct = b["off_steps"] / b["lockout_steps"] * 100.0
    print(
        f"  Lockout steps (OAT < {b['lockout_temp_c']:.2f} C): {b['lockout_steps']}, "
        f"Off during lockout: {b['off_steps']} ({off_pct:.1f}%), ER On: {b['er_on_steps']}"
    )
    print(
        f"  Min indoor temp during lockout: {b['min_t_in_lockout']:.3f} C (setpoint {b['setpoint_c']:.3f} C)"
    )
    print(
        f"  Whole-home Peak Electric Power: {b['peak_total_kw']:.3f} kW | "
        f"HVAC Peak: {b['peak_hvac_kw']:.3f} kW | "
        f"Unmet Heating: {b['unmet_c_hr']:.3f} C-hours | "
        f"HVAC Energy: {b['hvac_kwh']:.3f} kWh"
    )

    if args.verify_fix:
        assert a["spurious_off_steps"] == 0, f"Case A still had spurious Off steps: {a}"
        assert a["min_t_lockout_22h"] >= 21.60, f"Case A indoor temp dropped below setpoint: {a}"
        assert a["unmet_c_hr"] < 1e-6, f"Case A still has unmet heating load: {a}"
        assert b["off_steps"] == 0, f"Case B still turned Off during lockout: {b}"
        assert b["er_on_steps"] == b["lockout_steps"], f"Case B did not engage ER on all lockout steps: {b}"
        assert b["unmet_c_hr"] < 1e-6, f"Case B still has unmet heating load: {b}"
        assert b["peak_total_kw"] < 9.5, f"Case B still has sawtooth peak spike: {b}"
        print("\n[VERIFY-FIX PASSED] Zero spurious Off steps, zero unmet heating load, and smooth ER backup.")
        return 0
    else:
        if a["spurious_off_steps"] >= 3 and b["off_steps"] > 200 and b["unmet_c_hr"] > 2.0:
            print(
                f"\n[BUG CONFIRMED] Unpatched ASHPHeater shut off both HP and ER on "
                f"{b['off_steps']}/{b['lockout_steps']} ({off_pct:.1f}%) lockout steps in Case B "
                f"(inflating whole-home peak to {b['peak_total_kw']:.3f} kW and causing "
                f"{b['unmet_c_hr']:.3f} C-hours unmet heating) and {a['spurious_off_steps']} steps in unmodified Case A."
            )
            return 0
        print("\n[UNEXPECTED] Bug not reproduced (is the fix already applied?).")
        return 1


if __name__ == "__main__":
    sys.exit(main())
