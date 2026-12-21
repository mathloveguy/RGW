"""Obtain Earth Search STAC metadata and small C1 L2A windows. Run a single reader."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import time

import numpy as np
import requests

from cases import CASES, dates, load_archive
from window import BANDS, Remote, cut, location

URL = "https://earth-search.aws.element84.com/v1/search"


def inventory(root, sid, source, interval=None):
    path = root/(sid+"_catalog.json")
    if path.exists():
        return
    lon, lat = (float(source[k]) for k in ("lon", "lat"))
    start, end = interval or dates(sid)
    body = dict(collections=["sentinel-2-c1-l2a"], limit=250,
                intersects=dict(type="Point", coordinates=[lon, lat]),
                datetime=str(start)+"T00:00:00Z/"+str(end)+"T23:59:59Z")
    out = []
    with requests.Session() as session:
        session.trust_env = False
        for _ in range(5):
            response = session.post(URL, json=body, timeout=75, allow_redirects=False)
            response.raise_for_status()
            result = response.json()
            out.extend(result["features"])
            nxt = next((n for n in result["links"] if n["rel"] == "next"), None)
            if not nxt:
                break
            assert nxt["href"] == URL and nxt["method"] == "POST" and "body" in nxt
            body.update(nxt["body"])
            time.sleep(2)
        else:
            raise ValueError("Incomplete pagination")
    assert len(out) == len(set(a["id"] for a in out))
    with path.open("x") as handle:
        json.dump(out, handle)
    time.sleep(1)


def choose(root, sid, grid=None):
    features = json.loads((root/(sid+"_catalog.json")).read_text())
    tile = grid or CASES[sid][1]
    chosen = [f for f in features if f["id"].split("_")[1] == tile]
    assert chosen and all(re.fullmatch(r"[A-Za-z0-9_]+", f["id"]) for f in chosen)
    # A fixed grid covers all the available days at this point in the snapshot.
    assert ({f["properties"]["datetime"][:10] for f in features} ==
            {f["properties"]["datetime"][:10] for f in chosen})
    return chosen


def get_one(root, remote, sid, source, f):
    parent = root/sid
    parent.mkdir(exist_ok=True)
    dest = parent/(f["id"]+".npz")
    if dest.exists():
        return "cached"
    pos = location(f, source)
    data = {"scl": cut(remote, f, "scl", pos)}
    if np.isin(data["scl"][40:61, 40:61], (4, 5)).any():
        for band in BANDS[1:]:
            data[band] = cut(remote, f, band, pos)
    scratch = dest.with_suffix(".partial")
    with scratch.open("wb") as handle:
        np.savez_compressed(handle, **data)
    scratch.replace(dest)
    return "bands" if len(data) > 1 else "masked"


def main(root, archive, metadata_only, subset):
    sources, _ = load_archive(archive)
    root.mkdir(parents=True, exist_ok=True)
    for sid in subset:
        inventory(root, sid, sources[sid])
    work = [(sid, f) for sid in subset for f in choose(root, sid)]
    print(len(work), "items")
    if metadata_only:
        return
    # Interleave sites and periods in case collection is interrupted.
    work.sort(key=lambda item: hashlib.sha256(item[1]["id"].encode("ascii")).hexdigest())
    # The fourth site often straddles four tiles. Keep a single stream.
    remote = Remote(1.55, combine=True) if set(subset) <= {"TKM_S_053", "LBY_S_101"} else Remote()
    start = time.monotonic()
    bad = 0
    for j, (sid, f) in enumerate(work, 1):
        if remote.calls > 5800 or remote.size > 1_100_000_000 or time.monotonic()-start > 17800:
            raise SystemExit("Pause for resource check")
        try:
            state = get_one(root, remote, sid, sources[sid], f)
        except requests.RequestException as err:
            if isinstance(err, requests.HTTPError) and err.response.status_code in (401, 403, 429):
                raise
            bad += 1
            state = type(err).__name__
            if bad >= 6:
                raise
        if state != "cached":
            print(datetime.now(timezone.utc).isoformat(timespec="seconds"), j, len(work),
                  sid, f["id"], state, remote.calls, remote.size, flush=True)
    if bad:
        raise SystemExit("Incomplete windows. Check service and resume later.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--metadata-only", action="store_true")
    parser.add_argument("--site", choices=CASES, action="append",
                        help="Subset of case IDs, default all. Repeat for multiple sites.")
    args = parser.parse_args()
    main(args.cache, args.archive, args.metadata_only, dict.fromkeys(args.site or CASES))
