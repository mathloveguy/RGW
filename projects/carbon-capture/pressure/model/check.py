"""Fast standard-library validation of the stored tables and economic decisions."""
from math import isclose,exp
from common import OWN, ANNUAL, HOURS, TARGET, read
from qualified import humid,DC,capacity
from plant import score,Train, LIMIT
from candidate import best
from bores import charge
from ledger import items
from quote import reprice
from storage import costs
from complete import charges
from calendar_test import run
from network import scenarios


def close(x,y,atol=1.e-7):
    assert isclose(float(x),float(y),abs_tol=atol,rel_tol=1.e-8),(x,y)


def numeric(name,rows,keys):
    expected=read(name)
    actual=list(rows)
    assert len(expected)==len(actual) and actual
    for x,y in zip(actual,expected):
        for k in keys.split():
            close(x[k],y[k])


def audit():
    wet=read('wet')
    assert len(wet)==16 and min(float(x['hot_CO2']) for x in wet)>3.084
    close(wet[1]['min_swing'],6.6871126178)
    basis=read('outlet_basis')
    close(basis[1]['exit_total_bar'],66)
    close(basis[2]['exit_CO2_partial_bar'],66)
    close(basis[0]['original_needed_mol_kg'],wet[1]['min_swing'])
    x=score(Train(),66,34,145,detail=1)
    close(x['subtotal'],5.5835531323)
    close(x['total'],7.3644068053)
    close(x['mass'],387145.1644,.01)
    assert x['renewals']==3
    w=humid()
    close((LIMIT/(w[0]*(w[7]+.0352*w[8])/44.0095)-1)*2.42/DC,.0654585066)
    for name in ['candidate','routes','grid','preheat','qualified','columns','fixed']:
        for r in read(name):
            add=sum(float(r[k]) for k in ('compression','membranes','staff','utility','heat',
                'hx','initial','later','vessel','switch','other','utility_switch','extra_pump'))
            close(r['total'],add)
            close(r['room'],TARGET-add)
            assert float(r['heat_GJ'])<=LIMIT+1e-7
    close(charge(best(),True,30.)['adjusted'],5.8146315298)
    for r in read('bed'):
        close(r['net_proxy'],.95*float(r['captured'])/(2.42*float(r['feed'])))
    close(read('bed')[6]['net_proxy'],.8837804662)
    close(read('columns')[-3]['delivered'],read('peaks')[-1]['actual'])
    numeric('network',scenarios(),'subtotal vessel main transfer total')
    numeric('storage',costs(),'buffer installed usd_t with_buffer')
    numeric('complete',charges(),'storage_switch vessels thermal media subtotal')
    numeric('calendar',run(),'cap_10y at_210k reference_prices')
    numeric('ledger',items(),'usd_t annual_equivalent')
    for x in read('pulse'):
        assert .95<=float(x['net'])<.9501 and float(x['service_GJ'])<LIMIT
    gases=read('inerts')[-4:]
    for r in gases:
        close(float(r['purity_pct'])*10000+float(r['inert_ppm'])+200.,1.e6)
    assert float(gases[1]['purity_pct'])>99.95>float(gases[2]['purity_pct'])
    x=read('calendar')[-1]
    first=629656.1330269*6/ANNUAL*.0656/(1-1.0656**(-30))
    years=210000*1780/(HOURS*3600)
    close(x['first'],first)
    close(x['later'],first*(1.0656**(-years)+1.0656**(-2*years)))
    close(x['at_210k'],5.7848794707)
    close(x['at_210k'],reprice(years=30)['total_USD_t'])
    close(x['cap_10y'],reprice()['total_USD_t'])
    close(x['also_cycle_shell'],reprice(years=30,shell_life=210000)['total_USD_t'])
    assert float(x['cap_10y'])>TARGET>float(x['at_210k'])
    print('Passed gas inventory, heat, life, 7 table sums, uptake, network, storage and final ledger checks.')


if __name__=='__main__':
    audit()
