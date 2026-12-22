#!/usr/bin/env python3
"""ATLITE-01 against the released package (atlite 0.8.0 from PyPI).

Two questions. Which registered datasets reach the Reindl decomposition?
And which input units make its "enhanced" variant consistent?

Reach. TiltedIrradiation decomposes only a total-irradiance variable named
"influx"; the default clearsky_model=None picks "enhanced" only when the
cutout also has "temperature" and "humidity". The check lists each
registered dataset's variables.

Units. The papers were not readable from this session. The check uses a
consistency test instead. Reindl et al. (1990) fitted two correlations to the
same data: one from clearness index and solar altitude ("simple") and one
that adds temperature and relative humidity ("enhanced"). At typical weather
the two should give similar diffuse fractions. atlite's own
DiffuseHorizontalIrrad is evaluated on a grid of clearness index 0.05-0.95,
sin(altitude) 0.2/0.5/0.8, air temperature -10 to 30 degC and relative
humidity 30/60/90%, with temperature in degC or K and humidity as a fraction
or in percent. atlite stores temperature in K (its converters subtract
273.15).

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install atlite==0.8.0

Exit status 0 when no registered dataset reaches the decomposition and only
degC with a humidity fraction keeps the enhanced model close to the simple one.
"""
import itertools
import sys

import numpy as np
import xarray as xr

import atlite
import atlite.datasets
from atlite.pv.irradiation import DiffuseHorizontalIrrad


def fraction(model, k, sin_alt, t=None, rh=None):
    shape = (len(k), len(sin_alt))
    kk, ss = np.meshgrid(k, sin_alt, indexing="ij")
    dims = ("k", "s")
    ds = xr.Dataset({"influx_toa": (dims, np.full(shape, 1000.0))})
    if t is not None:
        ds["temperature"] = (dims, np.full(shape, t))
        ds["humidity"] = (dims, np.full(shape, rh))
    pos = xr.Dataset({"altitude": (dims, np.arcsin(ss))})
    influx = xr.DataArray(kk * 1000.0, dims=dims)
    out = DiffuseHorizontalIrrad(ds.chunk(), pos.chunk(), model, influx.chunk()).compute()
    return (out / influx).values


def main():
    print(f"atlite {atlite.__version__}")
    reach = {}
    for name, mod in atlite.datasets.modules.items():
        variables = set(itertools.chain.from_iterable(getattr(mod, "features", {}).values()))
        reach[name] = ("influx" in variables, "humidity" in variables)
        print(f"  {name:<9} provides influx: {reach[name][0]}; humidity: {reach[name][1]}")
    unreachable = not any(a for a, _ in reach.values())

    k = np.linspace(0.05, 0.95, 19)
    s = np.array([0.2, 0.5, 0.8])
    simple = fraction("simple", k, s)
    hypotheses = {"degC, fraction": (0.0, 1.0), "K, fraction": (273.15, 1.0),
                  "degC, percent": (0.0, 100.0), "K, percent": (273.15, 100.0)}
    print("\nEnhanced minus simple diffuse fraction, over all grid points")
    print(f"  {'temperature, humidity':<22} {'mean |diff|':>11} {'max |diff|':>10} {'share > 1':>9} {'at 0.1 floor':>12}")
    gaps = {}
    for label, (t_off, rh_scale) in hypotheses.items():
        diffs, above, floor, n = [], 0, 0, 0
        for t_c in (-10.0, 0.0, 10.0, 20.0, 30.0):
            for rh in (0.3, 0.6, 0.9):
                f = fraction("enhanced", k, s, t_c + t_off, rh * rh_scale)
                diffs.append(np.abs(f - simple).ravel())
                above += int((f > 1.0).sum())
                floor += int(np.isclose(f, 0.1).sum())
                n += f.size
        d = np.concatenate(diffs)
        gaps[label] = d.mean()
        print(f"  {label:<22} {d.mean():11.3f} {d.max():10.3f} {above / n:9.1%} {floor / n:12.1%}")

    best = min(gaps, key=gaps.get)
    ok = unreachable and best == "degC, fraction" and all(
        v > 3 * gaps[best] for key, v in gaps.items() if key != best)
    print(f"\nclosest to the simple model: {best}")
    print("release behaviour as recorded" if ok else "release behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
