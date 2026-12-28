from pathlib import Path
import csv,sys
from itertools import product
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'thermal'))
from plan import parameters
def terms():
    single=(1.5,2,3,4.5,6,7.5,9,10.5,12,15,18,24)
    for p in single:yield p,p
    for p in (6,9,12,15,18,24,30,36,45,60):
        for q in single:
            if q<p and q<=15:yield p,q
def train():
    for i,((b,v),(a,z),k,c,r) in enumerate(product([(-1,1),(1,0)],terms(),
                 [.003,.010],[25,15,35],[.5,.2,.8])):
        yield [i,b,v,c,r,k,.30,10.,0.,20.,3.,1,3.,2,1.,3.,a,z]
if __name__=='__main__':
    print(*parameters())
    for x in train():print(*x)
