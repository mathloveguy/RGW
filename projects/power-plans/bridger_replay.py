"""Reconstruct two 2024 Bridger dispatch examples and check against linear programs.
Requires NumPy and SciPy. Run with the path to bridger_hourly.csv.gz as argument.
"""
import csv
import gzip
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import brentq, linprog
from scipy.sparse import eye, hstack, vstack

WIND_MW, PV_MW, P, E, ETA = 751.445, 450., 600., 2400., .85


def profiles(filename):
    with gzip.open(filename, 'rt') as f:
        rows = list(csv.DictReader(f))
    fit = [r for r in rows if int(r['hour_mst'][:4]) <= 2023]
    obs = [r for r in rows if r['hour_mst'].startswith('2024')]
    hours = np.array([r['hour_mst'] for r in obs])
    assert np.array_equal(hours, np.arange('2024-01-01','2025-01-01',dtype='datetime64[h]').astype(str))
    def get(data, k):
        return np.array([float(r[k]) for r in data])
    def wind(v):
        return np.select([v<3, v<12, v<25], [0, .8*(v**3-27)/1701, .8], default=0.)
    def solar(i):
        return np.minimum(1., i/1000)
    v, i = (get(fit,k) for k in ('wind_100m_ms','ghi_wm2'))
    w = brentq(lambda x: np.mean(wind(x*v))-.39, 1.25, 1.40)
    s = brentq(lambda x: np.mean(solar(x*i))-.28, 1., 2.)
    print('scales from 2006-2023', w, s)
    load = .6667*(get(obs, 'n3_mwh')+get(obs, 'n4_mwh'))
    locwind = WIND_MW*wind(w*get(obs, 'wind_100m_ms'))
    locpv = PV_MW*solar(s*get(obs, 'ghi_wm2'))
    print('2024 GWh load wind PV',*[round(a.sum()/1000,5) for a in (load,locwind,locpv)])
    def match(key, target, limit):
        shape = np.maximum(get(obs, key), 0.)
        k = brentq(lambda x: np.sum(np.minimum(shape*x,limit))-target.sum(),0.,4., xtol=1e-14)
        out = np.minimum(k*shape,limit)
        assert abs(out.sum()-target.sum())<.001
        return out
    for key in ('Local', 'PACE','PACE_80pct'):
        if key == 'Local':
            a,b = locwind,locpv
        else:
            a = match('pace_wind_mw', locwind, WIND_MW*(.8 if key=='PACE_80pct' else 1.))
            b = match('pace_solar_mw', locpv, PV_MW)
        yield key,load-a-b


def lp(net,energy=False,green_charge=False):
    # Variables in each block are grid power, charging power, AC discharge,
    # state before charging, maximum grid power. Excess generation can spill.
    n=len(net)
    I=eye(n,format='csr')
    O=I*0
    U=I[np.roll(np.arange(n), -1)]
    z=np.zeros(n)
    one=np.ones(n)
    eq=hstack((O,-ETA*I,I,U-I,z[:,None]))
    le=vstack((hstack((-I,I,-I,O,z[:,None])),hstack((I,O,O,O,-one[:,None]))))
    obj=np.r_[one if energy else z, z,z,z, 0. if energy else 1.]
    # Restrict charging to renewable surpluses when minimizing energy or screening a clean-charging clause.
    if energy or green_charge:
        cbounds=[(0,min(P,max(-d,0))) for d in net]
        dbounds=[(0,min(P,max(d,0))) for d in net]
    else:
        cbounds=dbounds=[(0,P)]*n
    bounds=[(0,None)]*n+cbounds+dbounds+[(0,E)]*n+[(0,None)]
    result=linprog(obj,A_ub=le,b_ub=np.r_[-net,z],A_eq=eq,b_eq=z,bounds=bounds,method='highs')
    assert result.success,result.message
    grid,charge,dis,inventory=np.split(result.x[:-1],4)
    assert np.min(grid-charge+dis-net)>=-1e-6
    assert abs((inventory+ETA*charge-dis-np.roll(inventory,-1))).max()<1e-6
    return result.fun


def replay(net,firm):
    # Max-feasible inventory replay. Every tested year contains renewable surplus
    # that fills the store, permitting exact periodic state after the first pass.
    state=E
    for _ in range(2):
        begin=state
        unserved=0.
        for d in net:
            left=firm-d
            if left>=0:
                state+=min(E-state, ETA*min(P,left))
            else:
                take=min(-left,state,P)
                state-=take
                unserved+=-left-take
        assert state>=-1e-8
    assert abs(begin-state)<1e-5
    return unserved


def main(path):
    for name,net in profiles(path):
        result=lp(net)
        mwh=lp(net,energy=True)
        assert replay(net,result+1e-6)<.001
        assert abs(mwh-replay(net,0))<.001
        print(name,'minimum firm MW %.6f, minimum external GWh with no MW limit %.6f, residual MWh at 492 MW %.3f' %
              (result,mwh/1000,replay(net,492.)))
        if name in ('Local','PACE'):
            print('With charging from renewable surplus only, minimum firm MW %.6f' % lp(net,green_charge=True))
        if name=='Local':
            window=net[18:82]
            for power in (492.,result):
                # Any feasible schedule needs at least this initial SOC in the interval.
                a=sum(max(0,x-power)-ETA*min(P,max(0,power-x)) for x in window)
                print('Jan 1 18:00 through Jan 4 09:59 MST, 64-hour storage draw %.6f at %.6f MW' % (a,power))
                if power==result:
                    assert abs(a-E)<1e-4


if __name__=='__main__':
    main(Path(sys.argv[1]))
