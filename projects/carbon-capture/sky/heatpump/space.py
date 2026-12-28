"""Restrict the search to a positive reference pressure swing. No fitted materials."""
from pathlib import Path
from math import atanh,log,exp
from scipy.stats import qmc
import sys
HERE=Path(__file__).resolve().parent
R=.008314462618
NAMES='recipe capacity half binding shape water kinetic ratio hot low valve'.split()
def recipes():
    for i,u in enumerate(qmc.Sobol(10,seed=282,scramble=True).random_base2(13)):
        m,p,d,n,w,k,v,t,z,a=u
        temp=85.+30.*t
        low=3.*12.**z
        drive=4*atanh(.10+.70*d)
        h=R*(drive+log(1000.*low/42.))/(1./298.15-1./(temp+273.15))
        half=42.*exp(-.5*drive)*2.**(2*p-1)
        if not 60<=h<=115 or not 2<=half<=60: continue
        yield [i,1.5+1.5*m,half,h,2**int(3*n),.05*10.**w,1.5*(10/1.5)**k,
               2.*7.5**v,temp,low,[0.,.2,.4,.6][int(4*a)]]
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for row in recipes():print(*[format(v,'.12g') for v in row],file=f)
