"""Find central values far outside their own uncertainty range in the Danish Energy Agency
workbooks that PyPSA's technology-data reads.

    git clone --depth 1 https://github.com/PyPSA/technology-data
    python3 techdata_check.py technology-data     (needs pandas and openpyxl; about 15 seconds)
"""
import pathlib, re, sys
from multiprocessing import Pool
import openpyxl
import pandas as pd


def number(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def check(path):
    checked, found = 0, []
    for sheet in openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets:
        years = None
        for row in sheet.iter_rows(max_row=80, max_col=16, values_only=True):
            text = [str(v).strip() if v is not None else "" for v in row]
            if years is None:
                ranges = {re.search(r"20\d\d", t)[0]: j for j, t in enumerate(text) if re.match(r"(?i)uncertainty.*20\d\d", t)}
                if ranges:
                    years = {t[:4]: j for j, t in enumerate(text) if re.fullmatch(r"20\d\d(\.0)?", t)}
                continue
            for year, j in ranges.items():
                if year not in years or j + 1 >= len(row):
                    continue
                value, a, b = number(row[years[year]]), number(row[j]), number(row[j + 1])
                if None in (value, a, b):
                    continue
                checked += 1
                low, high = min(a, b), max(a, b)
                if high > 0 and low >= 0 and not low * 0.67 <= value <= high * 1.5:
                    label = next((v for v in row[:3] if isinstance(v, str)), "").strip()
                    found.append(f"{sheet.title} | {label} | {year}: {value:g}, range {low:g} to {high:g}")
    return path.name, checked, found


if __name__ == "__main__":
    root = pathlib.Path(sys.argv[1])
    with Pool(4) as pool:
        results = pool.map(check, sorted((root / "inputs").glob("*.xlsx")))
    print(f"{sum(n for _, n, _ in results):,} values with a range")
    for name, n, found in results:
        for f in found:
            print(f"   {name}: {f}")
    print("\nPublished efficiency of 'biomass HOP'")
    for f in sorted((root / "outputs").glob("costs_20*.csv")):
        d = pd.read_csv(f).set_index(["technology", "parameter"])
        print("  ", f.stem[-4:], round(d.loc[("biomass HOP", "efficiency"), "value"].item(), 4))
