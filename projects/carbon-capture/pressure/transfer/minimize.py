"""Bound maximum step count in a family with individual heat allocation."""
from pair import G,H,heats,weights
from allocate import schedule
from phase import slack
from steps import run
from price import price_one,media_s,ann_u,old,old_t,old_u,mass

def one(h,i,extra=0.,head=.001,nq=1):
    d=H*i/10000
    quota=G-slack(h,d,.5)+extra
    r=run(h,head,.5,d,nq,c_ads='law',feeds=schedule,quota=quota)
    return dict(price_one(h,r,d,'law'),i=i,quota=quota)

def average(rs,k):
    return sum(w*r[k] for w,r in zip(weights,rs))

def least():
    # Within this family the first qualifying f also uses the least heat.
    choices=[]
    for h in heats:
        one_cut=[]
        for i in range(22,61):
            try: one_cut.append(one(h,i))
            except ValueError: break
            if one_cut[-1]['count']<85: break
        choices.append(one_cut)
        print('h and count range',round(h,2),one_cut[0]['count'],one_cut[-1]['count'])
    for N in range(80,115):
        rs=[next((r for r in group if r['count']<=N),None) for group in choices]
        if None in rs: continue
        extra=G-average(rs,'quota')
        print('cap, heat left',N,extra)
        if extra>=0.:
            print('grid bps',[r['i'] for r in rs])
            return [r['i'] for r in rs]

def result(grid,head=.001,nq=1):
    extra=sum(w*slack(h,H*i/10000,.5) for w,h,i in zip(weights,heats,grid))
    assert extra>=0.
    rs=[one(h,i,extra,head,nq) for h,i in zip(heats,grid)]
    av=lambda k:average(rs,k)
    assert abs(av('quota')-G)<1e-8
    print('head, quadrature, final heat slack, average f',head,nq,extra,av('i')/10000)
    print('counts',*[r['count'] for r in rs])
    print('mean count, sec, UA, booster UA',av('count'),av('seconds'),av('u')*mass,av('extra_u')*mass)
    print('min thermal K, dp bar, wet bar, max heat residual',min(r['dt'] for r in rs),min(r['dp'] for r in rs),min(r['dew'] for r in rs),max(abs(r['balance']) for r in rs))
    print('thermal kJ/kg, hot/cold trim, hot rxn, sensible, external recovery',*[av(k) for k in ['high_gap','low_gap','reaction','sensible','extra_q']])
    base=old['budgeted']+(av('seconds')-old_t)*media_s+(av('u')-old_u)*ann_u
    print('max average dwell before added costs',(5.84-base)/(2*av('count')*media_s))
    for t in [0.,.5,1.,3.]:
        sec=av('seconds')+2*t*av('count')
        print('time, price, inventory, sec, lifetime events',t,base+2*t*av('count')*media_s,
              mass*sec,sec,2*av('count')*8760*.85*3600*10/sec)

if __name__=='__main__':
    grid=least()
    result(grid)
    result(grid,nq=4)
    result(grid,head=.01)
