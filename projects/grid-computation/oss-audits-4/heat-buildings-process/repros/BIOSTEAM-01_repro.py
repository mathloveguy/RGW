"""Standalone reproducer for BIOSTEAM-01:
Compressor._set_power passes power_utility.consumption [kW] to add_heat_utility()
which expects unit_duty [kJ/hr], undercounting steam-turbine-driver HPS duty and
utility cost by exactly 3,600x.

Target: BioSTEAMDevelopmentGroup/biosteam @ 435f506e5265aefcd1dbdf7620ea38f1168f21c7
File: biosteam/units/compressor.py:212
Exits 1 on unpatched HEAD, 0 when patched.
"""
import math
import sys
import biosteam as bst


def main() -> int:
    bst.F.set_flowsheet("repro_biosteam_01")
    bst.settings.set_thermo(["H2"])
    feed = bst.Stream("feed", H2=100, T=298.15, P=101325, phase="g")
    comp = bst.units.IsentropicCompressor("K1", ins=feed, outs="out1", P=50e5, eta=0.7)
    comp.simulate()

    hu = comp.heat_utilities[0]
    expected_unit_duty = comp.power_utility.consumption * 3600.0
    expected_duty = expected_unit_duty / hu.agent.heat_transfer_efficiency
    ratio = expected_duty / hu.duty

    print(f"Ideal power [kW]: {comp.design_results['Ideal power']:.6f}")
    print(f"Steam-turbine shaft/driver input [kW]: {comp.power_utility.consumption:.6f}")
    print(f"Expected HPS unit_duty [kJ/hr]: {expected_unit_duty:.2f}, actual: {hu.unit_duty:.2f}")
    print(f"Expected HPS duty [kJ/hr]: {expected_duty:.2f}, actual: {hu.duty:.2f}, ratio={ratio:.2f}x")
    print(f"Actual HPS cost [USD/hr]: {hu.cost:.6f} (expected ~{hu.cost * ratio:.4f})")

    ok = math.isclose(hu.unit_duty, expected_unit_duty, rel_tol=1e-6)
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
