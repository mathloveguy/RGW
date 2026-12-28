"""Fixed operating plans. Pressure and time policy chosen before the annual transfer."""
import sys,csv
from pathlib import Path
from itertools import product
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'thermal'))
from plan import parameters
# warm selector 0=sealed, 1=low, 2=high. High time in units of nominal withdrawal.
modes=[('sealed',0,1,0),('delayed',0,1,.6),('open',1,1,0),('warm',2,1,0),
       ('open_short',1,.5,0),('warm_short',2,.5,0),('warm_long',2,1,.2)]
def plan():
    i=0
    for pressure,(m,v),k,(T,rh),(name,j,s,e) in product([3.,1.],[(-1,1),(1,0)],[.01,.003],
           product([25,15,35],[.5,.2,.8]),modes):
        yield name,[i,m,v,T,rh,k,.30,10.,e,20,3.,1,3.,j,s,pressure]
        i+=1
if __name__=='__main__':
    print(*parameters())
    for label,row in plan():
        if len(sys.argv)>1:
            if row[3:5]!=[25,.5] or row[-1]!=3 or row[5]!=(.01 if row[1]<0 else .003):continue
            row[10]=.5
        print(*row)
