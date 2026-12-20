"""Reproducer for DEMAND-01: oemof/oemof-demand find_try_region raises NameError instead of ImportError.

Target: oemof/oemof-demand @ fc05e6f2bec091d098ce8438252de3ac888aa1bd
File:   src/oemof/demand/vdi/dwd_try.py:15-19, 50-57

Run with:
  /tmp/rgw_oss_3/risk-iam-storage/venv-demand/bin/python DEMAND-01_repro.py [repo_path]
Exits 1 on unpatched code, 0 on patched code.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_3/risk-iam-storage/oemof-demand")
    sys.path.insert(0, str(repo / "src"))

    # Simulate missing optional dependencies (same pattern as tests/test_vdi4655.py)
    failures = []
    for missing_mod in ("geopandas", "shapely"):
        saved_gpd = sys.modules.get("geopandas")
        saved_shp = sys.modules.get("shapely")
        try:
            sys.modules[missing_mod] = None  # type: ignore[assignment]
            import oemof.demand.vdi.dwd_try as dwd_try

            importlib.reload(dwd_try)
            try:
                dwd_try.find_try_region(13.42, 52.82)
            except ImportError as exc:
                msg = str(exc)
                if "geopandas" in msg and "shapely" in msg:
                    print(f"PASS ({missing_mod} missing): raised ImportError({msg!r})")
                else:
                    failures.append(f"{missing_mod}: unexpected ImportError message {msg!r}")
            except Exception as exc:
                failures.append(f"{missing_mod}: raised {type(exc).__name__}: {exc} (expected ImportError)")
            else:
                failures.append(f"{missing_mod}: expected ImportError, but call succeeded")
        finally:
            if saved_gpd is None:
                sys.modules.pop("geopandas", None)
            else:
                sys.modules["geopandas"] = saved_gpd
            if saved_shp is None:
                sys.modules.pop("shapely", None)
            else:
                sys.modules["shapely"] = saved_shp

    if failures:
        for f in failures:
            print("FAIL:", f)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
