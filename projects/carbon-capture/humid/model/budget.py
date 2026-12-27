"""Joint price ceilings at fixed physical duty. A negative ceiling means no budget."""
import csv
from dataclasses import replace
from cost import HERE, ANNUITY, TARGET, charge
from burden import EXTRA
from drying import SPEC
from geometry import limits
from report import write


def results():
    with (HERE/'tandem.csv').open() as f:
        best=[r for r in csv.DictReader(f) if r['rank']=='including_cooling'
              and float(r['dz'])<.001 and float(r['t']) in (20.,30.)]
    for row in best:
        x={k:float(v) for k,v in row.items() if k not in ('rank','cuts')}
        area=limits(x,.56)['area_bound']
        for service in ('including_cooling','shared'):
            base=x[service]-x['thermal']*(1+EXTRA)-x['initial']-x['replacement']
            for life in (2,5,10,30):
                kg=sum(charge(x['inventory'],replace(SPEC,solid=1.,life=life)).values())
                for reserve in (0.,.25,.50):
                    room=TARGET-base-reserve
                    max_hx=(room-6*kg)/((1+EXTRA)*ANNUITY)
                    yield dict(t=x['t'],n=x['n'],bar=x['p'],cooling=service,life=life,
                        reserve=reserve,other=base,room=room,kg_price_factor=kg,
                        hx_price_factor=x['UA']*(1+EXTRA)*ANNUITY,UA=x['UA'],area=area,
                        max_hx_per_kW_K_at_6=max_hx/x['UA'],max_per_m2_at_6=max_hx/area,
                        max_solid_at_100=(room-100*x['UA']*(1+EXTRA)*ANNUITY)/kg,
                        max_solid_at_500=(room-500*x['UA']*(1+EXTRA)*ANNUITY)/kg)


if __name__=='__main__':
    write('budget.csv',results())
