#!/usr/bin/env python3
"""PVLIB-01 and PVLIB-02 against the released package (pvlib 0.16.2 from PyPI).

PVLIB-01. bishop88(..., gradients=True) returns di/dv. Compare it with a
centered finite difference of the returned (i, v) curve in reverse bias for
an illustrative cell (Vd = -10 V, Vbr = -15 V, a = 2e-3, m = 3.28, which is
pvlib's default breakdown_exp; Rsh = 10 ohm). The parameters differ from the
earlier repro, so the values differ too. This is the derivative discussed on
pvlib issue 1757; pvlib asks for human-written discussion before any fix.

PVLIB-02. ModelChain with a CEC single-diode DC model and the PVWatts
inverter. Report the type and columns of results.ac. ModelChainResult
documents ac as a Series. No energy error is computed: summing columns
derived from voltage, current and power would not be meaningful.

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install pvlib==0.16.2

Exit status 0 when both observations match the recorded release behaviour.
"""
import sys

import numpy as np
import pandas as pd
import pvlib
from pvlib.singlediode import bishop88

CELL = dict(photocurrent=6.0, saturation_current=1e-9, resistance_series=0.005,
            resistance_shunt=10.0, nNsVth=0.026 * 1.1, breakdown_factor=2e-3,
            breakdown_voltage=-15.0, breakdown_exp=3.28)


def derivative_check(vd=-10.0, h=1e-5):
    out = bishop88(np.array([vd]), **CELL, gradients=True)
    i, v, p, di_dv = (float(np.asarray(x)[0]) for x in out[:4])
    ip, vp, _ = (float(np.asarray(x)[0]) for x in bishop88(np.array([vd + h]), **CELL))
    im, vm, _ = (float(np.asarray(x)[0]) for x in bishop88(np.array([vd - h]), **CELL))
    fd = (ip - im) / (vp - vm)
    # Same expression with the chain factor d(1 - vd/vbr)/dvd = -1/vbr restored.
    a, vbr, m, gsh = CELL["breakdown_factor"], CELL["breakdown_voltage"], CELL["breakdown_exp"], 1 / CELL["resistance_shunt"]
    t = 1 - vd / vbr
    g_brk = a * gsh * (t**-m + vd * -m * t**(-m - 1) * (-1 / vbr))
    g_diode = CELL["saturation_current"] * np.exp(vd / CELL["nNsVth"]) / CELL["nNsVth"]
    gi = -g_diode - gsh - g_brk
    corrected = gi / (1 - gi * CELL["resistance_series"])
    return di_dv, fd, corrected


def ac_shape_check():
    loc = pvlib.location.Location(33.45, -112.07, tz="US/Arizona", altitude=331)
    mods = pvlib.pvsystem.retrieve_sam("CECMod")
    module = mods.iloc[:, 0]
    system = pvlib.pvsystem.PVSystem(
        surface_tilt=30, surface_azimuth=180, module_parameters=module,
        inverter_parameters={"pdc0": 300.0},
        temperature_model_parameters=pvlib.temperature.TEMPERATURE_MODEL_PARAMETERS["sapm"]["open_rack_glass_glass"])
    mc = pvlib.modelchain.ModelChain(system, loc, dc_model="cec", ac_model="pvwatts",
                                     aoi_model="no_loss", spectral_model="no_loss")
    times = pd.date_range("2026-06-21 10:00", periods=3, freq="h", tz=loc.tz)
    mc.run_model(loc.get_clearsky(times))
    return mc.results.dc, mc.results.ac


def main():
    print(f"pvlib {pvlib.__version__}")
    ok = True

    di_dv, fd, corrected = derivative_check()
    print("\nPVLIB-01: bishop88 di/dv at Vd = -10 V, Vbr = -15 V, a = 2e-3, m = 3.28")
    print(f"  returned {di_dv:.6f} A/V; centered difference {fd:.6f} A/V; "
          f"with -1/Vbr restored {corrected:.6f} A/V")
    ok &= not np.isclose(di_dv, fd, rtol=1e-3) and np.isclose(corrected, fd, rtol=1e-4)

    dc, ac = ac_shape_check()
    print("\nPVLIB-02: ModelChain(dc_model='cec', ac_model='pvwatts')")
    print(f"  results.dc: {type(dc).__name__} with columns {list(getattr(dc, 'columns', []))}")
    print(f"  results.ac: {type(ac).__name__}" + (f" with columns {list(ac.columns)}" if isinstance(ac, pd.DataFrame) else ""))
    ok &= isinstance(ac, pd.DataFrame) and ac.shape[1] > 1

    print("\nrelease behaviour as recorded" if ok else "\nrelease behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
