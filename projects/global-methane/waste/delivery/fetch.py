"""Fetch only public CC BY acceleration series listed by OSF project 4vkfw.

Two concurrent, rate-limited downloads at most. Re-runs verify and skip the
local files. Never read a response as code or follow a path from a filename.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
from subprocess import run
import time
from concurrent.futures import ThreadPoolExecutor

NODES = {"micro":"60ddd5f531881a024b63c3d7", "macro":"60ddd90131881a025c635c94"}


def download(url,path):
    return run(["curl","-fsSL","--proto","=https","--max-time","105",
                "--max-filesize","3000000",url,"-o",str(path)],check=True)


def listing(folder):
    rows = []
    for bench, id_ in NODES.items():
        for page in ("","2"):
            f = folder/(bench[:3]+page+".json")
            if not f.exists():
                base = "https://api.osf.io/v2/nodes/4vkfw/files/osfstorage/"
                add = "page=2&" if page else ""
                download(f"{base}{id_}/?{add}page%5Bsize%5D=100", f)
            for entry in json.loads(f.read_text())["data"]:
                attrs = entry["attributes"]
                rows.append((bench,attrs["name"],attrs["size"],
                             attrs["extra"]["hashes"]["sha256"],entry["links"]["download"]))
    if len(rows)!=382 or len(set((r[0],r[1]) for r in rows))!=382:
        raise ValueError("Source listing changed")
    return sorted(rows)


def valid(f, count, digest):
    return (f.is_file() and f.stat().st_size==int(count)
            and hashlib.sha256(f.read_bytes()).hexdigest()==digest)


def fetch(root,row):
    bench, name, size, sha, url = row
    if not (bench in NODES and re.fullmatch(r"[A-Za-z0-9.-]+[.]txt",name)
            and re.fullmatch(r"https://osf[.]io/download/[a-zA-Z0-9]+/",url)):
        raise ValueError("Unexpected file")
    out = root/bench/name
    if valid(out,size,sha):
        return True
    tmp = out.with_suffix(".partial")
    time.sleep(.4)
    try:
        download(url,tmp)
        if valid(tmp,size,sha):
            tmp.replace(out)
            return True
    except Exception as exc:
        print(f"Skipped {bench}/{name} ({exc})",flush=True)
    return False


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root",type=Path)
    p.add_argument("--catalog",type=Path,required=True)
    p.add_argument("--from-listings",action="store_true")
    a = p.parse_args()
    a.root.mkdir(parents=True,exist_ok=True)
    if a.from_listings:
        with a.catalog.open("x",newline="") as f:
            w = csv.writer(f,lineterminator="\n")
            w.writerow(["bench","name","bytes","sha256","url"])
            w.writerows(listing(a.root))
    else:
        for key in NODES:
            (a.root/key).mkdir(exist_ok=True)
        with a.catalog.open() as f:
            rows = list(csv.reader(f))[1:]
        if len(rows)!=382:
            raise ValueError("Incomplete catalog")
        # Interleave the two rigs.
        rows.sort(key=lambda r:int(hashlib.sha256(r[1].encode()).hexdigest()[:8],16))
        start = time.monotonic()
        count = 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            for i,good in enumerate(pool.map(lambda r:fetch(a.root,r),rows),1):
                count+=good
                if i%10==0 or i==len(rows):
                    print(f"{count}/{i} files verified, {time.monotonic()-start:.0f} s",flush=True)
        if count!=len(rows):
            raise SystemExit("Incomplete. Re-run to retry missing series.")
