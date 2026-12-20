"""Reproducer for FLORIS-07: YawOptimizationSR._calc_powers_with_memory()
raises UnboundLocalError for local variable 'Ny' when called with a 2D
yaw_angles_subset and heterogeneous_inflow_config set.

Exits 1 on unpatched HEAD (8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0), 0 when patched.
"""

import sys

import numpy as np
from floris import FlorisModel
from floris.optimization.yaw_optimization.yaw_optimizer_sr import YawOptimizationSR


def main() -> int:
    fm = FlorisModel(configuration="defaults")
    fm.set(
        layout_x=[0.0, 500.0],
        layout_y=[0.0, 0.0],
        wind_directions=[270.0],
        wind_speeds=[8.0],
        turbulence_intensities=[0.06],
        heterogeneous_inflow_config={
            "speed_multipliers": [[1.0, 1.0, 1.0, 1.0]],
            "x": [-100.0, -100.0, 600.0, 600.0],
            "y": [-100.0, 100.0, -100.0, 100.0],
        },
    )
    yopt = YawOptimizationSR(fm)
    try:
        out = yopt._calc_powers_with_memory(np.array([[10.0, 0.0]]), use_memory=False)
    except UnboundLocalError as exc:
        print(f"FLORIS-07 FAIL: {type(exc).__name__}: {exc}")
        return 1
    print(f"FLORIS-07 OK: farm_powers={out.tolist()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
