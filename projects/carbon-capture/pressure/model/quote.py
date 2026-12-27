"""Reprice the last duty in complete.csv. This changes no physical or duty parameters."""
from argparse import ArgumentParser
from math import isfinite
from common import read, OWN, ANNUAL, TARGET, HOURS
from lifetime import cost
from switching import renewal


def reprice(kg_price=6.,years=10.,cycles=210000,thermal=150.,shell=None,shell_life=None,
            switches=1.,unpriced=0.,extra_capital=0.):
    x={k:float(v) for k,v in read('complete')[-1].items()}
    ledger={r['item']:float(r['usd_t']) for r in read('ledger')}
    valves=sum(ledger[k] for k in ('gas_switch','coolant_steam_switch','buffer_switch'))
    shell0=x['vessels']/OWN
    if shell is None: shell=shell0
    assert abs(ledger['thermal']-150*x['UA']*OWN)<1e-8
    annual=x['annual_cycles']
    if (not all(isfinite(i) and i>=0 for i in
        (kg_price,thermal,shell,switches,unpriced,extra_capital)) or
        not isfinite(years) or years<=0 or cycles<1 or (shell_life is not None and shell_life<1)):
        raise ValueError('Provide nonnegative prices and positive lives.')
    span,changes,first,later=cost(x['kg'],HOURS*3600/annual,cycles,kg_price,years)
    _,_,a,b=cost(x['kg'],HOURS*3600/annual,cycles,1.,years)
    repeat=0. if shell_life is None else renewal(annual,shell_life)/ANNUAL
    fixed=x['subtotal']-x['thermal']-x['vessels']-x['media']-valves
    total=(fixed+thermal*x['UA']*OWN+shell*(OWN+repeat)+switches*valves+
           first+later+unpriced+extra_capital*OWN)
    room=TARGET-total
    return dict(years_per_charge=span,cycles_per_charge=span*annual,renewals=changes,
                first_USD_t=first,renewals_USD_t=later,vessels_USD_t=shell*(OWN+repeat),
                switches_USD_t=valves*switches,total_USD_t=total,remaining_USD_t=room,
                thermal_ceiling_USD_per_kWK=thermal+room/(x['UA']*OWN),
                media_ceiling_USD_kg=kg_price+room/(a+b),
                pressure_shell_ceiling_USD=shell+room/(OWN+repeat))


if __name__=='__main__':
    p=ArgumentParser(description='Change prices at fixed nine-bed duty. No fade or geometry changes.')
    p.add_argument('--kg-price',type=float,default=6.,help='installed charge dollars per kg')
    p.add_argument('--years',type=float,default=10.,help='calendar life cap in years')
    p.add_argument('--cycles',type=int,default=210000,help='full cycle life limit')
    p.add_argument('--thermal',type=float,default=150.,help='installed dollars per kW/K')
    p.add_argument('--shell',type=float,help='total installed dollars for all nine primary shells')
    p.add_argument('--shell-life',type=int,help='full cycles per pressure shell')
    p.add_argument('--switches',type=float,default=1.,help='multiplier on all switching costs')
    p.add_argument('--unpriced',type=float,default=0.,help='additional operating dollars per tonne')
    p.add_argument('--extra-capital',type=float,default=0.,help='additional installed dollars')
    for key,val in reprice(**vars(p.parse_args())).items():
        print(f'{key:36} {val:14.5f}')
    print('Assumes unchanged gas volume, 95% modeled recovery and no fade. Ceilings vary one price at a time.')
