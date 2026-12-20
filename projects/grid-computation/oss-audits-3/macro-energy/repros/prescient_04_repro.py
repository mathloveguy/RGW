#!/usr/bin/env python3
"""Reproducer for prescient_04: storage extractor methods reference undefined 's' instead of 'storage'."""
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

Extractor = sys.modules["prescient.engine.egret.data_extractors"].ScedDataExtractor


class _FakeSced:
    data = {
        "elements": {
            "storage": {
                "bat1": {
                    "p_charge": {"values": [5.0]},
                    "p_discharge": {"values": [2.0]},
                    "state_of_charge": {"values": [12.5]},
                    "fuel": "battery",
                }
            }
        }
    }


failed = False
for fn in [
    "get_storage_input_dispatch_level",
    "get_storage_output_dispatch_level",
    "get_storage_soc_dispatch_level",
    "get_storage_type",
]:
    try:
        print(f"{fn} -> {getattr(Extractor, fn)(_FakeSced(), 'bat1')}")
    except Exception as exc:
        print(f"FAIL {fn}: {type(exc).__name__}: {exc}")
        failed = True
if failed:
    sys.exit(1)
print("PASS")
