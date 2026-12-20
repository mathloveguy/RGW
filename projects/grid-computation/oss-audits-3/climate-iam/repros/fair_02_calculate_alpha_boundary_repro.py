"""Reproducer for FAIR-02: calculate_alpha() drops iirf == iirf_max to 0.0.

At src/fair/gas_cycle/__init__.py:67:
    iirf = (iirf > iirf_max) * iirf_max + iirf * (iirf < iirf_max)
Strict inequalities omit iirf == iirf_max, collapsing iirf to 0.0 and
setting alpha = g0 instead of g0 * exp(iirf_max / g1).
"""

import numpy as np

from fair.gas_cycle import calculate_alpha


def main() -> None:
    # AR6 default CO2 gas-cycle parameters (species_configs_properties.csv row CO2)
    g0 = np.array([0.010178288])
    g1 = np.array([11.41262243])
    iirf_max = 100.0

    results = {}
    for iirf0 in (99.999999, 100.0, 100.000001):
        alpha = float(
            calculate_alpha(
                airborne_emissions=np.array([0.0]),
                cumulative_emissions=np.array([0.0]),
                g0=g0,
                g1=g1,
                iirf_0=np.array([iirf0]),
                iirf_airborne=np.array([0.0]),
                iirf_temperature=np.array([0.0]),
                iirf_uptake=np.array([0.0]),
                temperature=np.array([0.0]),
                iirf_max=iirf_max,
            )[0]
        )
        results[iirf0] = alpha

    expected = float(g0[0] * np.exp(iirf_max / g1[0]))
    for k, v in results.items():
        print(f"iirf={k:.6f}: alpha={v:.6f} (expected ~{expected:.6f})")
    ratio = expected / results[100.0]
    print(f"Boundary drop factor at iirf == iirf_max: {ratio:.2f}x too small!")

    assert np.isclose(results[100.0], expected, rtol=1e-12), (
        f"FAIR-02 reproduced: at iirf==iirf_max, alpha={results[100.0]:.6f} "
        f"instead of {expected:.6f} ({ratio:.2f}x drop)"
    )
    print("PASS: calculate_alpha handles exact iirf == iirf_max boundary.")


if __name__ == "__main__":
    main()
