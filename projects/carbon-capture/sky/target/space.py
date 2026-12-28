"""Conditional target search at fixed pressure lines. This file contains no material observations."""
from scipy.stats import qmc
from itertools import product
from math import log
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
NAMES='index variant ambient humidity capacity half_Pa binding_kJ n water speed_factor ratio hot end'.split()
WEATHERS=list(product([15,25,35],[.2,.5,.8]))


def recipes(power=13):
    for i,z in enumerate(qmc.Sobol(9,seed=1341,scramble=True).random_base2(power)):
        a,b,c,d,e,f,g,h,k=z
        # capacity, p_half at 25 C, isosteric heat, number of correlated sites,
        # fraction of water-only capacity, rate multiplier and design settings
        yield [i,1.+2.*a,2.*30**b,60.+55*c,2**int(4*d),
               .05*20**e,.5*20**f,2.*10**g,90.+30*h,3.*25**k]


def emit(path,power=13):
    with Path(path).open('w') as f:
        for i,*z in recipes(power):
            for v in [0,1]:
                for t,r in WEATHERS:
                    print(*[format(x,'.11g') for x in [i,v,t,r,*z]],file=f)


if __name__=='__main__':emit(sys.argv[1])
