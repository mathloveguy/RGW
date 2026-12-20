"""Standalone reproducer for PVDEG-04: esdiffusion uses Eads instead of Eade and writes time_step[row] instead of time_step[row + 1].

Expected on unpatched NatLabRockies/PVDegradationTools main @ 3e77ab77ba804e592112380d713673b1f3880054: exit 1.
Expected after applying patches/PVDEG-04.patch: exit 0.
"""

import sys
import numpy as np
import pandas as pd
import pvdeg


def main() -> int:
    # OX005 edge seal (Ead=45.01 kJ/mol, Do=3.37 cm^2/s) and
    # OX003 encapsulant (Ead=29.43 kJ/mol, Do=0.129 cm^2/s).
    # At 25 C with dt=1 h, edge_seal_width=1.5 cm (20 nodes), encapsulant_width=2.0 cm (50 nodes):
    # fos = 0.0267 <= 0.25, buggy foe (using Eads) = 0.0037 <= 0.25,
    # true foe (using Eade) = 1.987 > 0.25 -> unpatched solver leaves time_step=1 and blows up!
    temp = pd.DataFrame({"module_temperature": [25.0] * 100, "time": list(range(100))})
    out = pvdeg.diffusion.esdiffusion(
        temperature=temp,
        edge_seal="OX005",
        encapsulant="OX003",
        edge_seal_width=1.5,
        encapsulant_width=2.0,
        seal_nodes=20,
        encapsulant_nodes=50,
        press=0.21,
        repeat=1,
    )
    vals = out.iloc[:, 1:].to_numpy()
    vmin = float(np.nanmin(vals))
    vmax = float(np.nanmax(vals))
    print(f"OX005/OX003 25 C (100 h, w_s=1.5 cm, w_e=2.0 cm): min={vmin:.6e}, max={vmax:.6e}")
    # Concentrations must stay non-negative and bounded by boundary/solubility scale (< 1.0 g/cm^3)
    if not np.all(np.isfinite(vals)) or vmin < -1e-12 or vmax > 1.0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
