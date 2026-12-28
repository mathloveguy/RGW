"""Time-limited discharge study. Each row re-closes the lean inventory."""
from itertools import product
from pathlib import Path
import sys
def cases():
    for scale,margin in [(1.,.05),(1.,.20),(.5,.05),(2.,.05)]:
        for i,k,s in product([-1,1,-2,2],[.010,.003,.001,.030],[3.,1.5,.5]):
            for t,rh in product([25,15,35],[.50,.20,.80]):
                seconds=(600 if i>0 else 900)*scale
                for cut in (0.,.2,.4,.6,.8,.9):
                    yield i,t,rh,k,s,round(seconds*cut),margin,1.,scale
if __name__=='__main__':
    print(Path(sys.argv[1]).read_text().strip())
    for j,x in enumerate(cases()):print(j,*x)
