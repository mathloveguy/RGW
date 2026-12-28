"""Eight independent weather inputs. All controllers use the same clocks."""
from pathlib import Path
import sys,csv
print(Path(sys.argv[1]).read_text().strip())
with Path('sources.csv').open() as f:
    sites=[r['series'] for r in csv.DictReader(f)]
for rate in [.01,.003,.001]:
    for t in ([-1,1,2] if rate!=.001 else [-1]):
        for site in sites:
            for valve in [0,1,2]:print(site,t,rate,valve)
