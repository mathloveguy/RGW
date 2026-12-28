"""Fixed seasonal heat and control comparison. No post-selection across records."""
from plan import parameters,HERE,csv
def panel():
    with (HERE.parent/'relay/sources.csv').open() as f:
        sites=[d['series'] for d in csv.DictReader(f)]
    for U in (.30,.10,1.):
        for k in (.01,.003):
            for m in (-1,1):
                for site in sites:
                    for v in [0,1,2]:
                        yield site,m,k,U,v
if __name__=='__main__':
    print(*parameters())
    for x in panel(): print(*x)
