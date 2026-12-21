"""Secondary visual consistency check for the candidate on slide 18.

Inputs are a local presentation and the matching public plume PNG. Requires
Poppler, Pillow and NumPy. No pictures or coordinates are exported.
"""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image


def signal(path):
    """Use green-channel intensity within blue pixels. Input is signed for differences."""
    with Image.open(path) as image:
        r, g, b = np.asarray(image.convert("RGB"), dtype=np.int16).transpose((2, 0, 1))
    return np.where((b - r > 30) & (b - g > 25), g, 0)


def compare(source, slide):
    # Align the bright core. The slide draws squares about eight JPEG pixels wide.
    # This is an image consistency check, not a registration to ground coordinates.
    y, x = np.indices(source.shape)
    for axis, pos in enumerate((y, x)):
        origin = np.where(source > 150)[axis].mean()
        center = np.where(slide > 150)[axis].mean()
        pos[:] = np.rint(center + 8 * (pos - origin)).astype(int)
    in_frame = (y >= 0) & (y < slide.shape[0]) & (x >= 0) & (x < slide.shape[1])
    a = source[in_frame]
    b = slide[y[in_frame], x[in_frame]]
    for threshold in (0, 75):
        both = (a > threshold) & (b > threshold)
        either = (a > threshold) | (b > threshold)
        print("G >", threshold, "intersection / union", both.sum(), "/", either.sum())


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        subprocess.run(["pdfimages", "-f", "18", "-l", "18", "-j",
                        sys.argv[1], folder + "/panel"], check=True)
        panel = Path(folder) / "panel-004.jpg"
        backdrop = signal(panel)
        if backdrop.shape != (520, 601):
            raise ValueError("Check page 18 for an updated version")
        compare(signal(sys.argv[2]), backdrop)
