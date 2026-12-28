"""Freeze the annual geometry from the artificial grid, before weather simulation."""
import csv
from space import HERE,NAMES
def schedule():
    with (HERE.parent/'relay/sources.csv').open() as f:
        sites=[d['series'] for d in csv.DictReader(f)]
    with (HERE/'admitted.csv').open() as f:
        candidates={int(r['recipe']):r for r in csv.DictReader(f)}
    with (HERE/'best.csv').open() as f:
        sensitivity=list(csv.DictReader(f))
    picks=list(dict.fromkeys(int(x['recipe']) for x in sensitivity))
    easy=next(i for i,d in candidates.items() if float(d['kinetic'])<=3 and float(d['water'])>=.2)
    if easy not in picks:picks.append(easy)
    for i in picks:
        d=candidates[i]
        for stress in (1,0):
            for site in sites:
                for hardware in (0,1,2):
                    yield [site,stress,hardware,d['depth_mm'],*[d[k] for k in NAMES]]
if __name__=='__main__':
    for case in schedule():print(*case)
