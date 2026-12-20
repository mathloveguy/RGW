"""Standalone reproducer for FOXES-02 (FraunhoferIWES/foxes @ 9ac3092d).

Bastankhah2016Model.calc_data() computes the near-wake potential-core length as
  x0 = D * cosg * (2 - twoa) / (sqrt(2) * (4 * alpha * ti + beta * twoa))
with defaults alpha=0.58 and beta=0.077. In Bastankhah & Porte-Agel (2016)
Eq. (7.3), alpha* = 4*alpha = 2.32 and beta* = 2*beta = 0.154, so the beta
term is missing a factor of 2. Bastankhah2016Deflection also defaults to
beta=0.07 instead of 0.077.
"""
import numpy as np
import foxes
import foxes.variables as FV


def main():
    mbook = foxes.ModelBook()
    mbook.wake_models["b16_head"] = foxes.models.wake_models.wind.Bastankhah2016(
        superposition="ws_linear", k=0.04
    )
    mbook.wake_models["b16_ref"] = foxes.models.wake_models.wind.Bastankhah2016(
        superposition="ws_linear", k=0.04, beta=2.0 * 0.077
    )

    # Check direct x0 formula against Bastankhah & Porte-Agel (2016) Eq. (7.3)
    D, ti, ct, yaw = 126.0, 0.05, 0.80, 0.0
    cosg = np.cos(np.deg2rad(yaw))
    twoa = 1.0 - np.sqrt(1.0 - ct)
    x0_ref = D * cosg * (1.0 + np.sqrt(1.0 - ct)) / (
        np.sqrt(2.0) * (2.32 * ti + 0.154 * twoa)
    )
    x0_head = D * cosg * (2.0 - twoa) / (
        np.sqrt(2.0) * (4.0 * 0.58 * ti + 0.077 * twoa)
    )
    print(f"x0/D (ct=0.80, TI=0.05): HEAD={x0_head/D:.4f} vs BP2016={x0_ref/D:.4f} ({(x0_head/x0_ref-1)*100:+.2f}%)")

    # Quantify aligned downstream NREL 5MW turbine power error
    for xD, ti_val in [(5, 0.05), (4, 0.04), (7, 0.04), (10, 0.04)]:
        farm = foxes.WindFarm()
        farm.add_turbine(foxes.Turbine(xy=[0.0, 0.0], turbine_models=["NREL5MW"]))
        farm.add_turbine(foxes.Turbine(xy=[xD * 126.0, 0.0], turbine_models=["NREL5MW"]))
        st = foxes.input.states.SingleStateStates(ws=8.0, wd=270.0, ti=ti_val, rho=1.225)
        r_head = foxes.algorithms.Downwind(
            farm, st, rotor_model="centre", wake_models=["b16_head"], mbook=mbook, verbosity=0
        ).calc_farm()
        r_ref = foxes.algorithms.Downwind(
            farm, st, rotor_model="centre", wake_models=["b16_ref"], mbook=mbook, verbosity=0
        ).calc_farm()
        p_head = float(r_head[FV.P].values[0, 1])
        p_ref = float(r_ref[FV.P].values[0, 1])
        print(
            f"Aligned x={xD}D TI={ti_val:.2f}: "
            f"REWS={float(r_head[FV.REWS].values[0,1]):.4f} vs {float(r_ref[FV.REWS].values[0,1]):.4f} m/s | "
            f"P={p_head:.2f} vs {p_ref:.2f} kW ({(p_head/p_ref-1)*100:+.2f}%)"
        )

    # Quantify yawed case with Bastankhah2016Deflection
    mbook.wake_deflections["b16d_head"] = foxes.models.wake_deflections.Bastankhah2016Deflection()
    mbook.wake_deflections["b16d_ref"] = foxes.models.wake_deflections.Bastankhah2016Deflection(beta=2.0 * 0.077)
    mbook.turbine_models["set_yaw25"] = foxes.models.turbine_models.SetFarmVars()
    mbook.turbine_models["set_yaw25"].add_var(FV.YAWM, [25.0, 0.0])
    farm_y = foxes.WindFarm()
    farm_y.add_turbine(foxes.Turbine(xy=[0.0, 0.0], turbine_models=["set_yaw25", "NREL5MW"]))
    farm_y.add_turbine(foxes.Turbine(xy=[5 * 126.0, 0.0], turbine_models=["set_yaw25", "NREL5MW"]))
    st_y = foxes.input.states.SingleStateStates(ws=8.0, wd=270.0, ti=0.04, rho=1.225)
    ry_head = foxes.algorithms.Downwind(
        farm_y, st_y, rotor_model="centre", wake_models=["b16_head"], wake_deflection="b16d_head", mbook=mbook, verbosity=0
    ).calc_farm()
    ry_ref = foxes.algorithms.Downwind(
        farm_y, st_y, rotor_model="centre", wake_models=["b16_ref"], wake_deflection="b16d_ref", mbook=mbook, verbosity=0
    ).calc_farm()
    print(
        f"Yaw=25 deg x=5D TI=0.04: "
        f"REWS={float(ry_head[FV.REWS].values[0,1]):.4f} vs {float(ry_ref[FV.REWS].values[0,1]):.4f} m/s | "
        f"P={float(ry_head[FV.P].values[0,1]):.2f} vs {float(ry_ref[FV.P].values[0,1]):.2f} kW "
        f"({(float(ry_head[FV.P].values[0,1])/float(ry_ref[FV.P].values[0,1])-1)*100:+.2f}%)"
    )

    defl_default = foxes.models.wake_deflections.Bastankhah2016Deflection()
    print("Bastankhah2016Deflection default beta:", defl_default.beta, "(expected 0.077)")

    # Direct Bastankhah2016Model X0 check for actual NREL5MW ct at 8 m/s
    farm5 = foxes.WindFarm()
    farm5.add_turbine(foxes.Turbine(xy=[0.0, 0.0], turbine_models=["NREL5MW"]))
    farm5.add_turbine(foxes.Turbine(xy=[5 * 126.0, 0.0], turbine_models=["NREL5MW"]))
    st5 = foxes.input.states.SingleStateStates(ws=8.0, wd=270.0, ti=0.05, rho=1.225)
    r_exp = foxes.algorithms.Downwind(
        farm5, st5, rotor_model="centre", wake_models=["b16_head"], mbook=mbook, verbosity=0
    ).calc_farm()
    ct_nrel = float(r_exp[FV.CT].values[0, 0])
    twoa_n = 2.0 * foxes.models.axial_induction.MadsenAxialInduction().ct2a(ct_nrel)
    x0_bp = 126.0 * (2.0 - twoa_n) / (np.sqrt(2.0) * (2.32 * 0.05 + 0.154 * twoa_n))

    class _DummyAlgo:
        class mbook:
            axial_induction = {"Madsen": foxes.models.axial_induction.MadsenAxialInduction()}

    model = foxes.models.wake_models.wind.Bastankhah2016Model(alpha=0.58, beta=0.077, induction="Madsen")
    model.initialize(_DummyAlgo())
    class _FakeMData(dict):
        n_states = 1

        def states_i0(self, counter=True):
            return 0

        def add(self, name, data, dims):
            self[name] = data

    mdata = _FakeMData()
    orig_get = foxes.core.Model.get_data
    vals = {
        FV.D: np.array([[126.0]]),
        FV.CT: np.array([[ct_nrel]]),
        FV.REWS: np.array([8.0]),
        FV.TI: np.array([0.05]),
        FV.PA_ALPHA: np.array([0.58]),
        FV.PA_BETA: np.array([0.077]),
    }
    foxes.core.Model.get_data = lambda self, v, *a, **kw: vals[v]
    try:
        model.calc_data(
            _DummyAlgo(), mdata, None, None, 0, np.array([[630.0]]), np.array([[0.0]]), np.array([[0.04]])
        )
    finally:
        foxes.core.Model.get_data = orig_get
    x0_actual = float(mdata[model.MDATA_KEY][model.X0][0])
    print(
        f"Direct Bastankhah2016Model X0/D (NREL5MW ct={ct_nrel:.4f}, TI=0.05): "
        f"actual={x0_actual/126:.4f}, BP2016={x0_bp/126:.4f} ({(x0_actual/x0_bp-1)*100:+.2f}%)"
    )
    assert np.isclose(defl_default.beta, 0.077), f"Deflection beta={defl_default.beta} != 0.077"
    assert np.isclose(x0_actual, x0_bp, rtol=1e-6), f"X0 mismatch: {x0_actual} vs BP2016 {x0_bp}"


if __name__ == "__main__":
    main()
