"""NEATS-01: the aCCF V1.0A values are divided a second time by 0.508 / 0.492 / 0.52.

The V1.0A definition (Matthes et al. 2023, gmd-2023-92, Annex A) is
    V1.0A = f x V1.0,  f = 0.179 (O3), 0.058 (CH4), 0.641 (H2O),
with the V1.0 coefficients of Yin et al. (2023, gmd-16-3313-2023, Eqs. 1, 2, 5).
pyNEATS starts from the CLIMaCCF regressions, which are V1.0 divided by
0.508 / 0.492 / 0.52, and then multiplies by the same f.

Test: emit 1 kg of NO2 (or burn 1 kg of fuel) at three typical cruise states.
Take the EAGWP that pyNEATS reports, undo its documented metric conversion
(k_AGWP / k_ATR x efficacy^2), and compare the P-ATR20 left over with Annex A.

Exit 1 with the defect, 0 after the patch. Works on `main` and `dev`.
"""
from __future__ import annotations

import sys

import numpy as np

import pyneats.core.physics as ph
from pyneats.steps.climate_functions.local_accf import LocalACCFModel as M

F = {"O3": 0.179, "CH4": 0.058, "H2O": 0.641}


def annex_a(sp: str, t: float, gp: float, fin: float, pvu: float) -> float:
    if sp == "O3":
        v = -2.64e-11 + 1.17e-13 * t + 2.46e-16 * gp - 1.04e-18 * t * gp
        return F[sp] * max(v, 0.0)
    if sp == "CH4":
        v = -4.84e-13 + 9.79e-19 * gp - 3.11e-16 * fin + 3.01e-21 * gp * fin
        return F[sp] * min(v, 0.0)
    return F[sp] * (2.11e-16 + 7.70e-17 * abs(pvu))


def pyneats_regression(sp: str, t: float, gp: float, fin: float, pvu: float) -> float:
    a = np.array
    if sp == "O3":
        return float(M.o3_raw_formula(a([t]), a([gp]))[0])
    if sp == "CH4":
        return float(M.ch4_raw_formula(a([gp]), a([fin]))[0])
    # `main` applies the regression to PV in SI units (fixed on dev, audit O1);
    # give it PVU so that only the scaling is compared.
    unit = 1e-6 if hasattr(ph, "PVU_PER_SI") else 1.0
    return float(M.h2o_raw_formula(a([pvu * unit]))[0])


def pyneats_factor(sp: str) -> float:
    """Everything the default Method C applies besides k_AGWP/k_ATR x eff^2."""
    if hasattr(ph, "NON_CO2_FACTOR_ACCF_VERSION_METHOD_C"):  # dev
        from pyneats.core.non_co2_scaling import non_co2_scaling_factors

        return non_co2_scaling_factors("accf_version", "C")[sp]
    from pyneats.steps.climate_metrics.gwp import GWPParams

    scale = {"O3": ph.ACCF_SCALE_03, "CH4": ph.ACCF_SCALE_CH4, "H2O": ph.ACCF_SCALE_H2O}
    back = GWPParams().rf_backward_factor
    return 1.0 / (scale[sp]["V1.0A"] * back.get(sp, 1.0))


def main() -> int:
    bad = False
    # T [K], geopotential [m2 s-2], F_in [W m-2], PV [PVU]
    states = {
        "tropics 200 hPa": (222.0, 1.21e5, 1290.0, 0.3),
        "mid-latitude 250 hPa": (218.0, 1.03e5, 1200.0, 2.0),
        "polar 250 hPa": (223.0, 9.9e4, 900.0, 6.0),
    }
    for name, s in states.items():
        for sp in F:
            ref = annex_a(sp, *s)
            got = pyneats_regression(sp, *s) * pyneats_factor(sp)
            if ref == 0.0:
                print(f"{name:22s} {sp:4s} V1.0A is zero here")
                continue
            r = got / ref
            bad |= abs(r - 1.0) > 0.10  # 3-digit coefficients leave up to 7 % in O3
            print(f"{name:22s} {sp:4s} pyNEATS {got: .3e}  Annex A {ref: .3e}  ratio {r:.3f}")
    print("DEFECT: not the published V1.0A" if bad else "no defect")
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
