"""Check and summarise china_n2o_filings.csv (run: python3 -I china_n2o_filings.py).

One row per passage read in a listed company's 2025-2026 filing, or per report searched without a hit.
survey A: nitric acid and ammonium nitrate makers. survey B: adipic acid, caprolactam, gas firms, ESG reports.
class: T treatment stated; M other mention of N2O or an emissions figure; R recovery or sale of N2O;
P a production or capacity figure only; 0 report read, nothing on N2O; NF report not found.
"""
import csv
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CLASSES = {"T", "M", "R", "P", "0", "NF"}


def main():
    with open(os.path.join(HERE, "china_n2o_filings.csv"), encoding="utf8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    by = defaultdict(set)
    for r in rows:
        assert r["survey"] in ("A", "B") and r["class"] in CLASSES, r
        assert r["stock_code"].isdigit() and len(r["stock_code"]) == 6, r
        assert (r["class"] == "NF") == (r["url"] == ""), r
        assert r["url"] == "" or r["url"].startswith("https://static.cninfo.com.cn/finalpage/"), r
        assert r["class"] in ("0", "NF") or r["quote_zh"], r
        by[(r["survey"], r["company"])].add(r["class"])
    for s in ("A", "B"):
        firms = {c: k for (x, c), k in by.items() if x == s}
        told = sorted(c for c, k in firms.items() if k & {"T", "M", "R"})
        only_nf = sorted(c for c, k in firms.items() if k == {"NF"})
        print(f"survey {s}: {len(firms)} companies, {sum(r['survey'] == s for r in rows)} rows;"
              f" some N2O-related passage at {len(told)}: {', '.join(told)}")
        print(f"  treatment stated: {', '.join(sorted(c for c, k in firms.items() if 'T' in k)) or 'none'};"
              f" only a not-found row here: {', '.join(only_nf) or 'none'}")
    a = {c for (x, c) in by if x == "A"}
    assert len(a) == 14 and len({c for (x, c) in by if x == "B"}) == 12
    assert [c for (x, c), k in by.items() if x == "A" and k & {"T", "R"}] == []
    print("all checks passed")


if __name__ == "__main__":
    main()
