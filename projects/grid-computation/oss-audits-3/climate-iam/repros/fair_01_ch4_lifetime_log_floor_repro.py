"""Reproducer for FAIR-01: calculate_alpha_ch4() puts log_floor inside np.log().

Regression introduced in OMS-NetZero/FAIR PR #190 (v2.2.5) at
src/fair/gas_cycle/ch4_lifetime.py:86-88.
When 1 + T * sens <= 0 (extreme warming), np.fmax(neg, log_floor) stays negative
and np.log() returns NaN instead of log(floor).
When 0 < 1 + T * sens < floor, np.fmax(x, log_floor) returns x and fails to
clamp to floor.
"""

import warnings

import numpy as np

from fair.gas_cycle.ch4_lifetime import calculate_alpha_ch4


def _call_temp_only(temperature: float, sens: float = -0.0408, floor: float = 0.01):
    # Shape: (time=1, scenario=1, config=1, specie=1)
    emissions = np.zeros((1, 1, 1, 1))
    concentration = np.zeros((1, 1, 1, 1))
    temp = np.array([[[[temperature]]]])
    chem_sens = np.zeros((1, 1, 1, 1))
    temp_sens = np.array([[[[sens]]]])
    idx = np.array([False])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return float(
            calculate_alpha_ch4(
                emissions=emissions,
                concentration=concentration,
                temperature=temp,
                baseline_emissions=emissions,
                baseline_concentration=concentration,
                ch4_lifetime_chemical_sensitivity=chem_sens,
                ch4_lifetime_temperature_sensitivity=temp_sens,
                emissions_indices=idx,
                concentration_indices=idx,
                floor=floor,
            )[0, 0, 0, 0]
        )


def main() -> None:
    floor = 0.01
    # Case A: extreme warming with AR6 CH4 lifetime_temperature_sensitivity (-0.0408 / K)
    # 1 + 25.0 * (-0.0408) = -0.02 <= 0
    alpha_extreme = _call_temp_only(temperature=25.0, sens=-0.0408, floor=floor)
    # Case B: below positive floor threshold (1 + 24.4 * (-0.0408) = 0.00448 < 0.01)
    alpha_below_floor = _call_temp_only(temperature=24.4, sens=-0.0408, floor=floor)
    # Case C: well below -4.605 (1 + 200.0 * (-0.0408) = -7.16 < log(0.01) = -4.605)
    alpha_very_neg = _call_temp_only(temperature=200.0, sens=-0.0408, floor=floor)

    print(f"Case A (T=25.0 K, 1+T*s=-0.02):   alpha_ch4 = {alpha_extreme} (expected {floor})")
    print(f"Case B (T=24.4 K, 1+T*s=0.00448): alpha_ch4 = {alpha_below_floor:.6f} (expected {floor})")
    print(f"Case C (T=200 K,  1+T*s=-7.16):   alpha_ch4 = {alpha_very_neg} (expected {floor})")

    assert np.isfinite(alpha_extreme) and np.isclose(alpha_extreme, floor), (
        f"FAIR-01 reproduced: extreme warming produced alpha_ch4={alpha_extreme}, expected {floor}"
    )
    assert np.isclose(alpha_below_floor, floor), (
        f"FAIR-01 reproduced: sub-floor value not clamped, got {alpha_below_floor}, expected {floor}"
    )
    assert np.isfinite(alpha_very_neg) and np.isclose(alpha_very_neg, floor), (
        f"FAIR-01 reproduced: very negative value produced alpha_ch4={alpha_very_neg}, expected {floor}"
    )
    print("PASS: calculate_alpha_ch4 clamps temperature term correctly.")


if __name__ == "__main__":
    main()
