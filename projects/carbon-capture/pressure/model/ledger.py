"""Line-item price check of the nine-bed case at the 210k-only replacement interval."""
from common import read, write, OWN, ANNUAL, HOURS
from retune import reprice
from candidate import BASE
from qualified import DC
from lifetime import cost


def items():
    x={k:float(v) for k,v in read('pulse')[-1].items()}
    final=read('complete')[-1]
    assert x['m']==20 and x['throttle']==.7 and x['retain']==1.
    period=x['seconds']
    rate=x['kg']/period
    q=x['q']
    heat=x['average_MW']*1.e3/(rate*(q+DC*x['void']))
    y=reprice(period*(5/9+.0001),period*(2/9+.0001),period,9,q/2.42,heat,1.,30,.02)
    _,_,initial,rest=cost(x['kg'],period,210000,calendar=30.)
    total=0.
    for name,amount in [
        ('drying_membranes',y['membranes']),('compression_package_power',y['compression']),
        ('product_drop',float(final['compression_allowance'])),('labor',y['staff']),
        ('shared_cooling_fan',y['utility']),('added_pump',y['extra_pump']),
        ('purchased_heat',y['heat']),('thermal',y['hx']),('pressure_shell',y['vessel']),
        ('gas_switch',y['switch']+y['bore_cost']+x['added_gas']),
        ('coolant_steam_switch',x['circuit']),('buffer',float(final['storage'])),
        ('buffer_switch',float(final['storage_switch'])),('initial_active',initial),
        ('replacements',rest)]:
        total+=amount
        yield dict(item=name,usd_t=amount,annual_equivalent=amount*ANNUAL)
    assert abs(total-float(read('calendar')[-1]['at_210k']))<1e-7
    yield dict(item='total',usd_t=total,annual_equivalent=total*ANNUAL)


if __name__=='__main__':
    write('ledger',items())
