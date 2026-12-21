#!/usr/bin/env python3
"""Write the adapted scripts used by the Top 25 release check.

See TOP25_RELEASE_CHECK.md for the packages, run commands and results.
Eighteen of the 22 scripts that were run need no change. This helper writes
the four adapted copies and two support files into DIR:

    python top25_release_check.py DIR

    DIR/PANDAPIPES-03_repro.py  The expected mean velocity drops the
        fluid.get_normal_compressibility() factor, which pandapipes 0.18.0
        does not have; its own normalisation uses NORMAL_TEMPERATURE alone.
    DIR/PP-05_repro.py, DIR/PP-09_repro.py  Development-branch constructors
        (pandapowerNet(...), pandapower.create, pandapower.run) replaced by
        the top-level pandapower 3.5.6 API (create_empty_network, create_*,
        rundcpp, runpp). Nothing else changes.
    DIR/egret_03_repro.py  Reads the unit-commitment instance from its first
        argument. The gridx-egret 0.6.2 wheel and sdist ship no test JSON.
    DIR/tiny_min.json  A one-bus, one-load, one-thermal-unit instance with the
        generator name and fields egret_03 sets. The check depends only on
        that generator's startup lags, initial status and period length.
    DIR/stubs/tkinter/__init__.py  OCHRE imports tkinter at package import;
        this container's Python has no Tk. The GUI is never exercised.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rewrite(rel, reps, out):
    src = (HERE / rel).read_text()
    for old, new in reps:
        assert src.count(old) == 1, (rel, old)
        src = src.replace(old, new)
    out.write_text(src)
    print(f"wrote {out}")


def egret_instance(path, periods=8):
    keys = [str(i) for i in range(1, periods + 1)]
    md = {
        "system": {"time_keys": keys, "time_period_length_minutes": 30,
                   "baseMVA": 100.0, "reference_bus": "B1", "reference_bus_angle": 0.0,
                   "load_mismatch_cost": 1e6, "reserve_shortfall_cost": 1e5},
        "elements": {
            "bus": {"B1": {"base_kv": 100.0, "matpower_bustype": "ref", "v_min": 0.9, "v_max": 1.1}},
            "load": {"L1": {"bus": "B1", "in_service": True,
                            "p_load": {"data_type": "time_series", "values": [50.0] * periods}}},
            "generator": {"GEN1_0_t": {
                "generator_type": "thermal", "bus": "B1", "in_service": True, "fuel": "G",
                "p_min": 10.0, "p_max": 100.0, "ramp_up_60min": 100.0, "ramp_down_60min": 100.0,
                "startup_capacity": 100.0, "shutdown_capacity": 100.0,
                "p_cost": {"data_type": "cost_curve", "cost_curve_type": "polynomial",
                           "values": {"0": 0.0, "1": 10.0}},
                "must_run": False, "startup_cost": [[0.5, 100.0], [1.5, 500.0]],
                "initial_status": -1, "initial_p_output": 0.0,
                "min_up_time": 0.5, "min_down_time": 0.5}},
        },
    }
    path.write_text(json.dumps(md, indent=1))
    print(f"wrote {path}")


TK_STUB = '''# Test-harness stub: OCHRE imports its GUI at package import; the GUI is not exercised.
class _Any:
    def __getattr__(self, name): return _Any()
    def __call__(self, *a, **k): return _Any()
import sys as _sys
_sys.modules[__name__ + '.ttk'] = _Any()
_sys.modules[__name__ + '.filedialog'] = _Any()
_sys.modules[__name__ + '.messagebox'] = _Any()
def __getattr__(name): return _Any()
'''


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rewrite("flagship-pv-thermal-deep/repros/PANDAPIPES-03_repro.py",
            [("(NORMAL_TEMPERATURE * fluid.get_normal_compressibility())", "NORMAL_TEMPERATURE")],
            out / "PANDAPIPES-03_repro.py")
    rewrite("flagship-grid-deep/repros/PP-05_repro.py",
            [("    from pandapower.create import (\n", "    from pandapower import (\n"),
             ("        create_sgen,\n    )\n    from pandapower.network import pandapowerNet\n",
              "        create_sgen,\n        create_empty_network,\n    )\n"),
             ('net = pandapowerNet(name="pp05")', 'net = create_empty_network(name="pp05")')],
            out / "PP-05_repro.py")
    rewrite("bonus-fixes/repros/PP-09_repro.py",
            [("from pandapower import pandapowerNet\nfrom pandapower.create import (",
              "from pandapower import (\n    create_empty_network,"),
             ("from pandapower.run import rundcpp, runpp", "from pandapower import rundcpp, runpp"),
             ("-> pandapowerNet:", ":"),
             ('net = pandapowerNet(name="pp09_repro", sn_mva=sn_mva)',
              'net = create_empty_network(name="pp09_repro", sn_mva=sn_mva)')],
            out / "PP-09_repro.py")
    rewrite("grid-data-ops/repros/egret_03_repro.py",
            [("    inst = os.path.join(", "    inst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(")],
            out / "egret_03_repro.py")
    egret_instance(out / "tiny_min.json")
    stub = out / "stubs" / "tkinter"
    stub.mkdir(parents=True, exist_ok=True)
    (stub / "__init__.py").write_text(TK_STUB)
    print(f"wrote {stub / '__init__.py'}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
