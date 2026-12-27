"""Build a checked, deterministic archive from a closed inventory.

Verify every byte against the release manifest before writing. Never scan
a live folder for new records when preparing an archive.
"""
from pathlib import Path,PurePosixPath
import argparse
import hashlib
import zipfile

ROOT=Path(__file__).resolve().parent
INVENTORY="SHA256SUMS"


def checked():
    manifest=(ROOT/INVENTORY).read_bytes()
    paths=set()
    for row in manifest.decode("ascii").splitlines():
        digest,path=row.split("  ",1)
        p=PurePosixPath(path)
        local=ROOT/path
        if (p.is_absolute() or ".." in p.parts or path in paths or path!=p.as_posix()
                or local.resolve()!=local or path==INVENTORY or "\\" in path):
            raise ValueError("Unexpected release path")
        data=local.read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError(f"Does not match reviewed release: {path}")
        paths.add(path)
        yield path,data
    yield INVENTORY,manifest


def build(out):
    content=dict(checked())
    with zipfile.ZipFile(out,"x") as z:
        for name,data in sorted(content.items()):
            info=zipfile.ZipInfo("Collector-lab/"+name,(2026,12,27,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(content)
        for name,data in content.items():
            assert z.read("Collector-lab/"+name)==data
    print(len(content),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    build(p.parse_args().out)
