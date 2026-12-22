"""Find columns in PUDL's published tables that go blank from one year to the next.

    python blank_scan.py DIR     (DIR holds the parquet files scan.py downloads)

Prints columns that are at least 20% filled in one year and empty in the next year with data.
"""
import pathlib
import sys
import pyarrow.parquet as pq

DATES = ("report_year", "report_date", "datetime_utc", "date", "report_quarter")
tables = columns = 0
for path in sorted(pathlib.Path(sys.argv[1]).glob("*.parquet")):
    d = pq.read_table(path).to_pandas(ignore_metadata=True)
    key = next((c for c in DATES if c in d), None)
    if key is None or d.empty:
        continue
    year = d[key] if key == "report_year" else d[key].astype("datetime64[ns]").dt.year
    share = d.notna().groupby(year).mean()
    size = year.value_counts().sort_index()
    share = share[size.reindex(share.index) >= 20]
    tables += 1
    for c in share.columns.difference([key]):
        columns += 1
        s = share[c]
        for a, b in zip(s.index[:-1], s.index[1:]):
            if s[a] >= .2 and s[b] == 0:
                later = s.loc[b:]
                print(f"{path.stem} | {c} | {s[a]:.0%} in {a}, empty in {b} | "
                      f"{'empty to ' + str(s.index[-1]) if (later == 0).all() else 'returns ' + str(later[later > 0].index[0])}")
print(f"{tables} tables, {columns} columns")
