#!/usr/bin/env python3
"""Reproducer for powersimdata_03: _reindex_as_necessary passes a set indexer to .loc (breaks pandas >= 2.0)."""
import sys, types


class _AnyMod(types.ModuleType):
    __path__ = []

    def __getattr__(self, k):
        if k.startswith("__"):
            raise AttributeError(k)
        return type(k, (), {})


for _m in [
    "pypsa", "pypsa.descriptors", "fs", "fs.sshfs", "fs.azureblob",
    "fs.tempfs", "fs.osfs", "fs.memoryfs", "fs.errors", "fs.multifs",
    "fs.copy", "fs.base", "fs.glob", "fs.path", "fs.info", "fs.subfs",
    "fs.opener", "fs.walk", "paramiko",
]:
    sys.modules.setdefault(_m, _AnyMod(_m))
sys.modules["fs.errors"].ResourceNotFound = FileNotFoundError
sys.modules["fs.errors"].CreateFailed = OSError

import pandas as pd
from powersimdata.design.compare.helpers import _reindex_as_necessary

df1 = pd.DataFrame({"a": [1, 2]}, index=[10, 20])
df2 = pd.DataFrame({"a": [1, 3]}, index=[10, 20])
try:
    out1, out2 = _reindex_as_necessary(df1, df2, ["a"])
except Exception as exc:
    print(f"FAIL: {type(exc).__name__}: {exc}")
    sys.exit(1)
print(f"Reindexed index names: {out1.index.names}, {out2.index.names}")
print("PASS")
