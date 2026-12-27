"""Close the priced thermal buffer, valve and compressor allowances. No feasibility guarantee."""
from math import pi
from common import read,write,OWN,ANNUAL,HOURS,TARGET
from switching import bank,UPLIFT,renewal,POWER,FLOW
from blowdown import VARIABLE
from cost import POWER as WORK
from vessel import CHEAP


def charges():
    for interval,y in enumerate(read('storage')):
        x={k:float(v) for k,v in y.items()}
        r={k:float(v) for k,v in read('pulse')[interval//2].items()}
        assert abs(x['subtotal']-r['total'])<1.e-8
        # Saturated steam density proxy. Use equal-sized independent inlet and exit branches.
        steam=(x['peak_MW']-x['avg_MW'])*1000/x['latent']
        package=bank(steam/2.50,2.50,300,'lean',30.,.5)
        branches=2
        frequency=HOURS*3600*r['units']/r['seconds']
        work=package[5]*pi/(.15*(r['seconds']/r['units'])*1000)
        install=branches*package[0]*UPLIFT
        reserve=branches*package[0]*renewal(frequency,1000000)/ANNUAL
        valves=install*OWN+reserve+branches*work*POWER/FLOW
        # Assume constant peak product drop for pricing. Linear interpolation on the verified table.
        extra=(WORK[65]-WORK[66])*VARIABLE*r['dp_bar']
        cost=x['with_buffer']+valves+extra
        # Pressure connections at the adsorber itself remain at the assumed 66 bar.
        mass=r['kg']
        unit=r['units']
        area=r['area']
        charge_room=(TARGET-cost)/OWN
        yield dict(throttle=r['throttle'],retention=r['retain'],void=r['void'],cells=r['m'],
          reserve=x['fraction'],yield_net=r['net'],kg=mass,swing=r['q'],UA=r['UA'],
          heat=r['service_GJ'],cycle_limit=210000,annual_cycles=HOURS*3600/r['seconds'],
          vessels=r['vessel'],thermal=r['UA']*150*OWN,media=r['mass_price'],
          media_renewal=r['media_renewal'],utility_switch=r['circuit'],before_storage=r['total'],
          storage=x['usd_t'],ports=branches*package[1],steam_m_s=package[7],
          steam_dp_bar=package[6]/1e5,storage_switch_USD=install,storage_replacements=reserve,
          storage_switch=valves,product_drop=r['dp_bar'],compression_allowance=extra,
          subtotal=cost,room_USD=charge_room,
          base_prices=cost+r['vessel']*(1/CHEAP-1)+r['UA']*150*OWN,
          equivalent_250mm_L_kg=.25*area*1000/mass,
          shell_210k=cost+r['vessel']/OWN*renewal(HOURS*3600/r['seconds'],210000)/ANNUAL)


if __name__=='__main__':
    write('complete',charges())
