"""Standalone reproducer for ELZ-04:
Supervisor.__attrs_post_init__ computes `self.n_stacks * self.stack_rating_kW / 1e3`
without assigning it to `self.system_rating_MW`, leaving the attribute unset when
"system_rating_MW" is omitted from the supervisor dict.

Target: NatLabRockies/electrolyzer @ e91e9198215ac3ee75cd9997159491d55073a17d
File: electrolyzer/simulation/supervisor.py:142
Exits 1 on unpatched HEAD, 0 when patched.
"""
import math
import sys
from pathlib import Path
import electrolyzer
import electrolyzer.tools.validation as val
from electrolyzer.simulation.supervisor import Supervisor


def main() -> int:
    yaml_path = Path(electrolyzer.__file__).resolve().parents[1] / "tests/inputs/test_modeling_options.yaml"
    el = val.load_modeling_yaml(str(yaml_path))["electrolyzer"]
    el["supervisor"] = dict(el["supervisor"])
    el["supervisor"].pop("system_rating_MW", None)

    sup = Supervisor.from_dict(el)
    expected = sup.n_stacks * sup.stack_rating_kW / 1e3
    try:
        actual = sup.system_rating_MW
    except AttributeError as exc:
        print(f"CRASHED accessing sup.system_rating_MW: {exc} (expected {expected:.6f} MW)")
        print("PASS=False")
        return 1

    ok = math.isclose(actual, expected, rel_tol=1e-9)
    print(f"system_rating_MW={actual:.6f} MW (expected {expected:.6f} MW), PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
