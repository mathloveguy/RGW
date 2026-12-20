#!/usr/bin/env python3
"""Multi-century AR6 climate benchmark for FAIR-02 and FAIR-03.

Tests:
1. FAIR-03: 1750-2100 (350 yr) EnergyBalanceModel forced with a realistic SSP2-4.5-like
   and SSP5-8.5-like smooth anthropogenic radiative forcing ramp (0 -> 4.5 / 8.5 W/m^2),
   comparing dt=1.0 (reference), dt=0.5, and dt=0.25 yr, plus add_forcing(dt=0.5
   after init dt=1.0) and stochastic 1-yr Var(T0) ratio.
2. FAIR-02: Checks whether exact iirf == iirf_max triggers on a smooth CO2 pulse grid
   and quantifies the discontinuity width & magnitude around iirf_max=100.0.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def forcing_trajectory(t: np.ndarray, target_2100: float) -> np.ndarray:
    # Smooth historical-to-2100 forcing curve (1750=0, ~2.7 W/m^2 in 2020, target in 2100).
    x = np.clip((t - 1750.0) / 350.0, 0.0, 1.0)
    return target_2100 * (x ** 2.6)


def run_ebm(target_2100: float, dt: float) -> dict:
    from fair.energy_balance_model import EnergyBalanceModel

    years = 350.0
    n_steps = int(round(years / dt)) + 1
    t = 1750.0 + np.arange(n_steps) * dt
    f = forcing_trajectory(t, target_2100)
    ebm = EnergyBalanceModel(
        ocean_heat_capacity=[8.0, 100.0],
        ocean_heat_transfer=[1.2, 0.7],
        deep_ocean_efficacy=1.2,
        gamma_autocorrelation=2.0,
        stochastic_run=False,
        timestep=dt,
        n_timesteps=n_steps,
    )
    ebm.add_forcing(f, timestep=dt)
    ebm.run()
    idx_2025 = int(round((2025.0 - 1750.0) / dt))
    idx_2100 = int(round((2100.0 - 1750.0) / dt))
    return {
        "dt": dt,
        "T_2025_c": float(ebm.temperature[idx_2025, 0]),
        "T_2100_c": float(ebm.temperature[idx_2100, 0]),
        "F_filt_2100_wm2": float(ebm.stochastic_forcing[idx_2100]),
        "F_true_2100_wm2": float(f[idx_2100]),
    }


def run_benchmark() -> dict:
    from fair.energy_balance_model import EnergyBalanceModel
    from fair.gas_cycle import calculate_alpha

    ssp = {}
    for name, f2100 in (("SSP2_45", 4.5), ("SSP5_85", 8.5)):
        ssp[name] = {f"dt_{dt}": run_ebm(f2100, dt) for dt in (1.0, 0.5, 0.25)}

    # Step forcing + add_forcing dt mismatch (init dt=1.0, add_forcing dt=0.5)
    ebm_mm = EnergyBalanceModel(
        ocean_heat_capacity=[8.0, 100.0],
        ocean_heat_transfer=[1.2, 0.7],
        deep_ocean_efficacy=1.2,
        gamma_autocorrelation=2.0,
        stochastic_run=False,
        timestep=1.0,
        n_timesteps=701,
    )
    f_mm = forcing_trajectory(1750.0 + np.arange(701) * 0.5, 4.5)
    ebm_mm.add_forcing(f_mm, timestep=0.5)
    ebm_mm.run()

    # Exact deterministic 1-yr Var(T0) with dt=0.25 vs dt=1.0 (zero MC noise from cov matrix)
    var_ratios = {}
    for dt in (1.0, 0.25):
        ebm_s = EnergyBalanceModel(
            ocean_heat_capacity=[8.0, 100.0],
            ocean_heat_transfer=[1.2, 0.7],
            deep_ocean_efficacy=1.2,
            gamma_autocorrelation=2.0,
            sigma_eta=0.5,
            sigma_xi=0.5,
            stochastic_run=True,
            seed=42,
            timestep=dt,
            n_timesteps=20000,
        )
        draws = ebm_s.stochastic_d
        q_d = np.cov(draws, rowvar=False)
        a_d = ebm_s.eb_matrix_d
        cov = np.zeros((3, 3))
        for _ in range(int(round(1.0 / dt))):
            cov = a_d @ cov @ a_d.T + q_d
        var_ratios[f"dt_{dt}"] = float(cov[0, 0])

    # FAIR-02: exact iirf == iirf_max hit rate on float grid & AR6 CO2 alpha drop
    iirf_vals = np.array([99.9999, 100.0, 100.0001])
    g0, g1, iirf_max = np.array([0.010178288]), np.array([11.41262243]), 100.0
    z = np.zeros_like(iirf_vals)
    alphas = calculate_alpha(
        airborne_emissions=z, cumulative_emissions=z, g0=g0, g1=g1,
        iirf_0=iirf_vals, iirf_airborne=z, iirf_temperature=z,
        iirf_uptake=z, temperature=z, iirf_max=iirf_max,
    )
    lin = np.linspace(50.0, 150.0, 10001)
    zl = np.zeros_like(lin)
    a_lin = calculate_alpha(
        airborne_emissions=zl, cumulative_emissions=zl, g0=g0, g1=g1,
        iirf_0=lin, iirf_airborne=zl, iirf_temperature=zl,
        iirf_uptake=zl, temperature=zl, iirf_max=iirf_max,
    )
    n_hits = int(np.sum(lin == iirf_max))
    n_dropped = int(np.sum(a_lin < 1.0))

    return {
        "fair_03_ssp": ssp,
        "fair_03_add_forcing_mismatch_T2100_c": float(ebm_mm.temperature[700, 0]),
        "fair_03_stochastic_var_T0_1yr": var_ratios,
        "fair_03_var_ratio_025_over_1": var_ratios["dt_0.25"] / var_ratios["dt_1.0"],
        "fair_02_alpha_around_100": [float(x) for x in alphas],
        "fair_02_exact_grid_hits_in_10001": n_hits,
        "fair_02_alpha_dropped_in_10001": n_dropped,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
