#!/usr/bin/env python3
"""Multi-period UC/MGA benchmark for TEMOA-01 and TEMOA-02.

1. TEMOA-01: Multi-period (2025, 2030, 2035), 3-corridor exchange-tech UC ledger
   (365 starts/yr equivalent across 4 seasons x 24 h) measuring exact `output_cost`
   double-counting on `emiss` and `d_emiss` ledgers.
2. TEMOA-02: Runs real `SvMgaSequencer.start()` on `temoa`'s bundled
   `tests/testing_data/test_week.sql` (linearized UC, `cost_epsilon` sweep
   `0.0`, `0.05`, `0.10`), measuring true secondary-solve cost overshoot above
   the MGA cost-cap budget!
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pyomo.environ as pyo


def bench_temoa_01(repo: Path) -> dict:
    from temoa._internal.table_data_puller import poll_cost_results, poll_emissions
    from temoa._internal.table_writer import TableWriter

    schema_path = repo / "temoa" / "db_schema" / "temoa_schema_v4.sql"
    periods = [2025, 2030, 2035]
    corridors = [("R1-R2", "R2-R1"), ("R2-R3", "R3-R2"), ("R1-R3", "R3-R1")]
    regions_all = [a for pair in corridors for a in pair]
    seasons = ["S1", "S2", "S3", "S4"]
    tods = [f"D{i}" for i in range(1, 7)]  # 24 representative slices/period

    m = pyo.ConcreteModel()
    m.enabled_extensions = {"unit_commitment"}
    m.time_optimize = pyo.Set(initialize=periods)
    m.time_future = pyo.Set(initialize=periods)
    m.time_season = pyo.Set(initialize=seasons)
    m.time_of_day = pyo.Set(initialize=tods)
    m.global_discount_rate = pyo.Param(initialize=0.05)
    m.period_length = pyo.Param(m.time_optimize, initialize={p: 5 for p in periods})
    m.process_vintages = {(r, p, "tx"): [p] for r in [c[0] for c in corridors] for p in periods}
    m.uc_unit_capacity = pyo.Param(
        [(c[0], "tx") for c in corridors], initialize={(c[0], "tx"): 100.0 for c in corridors}
    )
    m.uc_startup_cost = pyo.Param([], initialize={})
    m.uc_startup_emissions = pyo.Param(
        [(c[0], "co2", "tx") for c in corridors],
        initialize={(c[0], "co2", "tx"): 1.8 for c in corridors},
    )
    m.cost_emission = pyo.Param(
        [(c[0], p, "co2") for c in corridors for p in periods],
        initialize={(c[0], p, "co2"): 80.0 for c in corridors for p in periods},
    )
    started_keys = [
        (c[0], p, s, d, "tx", p)
        for c in corridors for p in periods for s in seasons for d in tods
    ]
    m.v_uc_started = pyo.Var(started_keys, initialize=2.0)
    m.lifetime_process = pyo.Param([(r, "tx", p) for r in regions_all for p in periods], initialize=20)
    m.tech_annual = set()
    m.process_inputs = {(r, p, "tx", p): ("el",) for r in regions_all for p in periods}
    m.process_outputs_by_input = {(r, p, "tx", p, "el"): ("el",) for r in regions_all for p in periods}
    flow_keys = [(r, p, s, d, "el", "tx", p, "el") for r in regions_all for p in periods for s in seasons for d in tods]
    m.v_flow_out = pyo.Var(flow_keys, initialize=1.0)
    m.v_flow_out_annual = pyo.Var([], initialize=0.0)
    m.v_new_capacity = pyo.Var([], initialize=0.0)
    m.v_annual_retirement = pyo.Var([], initialize=0.0)
    m.cost_invest = pyo.Param([], initialize={})
    m.cost_fixed = pyo.Param([], initialize={})
    m.cost_variable = pyo.Param([], initialize={})
    m.emission_activity = pyo.Param([], initialize={})
    m.emission_embodied = pyo.Param([], initialize={})
    m.emission_end_of_life = pyo.Param([], initialize={})
    m.retirement_periods = {}
    m.active_capacity_rptv = []
    m.active_activity_rptv = []
    m.loan_lifetime_process = pyo.Param([], initialize={})
    m.loan_annualize = pyo.Param([], initialize={})
    m.is_survival_curve_process = {}
    m.myopic_discounting_year = pyo.Param(initialize=0)

    from temoa._internal.exchange_tech_cost_ledger import CostType

    regular_entries, exchange_entries = poll_cost_results(m, p_0=2025, epsilon=1e-5)
    emission_entries, _ = poll_emissions(m, p_0=2025, epsilon=1e-5)

    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = OFF")
    con.executescript(schema_path.read_text(encoding="utf-8"))
    con.execute("PRAGMA foreign_keys = OFF")
    writer = object.__new__(TableWriter)
    writer.con = con
    writer.tech_sectors = {"tx": "electric"}
    writer._unit_propagator = None
    writer._table_columns_cache = {}
    writer.output_threshold_cost = 1e-5
    writer.config = SimpleNamespace(scenario="test_uc", scenario_mode=None)
    writer._insert_cost_results(regular_entries, exchange_entries, emission_entries, iteration=None)

    total_emiss, total_demiss = con.execute(
        "SELECT COALESCE(SUM(emiss), 0.0), COALESCE(SUM(d_emiss), 0.0) FROM output_cost"
    ).fetchone()
    n_rows = con.execute("SELECT COUNT(*) FROM output_cost").fetchone()[0]
    writer.close()

    emiss_from_emission_poll = sum(float(v.get(CostType.EMISS, 0.0)) for v in emission_entries.values())
    demiss_from_emission_poll = sum(float(v.get(CostType.D_EMISS, 0.0)) for v in emission_entries.values())
    emiss_from_exchange_poll = sum(float(v.get(CostType.EMISS, 0.0)) for v in exchange_entries.values())
    demiss_from_exchange_poll = sum(float(v.get(CostType.D_EMISS, 0.0)) for v in exchange_entries.values())
    expected_emiss = 3 * 3 * 24 * 2.0 * 100.0 * 1.8 * 80.0 * 5.0  # corridors*periods*slices*starts*cap*ef*price*plen
    return {
        "n_periods": len(periods),
        "n_corridors": len(corridors),
        "n_output_cost_rows": int(n_rows),
        "expected_undisc_emiss_cost": expected_emiss,
        "emission_poll_emiss_cost": emiss_from_emission_poll,
        "exchange_poll_emiss_cost": emiss_from_exchange_poll,
        "total_output_cost_emiss": float(total_emiss),
        "emiss_inflation_ratio": float(total_emiss) / expected_emiss if expected_emiss else 0.0,
        "emission_poll_demiss_cost": demiss_from_emission_poll,
        "exchange_poll_demiss_cost": demiss_from_exchange_poll,
        "total_output_cost_demiss": float(total_demiss),
        "demiss_inflation_ratio": float(total_demiss) / demiss_from_emission_poll if demiss_from_emission_poll else 0.0,
    }


def bench_temoa_02(repo: Path) -> dict:
    from temoa.core.config import TemoaConfig
    from temoa.extensions.framework import get_known_extension_specs
    from temoa.extensions.single_vector_mga import sv_mga_sequencer

    schema_path = repo / "temoa" / "db_schema" / "temoa_schema_v4.sql"
    test_week_sql = repo / "tests" / "testing_data" / "test_week.sql"

    sweep = {}
    for eps in (0.0, 0.05, 0.10):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            db_path = td_path / "test_week.sqlite"
            con = sqlite3.connect(db_path)
            con.execute("PRAGMA foreign_keys = OFF")
            con.executescript(schema_path.read_text(encoding="utf-8"))
            con.execute("PRAGMA foreign_keys = OFF")
            for spec in get_known_extension_specs().values():
                if spec.schema_sql_path:
                    con.executescript(Path(spec.schema_sql_path).read_text(encoding="utf-8"))
            con.execute("PRAGMA foreign_keys = OFF")
            con.executescript(test_week_sql.read_text(encoding="utf-8"))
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
cost_epsilon = {eps}
activity_labels = ["uc_cheap"]
""",
                encoding="utf-8",
            )
            cfg = TemoaConfig.build_config(config_file=toml, output_path=td_path, silent=True)
            captured: dict[str, object] = {}
            orig_solve = sv_mga_sequencer.solve_instance
            orig_handle = sv_mga_sequencer.handle_results

            def spy_solve(instance, **kwargs):
                if "true_expr" not in captured:
                    captured["true_expr"] = instance.total_cost.expr
                return orig_solve(instance, **kwargs)

            def spy_handle(instance, **kwargs):
                if kwargs.get("iteration") == 0:
                    captured["base_cost"] = float(pyo.value(captured["true_expr"]))
                else:
                    captured["sec_true_cost"] = float(pyo.value(captured["true_expr"]))
                    captured["sec_cap_cost"] = float(pyo.value(instance.cost_cap.body))
                    captured["sec_cap_upper"] = float(pyo.value(instance.cost_cap.upper))
                return orig_handle(instance, **kwargs)

            def max_startups_obj(model, *_args, **_kwargs):
                return -sum(model.v_uc_started[idx] for idx in model.uc_indices_rpsdtv)

            with (
                patch.object(sv_mga_sequencer, "solve_instance", spy_solve),
                patch.object(sv_mga_sequencer, "handle_results", spy_handle),
                patch.object(sv_mga_sequencer.SvMgaSequencer, "construct_obj", staticmethod(max_startups_obj)),
            ):
                seq = sv_mga_sequencer.SvMgaSequencer(cfg)
                seq.start()

            base_cost = float(captured["base_cost"])
            sec_true = float(captured["sec_true_cost"])
            budget = float(captured["sec_cap_upper"])
            sweep[f"eps_{int(eps*100)}pct"] = {
                "base_cost": base_cost,
                "budget_cost": budget,
                "sec_true_cost": sec_true,
                "sec_cap_reported_cost": float(captured["sec_cap_cost"]),
                "overshoot_abs": sec_true - budget,
                "overshoot_pct_of_budget": 100.0 * (sec_true / budget - 1.0),
                "overshoot_pct_of_base": 100.0 * (sec_true / base_cost - 1.0),
            }
    return sweep


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    res = {"temoa_01": bench_temoa_01(args.repo), "temoa_02": bench_temoa_02(args.repo)}
    text = json.dumps(res, indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
