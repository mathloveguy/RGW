"""R15 negative check: can eu_box.py's whole-box bounds simply take interval ratios?

Do eu_box.py's integer interval derivative bounds resolve the fraction
derivatives when every customer's Q/P ratio is an interval instead of 0.95 lagging?

Replaces SLOPES with [0, tan] (lagging only) or [-tan, tan] (leading allowed),
lowers CAP to 2.00 or 1.60 (above the R15 thresholds) so that the contraction
bound still holds, and reports eu_box.signs(): how many (row, customer)
fraction derivatives are not sign-certified and the adverse allowance. Ratio
derivatives are not bounded here.

Run from the repository root:
    python3 projects/grid-envelopes/eu_reactive_box.py European_LV_Test_Feeder_v2.zip
"""
import sys
from fractions import Fraction as F
from pathlib import Path

zpath = sys.argv[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import eu_box as b  # noqa: E402

with b.source(Path(zpath)) as z:
    edges, customers = b.network(z), b.loads(z)
hi = F("0.3286842")
for label, slopes, cap in (("0.95 lagging (R12)", b.SLOPES, "2.20"),
                           ("lagging only [0, tan]", (F(0), hi), "2.00"),
                           ("lagging or leading [-tan, tan]", (-hi, hi), "1.60")):
    b.SLOPES, b.CAP = slopes, F(cap)
    packaged, k, a, ports, ph, caps = next(b.build(edges, customers))
    print(label, "cap", cap, flush=True)
    margin, error = b.signs(k, a, ports, ph, caps)
    print("   largest squared-voltage allowance", int(error.max()) / b.S**2,
          "rows with allowance", int(np.count_nonzero(error)), flush=True)
