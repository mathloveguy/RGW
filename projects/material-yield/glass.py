"""Recover plate counts and terminal strip widths from public final best scores."""
import csv
import hashlib
import io
import re
import sys
from pathlib import Path
from zipfile import ZipFile

SHA = {
    "B": "617ace487e5dccbb5bcd97d56e24529ff12e3e0ea9ebbf7d383afdc7b8632ff0",
    "X": "b0f6cdb3599e7f26dce5066edfffa8d5e07acc00edec7ee298b3fd9291345c16",
}
W, H = 6000, 3210  # instances_checker/global_param.csv


def data(archive, batch, kind):
    key = f"dataset_{batch[0]}/{batch}_{kind}.csv"
    text = archive.read(key).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text), delimiter=";"))


def infer(area, loss):
    length, remainder = divmod(area+loss, H)
    if remainder or length <= 0:
        raise ValueError("Score and area do not reconstruct a full-height strip")
    plates = (length+W-1)//W
    residual = plates*W-length
    if plates*W*H-area-residual*H != loss:
        raise ArithmeticError("Area imbalance")
    return plates, residual


def read_results(page):
    # Official tables B and X, in order, each with 15 cases and two time limits.
    html = page.read_text(encoding="utf-8")
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.I | re.S):
        row = [s.strip() for s in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.I | re.S)]
        if row and row[0] in ("3mn", "1h"):
            rows.append(row)
    if [row[0] for row in rows] != ["3mn", "1h"]*2 or any(len(row) != 16 for row in rows):
        raise ValueError("Review the final results page format")
    return [[int(x) for x in row[1:]] for row in rows]


def analyze(series, file, short, long):
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA[series]:
        raise ValueError(f"Expected official dataset {series}")
    total_parts = plates_a = plates_b = gains = minimum = defects = 0
    with ZipFile(file) as archive:
        for i, (a, b) in enumerate(zip(short, long), 1):
            batch = series+str(i)
            parts = data(archive, batch, "batch")
            area = sum(int(r["LENGTH_ITEM"])*int(r["WIDTH_ITEM"]) for r in parts)
            m, old = infer(area, a)
            n, new = infer(area, b)
            total_parts += len(parts)
            plates_a += m
            plates_b += n
            gains += a > b
            minimum += (n-1)*W*H < area
            if m != n or b > a or (new-old)*H != a-b:
                raise ArithmeticError(f"Recheck the published comparison for {batch}")
            # Count listed defect rectangles wholly inside the extra strip.
            markers = sum(W-new <= float(r["X"]) and float(r["X"])+float(r["WIDTH"]) <= W-old
                          for r in data(archive, batch, "defects") if int(r["PLATE_ID"]) == n-1)
            defects += markers > 0
            print(batch, area, a, b, m, n, old, new, markers, sep=",")
    print(series, "parts", total_parts, "losses", sum(short), sum(long),
          "plates", plates_a, plates_b, "improved", gains,
          "at area lower bound", minimum, "extra strips with defects", defects)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python3 glass.py dataset_B.zip dataset_X.zip finalResults.php")
    results = read_results(Path(sys.argv[3]))
    print("case,parts_mm2,loss_3m,loss_1h,plates_3m,plates_1h,strip_3m_mm,strip_1h_mm,defects_in_added_strip")
    for k, family in enumerate("BX"):
        analyze(family, Path(sys.argv[1+k]), *results[2*k:2*k+2])
