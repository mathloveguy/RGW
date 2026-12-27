"""Add NETL B6 operating-cost transfers to test the unpriced balance. See COST.md."""
from dataclasses import replace
from cost import (LOW, CCF, ANNUAL, ANNUITY, FLOW, STEAM, HEAT, ELEC, TARGET,
                  U_HIGH, RECOVERY, WACC, charge, pressure)
from staged import MASS, best
from drying import C, SPEC, sheet

# B6 Exhibits 5-53 to 5-58. Reprice overheads on this design, not per B6 boiler tonne.
LABOR = 1066625*1.25/ANNUAL
RATIO = (11089624+3548680*1.25+5323019)/671212000
AUX = (674328+581474)/ANNUAL + (1310+690)*ELEC/FLOW
EXTRA = RATIO/CCF
MODULE = 50.                 # installed USD/m2, hypothetical
RENEW = 10.                  # USD/m2 replaced every five years, hypothetical
MEMBRANE = RENEW*RECOVERY*sum((1+WACC)**-j for j in range(5,30,5))/ANNUAL


def test(n=5, bar=25, temp=20., z=.03, s=SPEC, gpu=10000, selectivity=3000, **kw):
    area, leak, _ = sheet(temp,z,gpu=gpu,selectivity=selectivity)
    limits = dict(z=z,dry_feed=True,leak=leak,**kw)
    # Retain the design selected before adding operations. No credit for lost capture.
    x = best(n,bar,s=s,gamma=143.1,kinetics=True,**limits)
    if x is None:
        return None
    p = pressure(bar,s)
    hx = (x['rec']+x['heater']+x['cooler'])*s.unit*s.install*ANNUITY
    a = dict(**p, **charge(x['seconds']*MASS,s), heat=HEAT*max(0.,x['heat']-STEAM),
             thermal=hx, membrane=MODULE*area*ANNUITY)
    assert abs(sum(a.values())-x['total']-a['membrane']) < 1e-8
    subtotal = sum(a.values())
    equip = sum(a[k] for k in ('compression','dryer','thermal','membrane'))
    a.update(membrane_renewal=area*MEMBRANE, operators=LABOR, maintenance_tax=equip*EXTRA)
    operating = sum(a.values())
    return dict(a, bar=bar, stages=n, cuts=x['cuts'], recovery=x['r'], duration=x['seconds'],
                cycles=s.life*8760*.85*3600/x['seconds'], heat_GJ_t=x['heat'], mean_H=x['h'],
                area_m2=area, front_capture=C/(.3075-leak), subtotal=subtotal,
                with_labor_and_maintenance=operating, quarter_cooling=operating+.25*AUX,
                half_cooling=operating+.50*AUX, remaining=TARGET-operating)


def cases():
    yield 'hypothesis', {}
    yield 'observed_HX_proxy', dict(s=replace(SPEC,u=U_HIGH))
    yield 'two_year_lots', dict(s=replace(SPEC,life=2))
    yield 'thirty_dollar_solid', dict(s=replace(SPEC,solid=30.))
    yield 'pressure_package', dict(s=replace(SPEC,compressor=1087,package=3))
    yield 'thermal_mass', dict(cp=2.46)
    yield 'gas_return_5pct', dict(void=.10625)
    yield 'ideal_fugacity', dict(ideal=True)
    yield 'larger_step_margin', dict(drive=.6)
    yield 'one_zone', dict(n=1)
    yield 'four_zones', dict(n=4)
    yield 'six_zones', dict(n=6)
    yield 'slower_membrane', dict(gpu=3395)
    yield '25C_sink', dict(temp=25,z=.05)
    yield '30C_sink', dict(temp=30,z=.05)
    yield 'combined', dict(cp=2.46,void=.10625,temp=25,z=.05,
                           s=replace(LOW,compressor=1087,package=3))


if __name__ == '__main__':
    print('Labor, equipment factor/year, cooling transfer', LABOR,RATIO,AUX)
    print(test())
    for label, spec in cases():
        x = test(**spec)
        print(label, *(round(x[k],4) for k in ('subtotal','with_labor_and_maintenance','half_cooling')))
