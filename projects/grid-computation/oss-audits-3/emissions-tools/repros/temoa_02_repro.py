"""Standalone reproducer for TEMOA-02.

MgaSequencer.start (mga_sequencer.py:209) and SvMgaSequencer.start
(sv_mga_sequencer.py:120) rebuild the relaxed cost-cap constraint by calling
total_cost_rule(instance) instead of capturing instance.total_cost.expr.
Extensions such as unit_commitment and economies_of_scale append their costs
to instance.total_cost via BuildAction, so total_cost_rule(instance) silently
omits those costs from cost_cap while the RHS tot_cost includes them.

This reproducer invokes the real SvMgaSequencer.start() on a linearized
test_week.sql database with slack=0.0, verifies whether cost_cap includes
unit_commitment startup/startup-emission costs, and compares the resulting
secondary-solve true total cost against the optimal baseline cost.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import sqlite3
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pyomo.environ as pyo

from temoa.core.config import TemoaConfig
from temoa.extensions.framework import get_known_extension_specs
from temoa.extensions.modeling_to_generate_alternatives import mga_sequencer
from temoa.extensions.single_vector_mga import sv_mga_sequencer

TEMOA_ROOT = Path("/tmp/rgw_oss_3/emissions-tools/temoa")
SCHEMA_PATH = TEMOA_ROOT / "temoa" / "db_schema" / "temoa_schema_v4.sql"
TEST_WEEK_SQL = TEMOA_ROOT / "tests" / "testing_data" / "test_week.sql"


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        db_path = td_path / "test_week.sqlite"
        con = sqlite3.connect(db_path)
        con.execute("PRAGMA foreign_keys = OFF")
        con.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        con.execute("PRAGMA foreign_keys = OFF")
        for spec in get_known_extension_specs().values():
            if spec.schema_sql_path:
                con.executescript(Path(spec.schema_sql_path).read_text(encoding="utf-8"))
        con.executescript(TEST_WEEK_SQL.read_text(encoding="utf-8"))
        con.execute("UPDATE unit_commitment SET linearized = 1")
        con.commit()
        con.close()

        toml = td_path / "cfg.toml"
        toml.write_text(
            f"""
scenario = "test_uc_svmga"
scenario_mode = "perfect_foresight"
solver = "appsi_highs"
input_database = "{db_path}"
output_database = "{db_path}"
extensions = ["unit_commitment"]
time_sequencing = "representative_periods"
days_per_period = 7
reserve_margin = "static"

[SVMGA]
cost_epsilon = 0.0
activity_labels = ["uc_cheap"]
""",
            encoding="utf-8",
        )
        cfg = TemoaConfig.build_config(config_file=toml, output_path=td_path, silent=True)
        # Capture the true baseline objective expression and cost_cap built inside
        # SvMgaSequencer.start(), and replace construct_obj with maximizing startups
        # so the omitted startup cost term actively violates cost_cap.
        captured: dict[str, object] = {}
        orig_solve = sv_mga_sequencer.solve_instance
        orig_handle = sv_mga_sequencer.handle_results

        def spy_solve(instance, **kwargs):
            if "true_expr" not in captured:
                captured["true_expr"] = instance.total_cost.expr
            return orig_solve(instance, **kwargs)

        def spy_handle(instance, **kwargs):
            if kwargs.get("iteration") == 0:
                captured["base_cost"] = pyo.value(captured["true_expr"])
            else:
                captured["sec_true_cost"] = pyo.value(captured["true_expr"])
                captured["cap_body_at_sec"] = pyo.value(instance.cost_cap.body)
                captured["cap_upper"] = pyo.value(instance.cost_cap.upper)
            return orig_handle(instance, **kwargs)

        def max_starts_obj(model, *_args, **_kwargs):
            return -sum(model.v_uc_started[idx] for idx in model.uc_indices_rpsdtv)

        with (
            patch.object(sv_mga_sequencer, "solve_instance", spy_solve),
            patch.object(sv_mga_sequencer, "handle_results", spy_handle),
            patch.object(sv_mga_sequencer.SvMgaSequencer, "construct_obj", staticmethod(max_starts_obj)),
        ):
            seq = sv_mga_sequencer.SvMgaSequencer(cfg)
            seq.start()

        base = float(captured["base_cost"])
        sec_true = float(captured["sec_true_cost"])
        cap_body = float(captured["cap_body_at_sec"])
        cap_upper = float(captured["cap_upper"])
        mga_uses_rule = "total_cost_rule(" in Path(mga_sequencer.__file__).read_text(encoding="utf-8")

        print(
            f"SvMgaSequencer (cost_epsilon=0.0): base_cost={base:.4f}, "
            f"cap_upper={cap_upper:.4f}, cost_cap_body_at_sec={cap_body:.4f}, "
            f"true_cost_at_sec={sec_true:.4f} ({(sec_true / base - 1.0) * 100:+.2f}%)"
        )
        print(f"mga_sequencer.py still calls total_cost_rule(...): {mga_uses_rule}")

        if abs(sec_true - cap_body) > 1e-3 or sec_true > cap_upper + 1e-3 or mga_uses_rule:
            return 1
        return 0


if __name__ == "__main__":
    sys.exit(main())
