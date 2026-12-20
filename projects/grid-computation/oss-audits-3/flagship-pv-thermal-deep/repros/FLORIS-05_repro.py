"""Reproducer for FLORIS-05: optimize_power_setpoints() drops exp_ws_std and
exp_thrust when calling compute_net_revenue() inside the optimization loop.

Exits 1 on unpatched HEAD (8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0), 0 when patched.
"""

import math
import sys

import numpy as np
from floris import FlorisModel, TimeSeries
from floris.optimization.load_optimization.load_optimization import (
    compute_net_revenue,
    optimize_power_setpoints,
)


def main() -> int:
    ts = TimeSeries(
        wind_directions=np.array([270.0]),
        wind_speeds=np.array([8.0]),
        turbulence_intensities=np.array([0.06]),
        values=np.array([50.0e-6]),
    )
    fm = FlorisModel(configuration="defaults")
    fm.set_operation_model("simple-derating")
    fm.set(layout_x=[0.0, 500.0], layout_y=[0.0, 0.0], wind_data=ts)
    fm.run()

    p_opt, nr_reported = optimize_power_setpoints(
        fm,
        A=1e-6,
        ambient_lti=np.array([0.08]),
        exp_ws_std=2.0,
        exp_thrust=2.0,
        power_setpoint_initial=np.array([[5e6, 5e6]]),
    )
    fm.set(power_setpoints=p_opt)
    fm.run()
    nr_true = compute_net_revenue(
        fm,
        A=1e-6,
        ambient_lti=np.array([0.08]),
        exp_ws_std=2.0,
        exp_thrust=2.0,
    )
    print(
        f"FLORIS-05: p_opt={p_opt.tolist()}, reported={float(nr_reported[0]):.2f}, "
        f"true_at_opt={float(nr_true[0]):.2f}"
    )
    if not math.isclose(float(nr_reported[0]), float(nr_true[0]), rel_tol=1e-9, abs_tol=1e-9):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
