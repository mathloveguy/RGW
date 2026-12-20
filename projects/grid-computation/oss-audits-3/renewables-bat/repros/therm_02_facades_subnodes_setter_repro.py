"""Standalone reproducer for THERM-02 (oemof/oemof-thermal @ e0c3c6dc).

oemof.thermal.facades assigns to self.subnodes (lines 77, 606, 753), which
became a read-only property in oemof.network>=0.5 (pulled in by
oemof.solph>=0.6). Because pyproject.toml declares 'oemof.solph >= 0.5.7'
with no upper bound, all three facade classes crash on instantiation.
"""
import oemof.network
import oemof.solph as solph
from oemof.thermal import facades


def main():
    print(f"oemof.solph={solph.__version__}, oemof.network={oemof.network.__version__}")
    es = solph.EnergySystem()
    bus_heat = solph.Bus(label="bus_heat")
    es.add(bus_heat)
    storage = facades.StratifiedThermalStorage(
        label="thermal_storage",
        bus=bus_heat,
        diameter=10,
        height=30,
        temp_h=95,
        temp_c=60,
        temp_env=10,
        u_value=0.5,
        min_storage_level=0.025,
        max_storage_level=0.975,
        capacity=2,
        efficiency=1,
        marginal_cost=0.0001,
    )
    es.add(storage)
    print("PASS: StratifiedThermalStorage created:", storage.label)


if __name__ == "__main__":
    main()
