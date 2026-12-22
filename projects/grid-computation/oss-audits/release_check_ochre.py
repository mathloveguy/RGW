#!/usr/bin/env python3
"""OCHRE-01 against the released package (ochre-nrel 0.9.2 from PyPI).

Two questions, each answered from the imported package rather than a copied method:

1. ZIP scaling. With distinct real and reactive ZIP vectors (2 kW constant
   impedance; 1 kvar constant power), what does Equipment.run_zip() return at
   0.95 and 1.05 per unit?
2. Voltage path. Does Dwelling.update(schedule_inputs={"Voltage (-)": v}), the
   call shown in the package's docs/source/ControllerIntegration.rst, reach the
   equipment that runs the ZIP model?

Setup used on 21 December 2026 (Python 3.12; OCHRE 0.9.2 requires <3.13):
    python3.12 -m venv venv && . venv/bin/activate
    pip install ochre-nrel==0.9.2 "pyarrow<17"
OCHRE imports tkinter for its GUI at package import. Where tkinter is absent,
put a stub module on PYTHONPATH; the GUI is not exercised here.

Exit status 0 when both observations match the recorded release behaviour.
"""
import datetime as dt
import os
import sys

import numpy as np

import ochre
from ochre import Dwelling
from ochre.Equipment import Equipment
from ochre.utils import default_input_path


class Probe(Equipment):
    name = "ZIP Probe"
    end_use = "Other"
    zone_name = None

    def update_internal_control(self):
        return "On"


def zip_check():
    # Real power: constant impedance. Reactive power: constant power.
    # pf chosen so q0 = 0.5 * p0, i.e. 1 kvar at 2 kW.
    pf = float(np.cos(np.arctan(0.5)))
    eq = Probe(
        start_time=dt.datetime(2018, 1, 15),
        time_res=dt.timedelta(minutes=10),
        duration=dt.timedelta(hours=1),
        verbosity=0,
        save_results=False,
        Zp=1.0, Ip=0.0, Pp=0.0,
        Zq=0.0, Iq=0.0, Pq=1.0,
        pf=pf,
    )
    rows = []
    for v in (0.95, 1.05):
        eq.electric_kw = 2.0
        eq.run_zip(v)
        expected = (2.0 * v**2, 1.0)
        swapped = (2.0, 1.0 * v**2)
        got = (float(eq.electric_kw), float(eq.reactive_kvar))
        rows.append((v, expected, swapped, got))
    return rows


def dwelling_check(hours=6):
    hpxml = os.path.join(default_input_path, "Input Files", "bldg0112631-up11.xml")
    sched = os.path.join(default_input_path, "Input Files", "bldg0112631_schedule.csv")
    weather = os.path.join(default_input_path, "Weather", "USA_CO_Denver.Intl.AP.725650_TMY3.epw")
    out = {}
    for v in (1.00, 0.95):
        dw = Dwelling(
            start_time=dt.datetime(2018, 1, 15),
            time_res=dt.timedelta(minutes=10),
            duration=dt.timedelta(hours=hours),
            hpxml_file=hpxml,
            hpxml_schedule_file=sched,
            weather_file=weather,
            verbosity=3,
            save_results=False,
            seed=0,
        )
        zip_equipment = [e for e in dw.equipment.values() if getattr(e, "zip_data", None)]
        seen = set()
        p_sum = q_sum = 0.0
        for _ in dw.sim_times:
            dw.update(schedule_inputs={"Voltage (-)": v})
            for e in zip_equipment:
                seen.add(e.current_schedule.get("Voltage (-)", "absent"))
            p_sum += dw.total_p_kw
            q_sum += dw.total_q_kvar
        out[v] = {
            "zip_equipment": sorted(e.name for e in zip_equipment),
            "voltages_seen": seen,
            "dwelling_voltage": dw.voltage,
            "p_sum": p_sum,
            "q_sum": q_sum,
        }
    return out


def main():
    print(f"OCHRE {ochre.__version__ if hasattr(ochre, '__version__') else '?'} from {os.path.dirname(ochre.__file__)}")
    ok = True

    print("\n1. Equipment.run_zip with Z real (2 kW) and P reactive (1 kvar)")
    for v, expected, swapped, got in zip_check():
        match_swapped = np.allclose(got, swapped, atol=1e-12)
        match_expected = np.allclose(got, expected, atol=1e-12)
        print(f"   v = {v:.2f}: expected (P, Q) = ({expected[0]:.4f}, {expected[1]:.4f}); "
              f"returned ({got[0]:.4f}, {got[1]:.4f}); swapped scaling {'matches' if match_swapped else 'does not match'}")
        ok &= match_swapped and not match_expected

    print("\n2. Dwelling.update(schedule_inputs={'Voltage (-)': v}), bundled bldg0112631-up11, 6 h at 10 min")
    d = dwelling_check()
    for v, r in d.items():
        print(f"   v = {v:.2f}: dwelling.voltage = {r['dwelling_voltage']}; "
              f"voltages seen by {len(r['zip_equipment'])} ZIP equipment = {sorted(map(str, r['voltages_seen']))}; "
              f"sum P = {r['p_sum']:.6f} kW-steps, sum Q = {r['q_sum']:.6f} kvar-steps")
    dropped = all(r["voltages_seen"] <= {"absent", 1} for r in d.values())
    identical = (abs(d[1.00]["p_sum"] - d[0.95]["p_sum"]) < 1e-9
                 and abs(d[1.00]["q_sum"] - d[0.95]["q_sum"]) < 1e-9)
    print(f"   voltage reaches equipment: {not dropped}; dwelling P and Q identical at 0.95 and 1.00: {identical}")
    ok &= dropped and identical

    print("\nrelease behaviour as recorded" if ok else "\nrelease behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
