"""Compare costs and physical conditions without awarding a technology pass."""
import argparse
import csv
from math import sqrt
from model import HERE,OWN,HEAT,STEAM,LIMIT,write
from financed import BUNDLE,LINKS
from foil import K,USD_KG,RHO


def table(prefix):
    def get(file):
        with (HERE/(prefix+file+'.csv')).open() as f:
            return list(csv.DictReader(f))
    trace = {r['case']:r for r in get('closure')}
    controls = {r['case']:r for r in get('hybrid')
                if int(r['levels'])==6 and float(r['delay_error'])==.01}
    shapes = {r['case']:r for r in get('pore_budget')}
    for row in get('package'):
        name = row['case']
        shape = shapes[name]
        s = {k:float(v) for k,v in row.items() if k not in ('case','schedule')}
        timed = name in trace
        cash = float(trace[name]['increment']) if timed else 0.
        net = float(trace[name]['net']) if timed else s['varying_net']
        valid = int(bool(s['pass_timed']) and net>=.95)
        aimed = name in controls
        blended = float(controls[name]['subtotal'])+cash if aimed else None
        h = s['hot_duty']
        b = s['raw_duty']
        headroom = (5.84-blended)/OWN if aimed else None
        feasible = aimed and blended<=5.84 and valid
        if feasible:
            capacity = min(LIMIT,max(h,STEAM)+(5.84-blended)/HEAT)
            overlap = max(0.,min(1.,(capacity-h)/b)) if b else 1.
        else:
            overlap = None
        count = BUNDLE.get(name,1)
        shared = count>1
        area = s['support_m2']/count
        gamma = s['installed_UA']*1000/s['kg']
        depth = float(shape['current_depth_um'])
        reach = depth*1e-6*count*(1+s['void'])
        # Reserve half of the extra 5% temperature difference for each path.
        kmin = gamma*1000*reach**2/(2*.025)
        density = s['installed_UA']*1000/area
        pitch = sqrt(2*.025*K*6e-6/density)
        installed = s['thermal']/OWN
        metal = RHO*area*6.e-6*USD_KG
        if name=='deep' and kmin>.10:
            raise ValueError('through-stack conductivity outside design limit')
        yield dict(case=name,schedule=row['schedule'],cost_before_blending=s['adjusted_USD_t'],
                   geometry_and_cycle=valid,net=net,both_films=int(timed),film_add=cash,
                   linked_pores=int(name in LINKS),diffusivity=LINKS[name][1] if name in LINKS else None,
                   six_splits=int(aimed),subtotal=blended,percent=100*blended/116.8 if aimed else None,
                   headroom=headroom,maximum_shared_heat=overlap,
                   same_heat_cost=blended+s['same_heat_charge'] if aimed else None,
                   same_heat_direct=int(h+b<=LIMIT),tower=blended+s['tower_floor'] if aimed else None,
                   reference_equipment=blended+s['price_stress'] if aimed else None,
                   depth_um=depth,depths_per_side=count if name in LINKS else None,
                   support_m2=area if name in LINKS else None,
                   foil_USD=metal if name in LINKS else None,
                   nominal_stack_um=reach*1e6 if shared else None,k_min=kmin if shared else None,
                   foil_run_mm=pitch*1000 if shared else None,
                   contact_km=area/(2*pitch*1000) if shared else None,
                   max_USD_m=(installed-metal)*2*pitch/area if shared else None)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    a=cli.parse_args()
    write(a.prefix+'decision.csv',table(a.prefix))
