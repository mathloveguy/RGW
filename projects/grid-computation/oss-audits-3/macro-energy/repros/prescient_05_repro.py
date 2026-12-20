#!/usr/bin/env python3
"""Reproducer for prescient_05: get_all_storage_types calls get_storage_soc_dispatch_level instead of get_storage_type."""
import importlib.util, sys, types
from pathlib import Path

ROOT = Path("/tmp/rgw_oss_3/macro-energy/Prescient")
for name in ["prescient", "prescient.engine"]:
    m = types.ModuleType(name)
    m.__path__ = []
    sys.modules[name] = m
spec = importlib.util.spec_from_file_location(
    "prescient.engine.data_extractors", ROOT / "prescient/engine/data_extractors.py"
)
m = importlib.util.module_from_spec(spec)
sys.modules["prescient.engine.data_extractors"] = m
spec.loader.exec_module(m)
Base = m.ScedDataExtractor


class _Dummy:
    @staticmethod
    def get_all_storage(sced):
        return ["bat1"]

    @staticmethod
    def get_storage_soc_dispatch_level(sced, storage):
        return 12.5

    @staticmethod
    def get_storage_type(sced, storage):
        return "battery"


res = Base.get_all_storage_types(_Dummy(), None)
print(f"get_all_storage_types -> {res!r} (expected {{'bat1': 'battery'}})")
if res != {"bat1": "battery"}:
    print("FAIL: returns SOC floats instead of storage fuel type strings")
    sys.exit(1)
print("PASS")
