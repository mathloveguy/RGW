"""COCIP-01 on real weather: tau_cirrus from the whole column against the slab CoCiP keeps (cruise +/- 40 hPa).

Not a repro (always exits 0). Usage: python COCIP-01-era5.py DIR (python -I is fine; needs numcodecs).
DIR holds uncompressed names `level`, `<date>.temperature`, `<date>.specific_cloud_ice_water_content`, which are the
zarr chunks `level/0` and `<variable>/<hours since 1900-01-01>.0.0.0` for 12 UTC on each date, from
https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/
(2019-01-15 12 UTC = 1043484, 2019-07-15 12 UTC = 1047828; about 210 MB in all). Grid thinned to 1 degree.
"""

import sys, numpy as np, xarray as xr, numcodecs, warnings

warnings.filterwarnings("ignore")
from pycontrails import MetDataset
from pycontrails.models.tau_cirrus import tau_cirrus
from pycontrails.core.coordinates import slice_domain

D = sys.argv[1]
rd = lambda f, t: np.frombuffer(numcodecs.Blosc().decode(open(D + "/" + f, "rb").read()), t)
lev = rd("level", "<i8").astype(float)
keep = lev >= 50
lat = np.linspace(90, -90, 721)
lon = np.arange(1440) * 0.25 - 0
for d in ("2019-01-15", "2019-07-15"):
    g = lambda v: rd(f"{d}.{v}", "<f4").reshape(37, 721, 1440)[keep][:, ::4, ::4]
    L = lev[keep]
    ds = xr.Dataset(
        {
            k: (("level", "latitude", "longitude", "time"), g(v)[..., None])
            for k, v in dict(
                air_temperature="temperature", specific_cloud_ice_water_content="specific_cloud_ice_water_content"
            ).items()
        },
        dict(level=L, latitude=lat[::4], longitude=lon[::4] - 180, time=[np.datetime64(d + "T12")]),
    )
    m = MetDataset(ds)
    full = tau_cirrus(m)
    for p in (216.7, 238.4, 262.0):
        cut = tau_cirrus(MetDataset(m.data.isel(level=slice_domain(m.data.level.values, np.array([p]), (40.0, 40.0)))))
        f = full.interp(level=p).isel(time=0)
        c = cut.interp(level=p).isel(time=0)
        for nm, s in (("tropics 20S-20N", slice(-20, 20)), ("30-60N", slice(30, 60))):
            F = f.sel(latitude=s)
            C = c.sel(latitude=s)
            w = np.cos(np.radians(F.latitude)) * xr.ones_like(F)
            W = lambda x: float((x * w).sum() / w.sum())
            M = F > 0.1
            print(
                d,
                p,
                nm,
                "mean full %.3f cut %.3f; cells full>0.1 %.1f%%; in them cut/full %.2f; cells losing >0.1 %.1f%% >0.5 %.1f%%"
                % (
                    W(F),
                    W(C),
                    100 * W(M * 1.0),
                    float((C * w).where(M).sum() / (F * w).where(M).sum()),
                    100 * W((F - C > 0.1) * 1.0),
                    100 * W((F - C > 0.5) * 1.0),
                ),
            )
