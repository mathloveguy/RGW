"""How many years must 210,000 cycles really buy? No terminal credit or service-life warranty."""
from common import write, read, OWN, TARGET, ANNUAL, HOURS
from lifetime import cost
from math import log

PERIOD=1780.
RATE=HOURS*3600/PERIOD


def run():
    for line in read('complete'):
        x={k:float(v) for k,v in line.items()}
        baseline=x['subtotal']
        kg=x['kg']
        a=cost(kg,PERIOD,210000)
        assert abs(a[2]+a[3]-x['media'])<1.e-8
        fixed=baseline-x['media']
        def value(years):
            return fixed+sum(cost(kg,PERIOD,210000,calendar=years)[-2:])
        service,n,first,renew=cost(kg,PERIOD,210000,calendar=30.)
        new=value(30)
        lo,hi=10.,service
        if new<=TARGET:
            for _ in range(35):
                mid=(lo+hi)/2
                if value(mid)<=TARGET:
                    hi=mid
                else:
                    lo=mid
        yield dict(throttle=x['throttle'],retention=x['retention'],void=x['void'],
            cells=x['cells'],fraction=x['reserve'],years=service,hours=service*HOURS,
            paid_cycles=round(service*RATE),renewals=n,first=first,later=renew,cap_10y=baseline,
            at_210k=new,also_cycle_shell=x['shell_210k']+new-baseline,
            reference_prices=x['base_prices']+new-baseline,
            years_needed=hi if new<=TARGET else None,cycles_needed=hi*RATE if new<=TARGET else None,
            media_USD_kg=(TARGET-fixed)*6/(first+renew),
            thermal_USD_kWK=150+(TARGET-new)/(x['UA']*OWN),room_USD=(TARGET-new)/OWN)


if __name__=='__main__':
    write('calendar',run())
