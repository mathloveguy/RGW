"""Standalone reproducer for BVF-03: analyseVFResultsBilInterpol includes rear irradiance in FRONT ONLY."""

import os
import sys
import tempfile

import pandas as pd
from bifacialvf import analysis


def main() -> int:
    test_csv = os.path.join(os.path.dirname(analysis.__file__), "tests", "Test_RICHMOND_mismatch.csv")
    with tempfile.TemporaryDirectory() as td:
        tmp_csv = os.path.join(td, "sample.csv")
        with open(test_csv, "r", encoding="utf-8") as src, open(tmp_csv, "w", encoding="utf-8") as dst:
            dst.write(src.read())

        analysis.analyseVFResultsBilInterpol(filename=tmp_csv, portraitorlandscape="landscape", bififactor=1.0)
        out_csv = os.path.join(td, "sample_BilInterpol.csv")
        df = pd.read_csv(out_csv, skiprows=2)

    fb_avg = float(df["BilInterpol FRONT + BACK (Averaged) PmaxIdeal [W]"].sum())
    fo_avg = float(df["BilInterpol FRONT ONLY (Averaged) PmaxIdeal [W]"].sum())
    fb_det = float(df["BilInterpol FRONT + BACK (Detailed) PmaxUnmatched [W]"].sum())
    fo_det = float(df["BilInterpol FRONT ONLY (Detailed) PmaxUnmatched [W]"].sum())
    print(f"FRONT+BACK avg={fb_avg:.4f} W, FRONT ONLY avg={fo_avg:.4f} W")
    print(f"FRONT+BACK det={fb_det:.4f} W, FRONT ONLY det={fo_det:.4f} W")
    if abs(fo_avg - fb_avg) < 1e-6 or abs(fo_det - fb_det) < 1e-6:
        print("FAIL: BilInterpol FRONT ONLY identically equals FRONT + BACK (rear irradiance not zeroed)")
        return 1
    print("PASS: BilInterpol FRONT ONLY strictly excludes rear irradiance")
    return 0


if __name__ == "__main__":
    sys.exit(main())
