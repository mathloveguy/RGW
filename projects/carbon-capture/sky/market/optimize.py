"""Allow fractional operation of a catalog of timed air cycles.
This relaxes state transitions between selected events. It is not plant control.
"""
from pathlib import Path
import sys,csv,math
from collections import defaultdict
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix,csr_matrix,eye,hstack,vstack,diags

HERE=Path(__file__).resolve().parent
N=8784
F=.90*8760/N
CARBON=.0440095
FX=1.082
CRF=.075
def price():
    with (HERE/'clock.csv').open() as f:
        a=np.array([float(d['EUR_per_MWh']) for d in csv.DictReader(f)])*FX/1000
    assert len(a)==N
    return a
def load(path):
    with path.open() as f:
        for row in csv.DictReader(f):
            yield {k:float(v) for k,v in row.items() if k!='site'}
def key(d):return tuple(int(d[x]) for x in ('recipe','stress','hardware'))
def ledger(rows,d):
    cycle={int(r['cycle']):r for r in rows}
    values=np.array([[cycle[i][x] for i in range(len(cycle))]
                     for x in ('feed','net','discharge','accepted')])
    feed,net,raw,sale=values*CARBON*F
    air=net-(raw-sale)
    A=coo_matrix(([r['grid_kJ']*F/3600 for r in rows],
                  ([int(r['hour']) for r in rows],[int(r['cycle']) for r in rows])),
                 shape=(N,len(cycle))).tocsr()
    mass=min(air.sum(),sale.sum())
    expected=(d['fan']+d['evacuation']/.70+d['uniform']+d['gap']
             +3.6*d['delivered']*CARBON*61.99102695/.75)*F/3600
    assert abs(mass-d['credit']*CARBON*F)<1.e-6
    assert abs(A.sum()-expected)<1.e-6
    fixed=P_FIXED(d['Lmm'])
    return A,feed,sale,air,mass,fixed
def P_FIXED(mm):return .30/5.+CRF*5./(476.*mm*.001)
def activity(ledger):
    A,f,s,r,m,F0=ledger
    n=len(s)
    # Homogenization: s*x and r*x both cover one tonne. Scale is annual kg of media per tonne.
    U=vstack([csr_matrix(np.vstack((-s,-r,f))),eye(n)]).tocsr()
    V=np.r_[0.,0.,0.,-np.ones(n)]
    b=np.r_[-1000.,-1000.,1000./.745,np.zeros(n)]
    return hstack([U,csr_matrix(V[:,None])]).tocsr(), b
def solve(ledger,prices,storage=None,ratio=None,goal=None):
    A,f,s,r,m,fixed=ledger
    n=len(s)
    U,b=activity(ledger)
    store=storage is not None
    bounds=(0,None)
    if not store:
        # No free load shifting. Each event pays its original clock price.
        c=np.r_[A.T@prices,fixed]
        fit=linprog(c,A_ub=U,b_ub=b,bounds=bounds,method='highs')
        if not fit.success:raise RuntimeError(fit.message)
        x=fit.x[:n]; media=fit.x[n]
        grid=A@x; battery=0.;battery_bill=0.
        resid=0.
    else:
        # x, installed medium, direct, grid-to-store, store-to-load, SOC, capacity
        # Demand = direct + discharge. State[i+1] = State[i] + .9 charge - discharge.
        # Net imports = direct + charge. No exports, unconstrained battery power.
        eff=.9
        zero=lambda r,c:csr_matrix((r,c))
        I=eye(N,format='csr')
        o=zero(N,N);z=zero(N,1)
        shift=coo_matrix((np.ones(N),(np.arange(N),(np.arange(N)+1)%N)),shape=(N,N)).tocsr()
        E=vstack([hstack([A,z,-I,o,-I,o,z]),
                  hstack([zero(N,n),z,o,-eff*I,I,shift-I,z])]).tocsr()
        rhs=np.zeros(2*N)
        ub=[hstack([U,zero(len(b),4*N+1)]),
            hstack([zero(N,n+1),o,o,o,I,-csr_matrix(np.ones((N,1)))])]
        limits=[b,np.zeros(N)]
        if ratio is not None:
            col=csr_matrix((-ratio*A.sum()/N)*np.ones((N,1)))
            ub.append(hstack([zero(N,n),col,I,I,o,o,z]))
            limits.append(np.zeros(N))
        ub=vstack(ub).tocsr()
        c=np.r_[np.zeros(n),fixed,prices,prices,np.zeros(2*N),storage*CRF]
        hlim=np.concatenate(limits)
        if goal is None:
            fit=linprog(c,A_ub=ub,b_ub=hlim,A_eq=E,b_eq=rhs,
                        bounds=bounds,method='highs')
        else:
            # Normalize storage to one delivered kWh. Variable t is annual
            # tonnes per kWh. The objective is net USD/yr per kWh before capex.
            Ct=np.r_[c,-goal]
            G=hstack([ub,csr_matrix(-hlim[:,None])])
            balance=hstack([E,zero(2*N,1)])
            limits=[(0.,None)]*(len(c)-1)+[(1.,1.),(0.,None)]
            fit=linprog(Ct,A_ub=G,b_ub=np.zeros(len(hlim)),A_eq=balance,b_eq=rhs,
                        bounds=limits,method='highs')
            if not fit.success or fit.x[-1]<=0 or fit.fun>=0:
                raise RuntimeError(str(fit.message))
            storage=-fit.fun/CRF
            fit.x=fit.x[:-1]/fit.x[-1]
            fit.fun=goal
        if not fit.success:raise RuntimeError(fit.message)
        x=fit.x[:n];media=fit.x[n];battery=fit.x[-1];battery_bill=battery*storage*CRF
        g,h,j,state=fit.x[n+1:-1].reshape(4,N)
        # Zero-price ties may charge and discharge at the same instant.
        # Cancel opposing flows while preserving state and meeting demand.
        paired=np.maximum(0,np.minimum(h,j/eff))
        g+=eff*paired; h-=paired; j-=eff*paired
        grid=g+h
        resid=max(abs(np.roll(state,-1)-state-.9*h+j).max(),abs(g+j-A@x).max())
        assert resid<1.e-5 and state.max()<=battery+1.e-5
    booked=min(float(s@x),float(r@x))
    assert abs(booked-1000)<.005 and booked>=.745*(f@x)-.005
    assert x.max()<=media+1.e-5 and x.min()>=-1.e-5
    power=float(grid@prices)
    assert abs(fit.fun-(fixed*media+power+battery_bill))<1.e-5
    return dict(subtotal=fit.fun,storage_USD_kWh=storage,media_and_face=media*fixed,power_bill=power,
             battery_bill=battery_bill,battery_kWh_tpy=battery,kWh_t=grid.sum(),
             dry_kg_tpy=media,output_fraction=1000/(media*m),recovery=booked/(f@x),
             effective_USD_MWh=power*1000/grid.sum(),draw_hours=int((grid>1.e-7).sum()),
             peak_to_full_average=grid.max()/(media*A.sum()/N),residual=resid)
def flat(E,fixed,tariff,cap=1.):
    # Hypothetical continuous output at full-year mean energy intensity, freely
    # shiftable imports and no storage fee. Charge capacity capped vs mean.
    p=np.sort(tariff)
    q=N/cap
    H=np.arange(1,math.ceil(q)+1,dtype=float)
    H[-1]=q
    c=np.cumsum(p[:len(H)])
    c[-1]-=(len(H)-q)*p[len(H)-1]
    unit=(fixed*q+E*c)/H
    i=unit.argmin()
    return dict(rating_ratio=cap,cheapest_h=H[i],utilization=H[i]/q,
                 fixed_t=fixed*q/H[i],energy_t=E*c[i]/H[i],subtotal=unit[i])
def save(path,rows):
    if not rows:return
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)),lineterminator='\n')
        w.writeheader()
        for d in rows:w.writerow({k:format(v,'.10g') if isinstance(v,(float,np.floating)) else v for k,v in d.items()})
def main(folder,dest):
    p=price();nonnegative=np.maximum(p,0.)
    groups=defaultdict(list)
    for x in load(folder/'grid.csv'):groups[key(x)].append(x)
    rows=[];dispatch=[];frontier=[]
    for d in load(folder/'meter.csv'):
        meta={k:int(d[k]) for k in ['recipe','stress','hardware']}
        if d['fault']:
            rows.append(dict(**meta,status='unresolved',fault=int(d['fault'])))
            continue
        book=ledger(groups[key(d)],d)
        A,f,s,r,m,fixed=book
        Q=1000/m
        rows.append(dict(**meta,status='pass' if m/f.sum()>=.745 else 'below recovery',
                         fault=0,annual_kg=m,recovery=m/f.sum(),kWh_t=A.sum()*Q,
                         face_media=fixed*Q,full_subtotal=Q*(fixed+float(nonnegative@(A@np.ones(len(f))))),
                         with_negative_prices=Q*(fixed+float(p@(A@np.ones(len(f)))))))
        print(key(d),len(f),m,flush=True)
        for mode,fee,cap in [('flexible',None,None),('paid',192.,None),('free_4x',0.,4.)]:
            dispatch.append(dict(**meta,scenario=mode,**solve(book,nonnegative,fee,cap)))
        dispatch.append(dict(**meta,scenario='price_ceiling_4x',
                            **solve(book,nonnegative,0.,4.,goal=5.)))
        for factor in (1.,2.,4.,8.):
            frontier.append(dict(**meta,**flat(A.sum()*Q,fixed*Q,nonnegative,factor)))
        save(dest/'whole.csv',rows);save(dest/'flexible.csv',dispatch);save(dest/'hours.csv',frontier)
    if dest==HERE:assert len(rows)==len(groups)==8 and len(dispatch)==32
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
