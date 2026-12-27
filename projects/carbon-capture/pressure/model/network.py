"""Reprice the 92–93-contact example with explicit timed equipment, pooled across cuts."""
import csv
from math import ceil, pi
import sys
from common import ROOT, read, write, OWN, K, HOURS, ANNUAL, TARGET
from lifetime import cost, reference
from switching import switching
from switching import purchase, renewal, TORQUE, UPLIFT, POWER, FLOW
from pressure_path import hydraulic, NOMINAL, MASS
from staged import contact
from vessel import vessel, CHEAP

rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader((ROOT/'transfer/branches.csv').open())]
sec_ref,m_ref,base=reference()
flow=m_ref/sec_ref
start=base-31291.92712377637*300*OWN


def avg(key):
    return sum(r['weight']*r[key] for r in rows)


count=avg('contacts')
ua=avg('specific_UA')*flow
base_time=avg('seconds_excl_gas')
ta=td=0.
for r in rows:
    a,d=contact(1000*r['heat_low']/(143.1*4),1000*r['heat_high']/(143.1*6.04),
                (2.42+r['D'])/3.,cold=307.15,hot=418.15)
    ta+=r['weight']*a
    td+=r['weight']*d


def profile(slices):
    sys.path.insert(0,str(ROOT/'transfer'))
    from allocate import schedule
    for r in rows:
        y=hydraulic(r['f'],r['h'],slices=slices,c_ads='law',feeds=schedule,quota=r['heat_quota'])
        assert y['levels']==r['contacts']
        yield dict(cut=r['cut'],weight=r['weight'],**y)


def joint(hyd,units,dwell,dead,life=1000000,scale=1.):
    """One time allowance per event including flow and non-flow overhead."""
    sec=base_time+2*dwell*count
    kg=flow*sec
    _,n,initial,renew=cost(kg,sec,210000)
    outlay=start+ua*300*OWN+initial+renew
    wall=vessel(66,kg,n=units,scale=scale)
    main=switching(kg/320.,66,0,units=units,period=sec,cold=ta/sec,hot=td/sec)
    choices=[]
    for h in range(1,units//2+1):
        # h simultaneous edges, one cycle per contact on each participating module.
        elapsed=min(h*sec/units,count*dwell)-count*dead
        if elapsed<=0:
            continue
        e=2*count/h
        freq=e*HOURS*3600/sec
        factor=renewal(freq,life)/ANNUAL
        for i,d in enumerate(NOMINAL):
            seconds=hyd[d]*kg/units/MASS
            parallel=ceil(seconds/elapsed)
            branches=units*h*parallel
            v=sum(purchase('lean',600,i))
            purchase_t=v*UPLIFT*OWN
            repl=v*factor
            drive=TORQUE[600][i]*pi*e/(.15*sec*1000)*POWER/FLOW
            choices.append((branches*(purchase_t+repl+drive),h,parallel,d,freq,
                            branches*purchase_t,branches*repl,branches*drive))
    transfer,h,k,d,freq,first,later,drive=min(choices)
    total=outlay+wall['usd_t']+main['usd_t']+transfer
    return dict(units=units,dwell=dwell,dead=dead,life=life,scale=scale,ua=ua,
        seconds=sec,kg=kg,initial=initial,later=renew,buys=n,subtotal=outlay,
        vessel=wall['usd_t'],main=main['usd_t'],feed=main['ads'],product=main['des'],
        headers=h,parallel=k,size=d,branches=h*k*units,events_year=freq,
        legs_installed=first/OWN,first_cost=first,renewal_cost=later,drive_cost=drive,
        transfer=transfer,total=total,room=TARGET-total)


def scenarios():
    hyd={d:sum(float(x['weight'])*float(x['sec_'+str(d)]) for x in read('adaptive')) for d in NOMINAL}
    for life in (1000000,5000000,0):
        for dwell in (.25,.5,1.,1.5,2.,3.):
            for dead in (0.,.1,.25,.5):
                if dead>=dwell:
                    continue
                vals=[joint(hyd,n,dwell,dead,life) for n in range(8,49)]
                yield dict(case='reference',**vals[16])
                yield dict(case='best_count',**min(vals,key=lambda x:x['total']))
                cut=[joint(hyd,n,dwell,dead,life,CHEAP) for n in range(8,49)]
                yield dict(case='discount_shell',**min(cut,key=lambda x:x['total']))


if __name__=='__main__':
    if len(sys.argv)>1:
        write('adaptive',profile(int(sys.argv[1])))
    write('network',scenarios())
