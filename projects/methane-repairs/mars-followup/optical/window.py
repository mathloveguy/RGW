"""Read a 20 m window of public Copernicus L2A COGs. No credentials."""
import math
from functools import lru_cache
from io import BytesIO
from time import sleep, monotonic
from urllib.parse import urlsplit

import numpy as np
import requests
import tifffile
from pyproj import Transformer

HOST = "e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com"
BANDS = ("scl", "swir16", "swir22")
HALF = 50


class Remote:
    def __init__(self, interval=2.65, combine=False):
        self.combine = combine
        self.session = requests.Session()
        self.session.trust_env = False
        self.next = 0
        self.interval = interval
        self.calls = self.size = 0

    def get(self, url, start, end, size):
        h = urlsplit(url)
        if ((h.scheme, h.netloc) != ("https", HOST) or h.query or
                not (0 <= start <= end < size and end-start < 2_200_000)):
            raise ValueError("Unexpected URL or byte range")
        rng = f"bytes={start}-{end}"
        for attempt in range(3):
            sleep(max(0, self.next-monotonic()))
            self.next = monotonic()+self.interval
            self.calls += 1
            try:
                headers = {"Range": rng, "Accept-Encoding": "identity"}
                with self.session.get(url, headers=headers, timeout=(10, 40),
                                      stream=True, allow_redirects=False) as response:
                    if response.status_code == 429:
                        raise RuntimeError("Pause for quota")
                    if (response.status_code != 206 or
                            response.headers.get("Content-Range") != f"bytes {start}-{end}/{size}"):
                        response.raise_for_status()
                        raise ValueError(f"Expected {rng}, got {response.status_code}")
                    payload = response.content
                    if len(payload) != end-start+1:
                        raise ValueError("Incorrect data length")
                    self.size += len(payload)
                    return payload
            except requests.RequestException as err:
                if attempt == 2 or isinstance(err, requests.HTTPError) and err.response.status_code < 500:
                    raise
                sleep(5*(attempt+1))


@lru_cache
def projection(epsg):
    return Transformer.from_crs(4326, epsg, always_xy=True)


def location(f, source):
    info = f["properties"]
    assert info["storage:requester_pays"] is False
    crs = info["proj:epsg"]
    x, y = projection(crs).transform(float(source["lon"]), float(source["lat"]))
    dx, r, x0, s, dy, y0 = f["assets"]["scl"]["proj:transform"]
    assert (dx, r, s, dy) == (20, 0, 0, -20)
    return math.floor((y-y0)/dy), math.floor((x-x0)/dx)


def cut(remote, f, band, center):
    a = f["assets"][band]
    target = f["assets"]["scl"]
    assert a["proj:transform"] == target["proj:transform"] and a["proj:shape"] == target["proj:shape"]
    if band != "scl":
        cfg = a["raster:bands"][0]
        assert (cfg["scale"], cfg["offset"], cfg["nodata"]) == (.0001, -.1, 0)
    row, col = center
    url = a["href"]
    size = int(a["file:size"])
    header = remote.get(url, 0, min(16383, size-1), size)
    with tifffile.TiffFile(BytesIO(header)) as tf:
        page = tf.pages[0]
        assert list(page.shape) == a["proj:shape"] and page.is_tiled and page.samplesperpixel == 1
        tw, th = page.tilewidth, page.tilelength
        r0, c0 = row-HALF, col-HALF
        r1, c1 = row+HALF, col+HALF
        assert 0 <= r0 <= r1 < page.shape[0] and 0 <= c0 <= c1 < page.shape[1]
        out = np.empty((2*HALF+1,)*2, dtype=page.dtype)
        cols = math.ceil(page.shape[1]/tw)
        for r in range(r0//th, r1//th+1):
            # On a tile corner, two adjacent blocks in the same row may be
            # separated by only a few metadata bytes. Read them in one range.
            columns = range(c0//tw, c1//tw+1)
            first = r*cols + columns.start
            last = r*cols + columns.stop - 1
            begin = page.dataoffsets[first]
            end = page.dataoffsets[last] + page.databytecounts[last]
            block = None
            if remote.combine and first < last:
                gap = end-begin-sum(page.databytecounts[first:last+1])
                if 0 <= gap <= 64 and 0 < end-begin <= 2_200_000:
                    block = remote.get(url, begin, end-1, size)
            for c in columns:
                k = r*cols+c
                start, n = page.dataoffsets[k], page.databytecounts[k]
                if block is None:
                    raw = remote.get(url, start, start+n-1, size)
                else:
                    raw = block[start-begin:start-begin+n]
                    assert len(raw) == n
                arr = page.decode(raw, k)[0][0, :, :, 0]
                y, x = r*th, c*tw
                top, bot = max(y, r0), min(y+th, r1+1)
                left, right = max(x, c0), min(x+tw, c1+1)
                out[top-r0:bot-r0, left-c0:right-c0] = arr[top-y:bot-y, left-x:right-x]
        return out
