"""Test spatial separation of bright SWIR signatures. No thermal or methane retrieval."""
import argparse
import csv
from datetime import date, timedelta
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from pyproj import Transformer
import tifffile

from cases import ARCHIVE
from collect import inventory, choose
from window import BANDS, Remote, cut, location

SID = "OMN_S_002"
DATE = date(2024, 1, 16)
WINDOW = DATE-timedelta(days=183), DATE+timedelta(days=183)
PRIOR = date(2023, 1, 17), date(2023, 7, 16)
GRID = "T40QCL"
LANDSAT = "9190ecc359d543cbebd21789bd3a729984711eac513ad03525a85ac87dd410a8"


def fetch(root, source, features):
    folder = root/SID
    folder.mkdir(exist_ok=True)
    remote = Remote()
    for index, f in enumerate(features, 1):
        out = folder/(f["id"]+".npz")
        if out.exists():
            continue
        pos = location(f, source)
        bands = {key: cut(remote, f, key, pos) for key in BANDS}
        with out.with_suffix(".partial").open("wb") as handle:
            np.savez_compressed(handle, **bands)
        out.with_suffix(".partial").replace(out)
        print(index, len(features), f["id"], remote.calls, remote.size, flush=True)


def inputs(path, root, download, prior=False):
    window = PRIOR if prior else WINDOW
    if sha256(path.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError("Review changed archive before updating")
    with ZipFile(path) as z:
        def table(key):
            with TextIOWrapper(z.open("unep_methanedata_detected_"+key+".csv")) as h:
                return [r for r in csv.DictReader(h) if r["source_id"] == SID]
        source, = table("sources")
        known = [r["plume_date_utc"][:10] for r in table("plumes") if r["tile"].startswith("S2")]
    if download:
        root.mkdir(parents=True, exist_ok=True)
        inventory(root, SID, source, window)
    features = choose(root, SID, GRID)
    days = [date.fromisoformat(f["properties"]["datetime"][:10]) for f in features]
    assert len(set(days)) == len(days) and min(days) >= window[0] and max(days) <= window[1]
    known = [t for t in known if window[0] <= date.fromisoformat(t) <= window[1]]
    assert set(known) <= set(map(str, days))
    if download:
        fetch(root, source, features)
    return source, known, features


def comparison_points(path, source):
    if sha256(path.read_bytes()).hexdigest() != LANDSAT:
        raise ValueError("Check the Oman image release")
    with tifffile.TiffFile(path) as f:
        keys = f.geotiff_metadata
        assert keys["ProjectedCSTypeGeoKey"] == 32640
        assert tuple(keys["ModelPixelScale"][:2]) == (10, 10)
        x0, y0 = keys["ModelTiepoint"][3:5]
        b7 = f.asarray()[:, :, 5]
        y, x = np.unravel_index(np.argmax(b7), b7.shape)
    origin = Transformer.from_crs(4326, 32640, always_xy=True).transform(
        float(source["lon"]), float(source["lat"]))
    peak = x0+10*(x+.5), y0-10*(y+.5)
    print("distance m", round(float(np.hypot(*(np.subtract(origin, peak)))), 1))
    return {"source": origin, "peak": peak}


def measure(root, feature, source, points, known):
    day = feature["properties"]["datetime"][:10]
    period = "before" if day < str(DATE) else "after" if day > str(DATE) else "action"
    if day < str(WINDOW[0]):
        period = "prior"
    assert feature["properties"]["proj:epsg"] == 32640
    r, c = location(feature, source)
    dx, _, x0, _, dy, y0 = feature["assets"]["scl"]["proj:transform"]
    xx = x0+(np.arange(c-50, c+51)+.5)*dx
    yy = y0+(np.arange(r-50, r+51)+.5)*dy
    with np.load(root/SID/(feature["id"]+".npz"), allow_pickle=False) as f:
        scl, a, b = (f[k] for k in BANDS)
        assert scl.shape == a.shape == b.shape == (101, 101)
        joint = np.minimum(a, b)
    out = dict(day=day, scene=feature["id"], period=period, listed=int(day in known))
    outside = np.ones_like(scl, dtype=bool)
    for name, (x, y) in points.items():
        disc = np.hypot(xx[None, :]-x, yy[:, None]-y) <= 60
        outside &= ~disc
        out[name+"_cells"] = int(disc.sum())
        out[name+"_land"] = int(np.isin(scl[disc], [4, 5]).sum())
        out[name+"_complete"] = int((joint[disc] > 0).all())
        out[name+"_maximum_min_dn"] = int(joint[disc].max())
    out["outside_maximum_min_dn"] = int(joint[outside].max())
    return out


def summarize(table):
    for period in ("prior", "before", "action", "after"):
        sample = [r for r in table if r["period"] == period]
        if not sample:
            continue
        usable = [r for r in sample if r["source_complete"] and r["peak_complete"]]
        print(period, "total", len(sample), "complete", len(usable))
        for code in (7000, 9000, 11000):
            a = {r["day"] for r in usable if r["source_maximum_min_dn"] > code}
            b = {r["day"] for r in usable if r["peak_maximum_min_dn"] > code}
            print("  above DN", code, "source, peak, both", len(a), len(b), len(a & b))
        print("  elsewhere in window", sum(r["outside_maximum_min_dn"] > 9000 for r in usable))
        for area in ("source", "peak"):
            land = [r for r in usable if r[area+"_land"] >= .8*r[area+"_cells"]]
            print(" ", area, "with local land mask",
                  sum(r[area+"_maximum_min_dn"] > 9000 for r in land), "/", len(land))
    for r in table:
        if r["listed"] or "2024-01-10" <= r["day"] <= "2024-02-10":
            print(r["day"], r["listed"], r["source_maximum_min_dn"], r["peak_maximum_min_dn"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("s2_chip", type=Path, help="Oman Landsat chip named s2.tif")
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--prior", action="store_true", help="Earlier Jan–Jul comparison in a separate cache")
    args = parser.parse_args()
    source, known, fs = inputs(args.archive, args.cache, args.fetch, args.prior)
    points = comparison_points(args.s2_chip, source)
    table = sorted((measure(args.cache, f, source, points, known) for f in fs),
                   key=lambda item: item["day"])
    with args.output.open("x", newline="") as h:
        writer = csv.DictWriter(h, fieldnames=list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    summarize(table)
