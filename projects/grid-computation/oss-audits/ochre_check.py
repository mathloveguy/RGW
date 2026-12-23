"""Focused reproduction of OCHRE-01 on an imported release or dev package.

Run with the pinned v0.9.2 wheel, then with PYTHONPATH pointing to the pinned
source archive. Use --verify-zip-fix only after the two-line ZIP repair on a
scratch copy. --dwelling adds the independent documented voltage-input check.
"""

import argparse
import datetime as dt
import hashlib
import inspect
import math
from pathlib import Path

import numpy as np
import ochre
import pandas as pd
from ochre.Equipment import Equipment, ScheduledLoad
from ochre.utils import default_input_path, load_csv

START = dt.datetime(2018, 1, 15)
STEP = dt.timedelta(minutes=10)
DURATION = dt.timedelta(hours=1)
OPTIONS = {
    "start_time": START,
    "time_res": STEP,
    "duration": DURATION,
    "verbosity": 0,
    "save_results": False,
    "seed": 0,
}
ZIP_KEYS = ("Zp", "Ip", "Pp", "Zq", "Iq", "Pq", "pf")


def coefficients(p, q, pf):
    return dict(zip(ZIP_KEYS, [*p, *q, pf]))


def expected(p0, p, q, pf, v, v0=1):
    """Documented polynomial with Q0 obtained from nominal power factor."""
    r = v / v0
    p_factor = p[0] * r * r + p[1] * r + p[2]
    q_factor = q[0] * r * r + q[1] * r + q[2]
    q0 = p0 * math.tan(math.acos(pf))
    return p0 * p_factor, q0 * q_factor


def run_zip(eq, p0, v, v0=1):
    eq.electric_kw = p0
    eq.run_zip(v, v0)
    return eq.electric_kw, eq.reactive_kvar


def same(a, b):
    return np.allclose(a, b, rtol=1e-10, atol=1e-10)


def require_zip_result(eq, label, p0, p, q, pf, v, fixed, v0=1):
    actual = run_zip(eq, p0, v, v0)
    target = expected(p0, p, q, pf, v, v0)
    transposed = expected(p0, q, p, pf, v, v0)
    if v == 0:
        assert same(actual, (0, 0)), (label, actual)
    elif v == v0:
        assert same(actual, (p0, p0 * math.tan(math.acos(pf)))), (label, actual)
    else:
        assert same(actual, target if fixed else transposed), (label, v, actual, target, transposed)
    return actual, target, transposed


def check_zip(fixed):
    p, q, pf = [1.0, 0.0, 0.0], [0.0, 0.0, 1.0], 2 / math.sqrt(5)
    eq = Equipment(**OPTIONS, **coefficients(p, q, pf))
    assert same(eq.zip_data[0], p) and same(eq.zip_data[1], q)
    for v in (0.0, 0.95, 1.0, 1.05):
        actual, target, _ = require_zip_result(eq, "distinct", 2, p, q, pf, v, fixed)
        if v != 0:
            print(
                f"Distinct vector v={v:.2f}: actual ({actual[0]:.6f}, {actual[1]:.6f}), expected ({target[0]:.6f}, {target[1]:.6f})"
            )
    require_zip_result(eq, "nonunit nominal voltage", 2, p, q, pf, 0.95, fixed, 1.05)
    require_zip_result(eq, "negative nominal real", -2, p, q, pf, 1.05, fixed)

    table = load_csv("ZIP Parameters.csv", index_col="Equipment Name")
    path = Path(default_input_path) / "ZIP Parameters.csv"
    print(
        "Built-in ZIP file:",
        path,
        "normalized SHA256",
        hashlib.sha256(path.read_text().encode()).hexdigest(),
    )
    table = table.loc[table["Included in OCHRE"]]
    mismatched_p, mismatched_q, mismatched_either = set(), set(), set()
    distinct = 0
    count = 0
    samples = {
        "ASHP Heater",
        "Air Conditioner",
        "Electric Baseboard",
        "Refrigerator",
        "MELs",
        "Dishwasher",
    }
    p0 = 3.0
    for name, row in table.iterrows():
        p = [float(row[k]) for k in ZIP_KEYS[:3]]
        q = [float(row[k]) for k in ZIP_KEYS[3:6]]
        pf = float(row["pf"])
        eq = Equipment(**OPTIONS, **coefficients(p, q, pf))
        assert same(eq.zip_data[0], p) and same(eq.zip_data[1], q)
        distinct += not same(p, q)
        for v in (0.95, 1.0, 1.05):
            actual, target, _transposed = require_zip_result(eq, name, p0, p, q, pf, v, fixed)
            count += 1
            if v != 1:
                if not same(actual[0], target[0]):
                    mismatched_p.add(name)
                if not same(actual[1], target[1]):
                    mismatched_q.add(name)
                if not same(actual, target):
                    mismatched_either.add(name)
                if name in samples:
                    print(
                        f"{name:20s} v={v:.2f}: actual ({actual[0]:.6f}, {actual[1]:.6f}), expected ({target[0]:.6f}, {target[1]:.6f})"
                    )
    print(
        "Built-in included entries",
        len(table),
        "distinct vectors",
        distinct,
        "cases checked",
        count,
    )
    print(
        "At least one off-nominal mismatch by entry: real",
        len(mismatched_p),
        "reactive",
        len(mismatched_q),
        "either",
        len(mismatched_either),
    )
    if fixed:
        assert not mismatched_either
    else:
        assert mismatched_either


def scheduled_load():
    # Equal ZIP vectors make this test independent of the vector swap.
    schedule = pd.DataFrame({"Probe (kW)": 2.0}, index=pd.date_range(START, periods=6, freq=STEP))
    return ScheduledLoad(
        name="Probe",
        schedule=schedule,
        **OPTIONS,
        **coefficients([1.0, 0.0, 0.0], [1.0, 0.0, 0.0], 2 / math.sqrt(5)),
    )


def check_schedule():
    eq = scheduled_load()
    eq.update(schedule_inputs={"Voltage (-)": 0.95})
    voltage = eq.current_schedule.get("Voltage (-)")
    print(
        "ScheduledLoad update:",
        eq.all_schedule_inputs,
        "voltage received",
        voltage,
        "P,Q",
        eq.electric_kw,
        eq.reactive_kvar,
    )
    assert voltage is None and same((eq.electric_kw, eq.reactive_kvar), (2.0, 1.0))
    eq = scheduled_load()
    eq.update_inputs()
    eq.current_schedule["Voltage (-)"] = 0.95
    eq.update_model()
    print(
        "Same ScheduledLoad with voltage inserted after input filtering:",
        eq.electric_kw,
        eq.reactive_kvar,
    )
    assert same((eq.electric_kw, eq.reactive_kvar), (1.805, 0.9025))


def check_dwelling():
    root = Path(default_input_path)
    opts = {
        "start_time": START,
        "time_res": STEP,
        "duration": dt.timedelta(days=1),
        "hpxml_file": str(root / "Input Files" / "bldg0112631-up11.xml"),
        "hpxml_schedule_file": str(root / "Input Files" / "bldg0112631_schedule.csv"),
        "weather_file": str(root / "Weather" / "USA_CO_Denver.Intl.AP.725650_TMY3.epw"),
        "verbosity": 0,
        "save_results": False,
        "seed": 0,
    }
    previous = None
    for v in (1.0, 0.95, 1.05):
        dw = ochre.Dwelling(**opts)
        eqs = [eq for eq in dw.equipment.values() if eq.is_electric and eq.zip_data is not None]
        dw.update(schedule_inputs={"Voltage (-)": v})
        actual = (dw.total_p_kw, dw.total_q_kvar)
        forwarded = [eq.name for eq in eqs if "Voltage (-)" in eq.current_schedule]
        print(
            f"Dwelling first step requested={v:.2f}, stored={dw.voltage:.2f}, P,Q={actual}, ZIP equipment={len(eqs)}, voltage key received={forwarded}"
        )
        assert dw.voltage == v and not forwarded and eqs
        if previous is not None:
            assert same(previous, actual)
        previous = actual


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify-zip-fix", action="store_true")
    ap.add_argument(
        "--zip-only", action="store_true", help="Skip the independent voltage forwarding check"
    )
    ap.add_argument("--dwelling", action="store_true")
    args = ap.parse_args()
    if args.zip_only and args.dwelling:
        ap.error("--zip-only and --dwelling are mutually exclusive")
    module_path = Path(inspect.getfile(Equipment))
    print(
        "OCHRE",
        ochre.__version__,
        "import",
        module_path,
        "normalized SHA256",
        hashlib.sha256(module_path.read_text().encode()).hexdigest(),
    )
    check_zip(args.verify_zip_fix)
    if not args.zip_only:
        check_schedule()
    if args.dwelling:
        check_dwelling()
    print(
        "Focused checks passed",
        "with only ZIP repair" if args.verify_zip_fix else "on unmodified source",
    )


if __name__ == "__main__":
    main()
