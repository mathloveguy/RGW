"""Restrict the loaded bed to the loaded side of the step until trim starts."""
from pathlib import Path
import csv
from pair import H,TH,TC,Q,G,Z,E,step
from steps import endpoint
from opt import opt

def slack(h,d,margin=0.):
    cap,rh,_=endpoint(h,d,'law')
    t=step(H-d,h)-margin
    req=E(H-d,TH)-E(H-d,t)+cap.energy(TH)-cap.energy(t)+rh
    return G+Q*(h+47*Z)-req

def filtered(margin):
    with Path('side.csv').open() as f:
        lines=list(csv.DictReader(f))
    valid=[r for r in lines if slack(float(r['h']),float(r['d']),margin)>=0.]
    if len({r['cut'] for r in valid})!=12:
        print('No feasible set at margin',margin)
        return
    path=Path('safe'+str(round(100*margin))+'.csv')
    with path.open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=lines[0].keys())
        wr.writeheader()
        wr.writerows(valid)
    print('Required margin',margin,'K')
    for t in [.5,1.,3.]: opt(path,t)

if __name__=='__main__':
    for m in [0.,.25,.5]: filtered(m)
