"""OPENAP-01: openap.contrail.rf_net combines a longwave term without optical depth with a shortwave term that has it.

Needs: openap. Exit 1 = defect present, 0 = fixed.
"""
import sys

import numpy as np
from openap import contrail

OLR, T = 240.0, 220.0


def reference_lw(tau, tau_c):
    """Schumann et al. (2012) Eqs. (2)-(4), spheres, r_eff = 16 um (constants as in pycontrails)."""
    emissivity = 1 - np.exp(-0.940846 * (1 - np.exp(-0.211276 * 16)) * tau)
    return (OLR - 1.93466 * (T - 152.237)) * emissivity * np.exp(-0.159942 * tau_c)


bad = False
print("tau   zenith   net RF openap   net RF with Schumann LW   [W/m2]")
for zenith in (120, 45):
    for tau in (0.0, 0.1, 0.3, 0.4, 0.71):
        got = float(contrail.rf_net(zenith, tau, 0.0, OLR, T))
        want = float(contrail.rf_shortwave(zenith, tau, 0.0)) + reference_lw(tau, 0.0)
        print(f"{tau:4.2f}  {zenith:4d}   {got:10.1f}   {want:15.1f}")
        bad |= abs(got - want) > 1.0
print("limiting case: with tau = 0 (no contrail) the net forcing must be 0")
sys.exit(1 if bad else 0)
