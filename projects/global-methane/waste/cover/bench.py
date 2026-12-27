"""Paperwork for a clean, unpowered mechanical comparison. No gas handling."""
import csv
from itertools import permutations
from math import isfinite
import sys

BASIC = ("cycles", "tear_mm", "punctures", "loose_parts", "back_leak_ml")
RIB = ("min_gap_mm", "cracks")
AIR = ("dry_pa","wet_pa","outlet_l_min")
HEADER = ("block","order","arm",*BASIC,*RIB,*AIR)
PLAN = [(str(i),str(j),arm) for i,order in enumerate(permutations("ABC"),1)
        for j, arm in enumerate(order,1)]


def failures(rows):
    if sorted(tuple(row[:3]) for row in rows) != sorted(PLAN):
        raise ValueError("Need each of the 18 planned coupons once")
    failed = []
    for row in rows:
        block, position, arm = row[:3]
        n = len(BASIC) + (len(RIB) if arm!="A" else 0) + (len(AIR) if arm=="C" else 0)
        if len(row)!=len(HEADER) or any(row[3+n:]):
            raise ValueError("Unexpected records for "+str(row[:3]))
        numbers = [float(v) for v in row[3:3+n]]
        if any(not isfinite(v) or v<0 for v in numbers):
            raise ValueError("Use nonnegative finite observations")
        a = dict(zip(HEADER[3:],numbers))
        checks = []
        if a["cycles"] < 230:
            checks.append("early stop")
        if any(a[k] for k in BASIC[1:]):
            checks.append("damage or water ingress")
        if arm!="A" and (a["min_gap_mm"]<3.34 or a["cracks"]):
            checks.append("crush or crack")
        if arm=="C":
            if not (0<a["dry_pa"]<=2.67 and 0<a["wet_pa"]<=2.67):
                checks.append("air resistance")
            if not 1.90<=a["outlet_l_min"]<=2.10:
                checks.append("air balance")
        if checks:
            failed.append(f"{block} / {arm} — "+", ".join(checks))
    return failed


if __name__=="__main__":
    if len(sys.argv)==1:
        out = csv.writer(sys.stdout,lineterminator="\n")
        out.writerow(HEADER)
        out.writerows([*row, *([""]*(len(HEADER)-3))] for row in PLAN)
    else:
        with open(sys.argv[1],newline="",encoding="utf-8-sig") as f:
            records = csv.reader(f)
            if tuple(next(records)) != HEADER:
                raise ValueError("Expected bench.csv headers")
            issues = failures(list(records))
        print(*issues,sep="\n")
        if any("/ B" in s or "/ C" in s for s in issues):
            sys.exit("Hold for failed mechanical controls. No field clearance.")
        print("Coupon gates clear. Relative wear, full-length performance and field use unresolved.")
