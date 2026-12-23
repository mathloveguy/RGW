"""Four local ZIP and voltage-forwarding interventions. See OCHRE_VOLTAGE.md."""

import argparse
from datetime import timedelta
from pathlib import Path

import numpy as np
from ochre import Dwelling
from ochre.utils import default_input_path

from ochre_check import START, STEP, scheduled_load

KEY = "Voltage (-)"
DAY = timedelta(days=1)
N = DAY // STEP
LEVELS = {
    "dev": (False, False),
    "fixed": (True, False),
    "forwarding": (False, True),
    "together": (True, True),
}


def make_dwelling():
    root = Path(default_input_path)
    return Dwelling(
        start_time=START,
        time_res=STEP,
        duration=DAY,
        hpxml_file=str(root / "Input Files" / "bldg0112631-up11.xml"),
        hpxml_schedule_file=str(root / "Input Files" / "bldg0112631_schedule.csv"),
        weather_file=str(root / "Weather" / "USA_CO_Denver.Intl.AP.725650_TMY3.epw"),
        verbosity=0,
        save_results=False,
        seed=0,
    )


def collect(request, forwarded):
    dw = make_dwelling()
    totals = []
    reference = []
    for v in request:
        dw.update(schedule_inputs={} if v is None else {KEY: v})
        assert dw.voltage == (1 if v is None else v)
        row = {}
        visits = 0
        for name, e in dw.equipment.items():
            row[name] = (e.electric_kw, e.reactive_kvar, e.zip_data)
            if e.is_electric and e.zip_data is not None:
                visits += 1
                assert e.current_schedule.get(KEY) == (v if forwarded else None)
        assert visits == 10
        totals.append((dw.total_p_kw, dw.total_q_kvar))
        reference.append(row)
    return np.array(totals), reference


def predict(steps, request, correct):
    out = []
    for row, v in zip(steps, request, strict=True):
        real, reactive = 0.0, 0.0
        for p0, q0, data in row.values():
            if data is None or v in (1.0, None):
                real += p0
                reactive += q0
            else:
                p, q, _ = data
                if not correct:
                    p, q = q, p
                real += p0 * (p[0] * v * v + p[1] * v + p[2])
                reactive += q0 * (q[0] * v * v + q[1] * v + q[2])
        out.append((real, reactive))
    return np.array(out)


def run(name):
    correct, forwarded = LEVELS[name]
    probe = scheduled_load()
    for v in (0.95, None, 1.05, 0.0, None, 1.0):
        probe.update(schedule_inputs={} if v is None else {KEY: v})
        r = v if forwarded and v is not None else 1.0
        np.testing.assert_allclose(
            (probe.electric_kw, probe.reactive_kvar), (2 * r * r, r * r), atol=1e-10, rtol=0.0
        )
    nominal, steps = collect([None] * N, forwarded)
    for desc, request in [
        ("lower", [0.95] * N),
        ("higher", [1.05] * N),
        ("sequence", [0.95, None, 1.05, 1.0] * (N // 4)),
    ]:
        measured, _ = collect(request, forwarded)
        target = predict(steps, request, True)
        expected = predict(steps, request, correct) if forwarded else nominal
        energy = measured.sum(axis=0) / 6
        kwh, kvarh = energy
        p, q = np.max(np.abs(measured - target), axis=0)
        print(
            f"{name:10s} {desc:9s} {kwh:.8f} kWh {kvarh:.8f} kvarh "
            f"max difference from labeled model {p:.8f} kW {q:.8f} kvar "
            f"implementation residual {abs(measured - expected).max():.2e}"
        )
        np.testing.assert_allclose(measured, expected, atol=1e-8, rtol=0.0)
        assert bool(np.allclose(measured, target, atol=1e-8, rtol=0.0)) == (forwarded and correct)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", choices=LEVELS)
    run(ap.parse_args().case)
