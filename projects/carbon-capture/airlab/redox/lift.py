"""Reversible release-pressure bounds conditional on a specified isosteric lift."""
from math import exp, log
from traces import save
from device import C, T, R, BASE, PRICE

def limits(product_pa, hot_C, end, N, H=60700):
    hot=hot_C+273.15
    cold_pa=C*R*T
    delta=1/T-1/hot
    tail=(1-end+end*log(end))/(1-end)
    watt=BASE*R*T/3.6e6
    gap=log(product_pa/cold_pa)+tail/N
    minimum=watt*(gap-H*delta/R)
    pressure=cold_pa*exp(H*delta/R)
    return dict(product_Pa=product_pa,hot_C=hot_C,residual=end,max_Hill=N,
                cold_Pa=cold_pa,H_used_kJ_mol=H/1000,
                release_start_Pa_if_uniform_H=pressure,
                release_stop_Pa_if_uniform_H=pressure*end**(1/N),
                min_kWh_t=minimum,US_electricity_USD_t=PRICE*minimum,
                Korea_electricity_USD_t=.1275969*minimum,NM_electricity_USD_t=.0585*minimum,
                H_needed_if_power_gets_5_kJ_mol=R*(gap-5/PRICE/watt)/(1000*delta),
                required_extra_geometric_pressure_lift=exp(max(0,(minimum-5/PRICE)/watt)),
                H_needed_for_isobaric_stop_if_uniform_kJ_mol=R*(log(product_pa/cold_pa)-log(end)/N)/(1000*delta))

if __name__=='__main__':
    save('lift.csv',(limits(p,t,b,n) for p in (100000,95000) for t in (80,100)
                     for b in (.05,.2) for n in (1,2,float('inf'))))
