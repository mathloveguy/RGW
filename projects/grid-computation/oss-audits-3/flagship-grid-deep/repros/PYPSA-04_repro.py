#!/usr/bin/env python3
"""Standalone reproducer for PYPSA-04.

Bug: PyPSA/PyPSA pypsa/optimization/constraints.py:1257-1259, 1275-1277
uses `status - status_prev` and `status_prev - status` in
`define_ramp_limit_constraints`, which turns start-up ramp limits into a
spurious minimum-output floor when `ramp_limit_start_up > ramp_limit_up` and
turns shut-down ramp limits into a spurious pre-shutdown output floor when
`ramp_limit_shut_down > ramp_limit_down` (for fixed and modular committables).
"""

from __future__ import annotations

import argparse
import sys
import types
from pathlib import Path


def install_optional_stubs() -> None:
    """Stub optional plotting/IO packages not needed for optimization."""
    roots = (
        "plotly",
        "pydeck",
        "folium",
        "cartopy",
        "seaborn",
        "netCDF4",
        "tables",
        "pypsa_data",
    )

    class _DummyAttr:
        def __getattr__(self, _name: str):
            return _DummyAttr()

        def __call__(self, *args, **kwargs):
            return _DummyAttr()

        def __or__(self, _other):
            return _DummyAttr()

        def __ror__(self, _other):
            return _DummyAttr()

    class _StubModule(types.ModuleType):
        def __getattr__(self, _name: str):
            return _DummyAttr()

    class _StubFinder:
        def find_spec(self, fullname: str, path, target=None):
            if fullname.split(".")[0] in roots:
                import importlib.machinery

                return importlib.machinery.ModuleSpec(fullname, self, is_package=True)
            return None

        def create_module(self, spec):
            mod = _StubModule(spec.name)
            mod.__path__ = []
            return mod

        def exec_module(self, module):
            pass

    sys.meta_path.insert(0, _StubFinder())


def run_case(pypsa, name: str, gen_kwargs: dict, load: list[float], expected_obj: float) -> bool:
    n = pypsa.Network(snapshots=range(len(load)))
    n.add("Bus", "bus")
    n.add("Load", "load", bus="bus", p_set=load)
    n.add("Generator", "peaker", bus="bus", p_nom=1000, marginal_cost=1000)
    n.add("Generator", "unit", bus="bus", committable=True, marginal_cost=10, **gen_kwargs)
    status, cond = n.optimize(solver_name="highs")
    if status != "ok":
        print(f"{name}: status={status}, cond={cond} (expected ok, obj={expected_obj:.1f})")
        return False
    obj = float(n.objective)
    p_unit = n.c.generators.dynamic.p["unit"].round(3).tolist()
    u_unit = n.c.generators.dynamic.status["unit"].round(3).tolist()
    ok = abs(obj - expected_obj) <= 1e-3
    print(
        f"{name}: obj={obj:10.1f} (expected {expected_obj:7.1f}, "
        f"ratio={obj / expected_obj:6.2f}x), p={p_unit}, status={u_unit}"
    )
    return ok


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("/tmp/rgw_oss_3/flagship-grid-deep/PyPSA"),
    )
    args = parser.parse_args()

    sys.path.insert(0, str(args.repo))
    install_optional_stubs()
    import pypsa  # noqa: E402

    base = dict(
        p_nom=100,
        p_min_pu=0.1,
        ramp_limit_up=0.2,
        ramp_limit_down=0.2,
        ramp_limit_start_up=0.8,
        ramp_limit_shut_down=0.8,
    )
    results = [
        run_case(pypsa, "fixed_startup_floor", base, [0, 50, 0], expected_obj=500.0),
        run_case(
            pypsa,
            "modular_startup_floor",
            {**base, "p_nom": 200, "p_nom_mod": 100, "build_mode": "modular"},
            [0, 50, 0],
            expected_obj=500.0,
        ),
        run_case(
            pypsa,
            "fixed_shutdown_penalty",
            {**base, "ramp_limit_start_up": 0.9, "ramp_limit_shut_down": 0.8},
            [20, 10, 0],
            expected_obj=300.0,
        ),
    ]
    if not all(results):
        failed = sum(not r for r in results)
        print(f"FAIL: {failed}/3 unit-commitment ramp cases produced distorted/infeasible solutions.")
        return 1
    print("PASS: All 3 unit-commitment ramp cases match exact analytical optima.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
