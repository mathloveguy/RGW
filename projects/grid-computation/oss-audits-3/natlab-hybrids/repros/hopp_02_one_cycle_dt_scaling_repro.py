"""Standalone reproducer for HOPP-02 (NatLabRockies/HOPP).

OneCycleBatteryDispatchHeuristic._charge_battery() and _discharge_battery()
(one_cycle_battery_dispatch_heuristic.py:126-132, 151-157) assign energy
remaining directly to fixed_dispatch[idx] without dividing by time_duration[idx].
With dt=0.5 h, a 1.0 h charge leaks across all 8 price slots (including peak).
"""
import pathlib
import sys
import types
import numpy as np
import pyomo.environ as pyo


def _load_cls():
    try:
        from hopp.simulation.technologies.dispatch.power_storage.one_cycle_battery_dispatch_heuristic import (
            OneCycleBatteryDispatchHeuristic,
        )
        return OneCycleBatteryDispatchHeuristic
    except ModuleNotFoundError:
        pass
    sys.modules.pop("hopp", None)
    root = pathlib.Path("/tmp/rgw_oss_3/natlab-hybrids/HOPP/hopp")
    for pkg in [
        "hopp", "hopp.simulation", "hopp.simulation.technologies",
        "hopp.simulation.technologies.dispatch",
        "hopp.simulation.technologies.dispatch.power_storage",
        "hopp.simulation.technologies.ldes",
        "hopp.simulation.technologies.financial",
    ]:
        m = types.ModuleType(pkg)
        m.__path__ = [str(root / pkg.replace(".", "/").removeprefix("hopp/"))]
        sys.modules[pkg] = m
    pysam = types.ModuleType("PySAM")
    for sub, cls in [("BatteryStateful", "BatteryStateful"), ("Singleowner", "Singleowner")]:
        sm = types.ModuleType(f"PySAM.{sub}")
        setattr(sm, cls, object)
        setattr(pysam, sub, sm)
        sys.modules[f"PySAM.{sub}"] = sm
    sys.modules["PySAM"] = pysam
    ldes_mod = types.ModuleType("hopp.simulation.technologies.ldes.ldes_system_model")
    ldes_mod.LDES = type("LDES", (), {})
    sys.modules["hopp.simulation.technologies.ldes.ldes_system_model"] = ldes_mod
    sys.modules["hopp.simulation.technologies.financial"].FinancialModelType = object
    from hopp.simulation.technologies.dispatch.power_storage.one_cycle_battery_dispatch_heuristic import (
        OneCycleBatteryDispatchHeuristic,
    )
    return OneCycleBatteryDispatchHeuristic


def main():
    Cls = _load_cls()

    class _FakeBatt:
        def __init__(self):
            self.vals = {
                "nominal_energy": 10000.0,
                "minimum_SOC": 10.0,
                "maximum_SOC": 90.0,
                "initial_SOC": 50.0,
                "SOC": 50.0,
                "control_mode": 1.0,
                "input_power": 0.0,
            }
        def value(self, k, v=None):
            if v is not None:
                self.vals[k] = v
            return self.vals[k]
        def setup(self):
            pass

    class _FakeFin:
        def value(self, k):
            return [0.0] if k == "om_batt_variable_cost" else 5000.0

    class _Opts:
        include_lifecycle_count = False

    m = pyo.ConcreteModel()
    idx = pyo.RangeSet(0, 7)
    m.idx = idx
    d = Cls(m, idx, _FakeBatt(), _FakeFin(), dispatch_options=_Opts())
    d.initialize_parameters()
    d.update_time_series_parameters(0)
    d.time_duration = [0.5] * 8
    d.max_charge_fraction = [0.9] * 8
    d.max_discharge_fraction = [0.9] * 8
    sorted_prices = [(i, 10.0 * (i + 1), 10.0) for i in range(8)]

    fd_ch, _ = d._charge_battery(1.0, 0, sorted_prices, [0.0] * 8)
    print("charge fd (dt=0.5, target=1.0h):", fd_ch, "sum(-fd*dt)=", sum(-x * 0.5 for x in fd_ch))
    fd_dis, _ = d._discharge_battery(1.0, 0, sorted_prices, [0.0] * 8)
    print("discharge fd (dt=0.5, target=1.0h):", fd_dis, "sum(fd*dt)=", sum(x * 0.5 for x in fd_dis))
    assert np.allclose(fd_ch, [-0.9, -0.9, -0.2, 0.0, 0.0, 0.0, 0.0, 0.0])
    assert np.allclose(fd_dis, [0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.9, 0.9])


if __name__ == "__main__":
    main()
