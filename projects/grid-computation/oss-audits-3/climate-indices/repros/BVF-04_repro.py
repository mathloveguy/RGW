"""Standalone reproducer for BVF-04: analyseVFResultsPVMismatch uses FRONT+BACK mean for FRONT ONLY (Averaged)."""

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

        analysis.analyseVFResultsPVMismatch(
            filename=tmp_csv, portraitorlandscape="landscape", bififactor=1.0, numcells=72
        )
        out_csv = os.path.join(td, "sample_PVMismatch.csv")
        df = pd.read_csv(out_csv, skiprows=2)

    fb_avg = float(df["PVMismatch FRONT + BACK (Averaged) PmaxIdeal [W]"].sum())
    fo_avg = float(df["PVMismatch FRONT ONLY (Averaged) PmaxIdeal [W]"].sum())
    fo_det = float(df["PVMismatch FRONT ONLY (Detailed) PmaxUnmatched [W]"].sum())
    pct_err = 100.0 * (fo_avg - fo_det) / fo_det
    print(f"FRONT+BACK avg={fb_avg:.4f} W, FRONT ONLY avg={fo_avg:.4f} W, FRONT ONLY det={fo_det:.4f} W ({pct_err:+.2f}%)")
    if abs(fo_avg - fb_avg) < 1e-6:
        print("FAIL: PVMismatch FRONT ONLY (Averaged) identically equals FRONT + BACK (Averaged)")
        return 1
    print("PASS: PVMismatch FRONT ONLY (Averaged) excludes rear irradiance")
    return 0


if __name__ == "__main__":
    sys.exit(main())
