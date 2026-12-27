"""Annual duty on a fixed contactor. Use measured hours only as weather weights."""
from collections import Counter
import csv
from functools import lru_cache
from math import expm1
from model import HERE, TOWER, POWER_CW, FLOW, OWN, circuits, HOURS
from utilities import chilling

RANGE = 100/9
RISES = tuple(i/2 for i in range(3,23))+(RANGE,)


@lru_cache(None)
def hours(site, year, schedule):
    """Even operation or a favorable choice of the coolest 7,446 observed hours."""
    values = []
    station = {'MI':'USW00094849','IN':'USW00093819'}[site]
    with (HERE.parent/'weather'/'wet_bulb.csv').open() as f:
        for row in csv.DictReader(f):
            if row['station']==station and int(row['year'])==year:
                values.extend([float(row['wet_C'])]*int(row['hours']))
    assert len(values)>=HOURS
    assert schedule in ('even','coolest')
    if schedule=='coolest':
        values = sorted(values)[:int(HOURS)]
    return Counter(max(15.6,t+4.8) for t in values)


@lru_cache(None)
def weather(water,precool=20.):
    condense = max(35.,water+RANGE+4.)
    raw = max(0.,chilling(precool)-chilling(min(30.,water+4.4)))*FLOW/.0036
    def kw(t):
        return 3*(condense-t)/(273.15+t)
    return condense,raw,kw(precool-5.),kw(20.6)


def seasonal(x,duty,y,site='MI',year=2024,schedule='even',capital=0.):
    """Given a water valve size, choose each hour's pump vs chiller trade.

    With capital>0 this prices the resulting peak after energy dispatch. The
    control policy need not minimize the combined objective at that price.
    """
    count = hours(site,year,schedule)
    n = sum(count.values())
    reaction = y['reaction_kW']
    peak = max(reaction,x.cold_slots*y['cold_kW'])  # Include the mean cost of heel return.
    other = y['rejected_GJ']*FLOW/.0036-reaction-y['pump_kW']
    base = y['subtotal']+y['peak_premium']-y['pump_kW']*POWER_CW/FLOW-y['fluid_switch']
    best = None
    # Descending order admits one more valve flow on each pass. Keep the
    # best allowed setting separately for every observed wet-bulb bin.
    records = [(w,h,*weather(w,duty.precool)) for w,h in count.items()]
    least = [None]*len(records)
    for rise in reversed(RISES):
        max_inlet = x.adsorb+rise/expm1(-rise/y['cold_lmtd'])
        ev = max_inlet-5
        pump = max(0.,reaction*(9.80665*duty.head*.3048/(4180*rise*.80)-1310*.0036/TOWER))
        switch = circuits(y['cold_kW'],1.,y['cold_kW']/y['steam_kW'],rise,duty.head,x.beds)[0]
        kw = pump_total = chiller_peak = pick = 0.
        for j,(water,h,cond,raw,w1,w2) in enumerate(records):
            scale = min(1.,max(0.,(water-max_inlet)/rise))
            aux = max(0.,other-raw)*max(0.,water-25.6)/RANGE
            chill = raw*w1+aux*w2+reaction*scale*3*(cond-ev)/(273.15+ev)
            row = (pump+chill,raw+aux+peak*scale,pump,rise)
            if least[j] is None or row<least[j]:
                least[j] = row
            cost,demand,lift,r = least[j]
            kw += cost*h
            pump_total += lift*h
            chiller_peak = max(chiller_peak,demand)
            pick += h*r
        subtotal = base+switch+POWER_CW*kw/n/FLOW
        total = subtotal+chiller_peak*capital*OWN
        if not best or total<best['priced']:
            best = dict(priced=total,operating_case=subtotal,minimum_rise=rise,
                        average_rise=pick/n,water_steam=switch,
                        pump_average_kW=pump_total/n,chill_average_kW=(kw-pump_total)/n,
                        chill_peak_MW=chiller_peak/1000,
                        max_usd_kW=(5.84-subtotal)/(chiller_peak*OWN) if chiller_peak else None)
    return best
