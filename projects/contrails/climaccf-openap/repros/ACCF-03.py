"""ACCF-03: potential vorticity derived from wind has the wrong sign of du/dy and no cos(latitude) in dx.

Needs: climaccf. Exit 1 = defect present, 0 = fixed.
"""
import sys

import numpy as np
import xarray as xr
from climaccf.calc_altrv_vars import get_pvu_det

G, OMEGA, R = 9.80665, 7.292e-5, 6371000.0
# WeatherStore always hands over ascending latitudes
lat, lon, lev = np.arange(40.0, 60.1, 0.5), np.arange(0.0, 20.1, 0.5), np.array([200.0, 250.0, 300.0])
shape = (1, lev.size, lat.size, lon.size)
theta = np.array([350.0, 335.0, 325.0])
temp = (theta * (lev / 1000.0) ** 0.2857)[None, :, None, None] * np.ones(shape)
j, i = lat.size // 2, lon.size // 2
f = 2 * OMEGA * np.sin(np.deg2rad(lat[j]))
dtheta_dp = np.gradient(theta, lev * 100.0, edge_order=2)[1]

y = np.deg2rad(lat) * R
x = np.deg2rad(lon)[None, :] * R * np.cos(np.deg2rad(lat))[:, None]
SHEAR = 5e-5  # 1/s, typical of the flanks of a jet stream


def pv(u, v):
    dims = ("time", "level", "latitude", "longitude")
    ds = xr.Dataset({"t": (dims, temp), "u": (dims, u * np.ones(shape)), "v": (dims, v * np.ones(shape))},
                    {"time": [0], "level": lev, "latitude": lat, "longitude": lon})
    return get_pvu_det(ds)[0, 0, 1, j, i] * 1e6


def h2o(p):  # aCCF-V1.0 of water vapour, K/kg(fuel)
    return (4.05e-16 + 1.48e-16 * abs(p)) / 1.92


bad = False
for name, u, v, zeta in (
    ("du/dy > 0 (equatorward flank of a westerly jet)", SHEAR * (y - y[j])[None, None, :, None], 0.0, -SHEAR),
    ("du/dy < 0 (poleward flank of a westerly jet)", -SHEAR * (y - y[j])[None, None, :, None], 0.0, SHEAR),
    ("dv/dx > 0", 0.0, (SHEAR * x)[None, None], SHEAR),
):
    got, want = pv(u, v), -G * dtheta_dp * (f + zeta) * 1e6
    print(f"{name}: PV {got:5.2f} PVU, expected {want:5.2f}; H2O aCCF x{h2o(got) / h2o(want):.2f}")
    bad |= abs(got / want - 1) > 0.03
sys.exit(1 if bad else 0)
