"""Stream one complete global trace at a time. All calculations are local."""
import csv
import gzip
from itertools import groupby
from pathlib import Path
from typing import NamedTuple
import sys

HERE = Path(__file__).resolve().parent
GLOBE = HERE.parents[1]/"globe"
sys.path.insert(0, str(HERE.parent))
from common import B, MC, MW, K, R, X, G, T, P_ATM, CAPTURE
from salt import sat

class Hour(NamedTuple):
    c: float
    rh: float
    p: float
    ps: float

    @property
    def k(self):
        return self.c+273.15

def traces():
    with (GLOBE/"points.csv").open() as f:
        sites = {r['station']: r for r in csv.DictReader(f)}
    seen = set()
    with gzip.open(GLOBE/"weather.csv.gz", 'rt') as f:
        for series, group in groupby(csv.DictReader(f), key=lambda r:r['series']):
            site, year = series.rsplit('_',1)
            values = []
            for i, r in enumerate(group):
                assert int(r['UTC_hour']) == i
                c, a, p = float(r['T_C']), float(r['RH_fraction']), 1000*float(r['total_kPa'])
                # Unobserved hours remain in the clock but supply no exchange.
                if not (-80<c<70 and 0<=a<=1 and 50e3<p<120e3):
                    values.append(Hour(-999.,0.,0.,0.))
                else:
                    values.append(Hour(c,a,p,sat(c+273.15) if 0<=c<=50 else 0.))
            assert len(values)==8760 and series not in seen
            seen.add(series)
            yield dict(series=series, station=site, year=int(year),
                       example=sites[site]['example'], stratum=sites[site]['stratum'],
                       control=int(site in ('daejeon','phoenix','singapore','london','delhi'))), values
    assert seen == {f"{name}_{year}" for name in sites for year in (2023,2025)}

def output(name, rows):
    rows = list(rows)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with (HERE/name).open('w', newline='') as f:
        out = csv.DictWriter(f, keys, lineterminator='\n')
        out.writeheader()
        for r in rows:
            out.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in r.items()})
