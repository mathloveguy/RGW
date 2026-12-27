"""Test a parallel low-grade heat substitution and non-overlap with the host steam."""
from dataclasses import replace
from common import write, ANNUAL, OWN, HEAT, STEAM, FLOW
from plant import Train, score, terms, LIMIT, Z
from inlet import exchange,CP
from explore import find


def rows():
    live=Train(coolant=2,dynamic=True)
    proposed=replace(live,head=20,joint=275.9,usd_lb=6.23,thermal=150,N=0,discharge=3,void=.25)
    for case,b,fixed in [('anchor',Train(),True),('finite',live,False),
                         ('light',proposed,False),('light66',proposed,True),
                         ('separate',replace(live,N=0,discharge=3,void=.25),False)]:
        for divert,price,drop,k in [(0,0,0,0),(20,6000,500,3),(40,6000,500,3),
                        (60,6000,500,3),(60,2062,250,1),(60,12000,1000,6)]:
            cfg=replace(b,divert=divert,gas_unit=price,drop=drop,multiplier=k)
            if case=='anchor':
                y=score(cfg,66,34,145,detail=1)
                y.update(rise_K=0.)
            else:
                y=find(cfg,fixed)
                y.pop('attempts')
                cfg=replace(cfg,units=y['units'],coolant=y['rise_K'])
            p,a,t,z,q=[y[h] for h in ('bar','cold','hot','z','q')]
            v=1-y['rec']
            params=terms(cfg,p,a,t,z,q)
            cap=params[13]
            rec,trim,delay,external,fan=exchange(cfg,a,t,v,cap,*params[16:18])
            extra=divert*(1-v)*CP*.0036/FLOW
            extra_charge=HEAT*(max(0,y['heat_GJ']+extra-STEAM)-max(0,y['heat_GJ']-STEAM))
            print(case,divert,price,p,round(y['total'],6),round(y['heat_GJ']+extra,5),flush=True)
            y.pop('rise_K')
            yield dict(case=case,divert=divert,per_UA=price,dp=drop,delay_factor=k,
                       rise_K=cfg.coolant,split=CP*divert/(cap*(t-a)),
                       exhaust=160-(1-v)*divert,gas_UA=external,gas_fan=fan,
                       gas_hx=price*external*OWN,gas_GJ=extra,rec_UA=rec,
                       trim_UA=trim,fully_shared_cost=y['total']+extra_charge,
                       fully_shared_heat_ok=int(y['heat_GJ']+extra<=LIMIT+1e-9),**y)


if __name__=='__main__':
    write('preheat',rows())
