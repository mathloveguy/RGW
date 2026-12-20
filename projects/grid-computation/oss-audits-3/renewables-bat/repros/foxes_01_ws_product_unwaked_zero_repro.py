"""Standalone reproducer for FOXES-01 (FraunhoferIWES/foxes @ 9ac3092d).

WSProduct stores the raw multiplicative factor starting from the zero-filled
wake_delta buffer and only resets it to 1.0 inside add_wake() when
max(|wake_delta|) < 1e-14. Whenever add_wake() is skipped (e.g., crosswind
layout with empty st_sel, or target beyond max_wake_length_km),
calc_final_wake_delta() evaluates amb * (0 - 1) = -amb, zeroing out wind
speed and turbine power. A full deficit (-1.0) is also erased by a later wake.
"""
import numpy as np
import foxes
import foxes.variables as FV


def main():
    mbook = foxes.ModelBook()
    mbook.wake_models["b14_prod"] = foxes.models.wake_models.wind.Bastankhah2014(
        superposition="ws_product", k=0.04
    )
    states = foxes.input.states.SingleStateStates(ws=10.0, wd=270.0, ti=0.06, rho=1.225)

    # Case A: Two crosswind turbines (1000 m apart, zero wake overlap)
    farm_cw = foxes.WindFarm()
    farm_cw.add_turbine(foxes.Turbine(xy=[0.0, 0.0], turbine_models=["NREL5MW"]))
    farm_cw.add_turbine(foxes.Turbine(xy=[0.0, 1000.0], turbine_models=["NREL5MW"]))
    res_cw = foxes.algorithms.Downwind(
        farm_cw, states, rotor_model="centre", wake_models=["b14_prod"], mbook=mbook, verbosity=0
    ).calc_farm()
    print("Case A (crosswind 1000 m) REWS:", res_cw[FV.REWS].values, "P [kW]:", res_cw[FV.P].values)

    # Case B: Two aligned turbines beyond max_wake_length_km
    farm_far = foxes.WindFarm()
    farm_far.add_turbine(foxes.Turbine(xy=[0.0, 0.0], turbine_models=["NREL5MW"]))
    farm_far.add_turbine(foxes.Turbine(xy=[5000.0, 0.0], turbine_models=["NREL5MW"]))
    res_far = foxes.algorithms.Downwind(
        farm_far,
        states,
        rotor_model="centre",
        wake_models=["b14_prod"],
        mbook=mbook,
        max_wake_length_km=2.0,
        verbosity=0,
    ).calc_farm()
    print("Case B (5 km, max_wake_length_km=2) REWS:", res_far[FV.REWS].values, "P [kW]:", res_far[FV.P].values)

    # Case C: Direct WSProduct unit check with a full deficit (-1.0) followed by -0.2
    sp = foxes.models.wake_superpositions.WSProduct()
    wdelta = np.zeros((1, 1, 1))
    sel = np.array([[True]])
    wdelta = sp.add_wake(None, None, None, None, 0, sel, FV.WS, wdelta, np.array([[-1.0]]))
    wdelta = sp.add_wake(None, None, None, None, 1, sel, FV.WS, wdelta, np.array([[-0.2]]))
    final_d = sp.calc_final_wake_delta(
        None, None, None, {FV.var2amb[FV.WS]: np.array([[[10.0]]])}, FV.WS, wdelta
    )
    print("Case C (d1=-1.0 then d2=-0.2) final REWS:", 10.0 + float(final_d[0, 0, 0]), "(expected 0.0)")

    assert np.allclose(res_cw[FV.REWS].values, [[10.0, 10.0]]), (
        f"Crosswind unwaked turbine distorted: {res_cw[FV.REWS].values}"
    )
    assert np.allclose(res_far[FV.REWS].values, [[10.0, 10.0]]), (
        f"Far unwaked turbine distorted: {res_far[FV.REWS].values}"
    )
    assert np.isclose(10.0 + float(final_d[0, 0, 0]), 0.0), (
        f"Full deficit (-1.0) erased by subsequent wake: REWS={10.0 + float(final_d[0, 0, 0])}"
    )


if __name__ == "__main__":
    main()
