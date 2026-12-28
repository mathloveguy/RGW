"""Two-point moment bounds for an isothermal mixture of apparent first-order rates."""
from math import log,exp
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parent
T=18.8
S=61.7
A=S/T
def knots(m,n):
    assert 0<m<1 and m**A<n<m
    u=(n/m)**(1/(A-1))
    lo=0;hi=m
    for _ in range(64):
        v=(lo+hi)/2
        if (1-v**A)/(1-v)<(1-n)/(1-m):lo=v
        else:hi=v
    v=(lo+hi)/2
    return u,m/u,v,(1-m)/(1-v)
def curves(t,m=.5,n=.2):
    assert t>0
    p=t/T
    u,w,v,b=knots(m,n)
    return 1-w*u**p,b*(1-v**p)
def station(m,n):
    u,w,v,b=knots(m,n)
    return T*log(b*log(v)/(w*log(u)))/log(u/v)

def line(t):
    a,b=curves(t)
    z=[q for m in (.48,.52) for n in (.18,.22) for q in curves(t,m,n)]
    return dict(t_min=t,early_limit=a,late_limit=b,lower=min(a,b),upper=max(a,b),width=abs(a-b),
                single_half_fit=1-2**(-t/T),lower_wide=min(z),upper_wide=max(z),
                width_wide=max(z)-min(z))
if __name__=='__main__':
    u,w,v,b=knots(.5,.2)
    t=station(.5,.2)
    print('u w v b t',u,w,v,b,t)
    assert T<t<S
    for t0,y in ((T,.5),(S,.8)):
        assert max(abs(x-y) for x in curves(t0))<1.e-13
    clocks=sorted({5,5.294572536,9.452968174,10,T,25,30,t,40,45,60,S,90,120,180,240})
    data=[line(j) for j in clocks]
    with (ROOT/'response.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        out.writeheader()
        for x in data:out.writerow({k:format(v,'.9g') for k,v in x.items()})
