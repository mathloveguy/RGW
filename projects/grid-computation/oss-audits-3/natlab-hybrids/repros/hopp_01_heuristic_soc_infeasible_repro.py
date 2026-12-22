"""Standalone reproducer for HOPP-01 (NatLabRockies/HOPP).

SimpleBatteryDispatchHeuristic:
1. update_soc() hardcodes self.time_duration[0] instead of the step's duration.
2. _fix_dispatch_model_variables() clamps fixed soc to [min_soc, max_soc] while
   fixing charge_power/discharge_power to the unclamped dispatch_factor * P_max,
   violating the Pyomo soc_inventory equality constraint (model infeasible).
"""
import pathlib
import sys
import types
import numpy as np
import pyomo.environ as pyo


def _load_cls():
    try:
        from hopp.simulation.technologies.dispatch.power_storage.simple_battery_dispatch_heuristic import (
            SimpleBatteryDispatchHeuristic,
        )
        return SimpleBatteryDispatchHeuristic
    except ModuleNotFoundError:
        pass
    import hopp as _hopp_unused  # noqa: F401
    # Fallback minimal stubs when PySAM/optional deps are not installed
    sys.modules.pop("hopp", None)
    import importlib.util
    spec = importlib.util.find_spec("hopp")
    root = pathlib.Path(spec.submodule_search_locations[0]) if spec else pathlib.Path("/tmp/rgw_oss_3/natlab-hybrids/HOPP/hopp")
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
    from hopp.simulation.technologies.dispatch.power_storage.simple_battery_dispatch_heuristic import (
        SimpleBatteryDispatchHeuristic,
    )
    return SimpleBatteryDispatchHeuristic


def main():
    Cls = _load_cls()

    class _FakeBatt:
        def __init__(self):
            self.vals = {
                "nominal_energy": 10000.0,
                "minimum_SOC": 10.0,
                "maximum_SOC": 90.0,
                "initial_SOC": 85.0,
                "SOC": 85.0,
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
    idx = pyo.RangeSet(0, 3)
    m.idx = idx
    d = Cls(m, idx, _FakeBatt(), _FakeFin(), fixed_dispatch=[-0.8, -0.8, 0.0, 0.0], dispatch_options=_Opts())
    d.initialize_parameters()
    d.update_time_series_parameters(0)

    # Check 1: variable time_duration ([0.5, 2.0, 1.0, 1.0])
    d.time_duration = [0.5, 2.0, 1.0, 1.0]
    d.initial_soc = 50.0
    d.user_fixed_dispatch = [0.0, -0.5, 0.0, 0.0]
    d.set_fixed_dispatch(gen=[10.0] * 4, grid_limit=[10.0] * 4)
    expected_soc1 = min(0.9, 0.5 + 2.0 * (d.charge_efficiency / 100.0) * 2.5 / 10.0)
    print(f"Variable dt [0.5, 2.0]: soc[1]={d.blocks[1].soc.value:.6f} vs expected={expected_soc1:.6f}")
    soc1_variable_dt = d.blocks[1].soc.value  # check 2 below overwrites the blocks

    # Check 2: SOC clamping vs soc_inventory equality residual
    d.time_duration = [1.0] * 4
    d.initial_soc = 85.0
    d.user_fixed_dispatch = [-0.8, -0.8, 0.0, 0.0]
    d.set_fixed_dispatch(gen=[10.0] * 4, grid_limit=[10.0] * 4)
    max_res = 0.0
    for t in range(4):
        b = d.blocks[t]
        prev = d.model.initial_soc.value if t == 0 else d.blocks[t - 1].soc.value
        rhs = prev + b.time_duration.value * (
            b.charge_efficiency.value * b.charge_power.value
            - b.discharge_power.value / b.discharge_efficiency.value
        ) / b.capacity.value
        res = b.soc.value - rhs
        max_res = max(max_res, abs(res))
        print(f"  t={t}: soc={b.soc.value:.4f}, charge_MW={b.charge_power.value:.4f}, rhs={rhs:.4f}, residual={res:.4f}")
    assert np.isclose(soc1_variable_dt, expected_soc1, atol=1e-6), (
        f"variable dt: soc[1]={soc1_variable_dt:.6f} != {expected_soc1:.6f}"
    )
    assert max_res < 1e-6, f"soc_inventory violated by {max_res:.4f}"


if __name__ == "__main__":
    main()
