"""Reconcile NETL-2024/4526 cases 1-EB, 2-EB, 3-EB on the same accounting basis.

Physical requirements come from Appendix A, Appendix B and section 5.
Cost inputs are May 2023 dollars in Appendix C. Price scenarios are ours.
"""
from math import pi
import accounts as a

BASE = '2023-05'
HOURS = a.CF*a.YEAR_H
BOOK = a.read('revision.csv')
DUTY = {row['case']:{k:float(v) for k,v in row.items() if k not in ('case','route')}
        for row in a.read('duties.csv')}
FILL_FT3 = 39754.
MASS = FILL_FT3*24*a.LB
FACE = 370*pi*(12*a.FT/2)**2
ELECTRIC = {'fans':'fan','steam':'boiler','product compression':'compression',
            'vacuum':'vacuum','utilities':'cw_pump cw_fan bfw gw misc'}
BLOCKS = {'contactor':'15.1','air distribution':'15.4','fans':'15.5',
          'steam':'15.7 15.9','gas collection':'15.6','buffer':'15.10',
          'vacuum':'15.12','drying':'15.11','product compression':'15.2 15.3',
          'media handling':'1 2 10','utilities':'3 9','electrical':'11',
          'controls':'12 15.8','civil':'13 14'}
CATEGORIES = ('capital_per_t','fixed_per_t','variable_per_t','closure_per_t','gate_per_t')

def equipment(case, mode='mixed'):
    return a.install([r for r in BOOK if r['case']==case],mode,BASE,
                     DUTY[case]['installed_kUSD']*1000)

def loads(case):
    d=DUTY[case]
    return {group:sum(d[name+'_kW'] for name in items.split()) for group,items in ELECTRIC.items()}

def price(case, mode='mixed', fcr=a.FCR, scale=1., kwh=.0851,
          calendar=False, reserve=0., isolate=None):
    """An optional isolate selects a single disjoint cost block.
    An even, uninvested end-of-life reserve is an explicit scenario input.
    """
    d=DUTY[case]
    groups=equipment(case,mode)
    select=lambda key: isolate is None or key==isolate
    tpc=sum(groups.get(key,0.) for name,keys in BLOCKS.items()
            for key in keys.split() if select(name))*scale
    kw=sum(v for group,v in loads(case).items() if select(group))
    if isolate is None:
        assert abs(tpc-sum(groups.values())*scale)<.01
    n=1. if mode=='original' else a.factor(a.GENERAL,BASE)
    labor=1. if mode=='original' else a.factor(a.LABOR,BASE)
    purchase=FILL_FT3*100*n*select('media')
    fraction=1. if calendar else a.CF
    fresh=purchase*fraction
    dispose=(FILL_FT3*.86*n*fraction*select('media')+
             d['glycol_disposal_USD_y']*n*select('drying'))
    chem=d['chemicals_USD_y']*n*select('chemicals')
    # Six 60-day periods make a 360-day accounting year. Reproduce the
    # working inventory in all three tables to the nearest $1,000.
    stock=(purchase+chem/a.CF)/6.
    time_based=(fresh+.86*FILL_FT3*n*select('media')) if calendar else 0.
    costs=a.charge(tpc,8*select('staff'),41*labor,d['water_USD_y']*n*select('water'),
                   chem,kw*HOURS*kwh,fresh,dispose,
                   156000*n*select('land'),purchase,stock,a.CF,a.TONNES,fcr=fcr,
                   closure_fund=reserve*tpc,t_and_s=None,calendar_consumables=time_based)
    return dict(case=case,price_USD_MWh=kwh*1000,power_kWh_t=kw*HOURS/a.TONNES,
                electricity_per_t=kw*HOURS*kwh/a.TONNES,medium_USD_kg=purchase/MASS,
                life_convention='calendar' if calendar else 'online',
                reserve_fraction_tpc_y=reserve,**costs)

def reconcile(case,source):
    d=DUTY[case]
    row = dict(case=case)
    pairs = {'installed':('installed_tpc','installed_kUSD',1000),
             'stock':('inventory','working_stock_kUSD',1000),
             'overnight':('overnight','overnight_kUSD',1000),
             'as_spent':('as_spent','as_spent_kUSD',1000),
             'fixed':('fixed_annual','reported_fixed_USD',1),
             'variable':('variable_annual','reported_variable_USD',1),
             'power':('electricity_annual','reported_power_USD',1),
             'gate':('gate_per_t','main_gate_USD_t',1)}
    for label,(key,ref,mult) in pairs.items():
        row[label+'_source']=d[ref]*mult
        row[label+'_replay']=source[key]
        row[label+'_delta']=source[key]-d[ref]*mult
    row['gate_appendix']=d['appendix_gate_USD_t']
    row['vs_appendix']=source['gate_per_t']-d['appendix_gate_USD_t']
    return row

def split(case):
    result=[]
    for group in list(BLOCKS)+['staff','media','water','chemicals','land']:
        c=price(case,isolate=group)
        result.append(dict(case=case,group=group,accounts=BLOCKS.get(group,''),
                           installed_2025=c['installed_tpc'],overnight_2025=c['overnight'],
                           power_kW=loads(case).get(group,0),kWh_t=c['power_kWh_t'],
                           power_per_t=c['electricity_per_t'],**{k:c[k] for k in CATEGORIES}))
    return result

def inputs(case):
    # Per-unit values normalize a specific installed account to a design quantity.
    # Repeated accounts are alternatives. Their costs must not be summed.
    d=DUTY[case]
    base=equipment(case,'original')
    now=equipment(case)
    air=d['air_kg_h']/(1.2*3600.)
    def row(codes,scope,unit,quantity):
        ids=codes.split()
        return dict(case=case,accounts=codes,scope=scope,unit=unit,quantity=quantity,
                    installed_2023_per_unit=sum(base[x] for x in ids)/quantity,
                    installed_2025_per_unit=sum(now[x] for x in ids)/quantity)
    result=[
        row('15.1','Contactor','vessel',370),
        row('15.1','Contactor at 0.28956 m depth','m2_total_face',FACE),
        row('15.1','Contactor','m3_bed',FILL_FT3*a.FT**3),
        row('15.4','All headers and isolation dampers','vessel',370),
        row('15.4','All headers and isolation dampers','m3_air_s',air),
        row('15.5','Fans plus one spare','operating_fan',185),
        row('15.5','Fans plus one spare','kWe_fan',d['fan_kW']),
        row('15.4 15.5','Fans plus headers and dampers','m3_air_s',air),
        row('15.6','Desorbed gas collection','vessel',370),
        row('15.7','Steam distribution','kg_steam_h',d['steam_lb_h']*a.LB),
        row('15.9','Boiler','kWe_boiler',d['boiler_kW']),
        row('15.7 15.9','Steam supply','kWe_boiler',d['boiler_kW']),
        row('15.10','Intermediate holdup','m3_gas_storage',d['buffer_m3']),
        row('15.2 15.3','Product compressor with aftercooler','kWe_compressor',d['compression_kW']),
        row('15.2 15.3 15.11','Dryer and product compression','tCO2_y',a.TONNES),
        row('15.11','TEG dryer','tCO2_y',a.TONNES),
        row('15.8 12','Controls and instruments','tCO2_y',a.TONNES),
        row('11','Electrical incl backup','kWe_operating',sum(loads(case).values())),
        row('9','Cooling system','kWth_rejected',d['cooling_GJ_h']*1000/3.6),
        row('1 2 10','Sorbent logistics','kg_inventory',MASS),
        row('1 2 3 9 10 11 12 13 14','All support accounts','tCO2_y',a.TONNES)]
    if d['vacuum_kW']:
        result += [
            row('15.12','Vacuum compressor','kWe_vacuum',d['vacuum_kW']),
            row('15.12','Vacuum compressor rated at 100 kPa','m3_discharge_min',127.4)]
    return result

def run():
    scenarios=[]
    totals=[]
    plant=[]
    allocation=[]
    units=[]
    for case in DUTY:
        original=price(case,'original',kwh=.06693)
        audit=reconcile(case,original)
        totals.append(audit)
        assert abs(audit['gate_delta'])<.16
        assert abs(audit['stock_delta'])<500
        assert abs(audit['fixed_delta'])<20
        assert abs(audit['overnight_delta'])<5000
        assert abs(audit['variable_delta'])<600
        scenarios.append(dict(basis='replay_2023',**original))
        strict=.08/(1-1.08**-25)
        for name,kw in [
            ('mixed_2025',{}),('GDP_2025',dict(mode=a.GENERAL)),
            ('machinery_2025',dict(mode=a.EQUIP)),('construction_2025',dict(mode=a.BUILD)),
            ('half_capital_2025',dict(scale=.50)),('high_capital_2025',dict(scale=1.50)),
            ('strict_2025',dict(fcr=strict,calendar=True,reserve=.10/25))]:
            scenarios.append(dict(basis=name,**price(case,**kw)))
        book=equipment(case,'original')
        now=equipment(case)
        for r in BOOK:
            if r['case']!=case:
                continue
            i=r['account']
            plant.append(dict(case=case,account=i,scope=r['scope'],installed_2023=book[i],
                              installed_2025=now[i],factor=now[i]/book[i],
                              installed_2025_per_tpy=now[i]/a.TONNES))
        parts=split(case)
        check=price(case)
        for k in CATEGORIES:
            assert abs(sum(r[k] for r in parts)-check[k])<1e-6
        allocation+=parts
        units+=inputs(case)
        print(case,'gate in 2023, 2025 and strict 2025:',
              *(round(x['gate_per_t'],3) for x in (original,check,scenarios[-1])))
    for name,rows in [('checks',totals),('costs',scenarios),('installed',plant),
                      ('units',units),('allocation',allocation)]:
        a.dump('rev_'+name+'.csv',rows)

if __name__=='__main__':
    run()
