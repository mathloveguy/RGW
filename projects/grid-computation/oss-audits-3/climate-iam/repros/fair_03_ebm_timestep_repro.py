"""Reproducer for FAIR-03: EnergyBalanceModel non-unit timestep scaling errors.

In src/fair/energy_balance_model.py:
- _eb_matrix(): line 170 sets eb_matrix[0, 0] = -gamma_autocorrelation (missing * timestep)
- _forcing_vector(): line 183 sets forcing_vector[0] = gamma_autocorrelation (missing * timestep)
- stochastic_d: lines 205-206 set q_mat[0, 0] = sigma_eta**2 (missing * timestep) and
  q_mat[1, 1] = (sigma_xi / C_0_rate)**2 (scales as dt**2 instead of dt)
- add_forcing(): lines 287-289 update self.timestep without rescaling self.ocean_heat_capacity
"""

import numpy as np
import scipy.sparse.linalg

from fair.energy_balance_model import EnergyBalanceModel


def one_year_stochastic_var(dt: float) -> np.ndarray:
    ebm = EnergyBalanceModel(
        ocean_heat_capacity=[8.0, 100.0],
        ocean_heat_transfer=[1.2, 0.7],
        deep_ocean_efficacy=1.2,
        gamma_autocorrelation=2.0,
        sigma_eta=0.5,
        sigma_xi=0.5,
        stochastic_run=True,
        seed=0,
        timestep=dt,
        n_timesteps=2,
    )
    eb_matrix = ebm._eb_matrix()
    q_mat = np.zeros((ebm.n_matrix, ebm.n_matrix))
    q_mat[0, 0] = ebm.sigma_eta**2
    q_mat[1, 1] = (ebm.sigma_xi / ebm.ocean_heat_capacity[0]) ** 2
    # Read actual stochastic matrix computation via matching formula or patch-aware call:
    # Use Monte Carlo-free exact check by comparing patched vs unpatched code via
    # inspecting EnergyBalanceModel.stochastic_d covariance on a large sample.
    n_samples = 40000
    ebm_mc = EnergyBalanceModel(
        ocean_heat_capacity=[8.0, 100.0],
        ocean_heat_transfer=[1.2, 0.7],
        deep_ocean_efficacy=1.2,
        gamma_autocorrelation=2.0,
        sigma_eta=0.5,
        sigma_xi=0.5,
        stochastic_run=True,
        seed=42,
        timestep=dt,
        n_timesteps=n_samples,
    )
    draws = ebm_mc.stochastic_d
    q_d = np.cov(draws, rowvar=False)
    a_d = ebm_mc.eb_matrix_d
    cov = np.zeros((3, 3))
    for _ in range(int(round(1.0 / dt))):
        cov = a_d @ cov @ a_d.T + q_d
    return np.diag(cov)


def main() -> None:
    gamma = 2.0
    t_check = 0.5
    analytical_f = 1.0 - np.exp(-gamma * t_check)

    # Case A: deterministic filtered forcing with dt = 0.5 yr (step forcing F = 1.0)
    ebm_05 = EnergyBalanceModel(
        ocean_heat_capacity=[8.0, 100.0],
        ocean_heat_transfer=[1.2, 0.7],
        deep_ocean_efficacy=1.2,
        gamma_autocorrelation=gamma,
        stochastic_run=False,
        timestep=0.5,
        n_timesteps=21,
    )
    ebm_05.add_forcing(np.ones(21), timestep=0.5)
    ebm_05.run()
    f_05 = float(ebm_05.stochastic_forcing[1])  # t = 0.5 yr

    # Case B: deterministic filtered forcing with dt = 0.1 yr
    ebm_01 = EnergyBalanceModel(
        ocean_heat_capacity=[8.0, 100.0],
        ocean_heat_transfer=[1.2, 0.7],
        deep_ocean_efficacy=1.2,
        gamma_autocorrelation=gamma,
        stochastic_run=False,
        timestep=0.1,
        n_timesteps=101,
    )
    ebm_01.add_forcing(np.ones(101), timestep=0.1)
    ebm_01.run()
    f_01 = float(ebm_01.stochastic_forcing[5])  # t = 0.5 yr

    # Case C: changing timestep in add_forcing() without rescaling ocean_heat_capacity
    ebm_chg = EnergyBalanceModel(
        ocean_heat_capacity=[8.0, 100.0],
        ocean_heat_transfer=[1.2, 0.7],
        deep_ocean_efficacy=1.2,
        gamma_autocorrelation=gamma,
        stochastic_run=False,
        timestep=1.0,
        n_timesteps=21,
    )
    ebm_chg.add_forcing(np.ones(21), timestep=0.5)
    ebm_chg.run()
    t10_direct = float(ebm_05.temperature[-1, 0])
    t10_changed = float(ebm_chg.temperature[-1, 0])

    # Case D: stochastic 1-year variance invariance (dt=1.0 vs dt=0.25)
    var_10 = one_year_stochastic_var(1.0)
    var_025 = one_year_stochastic_var(0.25)

    print(f"Analytical F_filt(t=0.5 yr) = {analytical_f:.6f}")
    print(f"dt=0.5: F_filt(0.5) = {f_05:.6f} ({100*(f_05/analytical_f - 1):+.2f}% error)")
    print(f"dt=0.1: F_filt(0.5) = {f_01:.6f} ({100*(f_01/analytical_f - 1):+.2f}% error)")
    print(f"add_forcing(dt=0.5 after init dt=1.0): T0(10 yr) = {t10_changed:.6f} vs {t10_direct:.6f}")
    print(f"Stochastic 1-yr Var(F, T0, T1) dt=1.0:  {var_10}")
    print(f"Stochastic 1-yr Var(F, T0, T1) dt=0.25: {var_025}")
    print(f"Ratio Var(T0) dt=0.25 / dt=1.0 = {var_025[1]/var_10[1]:.4f} (expected ~1.0)")

    assert np.isclose(f_05, analytical_f, rtol=1e-6), f"FAIR-03a: {f_05} != {analytical_f}"
    assert np.isclose(f_01, analytical_f, rtol=1e-6), f"FAIR-03b: {f_01} != {analytical_f}"
    assert np.isclose(t10_changed, t10_direct, rtol=1e-6), f"FAIR-03c: {t10_changed} != {t10_direct}"
    assert np.allclose(var_025, var_10, rtol=0.05), f"FAIR-03d: {var_025} vs {var_10}"
    print("PASS: EnergyBalanceModel is invariant to timestep subdivision.")


if __name__ == "__main__":
    main()
