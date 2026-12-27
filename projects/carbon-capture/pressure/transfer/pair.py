"""Adiabatic pressure swapping across an otherwise countercurrent sensible recuperator."""
from math import log
from equalize import L, H, V, CO, TH, TC, R, Z, Q, bar, energy, enthalpy, mol, DmolarT_INPUTS
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'humid/model'))
from temperatures import prepare
from staged import split, tail
from front import saturation
from staged import CO2
from burden import MASS
from CoolProp import iP,iT,iDmolar
terms=prepare(66,Z,12)
d=terms[0]
gross=d['gross']
mass=MASS*gross
cp=1.5
G=(1-.94773578)*cp*(TH-TC)
params=(Z,True,CO2-d['feed_co2'],gross,d['tail_water'])
cuts=split(12,95,*params)[1]
def fug(n,t):
    CO.update(DmolarT_INPUTS,n/V,t)
    return CO.fugacity(0)/1e5
fh=fug(H,TH)
def heat(k):
    pc=tail(k,*params)[0]
    return R*log(fh/(.64*pc))/(1/TC-1/TH)
heats=[heat(k) for k in cuts]
weights=[(k-i)/95 for i,k in zip([0]+list(cuts),cuts)]
def step(n,h):
    t=TH/(1+TH*R/h*log(H/n/.80))
    for _ in range(8):
        t=1/(1/TH+R/h*log(fh/.80/fug(n,t)))
    return t

def E(n,t):
    return cp*(t-TC)+energy(n,t)

def cap(n,t):
    CO.update(DmolarT_INPUTS,n/V,t)
    return cp+n*CO.cvmolar()/1000

def shift(n,t,q):
    target=E(n,t)+q
    y=t+q/cap(n,t)
    for _ in range(3):
        y-=(E(n,y)-target)/cap(n,y)
    return y

def donor(n,t,m):
    """Isolated rigid blowdown with the gas and dry solid at common temperature."""
    def slope(x,y):
        CO.update(DmolarT_INPUTS,x/V,y)
        cpv=cp+x*CO.cvmolar()/1000
        return y*(V/x)*CO.first_partial_deriv(iP,iT,iDmolar)/1000/cpv
    delta=m-n
    k1=slope(n,t)
    k2=slope(n+delta/2,t+delta*k1/2)
    k3=slope(n+delta/2,t+delta*k2/2)
    k4=slope(m,t+delta*k3)
    out=t+delta*(k1+2*k2+2*k3+k4)/6
    qh=(n-m)*(enthalpy(n,t)+4*enthalpy((n+m)/2,t+k2*delta/2)+enthalpy(m,out))/6
    return out,qh
