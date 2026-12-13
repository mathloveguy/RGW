"""Sensitivity of the engine 802 rod comparison to duty and sample selection."""
import hashlib
import re
import subprocess
import sys
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path
from statistics import mean


SHA = "230a486428a15970aa4a2f253cb4d8428140a8b1bded56ee4040c9cf4a7e91f8"
START, PHASE_II, END = date(1999, 7, 15), date(1999, 9, 21), date(2000, 1, 27)
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def schedule(pages):
    daily = {}
    for page in range(63, 68):
        for line in pages[page].splitlines():
            row = line.split()
            if not row or not re.fullmatch(r"\d+-[A-Z][a-z]{2}", row[0]):
                continue
            d, month = row[0].split("-")
            day = date(2000 if month == "Jan" else 1999, MONTHS.index(month)+1, int(d))
            testing = "Testing" in row
            run, out, idle = (0, 0, 0) if testing else map(F, row[-3:])
            # 9 August has a zero row for this engine. Leave those hours unassigned.
            if (day in daily or (not testing and day != date(1999, 8, 9)
                                and run+out+idle != 24)):
                raise ValueError(line)
            daily[day] = run, idle
    if set(daily) != {START+timedelta(days=i) for i in range((END-START).days+1)}:
        raise ValueError("Incomplete schedule")

    def totals(first):
        return tuple(map(sum, zip(*(v for day, v in daily.items() if day >= first))))

    full = totals(START)
    if full != (F("3292.3"), F("989.9")):
        raise ValueError("Mismatch with Appendix B totals")
    return full, totals(PHASE_II)


def rates(page, digits):
    lines = re.split("ENGINE 802", page, flags=re.I)[1].split("802 Average")[0]
    records = {}
    for line in lines.splitlines():
        if not re.match(r"\s*\d+/\d+/\d+\s", line):
            continue
        stamp, h1, _, h2, control, test, diff, *_ = line.split()
        month, day, year = map(int, stamp.split("/"))
        when = date(1999 if year == 99 else 2000, month, day)
        if when < PHASE_II:
            continue
        key = when, int(h1)
        if h1 != h2 or key in records:
            raise ValueError(line)
        # Retain the study's half-limit substitution only in the all-readings mean.
        if test.endswith("d") and test != "0.005d":
            raise ValueError("Check censoring")
        test = test.removesuffix("d")
        if any(len(rate.split(".")[1]) != digits for rate in (control, test)):
            raise ValueError("Review precision")
        records[key] = F(control)-F(test)
        if records[key] != F(diff) or len(diff.split(".")[1]) != digits:
            raise ValueError("Review printed differences")
    return records


def compare(label, idle, running, hours, extra=0):
    a, b = mean(idle), mean(running)
    print(label, f"idle {float(a):+.6f}, running {float(b):+.6f}, tie {float(-b/(a-b)):.3%}")
    for run, rest in hours:
        f = rest/(rest+run)
        net = f*a+(1-f)*b
        # Perturb each printed rate independently by half of its last place.
        radius = f*F(".001")+(1-f)*F(".01")
        # Alternative if the difference column itself is rounded from the raw data.
        direct = radius/2+f*extra
        radius += f*extra
        print(f"  {float(run)} h running, {float(rest)} h idle ({float(f):.3%}), "
              f"net {float(net):+.6f}, rate ±{float(radius):.6f}, difference ±{float(direct):.6f} scfm")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 duty.py PATH_TO_EPA_PDF")
    report = Path(sys.argv[1]).resolve()
    if hashlib.sha256(report.read_bytes()).hexdigest() != SHA:
        sys.exit("Use the archived EPA PDF")
    pages = [""] + subprocess.check_output(["pdftotext", "-layout", str(report), "-"],
                                            encoding="utf-8").split("\f")
    idle, running = rates(pages[28], 3), rates(pages[33], 2)
    matches = sorted(idle.keys() & running.keys())
    if (len(idle), len(running), [h for d, h in matches]) != (13, 11, [1527, 2885, 3597]):
        raise ValueError("Check the table extracts")
    for k in matches:
        print(*k, float(idle[k]), float(running[k]))
    hours = (*schedule(pages), (F("4930.1"), F("3336.2")))  # Table 3-6
    compare("Matched", [idle[k] for k in matches], [running[k] for k in matches], hours)
    compare("All Phase II", idle.values(), running.values(), hours, F(".005")/len(idle))
