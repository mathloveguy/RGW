#!/usr/bin/env python3
"""Screen historical Cumberland operation against broad high-demand windows.

With --build, combine PUDL's archived 2025 raw EPA CEMS and EIA-930 TVA workbooks.
No plant constraint, causal dispatch model or reliability verdict is implied.
"""
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime, timedelta
from hashlib import sha256, md5
from math import fsum
from collections import defaultdict
import argparse
import csv

from tva_hours import rows, EPOCH, SNAPSHOT

BASE = Path(__file__).resolve().parent
ARCHIVE = "https://zenodo.org/api/records/24649313/files/epacems-2025.zip/content"
CHECKSUM = "66d13996a9211145807d740ee88b3223"
# See tva_observed.py, 2025 annual/by-facility query, station 3399.
GROSS, MASS = 9794971.41, 10281710.852
MT = 0.90718474 / 1e6
YEAR = datetime(2025,1,1)
N = 8760
HEAD = ["hour_start_cst","adjusted_mw","forecast_mw","u1_mwh","u2_mwh",
        "u1_short_t_co2","u2_short_t_co2"]

def check(ok, message):
    if not ok:
        raise ValueError(message)

def exposure(book):
    """Convert EIA UTC hour ending to Central standard time, hour starting."""
    check(sha256(book.read_bytes()).hexdigest()==SNAPSHOT, "New EIA vintage")
    it = rows(book)
    header = next(it)
    check((header["B"],header["O"],header["H"]) ==
          ("UTC time","Adjusted demand","Demand forecast"), "Changed headings")
    out = {}
    for r in it:
        if not r:
            continue
        ts = EPOCH + timedelta(hours=round(float(r["B"])*24)-7)
        if ts.year==2025:
            check(r['A']=="TVA" and ts not in out,"Unexpected area or duplicate")
            out[ts]=(int(r["O"]), int(r["H"]))
    check(len(out)==N,"Incomplete EIA data")
    return out

def cems(path):
    """Filter before parsing the full US CSV. Values are checked against annual reports."""
    check(md5(path.read_bytes()).hexdigest()==CHECKSUM,"Archive differs from Zenodo record")
    print("Source SHA-256", sha256(path.read_bytes()).hexdigest())
    data = {}
    with ZipFile(path) as z:
        for q in range(1,5):
            with z.open(f"epacems-2025q{q}.csv") as f:
                hdr = next(csv.reader([next(f).decode()]))
                check([hdr[i] for i in (2,3,6,7,8,9,15)] ==
                      ["Facility ID","Unit ID","Date","Hour","Operating Time",
                       "Gross Load (MW)","CO2 Mass (short tons)"],"Changed CEMS headers")
                for r in csv.reader(line.decode() for line in f
                                    if line.startswith(b'"TN","Cumberland",3399,')):
                    if r[3] not in ("1","2"):
                        check(r[25]!="Coal" and not r[9] and not r[15], "Unexpected other unit")
                        continue
                    key = datetime.fromisoformat(r[6])+timedelta(hours=int(r[7])),int(r[3])
                    check(key not in data and key[1] in (1,2),"Unexpected unit or duplicate")
                    t = float(r[8])
                    check(t==0 or (r[9] and r[15]),f"Missing data during operation {key}")
                    power, mass = float(r[9] or 0), float(r[15] or 0)
                    check(t or (power==mass==0),"Energy with zero operating time")
                    data[key] = power,t,mass
    check(len(data)==N*2,"Incomplete unit reports")
    total = fsum(p for p,t,c in data.values())
    weighted = fsum(p*t for p,t,c in data.values())
    emissions = fsum(c for p,t,c in data.values())
    print("CEMS gross column sum, multiplied by operating time, mass sum",total,weighted,emissions)
    check(abs(emissions-MASS)<.01,"Unexpected CO2")
    check(abs(weighted-GROSS)<.01,"Unexpected generation")
    return {k:(p*t,c) for k,(p,t,c) in data.items()}

def build(archive, book, output):
    units = cems(archive)
    demand = exposure(book)
    with output.open("x", newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(HEAD)
        for ts,(d,h) in sorted(demand.items()):
            a,x = units[ts,1]
            b,y = units[ts,2]
            w.writerow([ts.isoformat(timespec="hours"),d,h,round(a,4),round(b,4),x,y])


def replay(path):
    with path.open() as f:
        it=csv.reader(f)
        check(next(it)==HEAD,"Changed column order")
        lines=list(it)
    check(len(lines)==N,"Expected a year")
    expected=[YEAR+timedelta(hours=i) for i in range(N)]
    check([datetime.fromisoformat(r[0]) for r in lines]==expected,"Timing")
    demand,forecast,a,b,x,y=zip(*(map(float,r[1:]) for r in lines))
    check(abs(fsum(a)+fsum(b)-GROSS)<.01 and abs(fsum(x)+fsum(y)-MASS)<.01,
          "Annual facility totals")
    # Blocks of 24 CST hours keep local standard time fixed year round.
    days=range(N//24)
    def top(values):
        peaks=[max(values[24*d:24*(d+1)]) for d in days]
        order=sorted(days,key=peaks.__getitem__,reverse=True)
        check(peaks[order[29]]>peaks[order[30]],"Tie at rank 30")
        print("30th daily max",peaks[order[29]])
        return set(order[:30])
    actual,predicted=top(demand),top(forecast)
    print("Both selections",len(actual&predicted),"Unique dates",len(actual|predicted))
    all_hours=set(range(N))
    # Conservatively include the first and last seven days in all expanded sets.
    edge={d for d in days if d<7 or d>=len(days)-7}
    def window(before,after):
        selected=edge|{d+j for d in actual|predicted for j in range(-before,after+1)}
        return {i for i in all_hours if i//24 in selected}
    winter={i for i,t in enumerate(expected) if t.month in (12,1,2)}
    overlap={i for i in all_hours if min(a[i],b[i])>0}
    print("Max gross MWh per unit", max(a),max(b))
    print("Peak CST, MW, unit gross MWh",expected[demand.index(max(demand))],max(demand),
          a[demand.index(max(demand))],b[demand.index(max(demand))])
    print("outside | hours | facility Mt | overlap h | overlap TWh, Mt | smaller TWh | lower Mt")
    for label, selected in [
        ("all",set()),
        ("top30",{i for i in all_hours if i//24 in actual}),
        ("two+one",window(2,1)),
        ("week+one",window(7,1)),
        ("also winter",window(7,1)|winter),
        ("week both + winter",window(7,7)|winter)
    ]:
        remaining=all_hours-selected
        pair=remaining&overlap
        print(label,len(remaining),round(fsum(x[i]+y[i] for i in remaining)*MT,6),
              len(pair),round(fsum(a[i]+b[i] for i in pair)/1e6,6),
              round(fsum(x[i]+y[i] for i in pair)*MT,6),
              round(fsum(min(a[i],b[i]) for i in pair)/1e6,6),
              round(fsum(min(x[i],y[i]) for i in pair)*MT,6))

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build",nargs=2,type=Path,metavar=("EPACEMS_ZIP","TVA_XLSX"))
    ap.add_argument("--data",type=Path,default=BASE/"tva_concurrent.csv")
    args=ap.parse_args()
    if args.build:
        build(*args.build,args.data)
    replay(args.data)
