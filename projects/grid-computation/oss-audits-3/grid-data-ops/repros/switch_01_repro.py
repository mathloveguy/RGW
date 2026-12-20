"""Reproducer for switch_01: _load_simple_cost_data shadows outer zone `z`.

In switch_model/energy_sources/fuel_costs/markets.py:507-508:
    for z, rfm in switch_data.data(name="ZONE_RFMS"):
        if z == z and switch_data.data(name="rfm_fuel")[rfm] == f:
            raise ValueError(...)

Because `z` shadows the outer loop variable from row["load_zone"], `z == z`
is always True. Specifying a simple fuel cost in fuel_cost.csv for ZoneB is
erroneously rejected whenever ZoneA uses a regional fuel market for that fuel.

Exits 1 on unpatched HEAD, 0 on patched HEAD.
"""

import os
import sys
import tempfile

from pyomo.environ import AbstractModel, DataPortal
from switch_model.energy_sources.fuel_costs.markets import _load_simple_cost_data


class _StubData:
    def __init__(self):
        self._data = {
            "LOAD_ZONES": ["ZoneA", "ZoneB"],
            "FUELS": ["NG"],
            "PERIODS": [2025],
            "REGIONAL_FUEL_MARKETS": ["RFM_A"],
            "rfm_fuel": {"RFM_A": "NG"},
            "ZONE_RFMS": [("ZoneA", "RFM_A")],
            "RFM_SUPPLY_TIERS": [],
            "rfm_supply_tier_cost": {},
        }

    def data(self, name=None):
        if name is None:
            return self._data
        return self._data[name]


def main() -> int:
    stub = _StubData()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "fuel_cost.csv")
        with open(path, "w") as fh:
            fh.write("load_zone,fuel,period,fuel_cost\nZoneB,NG,2025,4.5\n")
        try:
            _load_simple_cost_data(None, stub, path)
        except ValueError as exc:
            print(f"FAIL (unpatched): ValueError: {exc}")
            return 1

    assert "ZoneB_NG" in stub.data("REGIONAL_FUEL_MARKETS")
    assert ("ZoneB", "ZoneB_NG") in stub.data("ZONE_RFMS")
    assert stub.data("rfm_supply_tier_cost")[("ZoneB_NG", 2025, 0)] == 4.5
    print("PASS: ZoneB simple fuel cost accepted while ZoneA uses RFM_A")
    return 0


if __name__ == "__main__":
    sys.exit(main())
