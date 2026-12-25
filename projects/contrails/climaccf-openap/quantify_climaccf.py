"""Consequences on the ERA5 sample shipped with climaccf (June 2018, 06 UTC, 0.5 deg, 200/250/300 hPa).

Usage: python quantify_climaccf.py <climaccf checkout>   (unpatched checkout at 0184719, or with patches applied)
"""
import contextlib
import inspect
import io
import sys
import warnings

import numpy as np
import xarray as xr

warnings.filterwarnings("ignore")
import climaccf.contrail as contrail
from climaccf.accf import GeTaCCFs
from climaccf.weather_store import WeatherStore

ROOT = sys.argv[1].rstrip("/") + "/"
D = ROOT + "test/sample_data/"
pl = xr.open_dataset(D + "pressure_lev_june2018_res0.5.nc").load()
sf = xr.open_dataset(D + "surface_june2018_res0.5.nc").load()


def run(pl, sf, forecast_step=None, **cfg):
    with contextlib.redirect_stdout(io.StringIO()):
        ws = WeatherStore(pl, sf, ll_resolution=0.5, forecast_step=forecast_step)
        ws.ds, ws.path_lib = ws.get_xarray(), ROOT
        g = GeTaCCFs(ws)
        g.get_accfs(**{"PCFA-ISSR": {"rhi_threshold": 0.9, "temp_threshold": 235}, "Chotspots": False, **cfg})
        return g.get_xarray()[0]


base = run(pl, sf)
mean = lambda x: float(x.mean())

# ACCF-01
rng = np.random.default_rng(0)
for size in (10, 20, 40):
    hits = [float(pl.r.isel(time=t, latitude=slice(i, i + size), longitude=slice(j, j + size)).max()) <= 100
            for t in range(30) for _ in range(20)
            for i, j in [(rng.integers(0, 82 - size), rng.integers(0, 145 - size))]]
    print(f"ACCF-01: share of random {size / 2:.0f} deg boxes with maximum RH <= 100 %: {np.mean(hits):.0%}")
box = dict(latitude=slice(45, 35), longitude=slice(0, 10))
r = run(pl.sel(box).isel(time=[11]), sf.sel(box).isel(time=[11]), forecast_step=6)
print(f"ACCF-01: 12 June, 35-45N 0-10E: persistent share {mean(r.pcfa):.1%}, "
      f"true {mean(pl.r.sel(box).isel(time=11) >= 90):.1%}; merged aCCF x"
      f"{mean(r.aCCF_merged) / mean(base.aCCF_merged.isel(time=11).sel(latitude=slice(35, 45), longitude=slice(0, 10))):.1f}")

# ACCF-02: surface file with one more day than the pressure-level file
extra = xr.concat([sf, sf.isel(time=[-1]).assign_coords(time=sf.time[-1:] + np.timedelta64(1, "D"))], "time")
r = run(pl, extra)
print(f"ACCF-02: day share {mean(base.ssrd > 1):.0%} -> {mean(r.ssrd > 1):.0%}; contrail aCCF x"
      f"{mean(r.aCCF_Cont) / mean(base.aCCF_Cont):.2f}, merged aCCF x{mean(r.aCCF_merged) / mean(base.aCCF_merged):.2f}")

# ACCF-03: PV from wind and temperature against the ERA5 PV of the same file, 250 hPa
r, e = run(pl.drop_vars("pv"), sf), base.sel(level=[250])
q = r.aCCF_H2O.values / e.aCCF_H2O.values
print(f"ACCF-03: PV rmse {np.sqrt(np.mean((r.pv.values - e.pv.values) ** 2)) * 1e6:.2f} PVU, correlation "
      f"{np.corrcoef(r.pv.values.ravel(), e.pv.values.ravel())[0, 1]:.2f}; H2O aCCF ratio, percentiles 1/5/50/95/99: "
      f"{np.round(np.percentile(q, [1, 5, 50, 95, 99]), 2)}")
q = (r.aCCF_merged.values - e.aCCF_merged.values) / np.abs(e.aCCF_merged.values)
print(f"ACCF-03: change of merged aCCF, percentiles 1/99: {np.round(np.percentile(q, [1, 99]) * 100, 1)} %")

# Confirmed but not written up
no_ssrd = sf.drop_vars("ssrd")
x, y = (run(pl, no_ssrd, **{"NOx_EI&F_km": "ac_dependent", "unit_K/kg(fuel)": u}) for u in (True, False))
print(f"aliasing: merged aCCF mean {mean(x.aCCF_merged):.2e} with unit_K/kg(fuel), {mean(y.aCCF_merged):.2e} without")
h = run(pl, sf, Chotspots=True, Chotspots_calc_method_dynm={
    "hotspots_percentile": 95, "latitude": "(40,60)", "longitude": "(-10,20)"}).climate_hotspots
print(f"hotspots, 95th percentile over 40-60N 10W-20E: {mean(h):.0%} of all cells, "
      f"{mean(h.sel(latitude=slice(40, 60), longitude=slice(-10, 20))):.0%} of the region flagged (expected 5 % of the region)")
sac = {"PCFA": "PCFA-SAC", "PCFA-SAC": {"Q": 43e6, "eta": 0.3, "EI_H2O": 1.25}}
a = run(pl, sf, **sac)
exec(inspect.getsource(contrail.get_cont_form_thr).replace("0.8 * (G", "1.0 * (G"), contrail.__dict__)
b = run(pl, sf, **sac)
print(f"0.8 in the SAC humidity threshold: persistent share {mean(a.pcfa):.1%} against {mean(b.pcfa):.1%} without; "
      f"contrail aCCF x{mean(a.aCCF_Cont) / mean(b.aCCF_Cont):.2f}")
