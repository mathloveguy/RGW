"""Standalone reproducer for OPENOA-03: compute_shear drops valid 1.0 m/s wind speeds from u_ref.

Expected on unpatched NatLabRockies/OpenOA main @ 525c9754f468106c22e28dbff95c141b62347729
(identical blob on develop @ cf17ad9e197c4dce03553a5a617cb8e48529bfc3): exit 1.
Expected after applying patches/OPENOA-03.patch: exit 0.
"""

import sys
import numpy as np
import pandas as pd
from openoa.utils import met_data_processing as met


def main() -> int:
    df = pd.DataFrame(
        {
            "w1": [1.0, 1.0, 4.0, np.nan],
            "w2": [2.0, 1.0, 8.0, 9.0],
        }
    )
    alpha, z_ref, u_ref = met.compute_shear(
        df, {"w1": 50.0, "w2": 100.0}, return_reference_values=True
    )
    expected_u_ref = np.array([np.sqrt(2.0), 1.0, np.sqrt(32.0), 9.0])
    print(f"actual u_ref   : {u_ref}")
    print(f"expected u_ref : {expected_u_ref}")
    print(f"row 0 pct error: {(u_ref[0] - expected_u_ref[0]) / expected_u_ref[0] * 100:.2f}%")
    if not np.allclose(u_ref, expected_u_ref, equal_nan=True):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
