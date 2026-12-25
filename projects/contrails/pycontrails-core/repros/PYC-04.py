"""PYC-04: ERA5ModelLevel gives different products the same cache file.

A cached reanalysis file is served for an ensemble request (and one member for another) without any
download or error. No network is used: the cached file is synthetic. Exit 1 on a collision.
"""

import sys
import tempfile
import warnings

import numpy as np
import xarray as xr

from pycontrails import DiskCacheStore
from pycontrails.datalib.ecmwf import ERA5ModelLevel, HRESModelLevel

warnings.filterwarnings("ignore")

with tempfile.TemporaryDirectory() as tmp:
    store = DiskCacheStore(tmp)
    common = dict(
        time="2024-01-01T00",
        variables=["air_temperature"],
        pressure_levels=[250, 300],
        grid=1.0,
        cachestore=store,
        # A dead endpoint: any attempt to download fails
        url="http://localhost:9",
        key="none",
    )
    sources = {
        "reanalysis": ERA5ModelLevel(**common),
        "ensemble member 1": ERA5ModelLevel(
            **common, product_type="ensemble_members", ensemble_members=[1]
        ),
        "ensemble member 2": ERA5ModelLevel(
            **common, product_type="ensemble_members", ensemble_members=[2]
        ),
        "reanalysis, model levels 70-90": ERA5ModelLevel(
            **common, model_levels=list(range(70, 91))
        ),
    }
    names = {k: s.create_cachepath(s.timesteps[0]).rsplit("/", 1)[-1] for k, s in sources.items()}
    for k, v in names.items():
        print(f"{k:32s} {v}")

    # A synthetic "reanalysis" file with a recognisable temperature
    ds = xr.Dataset(
        {"t": (("time", "level", "latitude", "longitude"), np.full((1, 2, 3, 3), 222.0, "f4"))},
        coords={
            "time": [np.datetime64("2024-01-01T00", "ns")],
            "level": [250.0, 300.0],
            "latitude": [0.0, 1.0, 2.0],
            "longitude": [0.0, 1.0, 2.0],
        },
    )
    src = sources["reanalysis"]
    ds.to_netcdf(src.create_cachepath(src.timesteps[0]))

    ens = sources["ensemble member 1"]
    if ens.list_timesteps_not_cached():
        print("ensemble request: not cached, would be downloaded")
    else:
        mds = ens.open_metdataset()
        print(
            "ensemble request returned the reanalysis file; T =",
            mds["air_temperature"].data.load().mean().item(),
            "K; metadata product =",
            mds.product_attr,
        )

    hres = [
        HRESModelLevel(
            time="2024-01-01T00",
            variables=["air_temperature"],
            pressure_levels=[250],
            cachestore=store,
            model_levels=m,
        )
        for m in (None, [1, *range(70, 91)])
    ]
    hres_same = len({h.create_cachepath(h.timesteps[0]) for h in hres}) == 1
    print("HRESModelLevel: model_levels ignored in cache name:", hres_same)

if len(set(names.values())) < len(names) or hres_same:
    print("DEFECT PRESENT: different products share one cache file")
    sys.exit(1)
print("OK")
