#!/usr/bin/env python3
"""Reproducer for pypower_04: makePTDF treats (nb, 1) slack weight column vector as matrix, returning (nbr, 1)."""
import sys
import numpy as np
from pypower.api import case9, loadcase
from pypower.ext2int import ext2int
from pypower.makePTDF import makePTDF

ppc = ext2int(loadcase(case9()))
nb, nbr = ppc["bus"].shape[0], ppc["branch"].shape[0]
w1d = np.ones(nb)
w2d = w1d.reshape(nb, 1)
h1 = makePTDF(ppc["baseMVA"], ppc["bus"], ppc["branch"], slack=w1d)
h2 = makePTDF(ppc["baseMVA"], ppc["bus"], ppc["branch"], slack=w2d)
print(f"PTDF shape for 1D ({nb},): {h1.shape}; for 2D ({nb}, 1): {h2.shape} (expected {(nbr, nb)})")
if h2.shape != (nbr, nb) or not np.allclose(h2, h1):
    print("FAIL: (nb, 1) slack column vector misrouted to matrix multiply branch")
    sys.exit(1)
print("PASS")
