"""Standalone reproducer for PVDEG-01: degradation_spectral uses Celsius instead of Kelvin.

Expected on unpatched NatLabRockies/PVDegradationTools main @ 3e77ab77ba804e592112380d713673b1f3880054: exit 1.
Expected after applying patches/PVDEG-01.patch: exit 0.
"""

import sys
import numpy as np
import pandas as pd
import pvdeg


def main() -> int:
    idx = pd.RangeIndex(3)
    spectra = pd.Series([[0.5, 1.0, 0.8]] * 3, index=idx)
    rh = pd.Series([50.0, 50.0, 50.0], index=idx)
    wavelengths = np.array([300, 325, 350])
    Ea = 50.0  # kJ/mol

    temp_c = pd.Series([25.0, 25.0, 25.0], index=idx)
    actual_25 = pvdeg.degradation.degradation_spectral(
        spectra=spectra, rh=rh, temp=temp_c, wavelengths=wavelengths, time=None, Ea=Ea
    )
    # Compute expected Arrhenius factor using Kelvin (R_GAS in kJ/(mol*K))
    baseline = pvdeg.degradation.degradation_spectral(
        spectra=spectra, rh=rh, temp=temp_c, wavelengths=wavelengths, time=None, Ea=0.0
    )
    expected_25 = baseline * np.exp(-Ea / (pvdeg.degradation.R_GAS * (25.0 + 273.15)))
    actual_0 = pvdeg.degradation.degradation_spectral(
        spectra=spectra, rh=rh, temp=pd.Series([0.0] * 3, index=idx), wavelengths=wavelengths, time=None, Ea=Ea
    )
    actual_m5 = pvdeg.degradation.degradation_spectral(
        spectra=spectra, rh=rh, temp=pd.Series([-5.0] * 3, index=idx), wavelengths=wavelengths, time=None, Ea=Ea
    )
    print(f"deg(25 C, Ea=50): actual={actual_25:.6e}, expected={expected_25:.6e}, ratio={actual_25 / expected_25:.3e}")
    print(f"deg(0 C, Ea=50) : actual={actual_0}")
    print(f"deg(-5 C, Ea=50): actual={actual_m5}")
    if not np.isclose(actual_25, expected_25, rtol=1e-9) or not np.isfinite(actual_m5) or actual_0 == 0.0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
