"""Standalone reproducer for DEM-01 (oemof/oemof-demand @ fc05e6f2).

src/oemof/demand/vdi/dwd_try.py swallows ModuleNotFoundError at module import
time with `pass`, leaving `gpd` and `Point` undefined. When geopandas or
shapely is not installed, calling find_try_region() raises NameError instead
of the intended ImportError.
"""
import importlib
import sys
import oemof.demand.vdi.dwd_try as dwd_try


def main():
    orig_gpd = sys.modules.get("geopandas")
    sys.modules["geopandas"] = None
    try:
        importlib.reload(dwd_try)
        try:
            dwd_try.find_try_region(13.42, 52.82)
        except ImportError as exc:
            print("PASS: raised expected ImportError:", exc)
            return
        except NameError as exc:
            print("FAIL: raised NameError instead of ImportError:", exc)
            raise
    finally:
        if orig_gpd is None:
            sys.modules.pop("geopandas", None)
        else:
            sys.modules["geopandas"] = orig_gpd


if __name__ == "__main__":
    main()
