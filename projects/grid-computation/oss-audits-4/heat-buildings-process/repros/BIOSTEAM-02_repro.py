"""Standalone reproducer for BIOSTEAM-02:
PolytropicCompressor._schultz computes W_isen = out.H - feed.H [kJ/hr] instead of
specific molar work (out.H - feed.H) / out.F_mol [kJ/kmol], then multiplies
W_actual by out.F_mol on line 750. Work scales quadratically as F_mol^2, driving
10 kmol/hr H2 to ~6,159 K instead of ~986 K.

Target: BioSTEAMDevelopmentGroup/biosteam @ 435f506e5265aefcd1dbdf7620ea38f1168f21c7
File: biosteam/units/compressor.py:745
Exits 1 on unpatched HEAD, 0 when patched.
"""
import math
import sys
import biosteam as bst


def main() -> int:
    bst.F.set_flowsheet("repro_biosteam_02")
    thermo = bst.Thermo([bst.Chemical("H2")])
    thermo.mixture.include_excess_energies = True
    bst.settings.set_thermo(thermo)

    results = {}
    for n in (1.0, 10.0):
        feed = bst.Stream(f"f{int(n)}", H2=n, T=298.15, P=20e5, phase="g")
        comp = bst.units.PolytropicCompressor(
            f"K{int(n)}", ins=feed, outs=f"o{int(n)}", P=350e5, eta=0.7, method="schultz"
        )
        comp.simulate()
        results[n] = (comp.design_results["Polytropic work"], comp.outs[0].T)
        print(f"F_mol={n:4.1f} kmol/hr: W={results[n][0]:11.2f} kJ/hr ({results[n][0]/n:9.2f} kJ/kmol), T_out={results[n][1]:.2f} K")

    w1, t1 = results[1.0]
    w10, t10 = results[10.0]
    ratio = w10 / w1
    print(f"W(10)/W(1) = {ratio:.4f} (expected 10.0000); T_out(10) - T_out(1) = {t10 - t1:.2f} K (expected 0.00 K)")

    ok = math.isclose(ratio, 10.0, rel_tol=1e-4) and math.isclose(t10, t1, abs_tol=0.1)
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
