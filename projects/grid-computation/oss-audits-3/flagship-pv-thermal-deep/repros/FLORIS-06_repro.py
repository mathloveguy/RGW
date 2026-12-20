"""Reproducer for FLORIS-06: optimize_power_setpoints() crashes with
AttributeError when power_setpoint_initial is None because YAML-loaded
power_thrust_table['power'] is a Python list without .max().

Exits 1 on unpatched HEAD (8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0), 0 when patched.
"""

import sys

import numpy as np
from floris import FlorisModel, TimeSeries
from floris.optimization.load_optimization.load_optimization import optimize_power_setpoints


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
    try:
        p_opt, nr_opt = optimize_power_setpoints(fm, A=1e-6, ambient_lti=np.array([0.08]))
    except AttributeError as exc:
        print(f"FLORIS-06 FAIL: {type(exc).__name__}: {exc}")
        return 1
    print(f"FLORIS-06 OK: p_opt={p_opt.tolist()}, nr_opt={nr_opt.tolist()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
