"""Independent Python replay of integral flow and peak branch duties for shortlisted columns."""
from math import pi,ceil,floor
from bed import simulate,TA,TD,HOT,B,Q,F,INERT,W,TARGET as INTAKE,Z,unload,R
from retune import config
from common import write,read,HOURS,OWN,ANNUAL
from bores import select,INLET,EXIT
from switching import POWER,FLOW,UPLIFT,bank,renewal,GAS,RAW,RHO_IN,RHO_OUT,excess_fan
from routing import circuits
from qualified import HOT as density


def replay(row,m=4,ticks=400,limit=30.,retain=1.,save=False,throttle=1.):
    x={k:float(v) for k,v in row.items() if k!='tag'}
    n=int(x['units'])
    ta,td,sec=x['ta'],x['td'],x['seconds']
    feed=x['q']/Q
    cfg=config(m,x['beta'],x['bias'],x['slope'],throttle)
    profile,loaded,cold,ledger=simulate(m,ticks,retain=retain,time=ta/TA,extra_hot=td/TD,
        variable=True,feed=feed,detail=True,units=n,period=sec,
        spec=[(k,*r) for k,r in enumerate(cfg)],volume=x['void'])
    kg=x['mass']/n
    def tail(y):
        f=y['co2_out_bar']
        return f*(INERT+W-Z*(F-INTAKE))/(1-f*(1+Z))
    def ratio(y):
        return y['relative_feed']/ta*sec/n
    for y in profile:
        f=tail(y)
        y.update(feed_m3_s=INLET*ratio(y),
                 offgas_m3_s=EXIT*ratio(y)*(INERT+W+f+Z*(f-F+INTAKE))/(INERT+W+F-INTAKE),
                 cold_kW=kg*y['instantaneous_kW_kg'])
    if save:
        write('redesigned_trace',profile)
        write('redesigned_layers',(dict(cell=k,weight=r[0],onset=r[1],enthalpy=r[2],
              loaded=q,initial=a,delivered=q-a) for k,(r,q,a) in enumerate(zip(cfg,loaded,cold))))
    # Hot withdrawal starts once the specified free-gas inventory has been filled.
    heel=R*x['void']/.02
    lean=3*retain/(1+B**(-30))
    def hot(t):
        released=rate=heat=0.
        for (wt,onset,h,ca,cd),q in zip(cfg,loaded):
            u=unload(q,lean,t,HOT,cd)
            released+=wt*(q-u)
            r=wt*min(cd,(u-lean)/HOT)
            rate+=r
            heat+=r*h
        return released,kg*rate/(density*1000),kg*heat
    left,right=0.,td
    for _ in range(38):
        mid=(left+right)/2
        if hot(mid)[0]<heel:
            left=mid
        else:
            right=mid
    peak_gas=hot(right)[1]
    assert abs(hot(td)[0]-heel-ledger)<1e-6
    cold_peak=max(y['cold_kW'] for y in profile)
    steam_peak=hot(0.)[2]
    tail_peak=max(y['offgas_m3_s'] for y in profile)
    f=select(INLET/floor(n*ta/sec),True,limit)
    e=select(tail_peak,True,limit)
    e0=select(EXIT/floor(n*ta/sec),True,30.)
    f0=select(INLET/floor(n*ta/sec),True,30.)
    def valve(charge,torque):
        return n*(charge*(UPLIFT*OWN+renewal(HOURS*3600/sec,1e6)/ANNUAL)
             +torque*pi*POWER/(.15*sec*1000*FLOW))
    def price(m):
        return valve(m[0],m[1])
    def product(flow):
        v=bank(flow,93.,600,'lean',30.,.5)
        return valve(v[0],v[5]),v[6],v[1],v[2]
    original=product(GAS/floor(n*td/sec))[0]
    main,dp,k,size=product(peak_gas)
    change=price(e)+price(f)-price(e0)-price(f0)+main-original
    loss=(f[2]*INLET*RHO_IN+e[2]*EXIT*RHO_OUT)/RAW
    change+=excess_fan(loss)
    # Use peak demand per module on each branch. Keep average pumping energy unchanged.
    coolant=circuits(cold_peak,1,cold_peak/steam_peak,1.5,20,n)[0]
    spacing=sec/n
    # Superpose every other bed's reaction duty at start of hot release.
    maximum=sum(hot(i*spacing)[2] for i in range(ceil(td/spacing)))
    qavg=x['step_heat']*(x['q']+heel)*kg/spacing
    def cumulative(t):
        return kg*sum(w*h*(q-unload(q,lean,min(t,td),HOT,cd))
            for (w,_,h,_,cd),q in zip(cfg,loaded))
    def deficit(t):
        return sum(cumulative(i*spacing+t)-cumulative(i*spacing)
               for i in range(ceil(td/spacing)))-qavg*t
    buffer=max(deficit(j/64*spacing) for j in range(65))
    return dict(units=n,seconds=sec,m=m,ticks=ticks,retain=retain,limit=limit,
      kg=x['mass'],q=x['q'],actual=ledger,net=.95*ledger/x['q'],
      inlet=max(y['feed_m3_s'] for y in profile),base_tail=EXIT/floor(n*ta/sec),peak_tail=tail_peak,
      threshold_s=right,old_product=GAS/floor(n*td/sec),peak_product=peak_gas,
      product_count=k,product_nominal=size,dp_bar=dp/1e5,cold_kW=cold_peak,steam_kW=steam_peak,
      equiv_dp=loss,area=n*(f[5]+e[5]),starting=x['mixed'],added_gas=change,
      old_circuit=x['utility_switch'],circuit=coolant,
      reaction_peak_MW=maximum/1000,average_MW=qavg/1000,buffer_GJ=buffer*1.e-6,total=x['mixed']+change+coolant-x['utility_switch'])


def cases():
    rows=read('columns')
    exact=[r for r in rows if r['tag']=='refined' and int(r['cells'])==10]
    for x in exact+[read('fixed')[-1]]:
        for v in [30.,35.]:
            y=replay(x,4,360,v)
            print(y['units'],v,y['net'],y['total'],flush=True)
            yield y
    for r in [1.,.99,.97,.95]:
        yield replay(exact[0],6,600,30.,r)
    yield replay(exact[0],10,800,30.,save=True)


if __name__=='__main__':
    write('peaks',cases())
