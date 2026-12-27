"""Read plotted coordinates in the original Tuck et al. Fig. 4 PDF using Poppler."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
import hashlib
import sys
import numpy as np
from scipy.ndimage import label, find_objects
from PIL import Image

DIGEST = "b6d4af8b288ae16731c9b2302361ea94d7c1df424d6fb06553c0d15a8512d444"


def digitize(path, threshold=155):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the Birmingham repository version of Tuck et al. (2019)")
    with TemporaryDirectory() as d:
        run(["pdfimages", "-png", "-f", "6", "-l", "6", path, d + "/plot"], check=True)
        im = np.vstack([np.asarray(Image.open(f).convert("L"))
                        for f in sorted(Path(d).glob("plot-*.png"))])
    if im.shape != (1043, 1597):
        raise ValueError("Unexpected raster dimensions")
    # Pixel-centre calibration of the original axes.
    for row in [72, 885]:
        if (im[row, 143:1539] < 215).mean() < .99:
            raise ValueError("Missing horizontal axis")
    points = []
    for y, x in find_objects(label(im < threshold, np.ones((3, 3)))[0]):
        if not (9 <= x.stop - x.start <= 15 and 9 <= y.stop - y.start <= 15):
            continue
        u, v = (x.stop + x.start - 1) / 2, (y.stop + y.start - 1) / 2
        if not (150 < u < 1530 and 75 < v < 880) or (204 < u < 388 and 135 < v < 231):
            continue
        points.append(((u - 143) * 1.1 / 1396, (885 - v) * 600 / 813))
    points.sort()
    if len(points) != 29 or abs(points[-1][0] - 1.) > .002:
        raise ValueError("Unexpected symbol count or missing boxed observation")
    # Paper p. 96 and caption p. 97 mark the BOXED point as 10 s.
    result = []
    for i in range(0, len(points) - 1, 2):
        (t1, a), (t2, b) = points[i:i+2]
        if abs(t1-t2) > .002:
            raise ValueError("Unpaired markers")
        result.append(((t1+t2)/2, max(a, b), min(a, b)))
    return np.array(result), points[-1][1]

if __name__ == "__main__":
    series, late = digitize(sys.argv[1])
    for th in (115, 185):
        second, last = digitize(sys.argv[1], th)
        assert np.max(abs(series-second)) < 1 and abs(late-last) < 1
    print("time_s,disturbed_mm2,exposed_mm2")
    for t, area, exposed in series:
        print(f"{t:.3f},{area:.1f},{exposed:.1f}")
    print(f"10,,{late:.1f}")
    t, area, exposed = series[np.argmin(abs(series[:, 0] - .2))]
    # Projected volumes only, not mass recovery or savings.
    print(f"0.2 s pulse, 26.6 g/s, ideal water mass {26.6*.2:.2f} g")
    print(f"Nominal film volume over disturbed footprint {area*8/1000:.2f} mL")
    print(f"Nominal film volume over exposed footprint {exposed*8/1000:.2f} mL")
    print(f"Late total exposure deficit even if entire disturbed spot clears {late-area:.1f} mm2")
