#!/usr/bin/env python3
"""
Reproduction script for OCHRE Bug 01: Voltage-dependent ZIP model in Equipment
drops external "Voltage (-)" schedule_inputs AND transposes zip_p / zip_q.

Root causes in ochre/Equipment/Equipment.py:
  1. Equipment.run_zip() (lines 220-221) multiplies reactive_kvar by zip_p and
     electric_kw by zip_q (real and reactive ZIP coefficient vectors swapped).
  2. Equipment never registers or forwards "Voltage (-)" in update_inputs(), so
     Simulator.update_inputs() silently drops "Voltage (-)" from schedule_inputs
     when calling the documented API:
       dwelling.update(schedule_inputs={"Voltage (-)": v})
     (see docs/source/ControllerIntegration.rst).

Simulation parameters:
  - Unit check: ASHP Heater ZIP parameters from ochre/defaults/ZIP Parameters.csv
    (Zp=0.72, Ip=-0.98, Pp=1.26; Zq=14.78, Iq=-23.71, Pq=9.93; pf=0.84),
    nominal power P0 = 3.0 kW, evaluated at v = 0.95 p.u. and v = 1.05 p.u.
  - Whole-dwelling check: bundled bldg0112631-up11.xml + bldg0112631_schedule.csv
    + USA_CO_Denver.Intl.AP.725650_TMY3.epw, start_time = 2018-01-15 00:00,
    time_res = 10 min, duration = 1 day, seed = 0, evaluated at v = 0.95, 1.00,
    and 1.05 p.u. via dwelling.update(schedule_inputs={"Voltage (-)": v}).

Usage:
  python repro_ochre_01_zip_voltage_model.py              # Exits 0 on unpatched HEAD (confirms bug)
  python repro_ochre_01_zip_voltage_model.py --verify-fix # Exits 0 ONLY after patch is applied
"""

import argparse
import datetime as dt
import os
import sys
import numpy as np

from ochre import Dwelling
from ochre.Equipment import Equipment
from ochre.utils import default_input_path


class _AshpZipProbe(Equipment):
    name = "ASHP Heater Probe"
    end_use = "HVAC Heating"
    zone_name = None

    def update_internal_control(self):
        return "On"

    def calculate_power_and_heat(self):
        self.electric_kw = 3.0
        super().calculate_power_and_heat()


def run_unit_zip_check():
    p0 = 3.0
    zip_p = np.array([0.72, -0.98, 1.26])
    zip_q = np.array([14.78, -23.71, 9.93])
    pf = 0.84
    pf_mult = np.tan(np.arccos(pf))
    q0 = p0 * pf_mult

    eq = _AshpZipProbe(
        start_time=dt.datetime(2018, 1, 15, 0, 0),
        time_res=dt.timedelta(minutes=10),
        duration=dt.timedelta(hours=1),
        verbosity=0,
        save_results=False,
        Zp=zip_p[0],
        Ip=zip_p[1],
        Pp=zip_p[2],
        Zq=zip_q[0],
        Iq=zip_q[1],
        Pq=zip_q[2],
        pf=pf,
    )

    results = {}
    for v in (0.95, 1.05):
        v_vec = np.array([v**2, v, 1.0])
        expected_p = p0 * float(zip_p.dot(v_vec))
        expected_q = q0 * float(zip_q.dot(v_vec))

        eq.electric_kw = p0
        eq.run_zip(v)
        actual_p = float(eq.electric_kw)
        actual_q = float(eq.reactive_kvar)

        results[v] = {
            "p0": p0,
            "q0": q0,
            "expected_p": expected_p,
            "actual_p": actual_p,
            "expected_q": expected_q,
            "actual_q": actual_q,
            "expected_dp_pct": (expected_p - p0) / p0 * 100.0,
            "actual_dp_pct": (actual_p - p0) / p0 * 100.0,
            "expected_dq_pct": (expected_q - q0) / q0 * 100.0,
            "actual_dq_pct": (actual_q - q0) / q0 * 100.0,
        }
    return results


def run_dwelling_voltage_check():
    hpxml = os.path.join(default_input_path, "Input Files", "bldg0112631-up11.xml")
    sched = os.path.join(default_input_path, "Input Files", "bldg0112631_schedule.csv")
    weather = os.path.join(default_input_path, "Weather", "USA_CO_Denver.Intl.AP.725650_TMY3.epw")

    out = {}
    for v in (1.00, 0.95, 1.05):
        dw = Dwelling(
            start_time=dt.datetime(2018, 1, 15, 0, 0),
            time_res=dt.timedelta(minutes=10),
            duration=dt.timedelta(days=1),
            hpxml_file=hpxml,
            hpxml_schedule_file=sched,
            weather_file=weather,
            verbosity=8,
            metrics_verbosity=8,
            save_results=False,
            seed=0,
        )
        for _ in dw.sim_times:
            dw.update(schedule_inputs={"Voltage (-)": v})
        df, metrics, _ = dw.finalize()
        out[v] = {
            "total_kwh": float(metrics["Total Electric Energy (kWh)"]),
            "hvac_kwh": float(metrics["HVAC Heating Electric Energy (kWh)"]),
            "peak_kw": float(metrics["Peak Electric Power (kW)"]),
            "total_kvarh": float(metrics["Total Reactive Energy (kVARh)"]),
            "reported_v": float(df["Grid Voltage (-)"].mean()),
        }
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-fix",
        action="store_true",
        help="Verify that the patch fixes both ZIP transposition and Voltage propagation.",
    )
    args = parser.parse_args()

    unit = run_unit_zip_check()
    dw = run_dwelling_voltage_check()

    print("=== Part 1: Direct Equipment.run_zip() with ASHP Heater ZIP Parameters (P0 = 3.000 kW) ===")
    for v in (0.95, 1.05):
        r = unit[v]
        print(
            f"  v={v:.2f} p.u.: "
            f"P actual={r['actual_p']:.4f} kW ({r['actual_dp_pct']:+.2f}%) vs expected={r['expected_p']:.4f} kW ({r['expected_dp_pct']:+.2f}%) | "
            f"Q actual={r['actual_q']:.4f} kVAR ({r['actual_dq_pct']:+.2f}%) vs expected={r['expected_q']:.4f} kVAR ({r['expected_dq_pct']:+.2f}%)"
        )

    print("\n=== Part 2: Whole-Dwelling Voltage Response (bldg0112631-up11, Denver Jan 15, 1 day, 10-min) ===")
    nom = dw[1.00]
    for v in (1.00, 0.95, 1.05):
        r = dw[v]
        dp = (r["total_kwh"] - nom["total_kwh"]) / nom["total_kwh"] * 100.0
        dh = (r["hvac_kwh"] - nom["hvac_kwh"]) / nom["hvac_kwh"] * 100.0
        dq = (r["total_kvarh"] - nom["total_kvarh"]) / nom["total_kvarh"] * 100.0
        print(
            f"  v={v:.2f} (Grid Voltage reported={r['reported_v']:.2f}): "
            f"Total={r['total_kwh']:.3f} kWh ({dp:+.2f}%), "
            f"HVAC={r['hvac_kwh']:.3f} kWh ({dh:+.2f}%), "
            f"Peak={r['peak_kw']:.3f} kW, "
            f"Reactive={r['total_kvarh']:.3f} kVARh ({dq:+.2f}%)"
        )

    zip_swapped = (
        abs(unit[1.05]["actual_p"] - unit[1.05]["expected_p"]) > 0.5
        and abs(unit[1.05]["actual_q"] - unit[1.05]["expected_q"]) > 0.5
    )
    voltage_dropped = (
        abs(dw[0.95]["total_kwh"] - nom["total_kwh"]) < 1e-9
        and abs(dw[1.05]["total_kwh"] - nom["total_kwh"]) < 1e-9
        and abs(dw[1.05]["total_kvarh"] - nom["total_kvarh"]) < 1e-9
    )

    if args.verify_fix:
        for v in (0.95, 1.05):
            assert np.isclose(unit[v]["actual_p"], unit[v]["expected_p"], rtol=1e-9), (
                f"run_zip real power mismatch at v={v}: {unit[v]}"
            )
            assert np.isclose(unit[v]["actual_q"], unit[v]["expected_q"], rtol=1e-9), (
                f"run_zip reactive power mismatch at v={v}: {unit[v]}"
            )
        dp_low = (dw[0.95]["total_kwh"] - nom["total_kwh"]) / nom["total_kwh"]
        dp_high = (dw[1.05]["total_kwh"] - nom["total_kwh"]) / nom["total_kwh"]
        dq_low = (dw[0.95]["total_kvarh"] - nom["total_kvarh"]) / nom["total_kvarh"]
        dq_high = (dw[1.05]["total_kvarh"] - nom["total_kvarh"]) / nom["total_kvarh"]
        assert -0.05 < dp_low < -0.01, f"Unexpected CVR real power drop: {dp_low}"
        assert 0.01 < dp_high < 0.05, f"Unexpected overvoltage real power rise: {dp_high}"
        assert dq_low < -0.15, f"Unexpected reactive drop at 0.95 p.u.: {dq_low}"
        assert dq_high > 0.15, f"Unexpected reactive rise at 1.05 p.u.: {dq_high}"
        print(
            f"\n[VERIFY-FIX PASSED] ZIP vectors exact; Dwelling CVR_P={-dp_low/0.05:.2f}, CVR_Q={-dq_low/0.05:.2f}."
        )
        return 0
    else:
        if zip_swapped and voltage_dropped:
            print(
                "\n[BUG CONFIRMED] Both defects reproduced: "
                "(1) Equipment.run_zip swaps zip_p/zip_q (+32.94% vs +2.48% ASHP real power at 1.05 p.u.), and "
                "(2) Dwelling.update(schedule_inputs={'Voltage (-)': v}) silently drops voltage (0.00% change)."
            )
            return 0
        print("\n[UNEXPECTED] Bug not reproduced (is the fix already applied?).")
        return 1


if __name__ == "__main__":
    sys.exit(main())
