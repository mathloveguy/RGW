"""Charge the detached medium while retaining the same free processing hardware."""
from loaded import *
from scipy.sparse import diags,eye

def detached(data,mm,options,fee):
    # Active contacts do not overlap across catalog events. Storage and hot
    # positions consume media until the end of regeneration. No limit on hot slots.
    start,release,fed,net,sale,orig,fan,kwh,bill=data
    ids=np.array([r[0] for r in options])
    end=np.array([r[1] for r in options])
    delay=np.array([r[2] for r in options])
    cost=np.array([r[3] for r in options])
    n=len(sale);m=len(ids);j=np.arange(m)
    hits=coo_matrix((np.ones(m),(ids,j)),shape=(n,m)).tocsr()
    leaves=coo_matrix((np.ones(m),(end,j)),shape=(n+1,m)).tocsr()[:n]
    diff=diags([np.ones(n),-np.ones(n-1)],[0,-1],shape=(n,n))
    # x, cumulative inventory, active face capacity S, extra inventory U
    E=hstack([hits-leaves,-diff,csr_matrix((n,2))]).tocsr()
    L=csr_matrix(-np.ones((n,1)));o=csr_matrix((n,1))
    M=np.vstack([-sale[ids],-net[ids],fed[ids]])
    U=vstack([hstack([csr_matrix(M),csr_matrix((3,n+2))]),
              hstack([hits,csr_matrix((n,n)),L,o]),
              hstack([csr_matrix((n,m)),eye(n),L,L])]).tocsr()
    rhs=np.r_[-1000.,-1000.,1000./.745,np.zeros(2*n)]
    fixed=P_FIXED(mm)
    if fee is None:
        # Normalize to one kg of extra stock. Last variable = annual tonnes.
        c=np.r_[cost,np.zeros(n),fixed,0.,-5.]
        u=hstack([U,csr_matrix(-rhs[:,None])])
        e=hstack([E,o])
        bounds=[(0.,None)]*(m+n+1)+[(1.,1.),(0.,None)]
        ans=linprog(c,A_eq=e,b_eq=np.zeros(n),A_ub=u,b_ub=0.*rhs,
                    bounds=bounds,method='highs')
        if not ans.success or ans.fun>=0. or ans.x[-1]<=0.:raise RuntimeError(ans.message)
        fee=-ans.fun;mode='budget'
        vec=ans.x[:-1]/ans.x[-1]
        price=5.
    else:
        c=np.r_[cost,np.zeros(n),fixed,fee]
        ans=linprog(c,A_eq=E,b_eq=np.zeros(n),A_ub=U,b_ub=rhs,
                    bounds=(0,None),method='highs')
        if not ans.success:raise RuntimeError(ans.message)
        mode='medium only';vec=ans.x;price=ans.fun
    act,extra=vec[-2:];x=vec[:m]
    cap=np.cumsum(np.bincount(ids,x,minlength=n)-np.bincount(end,x,minlength=n+1)[:n])
    u=np.bincount(ids,x,minlength=n)
    produced=min(sale@u,net@u)
    assert max(cap)<act+extra+1.e-4 and max(u)<act+1.e-4 and abs(produced-1000)<.002
    assert produced>=(fed@u)*.745-1.e-4 and abs(fixed*act+fee*extra+cost@x-price)<1.e-5
    return dict(mode=mode,annual_extra_USD_kg=fee,media_price_5y=fee*5.,subtotal=price,
        media_face=act*fixed,paid_inventory=extra*fee,energy=cost@x,
        active_kg=act,extra_kg=extra,delay_h=(delay*sale[ids])@x/(sale@u),
        full_fraction=1000./(min(net.sum(),sale.sum())*act),recovery=produced/(fed@u))
def compare(folder):
    groups=defaultdict(list);rows=[]
    p=price().clip(min=0.)
    for x in load(folder/'episodes.csv'):groups[key(x)].append(x)
    for d in load(folder/'episodes_meter.csv'):
        data=catalog(p,groups[key(d)])
        opt=shifts(data,72.)
        meta=dict(zip(('recipe','stress','hardware'),key(d)))
        for fee in [.30/5.,None]:
            r=detached(data,d['Lmm'],opt,fee)
            rows.append(dict(**meta,**r))
            print(key(d),r['subtotal'],r['annual_extra_USD_kg'],flush=True)
        save(HERE/'detached.csv',rows)
    assert len(rows)==16
if __name__=='__main__':compare(Path(sys.argv[1]))
