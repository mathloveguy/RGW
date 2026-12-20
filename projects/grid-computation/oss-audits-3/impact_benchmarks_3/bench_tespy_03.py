#!/usr/bin/env python3
"""Multi-MW industrial CHP CombustionEngine entropy/exergy benchmark for TESPY-03.

Scales TESPY's CombustionEngine to a 10 MW_fuel industrial CHP unit (pr1=pr2=90%
under unit default ratio='%' AND '-', lamb=2.0, 200 kg/s jacket/exhaust water loops)
and compares reported entropy destruction, mechanical irreversibility P_irr_i,
exergy destruction E_D = T_0 * S_irr (T_0 = 298.15 K), and implied Second-Law
efficiency against exact control-volume entropy balance.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

AIR = {"N2": 0.7556, "O2": 0.2315, "Ar": 0.0129}
T0 = 298.15


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    sys.path.insert(0, str(Path(args.repo) / "src"))
    from tespy.components import CombustionEngine, PowerSink, Sink, Source
    from tespy.connections import Connection, PowerConnection
    from tespy.networks import Network

    def run_case(ratio_unit: str, ti_w: float, m_w: float) -> dict:
        nw = Network(iterinfo=False)
        nw.units.set_defaults(temperature="degC", pressure="bar", ratio=ratio_unit)
        engine = CombustionEngine("engine")
        c1 = Connection(Source("air"), "out1", engine, "in3")
        c2 = Connection(Source("fuel"), "out1", engine, "in4")
        c3 = Connection(engine, "out3", Sink("flue"), "in1")
        c4 = Connection(Source("w1"), "out1", engine, "in1")
        c5 = Connection(Source("w2"), "out1", engine, "in2")
        c6 = Connection(engine, "out1", Sink("w3"), "in1")
        c7 = Connection(engine, "out2", Sink("w4"), "in1")
        e1 = PowerConnection(engine, "power", PowerSink("grid"), "power")
        nw.add_conns(c1, c2, c3, c4, c5, c6, c7, e1)

        pr_val = 0.90 if ratio_unit == "-" else 90.0
        lamb_val = 2.0 if ratio_unit == "-" else 200.0
        engine.set_attr(pr1=pr_val, pr2=pr_val, lamb=lamb_val, ti=ti_w)
        c1.set_attr(p=5, T=25, fluid=AIR)
        c2.set_attr(T=25, fluid={"CH4": 1})
        c4.set_attr(p=3, T=60, m=m_w, fluid={"H2O": 1})
        c5.set_attr(p=3, T=80, m=m_w, fluid={"H2O": 1})
        nw.solve("design")
        nw.assert_convergence()
        engine.entropy_balance()

        exact_s_gen = float(
            engine.S_Qcomb
            - engine.S_Qloss
            + c4.m.val_SI * (c6.s.val_SI - c4.s.val_SI)
            + c5.m.val_SI * (c7.s.val_SI - c5.s.val_SI)
        )
        rep_s_gen = float(engine.S_comb + engine.S_irr)
        # Fuel chemical exergy proxy ~= ti_w (LHV * 1.04 for CH4)
        ex_in_kw = ti_w * 1.04 / 1000.0
        ed_rep_kw = rep_s_gen * T0 / 1000.0
        ed_exact_kw = exact_s_gen * T0 / 1000.0
        return {
            "ti_MW": ti_w / 1e6,
            "ratio_unit": ratio_unit,
            "P_elec_MW": float(-engine.P.val_SI / 1e6),
            "Q_heat_MW": float(-(engine.Q1.val_SI + engine.Q2.val_SI) / 1e6),
            "P_irr_i_kW": float(engine.P_irr_i / 1000.0),
            "S_Q1irr_W_K": float(engine.S_Q1irr),
            "S_Q2irr_W_K": float(engine.S_Q2irr),
            "S_irr1_W_K": float(engine.S_irr1),
            "S_gen_reported_W_K": rep_s_gen,
            "S_gen_exact_W_K": exact_s_gen,
            "balance_err_W_K": rep_s_gen - exact_s_gen,
            "E_D_reported_kW": ed_rep_kw,
            "E_D_exact_kW": ed_exact_kw,
            "E_D_err_kW": ed_rep_kw - ed_exact_kw,
            "eta_ex_reported_pct": (1.0 - ed_rep_kw / ex_in_kw) * 100.0,
            "eta_ex_exact_pct": (1.0 - ed_exact_kw / ex_in_kw) * 100.0,
            "eta_ex_err_pp": (-(ed_rep_kw - ed_exact_kw) / ex_in_kw) * 100.0,
        }

    out = {
        "label": args.label,
        "chp_10MW_si": run_case("-", 10e6, 200.0),
        "chp_10MW_pct": run_case("%", 10e6, 200.0),
    }
    Path(args.out).write_text(json.dumps(out, indent=2))
    c = out["chp_10MW_pct"]
    print(f"Wrote {args.out}: 10MW% E_D={c['E_D_reported_kW']:.1f} vs {c['E_D_exact_kW']:.1f} kW, eta_ex_err={c['eta_ex_err_pp']:+.2f} pp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
