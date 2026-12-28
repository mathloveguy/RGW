"""Deliver the same release pulse later. Exact interval packing on the episode catalog."""
from pathlib import Path
from collections import defaultdict
from optimize import N,F,CARBON,P_FIXED,price,load,save,key,HERE
from scipy.sparse import coo_matrix,csr_matrix,vstack,hstack
from scipy.optimize import linprog
import numpy as np
import sys,math
SLOTS=360

def catalog(p,rows):
    cycles={}
    cost=defaultdict(float)
    gride=defaultdict(float)
    for r in rows:
        j=int(r['cycle'])
        cycles[j]=r
        cost[j]+=r['grid_kJ']*p[int(r['hour'])]*F/3600.
        gride[j]+=r['grid_kJ']*F/3600.
    seq=sorted(cycles)
    def column(k):return np.array([cycles[j][k] for j in seq])
    orig=np.array([cost[j] for j in seq])
    kwh=np.array([gride[j] for j in seq])
    start,release=[column(k).astype(int) for k in ['start','regen']]
    fed,r,raw,yielded=[column(k)*F*CARBON for k in ['feed','net','discharge','accepted']]
    good=r-(raw-yielded)
    energy=[column(k)*F/3600. for k in ['preheat_kJ','release_kJ','dense_kJ']]
    # Every component is uniform over its own ten-minute interval.
    prices=np.r_[p,0.,0.]
    def bill(j,when):
        amt=np.zeros(len(j))
        for i,e in enumerate(energy):
            t=when+60*i
            h=t//SLOTS
            share=np.minimum(1.,(SLOTS-t%SLOTS)/60.)
            amt+=e[j]*(prices[h]*share+prices[h+1]*(1.-share))
        return amt
    contact=orig-bill(np.arange(len(start)),release)
    if np.min(contact)<-1.e-6:raise ValueError('negative residual fan cost')
    contact=contact.clip(min=0.)
    return start,release,fed,good,yielded,orig,contact,kwh,bill

def shifts(data,max_h,discard=False):
    start,release,fed,good,sale,orig,fan,kwh,bill=data
    n=len(orig)
    # Ties go to the earlier release. Later and more expensive choices occupy
    # a superset of the same slots and are dominated for the ideal shelf model.
    best=orig.copy()
    rows=[(i,i+1,0.,c) for i,c in enumerate(orig)]
    step=180
    for delay in range(step,1+int(max_h*SLOTS),step):
        final=release+delay+180
        seq=np.where((sale>0.) & (final<=N*SLOTS) & (best>fan+1.e-14))[0]
        if not len(seq):continue
        c=fan[seq]+bill(seq,release[seq]+delay)
        improve=c<best[seq]-1.e-14
        j=seq[improve]
        best[j]=c[improve]
        last=np.searchsorted(start,final[j],side='left')
        for item,end in zip(j,last):
            rows.append((item,int(end),delay/SLOTS,best[item]))
    if discard: # ignore the extra shelf footprint, retain registration at charging
        rows=[(j,j+1,h,c) for j,t,h,c in rows]
    return rows
def program(data,mm,max_h,rows,loss_day=0.,fixed_shelf=True):
    start,release,feed,good,sale,orig,fan,kwh,bill=data
    n=len(start);m=len(rows)
    ids=np.array([x[0] for x in rows])
    delay=np.array([x[2] for x in rows])
    cost=np.array([x[3] for x in rows])
    retained=(1.-loss_day)**(delay/24.)
    loss=sale[ids]*(1.-retained)
    # Event x uses a bed from its initial charging time to the end of its
    # retimed release. Occupancy can rise only at the original start times.
    # Build A as intervals using a lower-bidiagonal cumulative balance.
    ends=np.array([r[1] for r in rows]) if fixed_shelf else ids+1
    j=np.arange(m)
    delta=coo_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[ids,ends],np.r_[j,j])),
                     shape=(n+1,m)).tocsr()[:n]
    from scipy.sparse import diags,eye
    diff=diags([np.ones(n),-np.ones(n-1)],[0,-1],shape=(n,n))
    E=hstack([delta,-diff,csr_matrix((n,1))]).tocsr()
    M=np.vstack([-sale[ids]+loss,-good[ids]+loss,feed[ids]])
    U=vstack([hstack([csr_matrix(M),csr_matrix((3,n+1))]),
              hstack([csr_matrix((n,m)),eye(n),csr_matrix(-np.ones((n,1)))])]).tocsr()
    rhs=np.r_[-1000.,-1000.,1000./.745,np.zeros(n)]
    fixed=P_FIXED(mm)
    ans=linprog(np.r_[cost,np.zeros(n),fixed],A_eq=E,b_eq=np.zeros(n),A_ub=U,b_ub=rhs,
                method='highs',bounds=(0,None))
    if not ans.success:raise RuntimeError(ans.message)
    x=ans.x[:m];dry=ans.x[-1]
    cap=np.cumsum(np.bincount(ids,x,minlength=n)-np.bincount(ends,x,minlength=n+1)[:n])
    u=np.bincount(ids,x,minlength=n)
    gas=sale[ids]*retained
    produced=min(gas@x,(good[ids]-loss)@x)
    assert max(cap)<dry+1.e-5 and min(cap)>-1.e-5 and abs(produced-1000)<.002
    assert produced>=(feed@u)*.745-1.e-4 and abs(fixed*dry+cost@x-ans.fun)<1.e-5
    return dict(max_wait_h=max_h,shelf=('full' if fixed_shelf else 'free'),loss_day=loss_day,
        subtotal=ans.fun,media_face=fixed*dry,power=cost@x,
        kWh_t=kwh@u,USD_MWh=1000*(cost@x)/(kwh@u),dry_kg=dry,
        relative_output=1000./(min(good.sum(),sale.sum())*dry),
        recovery=produced/(feed@u),lost_kg_t=loss@x,
        avg_wait_h=(delay*gas)@x/(gas@x),share_delayed=(gas*(delay>0.))@x/(gas@x),
        retained_options=m)
def main(folder,dest):
    p=price().clip(min=0.)
    groups=defaultdict(list)
    for x in load(folder/'episodes.csv'):groups[key(x)].append(x)
    summaries=[]
    for a in load(folder/'episodes_meter.csv'):
        k=key(a)
        data=catalog(p,groups[k]);meta=dict(zip(('recipe','stress','hardware'),k))
        for h in [0,6,24,72]:
            options=shifts(data,h)
            for full,loss in ([(True,0.),(True,.01),(False,0.)] if h==72 else [(True,0.)]):
                out=program(data,a['Lmm'],h,options,loss,full)
                print(k,h,full,loss,round(out['subtotal'],4),len(options),flush=True)
                summaries.append(dict(**meta,**out))
        save(dest/'waiting.csv',summaries)
    if dest==HERE:assert len(summaries)==48
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
