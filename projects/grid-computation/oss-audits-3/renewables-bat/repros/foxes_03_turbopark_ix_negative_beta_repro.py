"""Standalone reproducer for FOXES-03 (FraunhoferIWES/foxes @ 9ac3092d).

TurbOParkWakeIX.calc_amplitude_sigma() computes beta = (1 - a) / (1 - 2 * a)
without clipping (unlike TurbOParkWake at turbopark.py:234, which clips to
[0, 3]). For high Ct (Ct > 1.178 under default Madsen induction, where
a > 0.5), beta becomes negative, np.sqrt(beta) produces NaN, and the
simulation crashes with ValueError in evaluate_lookup_geometry().
"""
import numpy as np
import pandas as pd
import foxes
import foxes.variables as FV


def main():
    mbook = foxes.ModelBook()
    mbook.wake_models["ti_ch"] = foxes.models.wake_models.ti.CrespoHernandezTIWake(
        superposition="ti_quadratic", k=0.04
    )
    mbook.wake_models["tpix_madsen"] = foxes.models.wake_models.wind.TurbOParkWakeIX(
        superposition="ws_linear", dx=10.0, k=0.04, induction="Madsen"
    )
    pc = pd.DataFrame(
        {
            "ws": [0.0, 3.0, 10.0, 25.0],
            "P": [0.0, 0.0, 5000.0, 5000.0],
            "ct": [0.0, 1.25, 1.25, 0.0],
        }
    )
    mbook.turbine_types["high_ct"] = foxes.models.turbine_types.PCtFromTwo(
        pc, pc, D=126.0, H=90.0
    )
    farm = foxes.WindFarm()
    farm.add_turbine(foxes.Turbine(xy=[0.0, 0.0], turbine_models=["high_ct"]))
    farm.add_turbine(foxes.Turbine(xy=[5 * 126.0, 0.0], turbine_models=["high_ct"]))
    states = foxes.input.states.SingleStateStates(ws=8.0, wd=270.0, ti=0.06, rho=1.225)
    a_val = foxes.models.axial_induction.MadsenAxialInduction().ct2a(1.25)
    print(f"Madsen a(Ct=1.25) = {a_val:.6f} -> unclipped beta = {(1 - a_val) / (1 - 2 * a_val):.6f}")

    res = foxes.algorithms.Downwind(
        farm,
        states,
        rotor_model="centre",
        wake_models=["ti_ch", "tpix_madsen"],
        mbook=mbook,
        max_wake_length_km=10.0,
        verbosity=0,
    ).calc_farm()
    rews = res[FV.REWS].values
    print("REWS:", rews, "P [kW]:", res[FV.P].values)
    assert np.all(np.isfinite(rews))


if __name__ == "__main__":
    main()
