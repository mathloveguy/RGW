#!/usr/bin/env python3
"""Full-year cold-climate residential HRV/ERV heat-pump home benchmark for OCHRE-03 & OCHRE-09.

Runs OCHRE's real Zone.update_infiltration() and HeatPumpHeater.make_equivalent_battery_model()
across 8,760 h of a deterministic Minneapolis-like cold-climate trace (seed=42, mean 7.5 C,
winter -20 C to summer +32 C, indoor SP 20 C heating / 24 C cooling, HRV SRE=0.80, 120 cfm).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.repo)))
    from ochre.Equipment.HVAC import HeatPumpHeater
    from ochre.Models.Envelope import Envelope

    rng = np.random.default_rng(42)
    start = dt.datetime(2025, 1, 1)
    dur = dt.timedelta(hours=8760)
    res = dt.timedelta(hours=1)
    times = pd.date_range(start, start + dur, freq=res, inclusive="left")

    doy = np.arange(8760) / 24.0
    hr = np.arange(8760) % 24
    noise = np.zeros(8760)
    for i in range(1, 8760):
        noise[i] = 0.96 * noise[i - 1] + rng.normal(0, 1.0)
    t_ext = np.clip(7.5 - 17.5 * np.cos(2 * np.pi * (doy - 15) / 365.0) - 4.0 * np.cos(2 * np.pi * hr / 24.0) + noise, -26.0, 35.0)
    wind = np.clip(rng.weibull(2.0, size=8760) * 3.8, 0.5, 14.0)

    sched = pd.DataFrame(
        {
            "Ambient Dry Bulb (C)": t_ext,
            "Ambient Humidity Ratio (-)": 0.005,
            "Ambient Pressure (kPa)": 101.325,
            "HVAC Heating Setpoint (C)": 20.0,
            "HVAC Cooling Setpoint (C)": 24.0,
            "HVAC Heating Deadband (C)": 1.0,
            "HVAC Cooling Deadband (C)": 1.0,
        },
        index=times,
    )
    env = Envelope(
        capacitances={"LIV": 4e6},
        resistances={("EXT", "LIV"): 1e-3},
        zones={"Indoor": {"Volume (m^3)": 600, "enable_humidity": False}},
        ext_zone_labels=["EXT"],
        schedule=sched,
        initial_schedule=sched.iloc[0].to_dict(),
        initial_temp_setpoint=20.0,
        external_radiation_method=None,
        internal_radiation_method=None,
        main_sim_name="",
        start_time=start,
        duration=dt.timedelta(hours=1),
        time_res=res,
        verbosity=6,
        save_results=False,
    )

    # OCHRE-09: full-year 8,760 h HRV ventilation heat-gain accounting (heating hours t_ext < 20 C)
    z = env.indoor_zone
    z.temperature = 20.0
    z.infiltration_method = "ACH"
    z.infiltration_parameters = {"Air Changes (1/hour)": 0.35}
    z.balanced_ventilation = True
    z.sens_recovery_eff = 0.80
    z.lat_recovery_eff = 0.70

    sens_total = np.zeros(8760)
    inf_h = np.zeros(8760)
    fv_h = np.zeros(8760)
    nv_h = np.zeros(8760)
    for i in range(8760):
        t_zone = 20.0 if t_ext[i] < 20.0 else min(24.0, t_ext[i])
        sg = z.update_infiltration(t_ext=float(t_ext[i]), t_zone=float(t_zone), wind_speed=float(wind[i]), density=1.2, vent_cfm=120.0)
        sens_total[i] = sg
        inf_h[i] = z.inf_heat
        nv_h[i] = z.nat_vent_heat
        fv_h[i] = z.forced_vent_heat

    heat_mask = sens_total < 0.0
    sum_parts = inf_h + nv_h + fv_h

    # OCHRE-03: 10 kW cold-climate ASHP (COP ~ 2.0-3.5 -> EIR ~ 0.29-0.50) across ambient profile
    hp = HeatPumpHeater(
        start_time=start,
        duration=dt.timedelta(hours=1),
        time_res=res,
        verbosity=6,
        save_results=False,
        envelope_model=env,
        zone_name="Indoor",
        **{
            "Capacity (W)": 10000.0,
            "EIR (-)": 0.35,
            "Duct DSE (-)": 1.0,
            "Rated Auxiliary Power (W)": 500.0,
            "Disable HVAC Biquadratics": True,
            "use_ideal_capacity": True,
            "schedule": sched,
            "initial_schedule": sched.iloc[0].to_dict(),
        },
    )
    # Sweep typical winter thermal heating loads (2, 4, 6, 8 kW_th) at cold-climate EIR=0.40 (COP=2.5)
    ebm_rows = []
    for cap_w, eir in [(2000.0, 0.30), (4000.0, 0.35), (6000.0, 0.40), (8000.0, 0.48)]:
        hp.capacity_ideal = cap_w
        hp.capacity_max = 10000.0
        hp.eir = eir
        ebm = hp.make_equivalent_battery_model()
        ebm_rows.append(
            {
                "capacity_ideal_W": cap_w,
                "eir": eir,
                "ebm_baseline_kW": float(ebm["HVAC Heating EBM Baseline Power (kW)"]),
                "ebm_max_kW": float(ebm["HVAC Heating EBM Max Power (kW)"]),
            }
        )

    out = {
        "label": args.label,
        "ochre_09": {
            "heating_hours": int(heat_mask.sum()),
            "true_annual_inf_vent_loss_kWh": float(-sens_total[heat_mask].sum() / 1000.0),
            "reported_sum_loss_kWh": float(-sum_parts[heat_mask].sum() / 1000.0),
            "reported_forced_vent_loss_kWh": float(-fv_h[heat_mask].sum() / 1000.0),
            "reported_inf_loss_kWh": float(-inf_h[heat_mask].sum() / 1000.0),
            "design_peak_true_W": float(-sens_total.min()),
            "design_peak_reported_sum_W": float(-sum_parts.min()),
        },
        "ochre_03": {"rows": ebm_rows},
    }
    Path(args.out).write_text(json.dumps(out, indent=2))
    o9 = out["ochre_09"]
    print(f"Wrote {args.out}: OCHRE-09 true={o9['true_annual_inf_vent_loss_kWh']:.1f} vs rep={o9['reported_sum_loss_kWh']:.1f} kWh; OCHRE-03 6kW={ebm_rows[2]['ebm_baseline_kW']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
