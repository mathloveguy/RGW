from pathlib import Path
import sys,csv
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'materials'))
from setups import parameters,block,cards,panel as earlier
def panel():
    d=cards()
    with (HERE.parent/'relay/sources.csv').open() as f:
        sites=[r['series'] for r in csv.DictReader(f)]
    for k in (.003,.01):
        for site in sites:
            for p,q in [(4.5,4.5),(12.,2.)]:
                yield [site,-1,k,.30,13,p,q,3.,*block(d[7269])]
    for row in earlier():
        if int(row[8]) in (7269,218) and row[5]==6:yield row
if __name__=='__main__':
    print(*parameters())
    for c in panel():print(*c)
