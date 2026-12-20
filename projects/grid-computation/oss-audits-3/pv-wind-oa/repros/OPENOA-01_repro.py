"""Standalone reproducer for OPENOA-01: ElectricalLosses frequency and monthly_meter bugs.

Expected on unpatched NatLabRockies/OpenOA main @ 525c9754f468106c22e28dbff95c141b62347729
(identical blob on develop @ cf17ad9e197c4dce03553a5a617cb8e48529bfc3): exit 1.
Expected after applying patches/OPENOA-01.patch: exit 0.
"""

import sys
import numpy as np
import pandas as pd
from openoa.plant import PlantData
from openoa.analysis.electrical_losses import ElectricalLosses


def _make_asset():
    return pd.DataFrame(
        {
            "asset_id": ["T1", "T2"],
            "latitude": [40.0, 40.005],
            "longitude": [-105.0, -105.005],
            "elevation": [100.0, 100.0],
            "rated_power": [2000.0, 2000.0],
            "hub_height": [80.0, 80.0],
            "rotor_diameter": [90.0, 90.0],
            "type": ["turbine", "turbine"],
        }
    )


def _asset_meta():
    return {
        "asset_id": "asset_id",
        "latitude": "latitude",
        "longitude": "longitude",
        "elevation": "elevation",
        "rated_power": "rated_power",
        "hub_height": "hub_height",
        "rotor_diameter": "rotor_diameter",
        "type": "type",
    }


def main() -> int:
    failed = False
    asset = _make_asset()

    # Case 1: 10min SCADA + 1h meter (expected electrical loss = 0.02)
    idx_10m = pd.date_range("2020-01-01", periods=144 * 5, freq="10min")
    idx_1h = pd.date_range("2020-01-01", periods=24 * 5, freq="1h")
    scada_1h = pd.concat(
        [
            pd.DataFrame(
                {
                    "time": idx_10m,
                    "asset_id": tid,
                    "WTUR_W": 1000.0,
                    "WTUR_SupWh": 1000.0 / 6.0,
                    "WMET_HorWdSpd": 8.0,
                }
            )
            for tid in ("T1", "T2")
        ],
        ignore_index=True,
    )
    meter_1h = pd.DataFrame({"time": idx_1h, "MMTR_SupWh": 2 * 980.0})
    meta_1h = {
        "latitude": 40.0,
        "longitude": -105.0,
        "capacity": 4.0,
        "scada": {
            "frequency": "10min",
            "WTUR_W": "WTUR_W",
            "WTUR_SupWh": "WTUR_SupWh",
            "WMET_HorWdSpd": "WMET_HorWdSpd",
        },
        "meter": {"frequency": "1h", "MMTR_SupWh": "MMTR_SupWh"},
        "asset": _asset_meta(),
    }
    plant_1h = PlantData(
        analysis_type="ElectricalLosses",
        metadata=meta_1h,
        scada=scada_1h,
        meter=meter_1h,
        asset=asset,
    )
    el_1h = ElectricalLosses(plant_1h, UQ=False)
    el_1h.run()
    loss_1h = float(el_1h.electrical_losses[0, 0])
    print(f"Case 1 (10min SCADA + 1h meter): meter_daily rows={len(el_1h.meter_daily)}, loss={loss_1h} (expected 0.02)")
    if len(el_1h.meter_daily) != 5 or not np.isclose(loss_1h, 0.02):
        failed = True

    # Case 2: 10min SCADA + MS monthly meter (expected electrical loss = 0.02)
    idx_m = pd.date_range("2020-01-01", periods=3, freq="MS")
    idx_91d = pd.date_range("2020-01-01", periods=144 * 91, freq="10min")
    scada_m = pd.concat(
        [
            pd.DataFrame(
                {
                    "time": idx_91d,
                    "asset_id": tid,
                    "WTUR_W": 1000.0,
                    "WTUR_SupWh": 1000.0 / 6.0,
                    "WMET_HorWdSpd": 8.0,
                }
            )
            for tid in ("T1", "T2")
        ],
        ignore_index=True,
    )
    meter_m = pd.DataFrame(
        {"time": idx_m, "MMTR_SupWh": [2 * 980.0 * 24 * d for d in (31, 29, 31)]}
    )
    meta_m = dict(meta_1h)
    meta_m["meter"] = {"frequency": "MS", "MMTR_SupWh": "MMTR_SupWh"}
    plant_m = PlantData(
        analysis_type="ElectricalLosses",
        metadata=meta_m,
        scada=scada_m,
        meter=meter_m,
        asset=asset,
    )
    el_m = ElectricalLosses(plant_m, UQ=False)
    print(f"Case 2 (10min SCADA + MS meter): monthly_meter={el_m.monthly_meter} (expected True)")
    if not el_m.monthly_meter:
        failed = True
    try:
        el_m.run()
        loss_m = float(el_m.electrical_losses[0, 0])
        print(f"Case 2 run loss={loss_m} (expected 0.02)")
        if not np.isclose(loss_m, 0.02):
            failed = True
    except Exception as exc:
        print(f"Case 2 run FAILED: {type(exc).__name__}: {exc}")
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
