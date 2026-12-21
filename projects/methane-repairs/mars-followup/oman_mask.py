"""Read four released MARS-S2L image chips to check the Oman label, offline."""
import math
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from pyproj import Proj
import tifffile

from labels import check, point, rows, ZIP_SHA
from reconcile import IMAGE, OMAN, read

HASHES = {
    "label": "54f9ab15fbd04054744d8ee977df7a61d641fd7ebe5c9f015d259ba30f784702",
    "cloudmask": "b567a5faead16b208700323b6530a03220bfd67a58b8cc9fae0dbd49d7d9a277",
    "ch4": "682ebe0fbf37f9e1b8f0cf08b994d7582d1d668c562f7f797e0750aacb986dc6",
    "s2": "9190ecc359d543cbebd21789bd3a729984711eac513ad03525a85ac87dd410a8",
}


def main(archive, folder):
    check(archive, ZIP_SHA)
    with ZipFile(archive) as z:
        source, = (r for r in rows(z, "sources") if r["source_id"] == OMAN)
    item, = (r for r in read(folder, "all") if r["id_loc_image"] == IMAGE)
    data = {}
    for key, sha in HASHES.items():
        path = folder/"oman"/(key+".tif")
        check(path, sha)
        with tifffile.TiffFile(path) as tif:
            grid = tif.pages[0].tags
            assert grid[33550].value[:2] == (10, 10)
            assert np.allclose(grid[33922].value[3:5],
                               (float(item["transform_c"]), float(item["transform_f"])),
                               rtol=0, atol=.01)
            data[key] = tif.asarray()
            assert data[key].shape[:2] == (200, 200)
    grid = Proj(item["crs"])
    lat, lon = point(source)
    east, north = grid(lon, lat)
    col = (east-float(item["transform_c"]))/10-.5
    row = (float(item["transform_f"])-north)/10-.5
    wind = math.degrees(math.atan2(float(item["wind_u"]), float(item["wind_v"])))
    wind = (wind-grid.get_factors(lon, lat).meridian_convergence) % 360
    mask = data["label"] == 1
    y, x = np.where(mask)
    bearing = math.degrees(math.atan2(x.mean()-col, row-y.mean())) % 360
    print("cloud codes", np.unique(data["cloudmask"]), "label cells", mask.sum())
    print("nearest labelled centre m", round(10*np.min(np.hypot(x-col, y-row)), 1))
    print("centroid, wind toward in grid degrees", round(bearing, 1), round(wind, 1))
    # GDAL descriptions in this product identify B06, B07 and their background bands.
    b6, b7, r6, r7 = data["s2"].astype(float)[:, :, [4, 5, 10, 11]].transpose(2, 0, 1)
    valid = (b6 > 0) & (b7 > 0) & (r6 > 0) & (r7 > 0)
    for group in (mask, ~mask):
        k = valid & group
        ratio = np.log(b6[k]/b7[k])-np.log(r6[k]/r7[k])
        print("cells, median enhancement, median log ratio change",
              k.sum(), round(float(np.median(data["ch4"][k])), 1), round(float(np.median(ratio)), 6))
    by, bx = np.unravel_index(np.argmax(b7), b7.shape)
    print("B07 peak distance m, inside label", round(10*math.hypot(bx-col, by-row)), mask[by, bx])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
