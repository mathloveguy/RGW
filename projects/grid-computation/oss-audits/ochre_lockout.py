"""Inspect model-requested heating demand at ASHP lockout on actual OCHRE.

Read-only observation of the normal controller, followed by deterministic
same-state replays of one selected missed call. The interventions act only on
one replayed time step and do not edit OCHRE source.
"""

import argparse
import datetime as dt
import hashlib
import inspect
import json
import statistics
from collections import Counter
from pathlib import Path

import numpy as np
import ochre
from ochre.Equipment.HVAC import ASHPHeater
from ochre.utils import default_input_path

CASES = {
    "default": {
        "start": dt.datetime(2018, 12, 30),
        "days": 2,
        "building": "BEopt_example.xml",
        "schedule": "BEopt_example_schedule.csv",
        "lockout": None,
    },
    "30F": {
        "start": dt.datetime(2018, 1, 1),
        "days": 14,
        "building": "bldg0112631-up11.xml",
        "schedule": "bldg0112631_schedule.csv",
        "lockout": -10 / 9,
    },
}


def model(case):
    root = Path(default_input_path)
    opts = {
        "start_time": case["start"],
        "time_res": dt.timedelta(minutes=10),
        "duration": dt.timedelta(days=case["days"]),
        "hpxml_file": str(root / "Input Files" / case["building"]),
        "hpxml_schedule_file": str(root / "Input Files" / case["schedule"]),
        "weather_file": str(root / "Weather" / "USA_CO_Denver.Intl.AP.725650_TMY3.epw"),
        "verbosity": 0,
        "save_results": False,
        "seed": 0,
    }
    if case["lockout"] is not None:
        opts["Equipment"] = {"HVAC Heating": {"Heat Pump Lockout Temperature (C)": case["lockout"]}}
    dw = ochre.Dwelling(**opts)
    heater = dw.get_equipment_by_end_use("HVAC Heating")
    assert isinstance(heater, ASHPHeater) and heater.use_ideal_capacity
    expected_lockout = -160 / 9 if case["lockout"] is None else case["lockout"]
    assert abs(heater.hp_lockout_temp - expected_lockout) < 1e-7
    assert heater.er_capacity_rated > 0
    return dw, heater


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def run(case, target=None, intervention=None):
    dw, heater = model(case)
    old_lockout = heater.hp_lockout_temp
    orig_control = heater.update_internal_control
    orig_er = heater.update_er_capacity
    records = []
    active = None
    step = None

    def observe_er(hp_capacity):
        nonlocal active
        requested = orig_er(hp_capacity)
        if active is None:
            return requested
        # This native method only calculates/returns capacity and changes no state.
        available_if_hp_zero = orig_er(0.0)
        effective = requested
        if intervention == "reallocate" and step == target and active["lockout"]:
            # Change only the capacity presented to the ER allocation during this
            # control decision. The subsequent native calculation executes normally.
            effective = available_if_hp_zero
        if "hp_proposed_W" in active:
            raise RuntimeError("Multiple ER allocation calls during one control decision")
        active.update(
            hp_proposed_W=float(hp_capacity),
            er_proposed_W=float(requested),
            er_if_hp_zero_W=float(available_if_hp_zero),
            er_used_for_mode_W=float(effective),
        )
        return effective

    def observe_control():
        nonlocal active
        oat = float(heater.current_schedule["Ambient Dry Bulb (C)"])
        active = {
            "step": step,
            "time": str(heater.current_time),
            "ambient_C": oat,
            "indoor_C": float(heater.zone.temperature),
            "setpoint_C": float(heater.current_schedule["HVAC Heating Setpoint (C)"]),
            "lockout": oat < old_lockout,
            "backup_permitted": oat < heater.er_lockout_temp,
            "backup_rated_W": float(heater.er_capacity_rated),
            "backup_fraction": float(heater.er_ext_capacity_frac),
            "external_hp": heater.ext_capacity,
            "external_er": heater.er_ext_capacity,
            "prior_mode": heater.mode,
            "mode_seconds": heater.time_in_mode.total_seconds(),
            "state_sha": digest(dw.envelope.states),
            "input_sha": digest(dw.envelope.inputs_init),
        }
        proposed = orig_control()
        active["ideal_W"] = float(heater.capacity_ideal)
        active["requested_mode"] = proposed
        active["hp_max_W"] = float(heater.capacity_max)
        assert "hp_proposed_W" in active
        records.append(active)
        active = None
        return proposed

    heater.update_er_capacity = observe_er
    heater.update_internal_control = observe_control
    n = len(dw.sim_times) if target is None else target + 1
    for step in range(n):
        if intervention == "allow_hp" and step == target:
            heater.hp_lockout_temp = None
        dw.update()
        if len(records) != step + 1:
            raise RuntimeError(
                "Expected exactly one internal heating decision each simulation step"
            )
        records[-1].update(
            executed_mode=heater.mode,
            delivered_W=float(heater.delivered_heat),
            electric_kW=float(heater.electric_kw),
            er_actual_W=float(heater.er_capacity),
            hp_actual_W=float(heater.capacity - heater.er_capacity),
        )
    return records, old_lockout


def eligible(row, tolerance=1.0):
    return (
        row["lockout"]
        and row["backup_permitted"]
        and row["external_hp"] is None
        and row["external_er"] is None
        and row["ideal_W"] > tolerance
        and row["er_if_hp_zero_W"] > tolerance
    )


def no_delivery(row):
    return row["executed_mode"] == "Off" and abs(row["delivered_W"]) < 1e-8


def missed_due_to_allocation(row, tolerance=1.0):
    return (
        eligible(row, tolerance)
        and row["requested_mode"] == "Off"
        and no_delivery(row)
        and row["hp_proposed_W"] > tolerance
        and row["er_proposed_W"] <= tolerance
    )


def brief(row):
    cols = (
        "step",
        "time",
        "ambient_C",
        "indoor_C",
        "setpoint_C",
        "ideal_W",
        "hp_proposed_W",
        "er_proposed_W",
        "er_if_hp_zero_W",
        "er_used_for_mode_W",
        "prior_mode",
        "requested_mode",
        "executed_mode",
        "delivered_W",
        "hp_actual_W",
        "er_actual_W",
        "electric_kW",
    )
    return {k: round(row[k], 6) if isinstance(row[k], float) else row[k] for k in cols}


def match_state(base, replay):
    for key in ("step", "time", "state_sha", "input_sha", "prior_mode", "mode_seconds"):
        assert base[key] == replay[key], (key, base[key], replay[key])
    for key in (
        "ambient_C",
        "indoor_C",
        "setpoint_C",
        "ideal_W",
        "hp_proposed_W",
        "er_proposed_W",
        "er_if_hp_zero_W",
    ):
        assert np.isclose(base[key], replay[key], atol=1e-7, rtol=1e-10), (
            key,
            base[key],
            replay[key],
        )


def report(name, case):
    rows, lockout = run(case)
    locked = [r for r in rows if r["lockout"]]
    print(f"--- {name}: {len(rows)} steps, HP threshold {lockout:.6f} C; locked {len(locked)} ---")
    print("Locked actual modes", Counter(r["executed_mode"] for r in locked))
    for tol in (0.0, 1.0, 10.0):
        positive = [r for r in locked if r["ideal_W"] > tol]
        possible = [r for r in locked if eligible(r, tol)]
        off_positive = [r for r in positive if no_delivery(r)]
        off_nonpositive = [r for r in locked if r["ideal_W"] <= tol and no_delivery(r)]
        attributed = [r for r in locked if missed_due_to_allocation(r, tol)]
        print(
            f"Demand >{tol:g} W: positive {len(positive)}, eligible backup {len(possible)}, off+positive {len(off_positive)}, "
            f"off+nonpositive {len(off_nonpositive)}, allocation misses {len(attributed)}"
        )
    gaps = [r for r in locked if missed_due_to_allocation(r)]
    if gaps:
        demand = [r["ideal_W"] for r in gaps]
        print(
            "Missed ideal demand W min,median,max",
            min(demand),
            statistics.median(demand),
            max(demand),
        )
        print(
            "Backup allocation could meet full ideal demand",
            sum(np.isclose(r["er_if_hp_zero_W"], r["ideal_W"]) for r in gaps),
            "of",
            len(gaps),
            "misses; indoor already at/below setpoint",
            sum(r["indoor_C"] <= r["setpoint_C"] for r in gaps),
        )
        witness = gaps[0]
        print("Baseline", brief(witness))
        for intervention in ("allow_hp", "reallocate"):
            replay, _ = run(case, witness["step"], intervention)
            matched = replay[-1]
            match_state(witness, matched)
            assert matched["delivered_W"] > 1
            if intervention == "allow_hp":
                assert matched["requested_mode"] == "HP On" and matched["executed_mode"] == "HP On"
            else:
                assert matched["requested_mode"] == "ER On" and matched["executed_mode"] == "ER On"
                assert abs(matched["hp_actual_W"]) < 1e-8
            print("Same-state replay", intervention, brief(matched))
    else:
        print("No positive-demand allocation failure found in this case.")
    no_need = [
        r for r in locked if r["ideal_W"] <= 0 and no_delivery(r) and r["er_if_hp_zero_W"] == 0
    ]
    if no_need:
        witness = no_need[0]
        print("No-demand control", brief(witness))
        replay, _ = run(case, witness["step"], "reallocate")
        matched = replay[-1]
        match_state(witness, matched)
        assert no_delivery(matched) and matched["requested_mode"] == "Off"
        print("Same-state no-demand reallocation", brief(matched))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--case", choices=(*CASES, "all"), default="all")
    ap.add_argument(
        "--out", type=Path, help="Optional scratch JSON of observations (no replay interventions)"
    )
    args = ap.parse_args()
    path = Path(inspect.getfile(ASHPHeater))
    print(
        "OCHRE",
        ochre.__version__,
        "import",
        path,
        "normalized SHA256",
        hashlib.sha256(path.read_text().encode()).hexdigest(),
    )
    selected = CASES if args.case == "all" else {args.case: CASES[args.case]}
    observations = {name: report(name, case) for name, case in selected.items()}
    if args.out:
        args.out.write_text(json.dumps(observations, sort_keys=True))


if __name__ == "__main__":
    main()
