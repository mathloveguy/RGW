"""Fixed valve settings, one optional early release. Standard input for stages.cpp."""
from itertools import product


def grid():
    for d,v,t,a in product([0,1],range(4),[15,20,25,30,35],[.20,.35,.50,.65,.80]):
        yield d,v,t,a,65,0
        for mid,p in product(range(45,100,5),[3,5,8,10,12,15,18,25,35,45,55,70]):
            if p>=(10 if d else 3): yield d,v,t,a,mid,p


if __name__=='__main__':
    for r in grid(): print(*r)
