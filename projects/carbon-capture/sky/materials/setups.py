from pathlib import Path
from itertools import product
import sys,csv
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'thermal'))
from plan import parameters
def cards():
    with (HERE.parent/'heatpump/admitted.csv').open() as f:
        return {int(d['recipe']):d for d in csv.DictReader(f)}
def block(d):
    return [d[k] for k in 'recipe capacity half binding shape water kinetic ratio hot low valve depth_mm'.split()]
def grid():
    for i,(d,(p,q),k,t,rh) in enumerate(product(cards().values(),[(2.,2.),(6.,1.5)],[.003,.01],
                                                 [25,15,35],[.5,.2,.8])):
        yield [i,1,0,t,rh,k,.20,7.,0.,20.,3.,1,3.,2,1.,3.,p,q,*block(d)]
def panel():
    known=cards()
    with (HERE/'picks.csv').open() as f:
        choices=list(csv.DictReader(f))
    with (HERE.parent/'relay/sources.csv').open() as f:
        sites=[r['series'] for r in csv.DictReader(f)]
    for row,k,site in product(choices,[.003,.01],sites):
        d=known[int(row['recipe'])]
        yield [site,1,k,.20,13,float(row['high']),float(row['low']),3.,*block(d)]
if __name__=='__main__':
    print(*parameters())
    for x in (grid() if len(sys.argv)==1 else panel()):print(*x)
