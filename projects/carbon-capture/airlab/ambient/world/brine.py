"""Chronological KCl water inventory, independent of the condensing branches."""
from math import log
from weather_io import R, MW, sat, X
from fibre import RATE, POWER, WATER, AREA_MASS

ACTIVITY=(.886,.877,.868,.859,.851,.843,.836,.830,.823,.817,.812)
SALT_COST=.3475

def aw(c):
    assert 0.<=c<=50.
    i=min(9,int(c/5))
    return ACTIVITY[i]+(ACTIVITY[i+1]-ACTIVITY[i])*(c/5-i)

def recharge(h):
    # Pass 30 m3 of outdoor air per hour per kg of resin through a separate contactor.
    if not (5<=h.c<=45) or h.rh < aw(h.c)+.03:
        return 0.
    vap=h.rh*h.ps
    dry=30.*(h.p-vap)/(R*h.k)
    w=vap/(h.p-vap)
    cp=.0291+.0336*w
    lo,hi=0.,min(w,(50.-h.c)*cp/45.)
    for _ in range(23):
        b=.5*(lo+hi)
        c=h.c+45.*b/cp
        if h.p*(w-b)/(1+w-b) > aw(c)*sat(c+273.15):
            lo=b
        else:
            hi=b
    return .5*dry*lo

def pinch(h):
    """Maximum brine-to-resin temperature difference while still supplying water vapor."""
    lo,hi=h.c-8.,h.c
    for _ in range(26):
        t=.5*(lo+hi)
        if aw(t)*sat(t+273.15)<.8*h.ps:
            lo=t
        else:
            hi=t
    return h.c-hi

def bank(a,events,available,capacity=14.,fan_dp=2.,price=POWER,value=WATER):
    # Reservoir holds water in addition to a 20% heel, with excess salt assumed.
    cost=1.2*capacity*MW*.60*SALT_COST + .20*capacity*MW*value/1000
    used=stock=volume=co2_flow=0.
    peak_ua=purge=0.
    active=0
    needs_air_removal=False
    purity=1.
    for h,b,event in zip(a,available,events):
        if event is not None:
            take=min(stock,event['charge_water'])
            if take:
                active+=1
                if needs_air_removal:
                    # 1 L/kg extra air volume, residual inert at 0.50 kPa.
                    s=500./h.p
                    purge+=.001*h.p*(1.-s+s*log(s))/.5/3.6e6
                    needs_air_removal=False
                y=event['released_C']
                purity=min(purity, y/(y/event['purity']+.001*500./(R*h.k)))
                peak_ua=max(peak_ua,44.e3*take/(3600*pinch(h)))
            used+=take
            stock-=take
        elif b>0. and stock<capacity:
            # Decline recharge when even full eventual use would not repay fan power.
            if value*b*MW/1000 <= price*30.*fan_dp/(.65*3.6e9):
                continue
            vol=30.*min(1.,(capacity-stock)/b)
            volume+=vol
            needs_air_removal=True
            co2_flow+=vol*X*(h.p-h.rh*h.ps)/(R*h.k)
            stock=min(capacity,stock+b)
    assert abs(used+stock) <= sum(available)+1.e-6
    water=used*MW/1000
    power=volume*fan_dp/(.65*3.6e6)
    net=water*value-(power+purge)*price/1000-RATE*cost
    return dict(cap_mol_kg=capacity, fan_Pa=fan_dp, water_USD_m3=value, draws=active,
                useful_mol=used, end_mol=stock, turnovers=used/capacity, inlet_m3=volume,
                added_inlet_CO2_mol=co2_flow, salt_and_heel_USD=cost, fan_kWh=power, purge_kWh=purge,
                purity_if_saline_draw=purity if active else None,
                water_saved_m3=water, net_USD_kg_y=net, hardware_room_USD_kg=net/RATE,
                hardware_room_USD_feed_m2=net/RATE*AREA_MASS, matched_UA_W_K_kg=peak_ua)
