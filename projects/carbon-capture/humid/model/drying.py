"""Equal-pressure, countercurrent membrane with a dry CO2-depleted exhaust sweep."""
from dataclasses import replace
from staged import CO2, H2O, K, LOW, TARGET, best, saturation, ANNUITY

GPU = 1e-6/22414*1e4/(101325/76)  # cm3(STP) per cm2 s cmHg to mol/(m2 s Pa)
D = 1-H2O
C = .95*CO2
S = D-C
SPEC = replace(LOW, life=10, u=LOW.u*(LOW.install*LOW.unit)/500)


def sheet(temp, z, divisions=4096, gpu=10000, selectivity=3000):
    """Countercurrent water/CO2 transfer with an impermeable inert and no pressure drop."""
    p = min(H2O, saturation(273.15+temp))
    start = p*D/(1-p)
    final = z*C
    transfer = start-final
    if transfer <= 0 or transfer/(S+transfer) >= p:
        return None
    # Integrate backwards from the wet end. Feed less sweep CO2 equals product C
    # at every section. The corresponding water difference is final = z*C.
    def local(x, leak):
        wet, dry = D+final+x-leak, S+x-leak
        water_drop = (final+x)/wet-x/dry
        co2_drop = (CO2-leak)/wet-(CO2-C-leak)/dry
        if min(water_drop,co2_drop,CO2-C-leak) <= 0:
            raise ValueError('Pinch or CO2 crossover exceeds all available slip')
        return 1/water_drop, co2_drop/(water_drop*selectivity)
    dx = transfer/divisions
    area = leak = 0.
    for i in range(divisions):
        x = transfer-i*dx
        increment = local(x,leak)[1]
        size, flow = local(x-dx/2,leak+dx*increment/2)
        area += size*dx
        leak += flow*dx
    assert CO2-leak > C
    return area*K/C/(1e5*gpu*GPU), leak, transfer


def temperature(p):
    lo,hi = 273.16,333.15
    for _ in range(60):
        t = (lo+hi)/2
        if saturation(t) > p:
            hi = t
        else:
            lo = t
    return t-273.15


def conditioned_cost(t, z, gpu=10000, selectivity=3000, module=50., n=5):
    item = sheet(t,z,gpu=gpu,selectivity=selectivity)
    if item is None:
        return None
    area,leak,transfer = item
    design = best(n,25,SPEC,reserve=1,gamma=143.1,kinetics=True,z=z,dry_feed=True,leak=leak)
    reactor = C/(CO2-leak)
    assert abs(reactor*(CO2-leak)/CO2-.95)<1e-12
    room = TARGET-1-design['total']
    return dict(temp=t,z=z,area_m2=area,water_mol_s=K*transfer/C,leak_pct=100*leak/CO2,
                capture_pct=100*reactor, duty=design['heat'], base=design['total']+1,
                ceiling=room/ANNUITY/area, with_membrane=design['total']+1+area*module*ANNUITY)


if __name__ == '__main__':
    z = .03
    print('condensation only C',temperature(z*C/(D+z*C)))
    print('passive pinch C',temperature(z/(1+z)), 'raw minimum z',H2O/D)
    print('GPU', GPU)
    for z in (.03,.05):
        for t in (15,20,22,23,25,30,40):
            row = conditioned_cost(t,z)
            if row:
                area,leak,_ = sheet(t,z,8192)
                assert abs(area/row['area_m2']-1)<1e-6
                assert abs(100*leak/CO2-row['leak_pct'])<1e-6
                print(*[round(v,5) for v in row.values()])
