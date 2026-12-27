"""Propagate the adiabatic network's exchanger and occupancy change into the project budget."""
from csv import DictReader
from pair import L,H,TH,TC,cap,shift,heats,weights,mass,cp,Q,Z
from steps import run, endpoint
from staged import contact
from cost import HERE, charge,FLOW,STEAM
from search import MAX_GAS
from burden import ANNUITY,EXTRA,SPEC

with (HERE/'margin.csv').open() as f:
    row=next(r for r in DictReader(f) if r['bar']=='66' and r['returned']=='0.0')
old={k:float(v) for k,v in row.items()}
old_t=old['kg']/mass
old_u=old['UA']/mass
old_rec=cp*old['recovery']/(1-old['recovery'])
media_s=sum(charge(mass,SPEC).values())
ann_u=mass*300.*ANNUITY*(1+EXTRA)
gamma=143.1
up=424.19-TH
down=TC-303.15

def integral(n,lo,hi,res,N=128,add=None):
    return sum((cap(n,t)+(add.cap(t) if add else 0.))/abs(t-res) for t in (lo+(i+.5)*(hi-lo)/N for i in range(N)))*(hi-lo)/N

def price_one(h,row,d,c_ads=None):
    ua=row['ua']
    g1,g2=row['high_gap'],row['low_gap']
    add,rx,rxc=endpoint(h,d,c_ads)
    t1,t2=contact(1000*rxc/(gamma*down),1000*rx/(gamma*up),(Q+d)/3.,cold=TC,hot=TH)
    top=shift(H-d,TH,-g1)
    for _ in range(8 if add.cp or add.law else 0): top=shift(H-d,TH,-g1+add.energy(TH)-add.energy(top))
    hot=integral(H-d,top,TH,424.19,add=add)
    cold=integral(L+d,TC,shift(L+d,TC,g2),303.15)
    total=ua+hot+cold+rx/up+rxc/down+row['extra_u']
    secs=t1+t2+(2*ua+hot+cold+row['extra_u'])*1000/gamma
    return dict(u=total,seconds=secs,reaction=rx,trim=hot+cold,**row)


def price(frac,head=.001,bias=.5,nq=1,c_ads=None,feeds=(),quota=None):
    d=frac*H
    from pair import G
    rows=[price_one(h,run(h,head,bias,d,nq,c_ads=c_ads,feeds=feeds,quota=G if quota is None else quota[h]),d,c_ads) for h in heats]
    avg=lambda k:sum(w*r[k] for w,r in zip(weights,rows))
    counts=[v['count'] for v in rows]
    duty=(avg('reaction')+avg('high_gap'))*mass*.0036/FLOW
    assert abs(duty-(STEAM+MAX_GAS))<1.e-6
    base=old['budgeted']+(avg('seconds')-old_t)*media_s+(avg('u')-old_u)*ann_u
    cost_s=2*avg('count')*media_s
    print('fraction',frac,'head',head,'bias',bias,'min',min(counts),'max',max(counts),
          'av',round(avg('count'),2),'onset',round(min(r['threshold'] for r in rows),4))
    vals=[avg('ua'),avg('u')*mass,avg('seconds'),base,(5.84-base)/cost_s,base+cost_s*.5,base+cost_s*3.]
    print('ua_rec, UA, sec, base, remaining per connection, cost at .5s and 3s',*(round(v,6) for v in vals))
    return rows

if __name__=='__main__':
    print('old duration, thermal, thermal rec per unit mass, $/s, $/UA per unit mass',
          old_t,old_u,old_rec,media_s,ann_u)
    for frac in [0.,.001,.002,.0022,.0023,.0024,.0025,.003,.0035,.004]:
        price(frac)
