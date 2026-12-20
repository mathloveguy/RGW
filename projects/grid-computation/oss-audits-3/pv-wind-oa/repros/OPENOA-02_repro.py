"""Standalone reproducer for OPENOA-02: TurbineLongTermGrossEnergy omits flag_neg from flag_final.

Expected on unpatched NatLabRockies/OpenOA main @ 525c9754f468106c22e28dbff95c141b62347729
(identical blob on develop @ cf17ad9e197c4dce03553a5a617cb8e48529bfc3): exit 1.
Expected after applying patches/OPENOA-02.patch: exit 0.
"""

import sys
import numpy as np
import pandas as pd
from openoa.plant import PlantData
from openoa.analysis.turbine_long_term_gross_energy import TurbineLongTermGrossEnergy
from openoa.utils import filters


def main() -> int:
    asset = pd.DataFrame(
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
    n = 500
    idx = pd.date_range("2020-01-01", periods=n, freq="10min")
    ws = np.linspace(3.0, 12.0, n)
    pwr = np.clip((ws - 3.0) * 200.0, 0.0, 2000.0)
    neg_idx = [100, 101, 102, 103, 104]  # ws in [4.804, 4.876] m/s (< window_start=5.0)
    pwr_bad = pwr.copy()
    pwr_bad[neg_idx] = -500.0
    scada = pd.concat(
        [
            pd.DataFrame(
                {
                    "time": idx,
                    "asset_id": tid,
                    "WTUR_W": pwr_bad if tid == "T1" else pwr,
                    "WTUR_SupWh": (pwr_bad if tid == "T1" else pwr) / 6.0,
                    "WMET_HorWdSpd": ws,
                    "WMET_EnvTmp": 15.0,
                    "WMET_WdDir": 180.0,
                }
            )
            for tid in ("T1", "T2")
        ],
        ignore_index=True,
    )
    reanal = pd.DataFrame(
        {
            "time": idx,
            "WMETR_HorWdSpdU": 0.0,
            "WMETR_HorWdSpdV": -ws,
            "WMETR_HorWdSpd": ws,
            "WMETR_EnvTmp": 288.15,
            "WMETR_EnvPres": 101325.0,
            "WMETR_AirDen": 1.225,
        }
    )
    meta = {
        "latitude": 40.0,
        "longitude": -105.0,
        "capacity": 4.0,
        "scada": {
            "frequency": "10min",
            "WTUR_W": "WTUR_W",
            "WTUR_SupWh": "WTUR_SupWh",
            "WMET_HorWdSpd": "WMET_HorWdSpd",
            "WMET_EnvTmp": "WMET_EnvTmp",
            "WMET_WdDir": "WMET_WdDir",
        },
        "reanalysis": {
            "era5": {
                "frequency": "10min",
                "WMETR_HorWdSpdU": "WMETR_HorWdSpdU",
                "WMETR_HorWdSpdV": "WMETR_HorWdSpdV",
                "WMETR_HorWdSpd": "WMETR_HorWdSpd",
                "WMETR_EnvTmp": "WMETR_EnvTmp",
                "WMETR_EnvPres": "WMETR_EnvPres",
                "WMETR_AirDen": "WMETR_AirDen",
            }
        },
        "asset": {
            "asset_id": "asset_id",
            "latitude": "latitude",
            "longitude": "longitude",
            "elevation": "elevation",
            "rated_power": "rated_power",
            "hub_height": "hub_height",
            "rotor_diameter": "rotor_diameter",
            "type": "type",
        },
    }
    plant = PlantData(
        analysis_type=None, metadata=meta, scada=scada, reanalysis={"era5": reanal}, asset=asset
    )
    lt = TurbineLongTermGrossEnergy(plant, UQ=False)
    lt.setup_inputs()
    lt._run = lt._inputs.loc[0]
    lt.sort_scada_by_turbine()
    lt.filter_turbine_data()
    sd = lt.scada_dict["T1"]
    flag_neg = filters.range_flag(sd["WTUR_W"], lower=0, upper=sd["WTUR_W"].max())
    unflagged = int((flag_neg & ~sd["flag_final"]).sum())
    print(f"Negative power rows flagged by range_flag: {int(flag_neg.sum())}")
    print(f"Negative power rows NOT flagged in flag_final: {unflagged}")
    print(f"flag_final on neg_idx: {sd.iloc[neg_idx]['flag_final'].tolist()}")
    return 1 if unflagged > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
