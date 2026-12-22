#!/usr/bin/env python3
"""OCHRE-02 against the released package (ochre-nrel 0.9.2): heating demand at lockout.

The earlier record counted heat pump steps that were 'Off' below the lockout
temperature. An off step may be ordinary coasting. Here every ASHPHeater
control decision is recorded with the ideal capacity OCHRE itself solves for
that step (the heat that holds the setpoint) and the heat actually delivered.

Below the lockout temperature each step falls in one of four groups:
  coast   ideal capacity <= 0 (normal; nothing needed);
  met     ideal capacity > 0 and the backup delivers it;
  short   ideal capacity > 0 and the backup delivers only part of it;
  missed  ideal capacity > 0 and nothing is delivered.

Cases (bundled inputs, Denver TMY3, 10 min steps, ideal capacity):
  A. bldg0112631-up11, 1-14 January, lockout -1.11 degC (30 F), as in the earlier repro.
  B. BEopt_example, 30-31 December, package default lockout -17.78 degC (0 F).

A counterfactual rerun of case A changes one line of the release logic in this
harness (the locked-out heat pump counts as zero capacity when the backup is
sized) to show what the missed steps change. It is not the stored patch, which
does not apply to the 0.9.2 wheel.

Setup as in release_check_ochre.py. Exit status 0 when every off step below
lockout in case A had positive demand that the heat pump alone could have met,
and the counterfactual has none.
"""
import datetime as dt
import os
import sys

import numpy as np

from ochre import Dwelling
from ochre.Equipment.HVAC import ASHPHeater, HeatPumpHeater
from ochre.utils import default_input_path

LOG = []
_orig_control = ASHPHeater.update_internal_control
_orig_capacity = ASHPHeater.update_capacity


FIX = False  # counterfactual: drop heat pump capacity before sizing the backup


def _fixed_control(self):
    """Release logic with one change: a locked-out heat pump counts as zero capacity
    when the backup is sized. Used only for the counterfactual run."""
    if not self.use_ideal_capacity:
        return _orig_control(self)
    self.update_setpoint()
    hp_capacity = HeatPumpHeater.update_capacity(self)
    t_ext_db = self.current_schedule["Ambient Dry Bulb (C)"]
    if self.hp_lockout_temp is not None and t_ext_db < self.hp_lockout_temp:
        hp_capacity = 0
    hp_on = hp_capacity > 0
    er_on = self.update_er_capacity(hp_capacity) > 0
    if er_on:
        return "HP and ER On" if hp_on else "ER On"
    return "HP On" if hp_on else "Off"


def _control(self):
    mode = _fixed_control(self) if FIX else _orig_control(self)
    LOG.append({
        "time": self.current_time,
        "t_ext": self.current_schedule["Ambient Dry Bulb (C)"],
        "lockout": self.hp_lockout_temp,
        "ideal_w": float(self.capacity_ideal),
        "hp_max_w": float(self.capacity_max),
        "requested": mode,
    })
    return mode


def _capacity(self):
    total = _orig_capacity(self)
    if LOG and LOG[-1]["time"] == self.current_time:
        LOG[-1]["mode"] = self.mode
        LOG[-1]["delivered_w"] = float(total)
        LOG[-1]["er_w"] = float(self.er_capacity)
    return total


ASHPHeater.update_internal_control = _control
ASHPHeater.update_capacity = _capacity


def run(hpxml, sched, start, days, lockout_c=None):
    LOG.clear()
    kwargs = {}
    if lockout_c is not None:
        kwargs["Equipment"] = {"HVAC Heating": {"Heat Pump Lockout Temperature (C)": lockout_c}}
    dw = Dwelling(
        start_time=start, time_res=dt.timedelta(minutes=10), duration=dt.timedelta(days=days),
        hpxml_file=os.path.join(default_input_path, "Input Files", hpxml),
        hpxml_schedule_file=os.path.join(default_input_path, "Input Files", sched),
        weather_file=os.path.join(default_input_path, "Weather", "USA_CO_Denver.Intl.AP.725650_TMY3.epw"),
        verbosity=7, metrics_verbosity=7, save_results=False, seed=0, **kwargs)
    df, metrics, _ = dw.simulate()
    # update_capacity is not called in an 'Off' step, so nothing is delivered there.
    rows = [dict(r, mode=r.get("mode", r["requested"]), delivered_w=r.get("delivered_w", 0.0)) for r in LOG]
    assert all(r["requested"] == "Off" for r in LOG if "delivered_w" not in r)
    lock = [r for r in rows if r["t_ext"] < r["lockout"]]
    groups = {"coast": [], "met": [], "short": [], "missed": []}
    for r in lock:
        need = r["ideal_w"] > 1.0
        got = r["delivered_w"]
        if not need:
            groups["coast"].append(r)
        elif got <= 1.0:
            groups["missed"].append(r)
        elif got < r["ideal_w"] - 1.0:
            groups["short"].append(r)
        else:
            groups["met"].append(r)
    # Missed steps whose demand the heat pump alone could have met.
    hp_could = sum(r["ideal_w"] <= r["hp_max_w"] for r in groups["missed"])
    deficit_kwh = sum(max(r["ideal_w"] - r["delivered_w"], 0) for r in lock) / 1e3 / 6
    tin = df["Temperature - Indoor (C)"]
    tset = df["HVAC Heating Setpoint (C)"]
    return {
        "steps": len(rows), "lockout_steps": len(lock),
        **{k: len(v) for k, v in groups.items()},
        "missed_hp_could": hp_could,
        "missed_median_kw": float(np.median([r["ideal_w"] for r in groups["missed"]]) / 1e3) if groups["missed"] else 0.0,
        "deficit_kwh": deficit_kwh,
        "min_margin_c": float((tin - tset).min()),
        "unmet_c_h": float(metrics.get("Unmet Heating Load (C-hours)", float("nan"))),
        "hvac_kwh": float(metrics["HVAC Heating Electric Energy (kWh)"]),
        "hvac_peak_kw": float(df["HVAC Heating Electric Power (kW)"].max()),
        "peak_kw": float(metrics["Peak Electric Power (kW)"]),
    }


def show(label, r):
    print(f"\n{label}")
    print(f"  heater steps {r['steps']}; below lockout {r['lockout_steps']}: coast {r['coast']}, met {r['met']}, "
          f"short {r['short']}, missed {r['missed']} (heat pump alone could meet {r['missed_hp_could']}; "
          f"median missed demand {r['missed_median_kw']:.2f} kW)")
    print(f"  heat not delivered below lockout {r['deficit_kwh']:.2f} kWh_th; lowest indoor minus setpoint "
          f"{r['min_margin_c']:+.2f} degC; unmet heating {r['unmet_c_h']:.3f} degC-h")
    print(f"  heating electricity {r['hvac_kwh']:.2f} kWh; heating peak {r['hvac_peak_kw']:.3f} kW; "
          f"whole-home peak {r['peak_kw']:.3f} kW")


def main():
    a = run("bldg0112631-up11.xml", "bldg0112631_schedule.csv", dt.datetime(2018, 1, 1), 14, lockout_c=-10 / 9)
    show("A. bldg0112631-up11, 1-14 Jan, lockout -1.11 degC", a)
    b = run("BEopt_example.xml", "BEopt_example_schedule.csv", dt.datetime(2018, 12, 30), 2)
    show("B. BEopt_example, 30-31 Dec, default lockout -17.78 degC", b)
    global FIX
    FIX = True
    af = run("bldg0112631-up11.xml", "bldg0112631_schedule.csv", dt.datetime(2018, 1, 1), 14, lockout_c=-10 / 9)
    show("A with the locked-out heat pump counted as zero when sizing the backup (counterfactual)", af)
    FIX = False
    ok = a["missed"] > 0 and a["coast"] == 0 and a["missed_hp_could"] == a["missed"] and af["missed"] == 0
    print("\nrelease behaviour as recorded" if ok else "\nrelease behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
