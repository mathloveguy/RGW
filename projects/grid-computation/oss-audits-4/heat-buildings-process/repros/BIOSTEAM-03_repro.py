"""Standalone reproducer for BIOSTEAM-03:
Turbine._design() and Turbine._cost() guard on `self.P > self.feed.P` instead of
`>=`, while IsentropicTurbine._run() skips execution when `self.P >= feed.P`.
Equal inlet/outlet pressure crashes with KeyError: 'Ideal power'.

Target: BioSTEAMDevelopmentGroup/biosteam @ 435f506e5265aefcd1dbdf7620ea38f1168f21c7
File: biosteam/units/turbine.py:134,147
Exits 1 on unpatched HEAD, 0 when patched.
"""
import sys
import warnings
import biosteam as bst


def main() -> int:
    bst.F.set_flowsheet("repro_biosteam_03")
    bst.settings.set_thermo(["H2O"])
    feed = bst.Stream("feed", H2O=10, T=500.0, P=10e5, phase="g")
    turb = bst.units.IsentropicTurbine("T_eq", ins=feed, outs="out", P=10e5, eta=0.7)

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            turb.simulate()
    except KeyError as exc:
        print(f"CRASHED with KeyError: {exc}")
        print("PASS=False")
        return 1

    ok = (turb.power_utility.production == 0.0) and ("Turbine(s)" not in turb.baseline_purchase_costs)
    print(f"P == feed.P handled cleanly: production={turb.power_utility.production}, costs={turb.baseline_purchase_costs}")
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
