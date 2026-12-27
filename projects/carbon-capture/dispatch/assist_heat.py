"""Countercurrent raw gas assist. Recompute sensible time on a fixed column."""
import argparse
import csv
from math import log1p
from annual import seasonal
from model import (HERE, LIMIT, FLOW, OWN, STEAM, HEAT, VARIABLE_CW, POWER_CW, write)
from inlet import CP, VOLUME
from reproduce import parse
from tune_dispatch import CASES


def inverse_lmtd(start,change):
    return log1p(change/start)/change if abs(change)>1e-9 else 1/start


def profile(x,duty,y,legs,cut,d1,d2):
    """Meet in two zones starting from the hot end. d1,d2 are gas drops (K)."""
    c = 1.5*(1+duty.ballast)
    capacity = c*y['kg']/x.period
    idle = y['free_s']*.001*x.gamma/c
    span = 145-x.adsorb
    cold = y['cold_lmtd']
    a,b = CP*d1/capacity, CP*d2/capacity
    end_gap = 160-d1-d2-x.adsorb
    if end_gap<5:
        return None

    def need(s):
        first,second = cut*(span-s),(1-cut)*(span-s)
        # The lean-solid approach widens by exactly the gas contribution.
        rec = ((first-a)*inverse_lmtd(s,a)+(second-b)*inverse_lmtd(s+a,b))
        top = 15+s
        mid = top+first-d1
        if mid<=0:
            return None
        gas = a*inverse_lmtd(top,mid-top)+b*inverse_lmtd(mid,end_gap-mid)
        trim = log1p(s/6.04)+log1p((s+a+b)/cold)
        return legs*rec+trim+3*gas,mid,gas*capacity,rec*capacity,trim*capacity

    lo,hi = 0.,min(span-a/cut,span-b/(1-cut),span)
    if hi<=0:
        return None
    last = need(hi)
    if not last or last[0]>idle:
        return None
    # Increasing the steam span shortens both recuperator zones and widens
    # every pinch. Force 5 K also at the junction, where time may be slack.
    for _ in range(32):
        s = (lo+hi)/2
        z = need(s)
        if not z or z[0]>idle or z[1]<5:
            lo = s
        else:
            hi = s
    z = need(hi)
    if z[1]<5 or z[0]>idle+1.e-7:
        return None
    kW = y['reaction_kW']+capacity*hi
    return dict(steam_span=hi,gas_GJ=(d1+d2)*CP*.0036/FLOW,hot_GJ=kW*.0036/FLOW,
                approach=min(z[1],15+hi,end_gap),gas_UA=z[2],rec_UA=z[3],trim_UA=z[4],
                time_used=z[0]*c*1000/x.gamma)


def reprice(y,result,usd,drop):
    # Diverted raw heat is already counted once at the plant boundary.
    old,new = y['required_GJ'],result['hot_GJ']
    fan = VOLUME*drop/(.7*1000*FLOW) if result['gas_GJ']>0 else 0.
    gas_cost = result['gas_UA']*usd*OWN
    z = y.copy()
    z['rejected_GJ'] += new-old+.0036*fan
    z['subtotal'] += (HEAT*(max(0.,new-STEAM)-max(0.,old-STEAM))+
                      VARIABLE_CW*(new-old)+gas_cost+fan*POWER_CW)
    z['required_GJ'] = new
    return z


def best(x,duty,y,legs,usd,drop,uniform=False):
    winner = None
    for cut in ((.5,) if uniform else (.1,.2,.3,.4,.5,.7)):
        for total in range(0,111,5):
            for d1 in ([total*cut] if uniform else range(0,total+1,5)):
                r = profile(x,duty,y,legs,cut,d1,total-d1)
                if not r:
                    continue
                z = reprice(y,r,usd,drop)
                if not total:
                    reference = z['subtotal']+z['peak_premium']
                cost = z['subtotal']+z['peak_premium']
                if not winner or cost<winner['peak_total']:
                    winner = dict(legs=legs,usd_per_UA=usd,extra_Pa=drop,
                                  mode='uniform' if uniform else 'two zones',cut=cut,
                                  d1=d1,d2=total-d1,**r,unassisted=reference,
                                  peak_total=cost,saving=reference-cost)
    return winner


def study(rows):
    for row in rows:
        name = row['case']
        x = parse(row)
        duty = CASES[name][2]
        y = {k:float(v) for k,v in row.items() if k!='case'}
        for legs in (2,4):
            for usd,drop,uniform in ((6000,500,False),(2062,250,True),(2062,250,False)):
                r = best(x,duty,y,legs,usd,drop,uniform)
                z = reprice(y,r,usd,drop)
                warm = seasonal(x,duty,z)['priced']
                cool = seasonal(x,duty,z,schedule='coolest')['priced']
                # Overlap replaces host heat. Actual heat through the capture
                # boundary is unchanged. Only the purchased share increases.
                actual = max(0.,r['hot_GJ']-STEAM)
                gross = r['hot_GJ']+r['gas_GJ']
                exposure = HEAT*(max(0.,gross-STEAM)-actual)
                room = (5.84-r['peak_total'])/HEAT
                allowed = (max(0.,STEAM-r['hot_GJ'])+room) if room>=0 else 0.
                share = min(1.,allowed/r['gas_GJ']) if r['gas_GJ'] else None
                yield dict(case=name,**r,even_MI_2024=warm,coolest_MI_2024=cool,
                           full_overlap=r['peak_total']+exposure,max_overlap_cost_only=share,
                           overlap_heat_GJ=gross,overlap_direct_ok=int(gross<=LIMIT),
                           valid=int(y['net']>=.95 and y['drop_bar']<=1 and
                                     y['inert_ppm']<=300 and r['hot_GJ']<=LIMIT))


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prefix',default='')
    args = ap.parse_args()
    with (HERE/(args.prefix+'columns.csv')).open() as f:
        write(args.prefix+'cascade.csv',study(csv.DictReader(f)))
