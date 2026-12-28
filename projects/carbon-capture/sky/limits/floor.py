"""Analytic productivity envelope and a bracket over every positive thickness and speed."""
from pathlib import Path
from dataclasses import dataclass
import sys,math,heapq,csv
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'amine'),str(HERE.parent/'physics')]
from joint import SITES,state,psat,R
from service import TON,dilute,GAS
T=298.15
rho=476.
rt=R*T
C=101.325*.000420/rt # favorable dry volumetric molarity
V=TON/C
MW=.0440095
SECONDS=8760*.9*3600
W=dilute(x=.000420,r=.745)+GAS[25][0]
eps=.36
a=150*1.85e-5*(1-eps)**2/(eps**3*.0006**2)
b=1.75*1.14*(1-eps)/(.0006*eps**3) # favorable gas density
@dataclass
class Bed:
    tag:str
    M:float
    ka:float
    kd:float
    idle:float
    P:float
    years:float
    face:float
def integral(v,B,f):
    # Integrate positive part of 1-v*(t_ads'(x)+t_release'(x)).
    M,ka,kd=B.M,B.ka,B.kd
    c=max(0.,M-f/ka)
    l=M;h=0.;t=0.
    if c and v<f:
        x=v/kd/(1-v/f)
        if x<c:
            l=x;h=c
            t+=(c-x)/f+math.log(c/x)/kd
    mid=M-v/ka+v/kd
    disc=mid*mid-4*v*M/kd
    if disc>0 and mid>0:
        y=(mid+math.sqrt(disc))/2
        x=max(c,v*M/kd/y)
        if x<y and x<M and y<M:
            l=min(l,x);h=max(h,y)
            t+=math.log((M-x)/(M-y))/ka+math.log(y/x)/kd
    return max(0.,h-l)-v*(t+B.idle),l,h,t

def throughput(B,f):
    # Result is a bracket. Multiply by seconds × kg/mol for kg CO2/(kg year).
    if B.idle==0:
        x=max(B.M-f/B.ka,B.M*math.sqrt(B.ka)/(math.sqrt(B.ka)+math.sqrt(B.kd)))
        peak=SECONDS*MW/(1/min(f,B.ka*(B.M-x))+1/(B.kd*x))
        return peak,peak
    lo,hi=0.,min(B.M*B.ka,B.M*B.kd,f)
    for _ in range(42):
        v=(lo+hi)/2
        if integral(v,B,f)[0]>0:lo=v
        else:hi=v
    return lo*SECONDS*MW,hi*SECONDS*MW

def size(B,tariff,s_air,rate):
    # Lower charge at given s = u/L and given kg/(kg year).
    z=tariff*.001*V/(3.6e6*.70)
    A=.075*B.face*1000/(rho*rate)
    p=B.P*1000/(B.years*rate)
    if s_air==0:return p+10*z,math.inf
    b2=z*a*s_air;b3=z*b*s_air*s_air
    lo,hi=0.,(A/(2*b2))**(1./3.)
    for _ in range(50):
        m=(lo+hi)/2
        if m**3*(2*b2+3*b3*m)<A:lo=m
        else:hi=m
    L=(hi+lo)/2
    return p+A/L+z*10+b2*L**2+b3*L**3,L

def minimize(B,tariff,tol=.002):
    s_max=B.ka*B.M*rho/C
    heap=[];inc=math.inf;primal={}
    def admit(l,h):
        nonlocal inc,primal
        u,v=throughput(B,h*C/rho)
        lower,_=size(B,tariff,l,v)
        cost,L=size(B,tariff,h,u)
        if cost<inc:
            inc=cost
            primal=dict(s=h,Lmm=L*1000,vel=h*L,kg_kg_y=u,
                medium=B.P*1000/(B.years*u),face_charge=.075*B.face*1000/(rho*u*L))
        heapq.heappush(heap,(lower,l,h))
    admit(0.,s_max)
    while inc-heap[0][0]>tol:
        lb,l,h=heapq.heappop(heap)
        m=(l+h)/2
        admit(l,m);admit(m,h)
    return dict(**vars(B),tariff=tariff,relax_lo=heap[0][0],relax_hi=inc,
         relax_with_work=heap[0][0]+W*tariff*.001,**primal)

def cases():
    k=lambda t:.0239*math.exp(-9.58/(R*t))
    wet=psat(T)*.5
    M=state(T,(101.325-wet)*.000420,wet,'one')[0]
    yield Bed('all_sites',sum(q for z,h,q in SITES),k(338.15),.01,0,7.64,2,30)
    for pause in (0,900):
        yield Bed('A_room',M,k(T),.01,pause,7.64,2,30)
    with (HERE.parent/'heatpump/admitted.csv').open() as src:
        row=next(csv.DictReader(src))
    assert int(row['recipe'])==7269
    for cost,years,area in [(7.64,2,30),(.30,5,5)]:
        for tau in (0,600):
            yield Bed('7269_capacity',float(row['capacity']),.5*float(row['kinetic'])*k(T),
                     .003,tau,cost,years,area)
def test():
    for case in cases():
        if case.idle==0:
            f=case.ka*case.M
            r=case.M/(1/math.sqrt(case.ka)+1/math.sqrt(case.kd))**2
            assert abs(throughput(case,f)[1]/(SECONDS*MW)/r-1)<1e-8
        else:
            f=case.ka*case.M*.55
            _,rate=throughput(case,f)
            z,l,h,t=integral(rate/(SECONDS*MW),case,f)
            assert abs(z)<1.e-8 and abs((h-l)/(case.idle+t)*SECONDS*MW-rate)<1e-6
if __name__=='__main__':
    test()
    rows=[minimize(d,t) for d in cases() for t in (12.,30.)]
    with (HERE/'bounds.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader()
        for d in rows:w.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in d.items()})
