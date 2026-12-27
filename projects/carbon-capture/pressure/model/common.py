"""Shared price basis and I/O. Run scripts with Python 3.10+ from any directory."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'results'
sys.path.insert(0, str(ROOT.parent / 'humid' / 'model'))
from cost import ANNUAL, ANNUITY, CCF, FLOW, WACC, RECOVERY, M, TARGET, ELEC, STEAM, HEAT, K
from burden import EXTRA, RATIO

HOURS = 8760 * .85
OWN = ANNUITY * (1+EXTRA)
assert abs(OWN - (CCF+RATIO)/ANNUAL) < 1.e-15


def write(name, rows):
    with (DATA/(name+'.csv')).open('w', newline='') as file:
        for i, row in enumerate(rows):
            if not i:
                writer = csv.DictWriter(file, row.keys(),lineterminator='\n')
                writer.writeheader()
            writer.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in row.items()})
            file.flush()


def read(name):
    with (DATA/(name+'.csv')).open() as file:
        return list(csv.DictReader(file))
