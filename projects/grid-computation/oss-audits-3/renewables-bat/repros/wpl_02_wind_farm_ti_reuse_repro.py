"""Standalone reproducer for WPL-02 (wind-python/windpowerlib @ 191d8ca8).

WindFarm.assign_power_curve() overwrites the local turbulence_intensity
variable and mutates kwargs["turbulence_intensity"] on the first turbine
when estimating TI from roughness_length, reusing turbine 0's hub-height TI
for all remaining turbines (and for wind_farm_power_curves smoothing).
"""
import numpy as np
import pandas as pd
from windpowerlib import WindFarm, WindTurbine


def main():
    pc = pd.DataFrame(
        {
            "wind_speed": [0.0, 3.0, 6.0, 9.0, 12.0, 15.0, 25.0],
            "value": [0.0, 0.0, 4.0e5, 1.5e6, 3.0e6, 3.0e6, 3.0e6],
        }
    )
    t_low = WindTurbine(hub_height=60, nominal_power=3.0e6, power_curve=pc.copy(), path=None)
    t_high = WindTurbine(hub_height=150, nominal_power=3.0e6, power_curve=pc.copy(), path=None)

    for order in ("turbine_power_curves", "wind_farm_power_curves"):
        wf_lh = WindFarm([t_low.to_group(1), t_high.to_group(1)])
        wf_hl = WindFarm([t_high.to_group(1), t_low.to_group(1)])
        kw = dict(
            smoothing=True,
            smoothing_order=order,
            standard_deviation_method="turbulence_intensity",
            roughness_length=0.5,
            wake_losses_model=None,
        )
        wf_lh.assign_power_curve(**kw)
        wf_hl.assign_power_curve(**kw)
        diff = (wf_lh.power_curve["value"] - wf_hl.power_curve["value"]).abs()
        ws3_lh = float(wf_lh.power_curve.loc[wf_lh.power_curve["wind_speed"] == 3.0, "value"].iloc[0])
        ws3_hl = float(wf_hl.power_curve.loc[wf_hl.power_curve["wind_speed"] == 3.0, "value"].iloc[0])
        print(
            f"[{order}] max |P(60,150) - P(150,60)| = {diff.max():.2f} W | "
            f"ws=3.0 m/s: {ws3_lh:.2f} W vs {ws3_hl:.2f} W "
            f"({(ws3_lh / ws3_hl - 1.0) * 100:+.2f}%)"
        )
        assert np.allclose(wf_lh.power_curve["value"], wf_hl.power_curve["value"]), (
            f"Smoothed WindFarm power curve depends on turbine order for {order}: "
            f"max diff = {diff.max():.2f} W"
        )


if __name__ == "__main__":
    main()
