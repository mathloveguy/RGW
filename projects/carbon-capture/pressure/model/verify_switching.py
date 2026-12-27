"""Focused checks against hand calculations and the saved outputs."""
import csv
from math import isclose, pi
from pathlib import Path
from switching import (ANNUAL, FIXED, REFERENCE_VOLUME, PERIOD, service, switching,
                       relaxed, renewal, WACC, CRF)
from flow_check import flow
from header_use import header
from thermal_paths import utility
from pressure_path import read_data, timed_cost


def close(a,b,rtol=1.e-7):
    assert isclose(float(a),float(b),rel_tol=rtol,abs_tol=1.e-8),(a,b)


def results(name):
    with (Path(__file__).resolve().parents[1]/'results'/name).open() as file:
        return list(csv.DictReader(file))


def verify():
    base=switching(REFERENCE_VOLUME,66,2)
    assert (base['units'],base['count'],base['ads'],base['des'])==(24,168,9,6)
    valves=24*(2*16804+2*11784+725+2*3478)*558.306/453
    drives=168*7000*308.903/339.778
    close((valves+drives)*1.18*1.48*1.10,base['installed'])
    close(base['installed']*FIXED+.009941513,base['usd_t'])
    a=results('switching.csv')
    row=next(x for x in a if x['basis']=='lean' and x['test']=='size'
             and x['units']=='24' and x['bar']=='66')
    close(row['usd_t'],base['usd_t'])
    assert base['replacements']==0
    for times in (1,8,48):
        interval=1.e6*PERIOD/(7446*3600*times)
        direct=sum((1+WACC)**(-j*interval) for j in range(1,100)
                   if j*interval<30)
        close(CRF*direct,renewal(1.e6/interval,1.e6))
    close(results('service.csv')[0]['service_case'],next(service())['service_case'])
    close(results('relaxed.csv')[8]['usd_t'],relaxed()['usd_t'])
    for price in ('fob','lean','utility'):
        for loss in (0.,.5,1.):
            bound=relaxed(price,600,loss)['usd_t']
            for n in (8,12,16,24,36,48):
                for v in (15.,30.,60.,90.):
                    assert bound<=switching(REFERENCE_VOLUME,66,0,price,n,loss=loss,vmax=v)['usd_t']
    # Constant-flow isothermal packed-bed control.
    z=flow(case='small')
    v=45.8653/9/(pi*z['diameter']**2/4)
    e=.68
    dp=.000525
    calc=z['length']*(150*15.e-6*(1-e)**2*v/(e**3*dp**2)+
                      1.75*(1-e)*1.11679*v*v/(e**3*dp))
    close(calc,z['z_pa'])
    r=flow(mode='radial')
    close(r['z_pa'],flow(mode='radial',cells=8192)['z_pa'],2.e-5)
    close(r['extra_gas_mol_kg'],.45635333)
    row=next(x for x in results('flow.csv') if x['mode']=='radial' and
             x['aspect']=='3.0' and x['case']=='linear' and x['plenum_v']=='30.0')
    close(row['mean_total_excess_fan_t'],r['mean_total_excess_fan_t'])
    assert header(25,4.)['status']=='no_time'
    close(header(8)['usd_t'],results('header_use.csv')[3]['usd_t'])
    close(header(8,4.)['usd_t'],.95047779)
    u=utility()
    close(u['water_m3_s']*995*(134.09-125.73),u['duty_kW'])
    close(u['duty_kW'],u['steam_kg_s']*2110.6)
    close(u['usd_t'],1.21840108)
    opt=results('thermal_minima.csv')[-1]
    close(utility(2.59,3.,200)['usd_t'],opt['usd_t'])
    assert not utility(2.60,3.,200)['contact_ok']
    schedules=read_data()
    assert timed_cost(schedules[0],2,.5)['status']=='no_time'
    close(timed_cost(schedules[0],4,0.)['usd_t'],4.07866553)
    close(timed_cost(schedules[3],4,.5)['usd_t'],3.03474880)
    close(timed_cost(schedules[0],2,0.)['usd_t'],results('contact_costs.csv')[0]['usd_t'])
    close(ANNUAL,1181467*.95*.85)
    print('Switching, duty, renewal, pressure drop and header checks passed.')


if __name__=='__main__':
    verify()
