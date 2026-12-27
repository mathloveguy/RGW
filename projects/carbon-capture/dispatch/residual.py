"""Can the gas left after preheating replace the extra fuel? Fixed cool-hour duties."""
import csv
from dataclasses import replace
from pathlib import Path
import argparse
from model import HERE, HEAT, STEAM, OWN, ELEC, FLOW, VARIABLE_CW, load, write
from compact import spec, PORE
from reproduce import parse
from integrated import evaluate_joint
from allocate_heat import solutions
from assist_heat import reprice, CP, VOLUME
from model import POWER_CW, LIMIT
from math import expm1, log
from financed import calendar


def cascade(y,temp,profile,opts):
    # Keep delivery and cooling hardware fixed. At these temperatures a
    # marginal change in tower rejection leaves auxiliary chilling unchanged.
    assert max(calendar('coolest'))<=25.6
    rate = CP*.0036/FLOW
    power = ELEC/.0036
    def original(r):
        return reprice(y,r,2062,250)['subtotal']
    base = temp-original(profile)
    for r in opts:
        hot = 145.-r['steam_span']+273.15
        source = 160.-r['drop']+273.15
        maximum = max(0.,r['hot_GJ']-STEAM)
        # Solve for the point where the marginal work cancels the avoided
        # heat and cooling costs. Give the pump a cooling credit on all Q.
        cutoff = max(313.15,hot*(1-(HEAT+VARIABLE_CW)/power))
        q = min(maximum,max(0.,rate*hot*log(source/cutoff)))
        absorbed = -rate*source*expm1(-q/(rate*hot))
        downstream = source-absorbed/rate
        assert downstream>=313.15-1.e-8
        work = q-absorbed
        price = base+original(r)-q*(HEAT+VARIABLE_CW)+work*power
        yield dict(cascade_price=price,drop_K=r['drop'],sink_C=hot-273.15,
                   downstream_C=downstream-273.15,pump_heat_GJ_t=q,
                   pump_kWh_t=work/.0036,gas_heat_GJ_t=maximum-q)



def lift(y,temp,profile,opts,eff,approach):
    # No export of work from hotter gas. Buy one gas-side fan allowance
    # even if all the original raw-gas preheater area is removed.
    rate = CP*.0036/FLOW
    power = ELEC/.0036
    a = eff*(418.15+approach)
    b = 418.15+2*approach-a
    cutoff = max(313.15,b+a*(1-(HEAT+VARIABLE_CW)/(power+VARIABLE_CW)))
    base = temp-reprice(y,profile,2062,250)['subtotal']
    for r in opts:
        maximum = max(0.,r['hot_GJ']-STEAM)
        source = 433.15-r['drop']
        cost = base+reprice(y,r,2062,250)['subtotal']
        if r['hot_GJ']<=LIMIT:
            yield cost,r['drop'],0.,0.,0.,maximum
        direct = min(maximum,rate*max(0.,source-a-b))
        source -= direct/rate
        q = min(maximum-direct,rate*a*log(max(1.,(source-b)/(cutoff-b))))
        absorbed = -rate*(source-b)*expm1(-q/(rate*a))
        work = q-absorbed
        assert -1.e-9<=work<=q+1.e-9 and source-absorbed/rate>=313.15-1.e-8
        if r['hot_GJ']-q-direct>LIMIT or q+direct==0:
            continue
        if r['drop']==0:
            cost += VOLUME*250/(.7*1000*FLOW)*POWER_CW
        price = cost-HEAT*(direct+q)-VARIABLE_CW*(direct+absorbed)+work*power
        yield price,r['drop'],direct,q,work/.0036,maximum-direct-q


def row(name):
    with (HERE/(name+'_input.csv')).open() as stream:
        p = next(csv.DictReader(stream))
    with (HERE/(name+'.csv')).open() as stream:
        best = min((z for z in csv.DictReader(stream) if z['pass_model']=='1' and float(z['stagnant'])==0),
                   key=lambda z:float(z['total']))
    x = parse(p)
    duty = spec(int(p['zones'])-1,float(p['bore_L_kg']),float(p['length_um']),
                float(p['void']),float(p['margin']),int(p['ppm']),float(p['link_velocity']),
                name=='ends',float(p.get('pore',PORE)))
    if 'cuts' in p:
        duty = replace(duty,cuts=tuple(map(int,p['cuts'].split())))
    duty = replace(duty,cold_steps=960)
    _,y,_ = evaluate_joint('shift',x,duty,1,20)
    opts = list(solutions(x,y,2,ballast=duty.ballast))
    profile = min(opts,key=lambda z:reprice(y,z,2062,250)['subtotal'])
    assert abs(float(best['hot_GJ'])-profile['hot_GJ']) < 1.e-7
    # Grant every unit of supplemental heat the lowest final trim temperature.
    hot = 145.-profile['steam_span']+273.15
    source = 160.-profile['drop']+273.15
    fraction = max(0.,1.-source/hot)
    amount = max(0.,profile['hot_GJ']-STEAM)
    temp = float(best['total'])
    # Up to one GJ of wet cooling can disappear per GJ delivered to the bed.
    # Ignore finite-source cooling, approach, hardware, and amortization.
    limit = temp-amount*(HEAT+VARIABLE_CW)
    minimum = min(temp,limit+amount*fraction*ELEC/.0036)
    free = temp-amount*HEAT
    required = max(0.,temp-5.84)/HEAT
    choice = min(cascade(y,temp,profile,opts),key=lambda r:r['cascade_price'])
    limits = {}
    for mode,eff,gap in [('ideal',1.,0.),('approach',1.,5.),('half',.5,5.)]:
        value = min(lift(y,temp,profile,opts,eff,gap))
        keys = ['USD_t','drop_K','direct_GJ_t','pumped_GJ_t','kWh_t','fuel_GJ_t']
        limits.update({mode+'_'+k:v for k,v in zip(keys,value)})
    return dict(case=name,profiles=len(opts),**choice,**limits,original=temp,gas_drop_K=profile['drop'],residual_C=source-273.15,
                low_sink_C=hot-273.15,extra_GJ_t=amount,extra_MW=amount*FLOW/3.6,
                required_MW_if_free=required*FLOW/3.6,full_free_price=free,
                room_if_free_USD=(5.84-free)/OWN,variable_cooling_credit=amount*VARIABLE_CW,
                power_fraction=fraction,minimum_USD_t=minimum,
                price_cap_USD_GJ=(5.84-free)/amount if amount else None,
                zero_work_with_cooling=limit)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib',type=Path)
    a = cli.parse_args()
    load(a.lib)
    write('residual.csv',(row(n) for n in ('compact','redistribute','trim','ends')))
