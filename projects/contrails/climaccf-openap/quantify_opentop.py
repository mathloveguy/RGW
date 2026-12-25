"""OPENAP-02: A320 cruise Amsterdam-Madrid optimised with the released and the corrected NOx weight. Needs opentop.

Also prints the size of the BFFM2 Mach-exponent difference in openap.emission (confirmed, not written up).
"""
import warnings

import numpy as np
import openap
import opentop as top
from openap import aero
from opentop import _objectives as o

warnings.filterwarnings("ignore")
coeff = dict(o._CLIMATE_COEFF)
for objective in ("gwp20", "gwp100", "gtp50"):
    for label, scale in (("released", 1.0), ("NOx as N", 14.007 / 46.0055)):
        o._CLIMATE_COEFF.update({k: (a, n * scale, s, b) for k, (a, n, s, b) in coeff.items()})
        opt = top.Cruise("A320", (52.308, 4.764), (40.47, -3.56), m0=0.85)
        opt.setup(max_iter=1000)
        d = opt.trajectory(objective=objective)
        print(f"{objective:7s}{label:9s} success {opt.success}  fuel {d.mass.iloc[0] - d.mass.iloc[-1]:.0f} kg  "
              f"median FL{d.altitude.median() / 100:.0f}  M {d.mach.median():.3f}  time {d.ts.iloc[-1]:.0f} s")

em, ff, mach, alt = openap.Emission("A320"), 0.72, 0.78, 35000
theta, delta = aero.temperature(alt * aero.ft) / 288.15, aero.pressure(alt * aero.ft) / 101325
sl, ratio = em._fl2sl(ff, aero.mach2tas(mach, alt * aero.ft) / aero.kts, alt)
sl_ref, ratio_ref = ff / 2 / delta * theta**3.8 * np.exp(0.2 * mach**2), theta**3.3 / delta**1.02
ei = lambda w: np.interp(w, [em.engine["ff_" + k] for k in ("idl", "app", "co", "to")],
                         [em.engine["ei_nox_" + k] for k in ("idl", "app", "co", "to")])
print(f"BFFM2 at M {mach}: EI NOx openap / standard = {ei(sl) * ratio**-0.5 / (ei(sl_ref) * ratio_ref**-0.5):.3f}")
