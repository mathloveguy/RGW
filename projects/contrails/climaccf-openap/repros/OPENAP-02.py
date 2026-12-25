"""OPENAP-02: opentop's climate objectives multiply NOx as NO2 by metrics that are per kg of nitrogen.

Needs: opentop (junzis/openap-top) and openap. Exit 1 = defect present, 0 = fixed.
"""
import sys

import openap
from openap import aero
from opentop._objectives import obj_climate

# Lee et al. (2021), Atmos. Environ. 244, 117834, Table 5: metric, 2018 CO2-eq (Tg)
NOX = {"gwp20": (619, 887), "gwp50": (205, 293), "gwp100": (114, 163)}
CO2 = 1034.0  # Tg
fuel = CO2 / 3.16
print("NOx emission implied by Lee et al. Table 5 (CO2-eq / metric), against 2018 fuel:")
for k, (m, eq) in NOX.items():
    tg = eq / m
    print(f"  {k}: {tg:.2f} Tg = {1000 * tg / fuel:.1f} g/kg fuel; if N, {1000 * tg / fuel * 46.0055 / 14.007:.1f} g NO2/kg fuel")

N_PER_NO2 = 14.007 / 46.0055
unit_nox = lambda x, u, **kw: (0.0, 0.0, 0.0, 0.0, 1.0)  # 1 g/s of NOx as NO2, as openap.Emission.nox
coeff = obj_climate(None, None, 1.0, metric="gwp100", calc_emission=unit_nox)
print(f"GWP100 applied by opentop to 1 g of NOx (as NO2): {coeff:.1f}; expected {114 * N_PER_NO2:.1f}")

print("CO2-eq cost of burning 1 kg of fuel in cruise, g (opentop now | with NOx as N):")
for ac, mass, mach, alt in (("A320", 62e3, 0.78, 35000), ("B77W", 280e3, 0.84, 35000)):
    tas = aero.mach2tas(mach, alt * aero.ft) / aero.kts
    ff, em = float(openap.FuelFlow(ac).enroute(mass, tas, alt)), openap.Emission(ac)
    rates = [float(v) for v in (em.co2(ff), em.h2o(ff), em.sox(ff), em.soot(ff), em.nox(ff, tas, alt))]
    row = []
    for metric in ("gwp20", "gwp100", "gtp20", "gtp50"):
        now = obj_climate(None, None, 1.0, metric=metric, calc_emission=lambda x, u, **kw: rates) / ff
        ok = obj_climate(None, None, 1.0, metric=metric,
                         calc_emission=lambda x, u, **kw: rates[:4] + [rates[4] * 114 * N_PER_NO2 / coeff]) / ff
        row.append(f"{metric} {now:.0f} | {ok:.0f}")
    print(f"  {ac} (EI NOx {rates[4] / ff:.1f} g NO2/kg): " + ";  ".join(row))
sys.exit(1 if abs(coeff / (114 * N_PER_NO2) - 1) > 0.01 else 0)
