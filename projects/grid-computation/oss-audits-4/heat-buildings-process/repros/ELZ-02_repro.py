"""Standalone reproducer for ELZ-02:
Stack.calc_end_of_life_voltage() divides H2 mass flow rate [kg/s] by self.dt [s]
and hardcodes PEM-only attributes self.cell.n / self.cell.M. For dt != 1 s, d_eol
is wildly wrong (61.88 V at dt=60 s; 0.0031 V at dt=3600 s vs 0.2030 V at dt=1 s),
and alkaline Stack initialization crashes with AttributeError: 'AlkalineCell' object
has no attribute 'n'.

Target: NatLabRockies/electrolyzer @ e91e9198215ac3ee75cd9997159491d55073a17d
File: electrolyzer/simulation/stack.py:622-630
Exits 1 on unpatched HEAD, 0 when patched.
"""
import math
import sys
from pathlib import Path
import electrolyzer.tools.validation as val
from electrolyzer.simulation.stack import Stack


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    yaml_path = Path("/tmp/rgw_oss_4/heat-buildings-process/electrolyzer/tests/inputs/test_modeling_options.yaml")
    if not yaml_path.exists():
        # Allow running with repo checkout in CWD or via editable install path
        import electrolyzer
        yaml_path = Path(electrolyzer.__file__).resolve().parents[1] / "tests/inputs/test_modeling_options.yaml"
    el = val.load_modeling_yaml(str(yaml_path))["electrolyzer"]

    d_eols = {}
    for dt in (1, 60, 3600):
        st = Stack(
            dt=dt,
            cell_type="PEM",
            temperature=el["stack"]["temperature"],
            n_cells=el["stack"]["n_cells"],
            degradation=el["degradation"],
            cell_params=el["cell_params"],
        )
        d_eols[dt] = st.d_eol
        print(f"PEM dt={dt:4d} s -> d_eol={st.d_eol:.6f} V")

    alk_ok = False
    try:
        st_alk = Stack(
            dt=3600,
            cell_type="alkaline",
            temperature=80.0,
            n_cells=10,
            degradation={"eol_eff_percent_loss": 10, "ALK_params": {"rate_steady": 1e-9, "rate_fatigue": 1e-9, "rate_onoff": 1e-5}},
            cell_params={"ALK_params": {
                "model": "test",
                "electrode": {"A_electrode": 300.0, "e_e": 0.2, "d_em": 0.05, "d_ac": 0.1},
                "electrolyte": {"w_koh": 30.0},
                "membrane": {"e_m": 0.05},
                "pressure_operating": 1.0,
                "turndown_ratio": 0.2,
                "max_current_density": 0.5,
                "f_1": 250.0,
                "f_2": 0.96,
            }},
        )
        print(f"Alkaline dt=3600 s -> d_eol={st_alk.d_eol:.6f} V")
        alk_ok = math.isfinite(st_alk.d_eol) and st_alk.d_eol > 0.0
    except AttributeError as exc:
        print(f"Alkaline Stack init CRASHED: AttributeError: {exc}")

    dt_invariant = (
        math.isclose(d_eols[60], d_eols[1], rel_tol=1e-9)
        and math.isclose(d_eols[3600], d_eols[1], rel_tol=1e-9)
    )
    ok = dt_invariant and alk_ok
    print(f"dt_invariant={dt_invariant}, alk_ok={alk_ok}, PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
