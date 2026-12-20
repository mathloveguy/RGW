"""Standalone reproducer for BIOSTEAM-04:
UtilityAgent._get_property() checks `if key in property_cache:` with
`key = (name, literal)` but stores the result under `property_cache[name]`,
causing a 100% cache miss rate on every lookup.

Target: BioSTEAMDevelopmentGroup/biosteam @ 435f506e5265aefcd1dbdf7620ea38f1168f21c7
File: biosteam/_heat_utility.py:165,169
Exits 1 on unpatched HEAD, 0 when patched.
"""
import sys
import biosteam as bst


def main() -> int:
    bst.F.set_flowsheet("repro_biosteam_04")
    bst.settings.set_thermo(["Water"])
    lps = bst.settings.get_heating_agent("low_pressure_steam")
    lps.reset_cache()
    _ = lps._get_property("H", T=lps.T, P=lps.P)
    expected_key = ("H", (lps.phase, lps.T, lps.P))
    keys = list(lps._property_cache.keys())
    print(f"Expected cache key: {expected_key}")
    print(f"Actual cache keys:  {keys}")

    lps.reset_cache()
    _ = lps._get_property("Hvap", nophase=True, T=lps.T, P=lps.P)
    expected_key_np = ("Hvap", (lps.T, lps.P))
    keys_np = list(lps._property_cache.keys())
    print(f"Expected nophase key: {expected_key_np}")
    print(f"Actual nophase keys:  {keys_np}")

    ok = (expected_key in keys) and (expected_key_np in keys_np)
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
