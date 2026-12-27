"""Check the pressure trajectory when heating is limited by a specified conductance."""
import csv
from dataclasses import replace
from paths import HERE
from release import Bed, Release, Heating, uptake, state
from cost import LOW, K, M, STEAM, HEAT, charge, pressure, recovery_cost

SUPPLY = 151.04+273.15


def heater(c,r,h,gamma,nc,nw):
    """No recuperation here. At most gamma W/kg/K and 100 K per ramp time."""
    orig_c,orig_w=nc,nw
    old,_,_,pc,pw = state(c.cold,0,c,r,(0.,0.,0.),nc,nw,1.)
    assert pc+pw<r.bar
    first = old
    start_gas = nc-sum(first[:2])
    cap = r.temp+273.15
    dt = h.dt
    t = c.cold
    on = reached = duty = worst = 0.
    low,high = r.bar,0.
    for i in range(1,int((h.ramp+h.hold)/dt)+1):
        def balance(temp):
            out = state(temp,dt,c,r,old,nc,nw,1.)
            solid = out[0]
            used = (c.cp*(temp-t)+c.hc*(sum(old[:2])-sum(solid[:2]))+
                    c.hw*(old[2]-solid[2]))
            return used-gamma*.001*dt*(SUPPLY-temp),used,out
        temp = min(cap,t+dt*(cap-c.cold)/h.ramp)
        diff,used,out = balance(temp)
        if diff>1.e-8:
            hi,upper = temp,diff
            lo = max(c.cold,t-2.)
            lower = balance(lo)[0]
            if lower>=0:
                raise ArithmeticError(('no heat balance',t,lo,lower))
            for j in range(50):
                temp = (hi*lower-lo*upper)/(lower-upper) if j%6<5 else (lo+hi)/2
                diff,used,out = balance(temp)
                if abs(diff)<1.e-8:
                    break
                if diff>0:
                    hi,upper = temp,diff
                else:
                    lo,lower = temp,diff
            else:
                raise ArithmeticError(('heater failed to converge',diff))
        assert used>=-1.e-7 and diff<=1.e-8
        duty += used
        worst = max(worst,1000*used/dt/(SUPPLY-temp))
        t=temp
        old,cc,ww,pc,pw=out
        if not reached and t>=cap-1.e-7:
            reached=i*dt
        if nc-cc>1.e-9:
            if not on:
                on=i*dt
            low,high=min(low,pc),max(high,pc)
        nc,nw=cc,ww
    sensible = c.cp*(t-c.cold)
    dry = c.hc*(sum(first[:2])-sum(old[:2]))
    water = c.hw*(first[2]-old[2])
    assert abs(sensible+dry+water-duty)<1.e-7
    assert abs(orig_c-nc-(dry/c.hc+start_gas-r.void*pc/(.08314462618*t)))<1.e-7
    return dict(temp=t-273.15,on=on,reached=reached,min_pc=low,max_pc=high,
                delivered=orig_c-nc,vapor=orig_w-nw,left=nc,retained=nw,duty=duty,
                sensible=sensible,dry=dry,wet=water,required=worst)


def repeat(c,r,h,gamma,eps=.0002,limit=175):
    nc = nw = 0.
    for it in range(1,limit+1):
        contact = replace(c,initial=nc,retained=nw,cp=c.cp+.075*nw)
        cold = uptake(contact)
        if not cold:
            return 'no_cut',it,{}
        x = heater(contact,r,h,gamma,nc+cold['q'],nw+cold['water'])
        x.update(ads=cold['seconds'],err_c=x['left']-nc,err_w=x['retained']-nw)
        if max(abs(x['err_c']),abs(x['err_w']))<eps and x['delivered']>.01:
            return 'closed',it,x
        nc,nw = x['left'],x['retained']
    return 'unresolved',limit,{}


def delivery(bar):
    # A half-bar is interpolated only for compressor power and capital.
    p=int(bar)
    low=pressure(p,LOW)
    high=pressure(p+1,LOW)
    return sum(low[k]+(bar-p)*(high[k]-low[k]) for k in low)


def price(c,r,h,x):
    """Price the actual fixed-bed heating duty. Ignore cool-down and bed switching time."""
    q = x['delivered']
    inventory = K/q*(x['ads']+h.ramp+h.hold)
    # Every fixed module must tolerate both heat-up and adsorption. Allow wall reuse.
    ua = inventory*max(x['required'],c.ua/c.bulk)/1000
    hx = recovery_cost(ua,LOW)
    lots = charge(inventory,LOW)
    gas = delivery(r.bar)
    dose = x['duty']/(M*q)
    paid = max(0.,dose-STEAM)*HEAT
    base = gas+sum(lots.values())+sum(hx.values())
    reaction = (x['dry']+x['wet'])/(M*q)
    return dict(kg=inventory,conductance=ua,delivery=gas,**hx,**lots,
                GJ_t=dose,reaction_GJ_t=reaction,heat_cost=paid,
                total=base+paid,free_sensible=base+HEAT*max(0.,reaction-STEAM),
                reaction_plus_power=HEAT*max(0.,reaction-STEAM)+
                    pressure(int(r.bar),LOW)['power']*(1-r.bar%1)+
                    pressure(int(r.bar)+1,LOW)['power']*(r.bar%1))


def cases():
    ref=Bed()
    for bar in (9.,10.5,11.):
        for v in (2.125,.425):
            for amp in (1.,4.,16.):
                yield 'kiln',ref,Release(bar=bar,void=v),Heating(),amp*ref.ua/ref.bulk
    for bar in (9.,10.5):
        for amp in (1.,4.,16.):
            for hold in (180,300):
                yield 'short',ref,Release(bar=bar,void=2.125),Heating(hold=hold),amp*ref.ua/ref.bulk
        for y in (.00925,.013):
            c=Bed(water=y,co2=.3075*(1-y)/.9405)
            for amp in (1.,4.):
                yield 'conditioned',c,Release(bar=bar,void=2.125),Heating(),amp*c.ua/c.bulk
        yield 'prescribed',ref,Release(bar=bar,void=2.125),Heating(),1.e5
        yield 'fine',Bed(cells=96,dt=.5),Release(bar=bar,void=2.125),Heating(dt=1.),4.*ref.ua/ref.bulk


def main():
    names = ('tag bar void gamma feed_water hold dt status cycles temp on reached min_pc '
             'max_pc delivered vapor left retained duty sensible dry wet required ads err_c err_w '
             'kg conductance delivery fabricated installation initial replacement GJ_t '
             'reaction_GJ_t heat_cost total free_sensible reaction_plus_power').split()
    with (HERE/'heated.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,names,lineterminator='\n')
        writer.writeheader()
        for tag,c,r,h,rate in cases():
            status,i,x=repeat(c,r,h,rate)
            if x:
                x.update(price(c,r,h,x))
            row=dict(tag=tag,bar=r.bar,void=r.void,gamma=rate,feed_water=c.water,
                     hold=h.hold,dt=h.dt,status=status,cycles=i,**x)
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
            f.flush()


if __name__=='__main__':
    main()
