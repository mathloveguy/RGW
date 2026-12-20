#!/usr/bin/env python3
"""Reproducer for prescient_03: get_thermal_reserve_provided silently returns 0.0 for zonal/area reserves."""
import importlib.util, sys, types
from pathlib import Path

ROOT = Path("/tmp/rgw_oss_3/macro-energy/Prescient")
for name in [
    "egret", "egret.model_library", "egret.model_library.transmission",
    "egret.model_library.transmission.tx_utils",
    "prescient", "prescient.engine", "prescient.engine.egret", "prescient.util",
]:
    m = types.ModuleType(name)
    m.__path__ = []
    sys.modules[name] = m
sys.modules["egret.model_library.transmission.tx_utils"].ancillary_services = [
    "spinning_reserve"
]
for mod_name, rel in [
    ("prescient.util.math_utils", "prescient/util/math_utils.py"),
    ("prescient.engine.data_extractors", "prescient/engine/data_extractors.py"),
    ("prescient.engine.egret.data_extractors", "prescient/engine/egret/data_extractors.py"),
]:
    spec = importlib.util.spec_from_file_location(mod_name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = m
    spec.loader.exec_module(m)

ReserveIdentifier = sys.modules["prescient.engine.data_extractors"].ReserveIdentifier
Extractor = sys.modules["prescient.engine.egret.data_extractors"].ScedDataExtractor


class _FakeSced:
    data = {
        "elements": {
            "generator": {
                "g1": {"zone": "Z1", "area": "A1", "spinning_reserve_provided": 50.0},
                "g2": {"zone": "Z2", "area": "A2", "spinning_reserve_provided": 30.0},
            }
        }
    }


z_val = Extractor.get_thermal_reserve_provided(_FakeSced(), ReserveIdentifier("zone", "Z1", "spinning_reserve"), "g1")
a_val = Extractor.get_thermal_reserve_provided(_FakeSced(), ReserveIdentifier("area", "A1", "spinning_reserve"), "g1")
print(f"zone Z1={z_val}, area A1={a_val} (expected 50.0, 50.0)")
if abs(z_val - 50.0) > 1e-9 or abs(a_val - 50.0) > 1e-9:
    print("FAIL: zonal/area RT reserve provision silently dropped")
    sys.exit(1)
print("PASS")
