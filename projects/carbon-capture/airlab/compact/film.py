"""Isothermal gas-to-pore step, finite volumes, and an exposure-time identity."""
import sys,csv,math
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'globe'))
from climate import save,psat
sys.path.insert(0,str(HERE.parent/'cassette'))
from shape import panel
R=8.314462618
T0=298.15
DS=1123.1
def matrix(c,rh,p,rho,w,rad,tau,km,factor):
    t=c+273.15
    pc=.42*(p-rh*psat(t))
    feed=pc/(R*t)
    half=9.707865665*math.exp((1/T0-1/t)*114505.578/R)
    q=2.921346294*pc/(pc+half)
    k=.0239*.5*4.876199846*math.exp(-9580./(R*t))
    D=5.75e-10*t**1.81*101.325/p
    Kn=2/3*rad*1.e-9*math.sqrt(8*R*t/(math.pi*.0440095))
    eps=1-rho/DS
    L=w*.5e-6
    eff=eps/tau/(1/Kn+1/D)
    delay=(eps+rho*q/feed)*(L/km+L**2/(3*eff))
    return dict(air_C=c,rh=rh,p_kPa=p,rho=rho,w_um=w,radius_nm=rad,tau=tau,film=km,factor=factor,
            eps=eps,L=L,free_D=D,Knudsen=Kn,D=eff,feed=feed,p50=half,ratio=pc/half,q=q,k=k,
            delay=delay,MAT_lower=1/(k*factor)+delay/(1+pc/half),MAT_upper=1/(k*factor)+delay,
            required_factor_bound=1/(1-k*delay) if k*delay<1 else None)
def solve(data,N=16,dt=5.,stop=16000.):
    # Each row is a different coupon. Dimensionless concentration and loading use their fed values.
    rows=list(data)
    def col(k):return np.array([[x[k]] for x in rows])
    h=col('L')/N
    beta=col('D')*dt/h**2
    face=dt/h/(1/col('film')+.5*h/col('D'))
    epsilon=col('eps');storage=col('rho')*col('q')/col('feed')
    alpha=1/(1+1/(dt*col('k')*col('factor')))
    B=col('ratio')
    c=np.zeros((len(rows),N))
    q=np.zeros_like(c)
    half=np.zeros(len(rows));ninety=half.copy()
    area=q.copy();gas=c.copy();total=epsilon*0
    maxerr=0
    for j in range(1,int(stop/dt)+1):
        v=c.copy()
        for it in range(15):
            u=q+alpha*(v*(1+B)/(1+v*B)-q)
            bal=epsilon*(v-c)+storage*(u-q)
            J=epsilon+storage*alpha*(1+B)/(1+v*B)**2
            diff=beta*(v[:,1:]-v[:,:-1])
            bal[:,:-1]-=diff;bal[:,1:]+=diff;bal[:,0]-=face[:,0]*(1-v[:,0])
            if np.max(np.abs(bal)/storage)<1.e-10:break
            J+=2*beta
            J[:,0]+=face[:,0]-beta[:,0];J[:,-1]-=beta[:,0]
            for k in range(1,N):
                z=beta[:,0]/J[:,k-1]
                J[:,k]-=z*beta[:,0];bal[:,k]+=z*bal[:,k-1]
            bal[:,-1]/=J[:,-1]
            for k in range(N-2,-1,-1):bal[:,k]=(bal[:,k]+beta[:,0]*bal[:,k+1])/J[:,k]
            v-=bal
        else:raise RuntimeError('pore update')
        assert np.min(v)>-1.e-8 and np.max(v)<1+1.e-8
        total+=face*(1-v[:,:1])/N
        gas+=dt*(1-v);area+=dt*(1-u)
        h0=q.mean(axis=1);h1=u.mean(axis=1)
        for mark,target in [(half,.5),(ninety,.9)]:
            hit=(h0<target)&(h1>=target)
            mark[hit]=dt*(j-1+(target-h0[hit])/(h1[hit]-h0[hit]))
        c,q=v,u
        err=abs(total-storage*q.mean(axis=1,keepdims=True)-epsilon*c.mean(axis=1,keepdims=True))/storage
        maxerr=max(maxerr,float(err.max()))
        if np.min(q)>.99998:break
    assert maxerr<2.e-5
    for i,row in enumerate(rows):
        vals=dict(cells=N,dt_s=dt,t50=half[i] or None,t90=ninety[i] or None,end_s=j*dt,finish=q[i].mean(),
            area_prior_s=dt+area[i].mean(),gas_area_s=gas[i].mean(),max_balance_group=maxerr)
        for t,a in [(50,half[i]),(90,ninety[i])]:
            vals['effective_ratio_'+str(t)]=math.log(100/(100-t))/(row['k']*a) if a else None
        yield dict(**row,**vals)
def cases():
    for state in [(25,.8,100),(10,.6,100),(25,.8,76),(40,.2,100),(32,.9,101)]:
        for rho,w in [(220,200),(550,100),(550,200),(550,400),(420,200)]:
            for r,t,f in [(200,2,.12),(75,3,.05),(20,6,.01)]:
                for k in (1.,1.5,2.):
                    yield matrix(*state,rho,w,r,t,f,k)
def form():
    for rho in (220,420,550):
        for w in (100,200,400):
            for g in (200,250,350):
                for n in (4,6,8):
                    core=panel(218,w*1e-6,g*1e-6,n,rho)
                    poor=panel(218,w*1e-6,g*1e-6,n,rho,kair=.015,h=100.)
                    yield dict(**core,low_conductance=poor['conductance_W_K_10g'])
if __name__=='__main__':
    a=list(solve(cases()))
    save(HERE/'transient.csv',a)
    b=list(solve([matrix(25,.8,100,550,200,75,3,.05,k) for k in (1.,1.5,2.)],32,2.5))
    save(HERE/'resolution.csv',b)
    save(HERE/'geometry.csv',form())
