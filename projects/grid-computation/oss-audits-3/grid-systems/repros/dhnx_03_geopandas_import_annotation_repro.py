"""Standalone reproducer for DHNX-03: import dhnx crashes without optional geopandas dependency.

Pinned repo: oemof/dhnx @ dev 7cd69cb7d0b2a10cfd636c75d35e2204f113dae1
Location: src/dhnx/gistools/geometry_operations.py:325

`dhnx/__init__.py` eagerly imports `gistools.connect_points` -> `gistools.geometry_operations`.
Without `from __future__ import annotations`, the bare annotation `lines_all: gpd.GeoDataFrame`
triggers the optional-import placeholder in `dhnx/helpers.py:41`, crashing `import dhnx`
with `ImportError` whenever optional `[gis]` extra `geopandas` is absent.
"""
import subprocess
import sys


def main() -> int:
    code = "import sys; sys.modules['geopandas'] = None; import dhnx"
    proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.strip().splitlines()[-6:])
        print(f"FAIL: `import dhnx` crashed without geopandas:\n{tail}")
        return 1
    print("PASS: `import dhnx` succeeded without geopandas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
