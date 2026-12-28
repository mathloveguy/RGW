"""One-stage temperature matching, with passive recovery and work-charged heat pumps."""
import csv,sys
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path):
    with (HERE/path).open() as f:
        for row in csv.DictReader(f):
            yield {k:(x if k in ('key','bed','schedule') else float(x)) for k,x in row.items()}
def save(path,rows):
    with (HERE/path).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in r.items()})

def solve(stream,ambient,eta,without_gas=False):
    # Electricity per unit delivered heat, including a unit upper limit
    # for a resistive backup. Source-grade quantities cannot be spent twice.
    A=ambient-5.
    src=[(k,t,q) for (k,t),q in stream.items() if k!='demand' and t>A and (not without_gas or k=='plate')]
    dst=[(t,q) for (k,t),q in stream.items() if k=='demand']
    nr=len(src);nc=len(dst)
    ct=np.array([t+273.15 for t,q in dst])
    need=np.array([q for t,q in dst])
    ht=np.array([t+273.15 for k,t,q in src]+[A+273.15])
    have=np.array([q for k,t,q in src])
    e=np.clip((1.-ht[:,None]/ct[None,:])/eta,0.,1.)
    # Each decision variable is kJ delivered. A source supplies (1-e)
    # per kJ. Ambient has no quantity cap and costs the last row.
    i,j=np.indices(e.shape)
    row,col=i.ravel(),j.ravel()
    u=np.arange(e.size)
    demand=coo_matrix((np.ones(e.size),(col,u)),shape=(nc,e.size))
    cap=coo_matrix(((1.-e[:-1]).ravel(),(row[:nr*nc],u[:nr*nc])),shape=(nr,e.size))
    sol=linprog(e.ravel(),A_ub=cap,b_ub=have,A_eq=demand,b_eq=need,bounds=(0,None),method='highs')
    if not sol.success:raise ValueError(sol.message)
    x=sol.x.reshape(e.shape)
    y,z=sol.eqlin.marginals,sol.ineqlin.marginals
    take=(x*(1.-e)).sum(axis=1)
    # Explicit primal and dual feasibility and strong-duality check.
    assert np.all(abs(x.sum(axis=0)-need)<5e-6) and np.all(take[:-1]<=have+5e-6)
    assert np.max(np.r_[z,0.])<1e-6 and np.all(y+np.r_[z,0.][:,None]*(1-e)<=e+2e-6)
    gap=sol.fun-y@need-z@have
    assert abs(gap)<2e-5
    return dict(work=sol.fun,ambient_only=e[-1]@need,
        direct=x[e==0].sum(),hotbed=sum(take[j] for j,q in enumerate(src) if q[0]=='plate'),
        exhaust=sum(take[j] for j,q in enumerate(src) if q[0]=='gas'),air=take[-1],
        dual_gap=abs(gap))

def main():
    prices={d['id']:d for d in load('inputs.csv')}
    grade=defaultdict(dict)
    for d in load('duties.csv'):
        grade[d['id'],d['UA'],d['relaxed']][d['key'],d['C']]=d['kJ_kg']
    out=[];groups=defaultdict(list)
    for (n,G,r),q in grade.items():
        x=prices[n]
        for eta in (.5,1.):
            b=solve(q,x['C'],eta)
            y=solve(q,x['C'],eta,True) if not r and eta==.5 else None
            kg=x['kg']
            toK=1/(3.6*kg)
            E=x['power']+toK*b['work']
            d=dict(id=n,bed=x['bed'],schedule=x['schedule'],C=x['C'],RH=x['RH'],
                UA=G,relaxed=r,eta=eta,kg_y=x['kg_y'],fixed=x['fixed'],
                gas_kWh_gain=(y['work']-b['work'])*toK if y else '',
                reference=x['total'],mechanical=x['power'],air_only=x['power']+toK*b['ambient_only'],
                heat_pump=b['work']*toK,total=E,partial12=x['fixed']+.012*E,
                price5=(5.-x['fixed'])*1000./E,dual_gap=b['dual_gap'])
            for k in ('direct','hotbed','exhaust','air'):
                d[k+'_GJ']=b[k]/(1000.*kg)
            out.append(d)
            groups[d['bed'],d['schedule'],G,r,eta].append(d)
    save('cases.csv',out)
    combined=[]
    for (bed,sch,g,r,e),rows in groups.items():
        assert len(rows)==9
        weight=sum(d['kg_y'] for d in rows)
        def avg(k):return sum(d['kg_y']*d[k] for d in rows)/weight
        z=dict(bed=bed,schedule=sch,UA=g,relaxed=r,eta=e,kg_y=weight/9.)
        for k in ('fixed','reference','mechanical','air_only','heat_pump','total','partial12'):
            z[k]=avg(k)
        z.update(price5=1000.*(5.-z['fixed'])/z['total'],
                price19=1000.*(19.-z['fixed'])/z['total'],
                gas_kWh_gain=avg('gas_kWh_gain') if not r and e==.5 else '')
        combined.append(z)
    save('frontier.csv',combined)
if __name__=='__main__':main()
