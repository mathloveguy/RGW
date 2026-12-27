"""Maintain 0.5 K clearance into the final sensible heating segment by assigning the same total heat by cut."""
from phase import slack
from boost import plan
from pair import heats,H,G,weights
from price import price, media_s, mass, old, old_t, old_u, ann_u

schedule=plan([(125,145,130),(105,130,110),(90,110,95)])

def trial(f,head=.001,margin=.5,nq=1):
    short=[slack(h,H*f,margin) for h in heats]
    mean=sum(w*s for s,w in zip(short,weights))
    if mean<0:
        print('insufficient heat at',f,margin,mean)
        return
    quota={h:G-s+mean for h,s in zip(heats,short)}
    print('energy clearance kJ/kg, quota range',mean,min(quota.values()),max(quota.values()))
    rs=price(f,head=head,c_ads='law',feeds=schedule,quota=quota,nq=nq)
    print('counts',*[r['count'] for r in rs])
    avg=lambda k:sum(w*r[k] for w,r in zip(weights,rs))
    print('min thermal approach, min pressure head, min dew gap, max heat error',
          min(r['dt'] for r in rs),min(r['dp'] for r in rs),min(r['dew'] for r in rs),
          max(abs(r['balance']) for r in rs))
    print('mean kJ/kg high trim, low trim, heat recovered, sensible, extra thermal UA',
          *(avg(k) for k in ['high_gap','low_gap','extra_q','sensible']),avg('extra_u')*mass)
    base=old['budgeted']+(avg('seconds')-old_t)*media_s+(avg('u')-old_u)*ann_u
    for t in [.5,1.]:
        sec=avg('seconds')+2*t*avg('count')
        print('dwell, $/t, sec, kg, 10-y engagements',
          t,base+2*t*avg('count')*media_s,sec,mass*sec,2*avg('count')*8760*.85*3600*10/sec)
    return quota

if __name__=='__main__':
    for f in [.001,.002,.003,.0034,.0035,.0036,.0037,.0038,.004]:
        trial(f)
