"""Reconcile an electric-boiler air plant and reprice it without changing the duty.
All money in US dollars of the labeled year. No process simulator or field evidence.
"""
import csv
from pathlib import Path
from math import pi

HERE = Path(__file__).resolve().parent
YEAR_H = 8760
CF = .85
TONNES = 100_000
LB = .45359237
FT = .3048
VOL = 62203.
MASS = VOL*24*LB
FCR = .0707
BASE_TPC = 140_567_000.
AS_SPENT = 1.093
POWER_KW = {'fan':28800.,'compression':1490.,'boiler':19510.,'bop':163.}
POWER = sum(POWER_KW.values()) * YEAR_H * CF
GAS_USD_GJ = 5.00 / (1.037 * 1.05505585262)

def read(path):
    with (HERE / path).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def dump(path, data):
    with (HERE / path).open('w', newline='', encoding='utf-8') as f:
        out = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        out.writeheader()
        for row in data:
            out.writerow({k:format(v,'.11g') if isinstance(v,float) else v for k,v in row.items()})

INDEX = {(r['series'],r['from']):float(r['to_2025']) for r in read('indices.csv')}
EQUIP, LABOR, BUILD, PUMP, GENERAL = 'WPU11','CIU2013000000000I','PCU236211236211','WPU11411501','GDPDEF'

def factor(series, base='2019-09'):
    return INDEX[series,base]

def install(rows, mode='mixed', base='2019-09', tpc=BASE_TPC):
    # Preserve each group's engineering and contingency markups. The totals
    # in the report are rounded independently, so reconcile to the published TPC.
    suffix='_'+base[:4]+'_kUSD'
    total = sum(float(r['installed'+suffix]) for r in rows)
    result={}
    for r in rows:
        a=r['account']
        e,m,l=[float(r[k+suffix]) for k in ('equipment','material','field_labor')]
        if mode=='mixed':
            eq=PUMP if a in ('15.2','15.12') else EQUIP
            ratio=(e*factor(eq,base)+m*factor(EQUIP,base)+l*factor(BUILD,base))/(e+m+l)
            if a in ('13','14'):
                ratio=factor(BUILD,base)
        elif mode=='original':
            ratio=1.
        elif mode in (EQUIP,GENERAL,BUILD):
            ratio=factor(mode,base)
        else:
            raise ValueError('unknown escalator')
        result[a]=float(r['installed'+suffix])*tpc/total*ratio
    return result

def charge(tpc, people, wage, water, chemicals, energy, fresh, spent, land, initial, inventory,
           cf, years_tonnes, fcr=FCR, t_and_s=0., additional_annual=0., closure_fund=0.,
           calendar_consumables=0.):
    """2019 account structure. Annual cash in USD/year, stocks in USD.
    Inventory means a separate working stock, not the first fill. No power plant
    or vacuum is assumed beyond the delivered, installed TPC and metered energy.
    """
    if not (0 < cf <= 1 and years_tonnes > 0 and fcr > 0):
        raise ValueError('invalid utilization, tonnes or charge')
    operations=YEAR_H*people*wage*1.30
    repairs_labor=.0076*tpc
    admin=.25*(operations+repairs_labor)
    property_cost=.02*tpc
    repairs_parts=.0114*tpc
    fixed=operations+repairs_labor+admin+property_cost
    variable=repairs_parts+water+chemicals+energy+fresh+spent+additional_annual
    pre_labor=.5*(operations+repairs_labor+admin)
    pre_goods=(repairs_parts+water+chemicals+energy+fresh+spent-calendar_consumables)/(12*cf)
    pre_goods+=calendar_consumables/12
    startup=pre_labor+pre_goods+.02*tpc
    spares=.005*tpc
    owners=.15*tpc
    finance=.027*tpc
    overnight=tpc+startup+spares+inventory+initial+land+owners+finance
    as_spent=overnight*AS_SPENT
    capital_charge=fcr*as_spent
    total=capital_charge+fixed+variable+closure_fund
    return dict(t_per_year=years_tonnes,availability=cf,charge_rate=fcr,
                installed_tpc=tpc,startup_labor=pre_labor,startup_goods=pre_goods,
                startup_base=.02*tpc,spares=spares,inventory=inventory,initial_fill=initial,
                site_land=land,other_owner=owners,finance=finance,overnight=overnight,
                as_spent=as_spent,capital_annual=capital_charge,operations_annual=operations,
                maintenance_labor_annual=repairs_labor,admin_annual=admin,
                property_insurance_annual=property_cost,fixed_annual=fixed,
                maintenance_parts_annual=repairs_parts,water_annual=water,chemicals_annual=chemicals,
                electricity_annual=energy,replacements_annual=fresh,spent_annual=spent,
                other_variable_annual=additional_annual,variable_annual=variable,
                closure_fund_annual=closure_fund,capture_annual=total,
                capital_per_t=capital_charge/years_tonnes,fixed_per_t=fixed/years_tonnes,
                variable_per_t=variable/years_tonnes,closure_per_t=closure_fund/years_tonnes,
                gate_per_t=total/years_tonnes,transport_storage_per_t=t_and_s,
                capture_plus_ts_per_t=total/years_tonnes+t_and_s if t_and_s is not None else None)

def benchmark(tag, mode, price=85.1, fcr=FCR):
    groups=install(read('plant.csv'),mode)
    n=1. if mode=='original' else factor(GENERAL)
    labor=1. if mode=='original' else factor(LABOR)
    first_fill=248814.*n
    fresh=422984.*n
    spent=90941.*n
    inventory=89000.*n
    rate=10. if mode=='original' else (2.07+8.32)*factor(GENERAL,'2018')
    tpc=sum(groups.values())
    c=charge(tpc,8,38.50*labor,35836.*n,30901.*n,POWER*price/1000,fresh,spent,
             125000.*n,first_fill,inventory,CF,TONNES,fcr=fcr,t_and_s=rate)
    return dict(case=tag,price_USD_MWh=price,medium_USD_kg=first_fill/MASS,
                power_kWh_t=POWER/TONNES,electricity_per_t=POWER*price/(1000*TONNES),
                **c)

def breakdown():
    legacy=install(read('plant.csv'),'original')
    current=install(read('plant.csv'))
    result=[]
    for r in read('plant.csv'):
        i=r['account']
        result.append(dict(account=i,scope=r['scope'],installed_2019=legacy[i],installed_2025=current[i],
                           factor=current[i]/legacy[i],installed_2025_per_tpy=current[i]/TONNES))
    return result

def rates():
    old=install(read('plant.csv'),'original')
    today=install(read('plant.csv'))
    def row(k,label,unit,n):
        codes=k.split('+')
        return dict(accounts=k,scope=label,unit=unit,quantity=n,
                    USD_2019_per_unit=sum(old[x] for x in codes)/n,
                    USD_2025_per_unit=sum(today[x] for x in codes)/n)
    area=VOL*FT**3/(2*FT)
    # Same volume basis, no assumption about depth scaling.
    return [
        row('15.1','Equivalent shell at 0.6096 m bed depth','m2_of_total_face',area),
        row('15.1','Equivalent shell','m3_of_bed',VOL*FT**3),
        row('15.2+15.3','Dryer plus compressor and aftercooler','kWe_rated',POWER_KW['compression']),
        row('15.2+15.3','Dryer plus compressor and aftercooler','tCO2_y',TONNES),
        row('15.4','Air headers and dampers','kg_air_s',36102230./3600),
        row('15.5','Fans at 1935 Pa','kWe_rated',POWER_KW['fan']),
        row('15.4+15.5','Fans and headers at reported density','m3_air_s',36102230./(1.2*3600)),
        row('15.6','Product handling excluding compressor','kg_CO2_h',13430.),
        row('15.7','Steam distribution','kg_steam_h',26339.),
        row('15.9','Electric boiler','kWe_rated',POWER_KW['boiler']),
        row('15.7+15.9','Electric boiler and headers','kWe_rated',POWER_KW['boiler']),
        row('11','Plant electrical systems','kWe_rated',sum(POWER_KW.values())),
        row('12+15.8','Local controls and distributed automation','tCO2_y',TONNES),
        row('9','Cooling at 36 GJ/h','kWth_rejected',36*1000/3.6),
        row('1+2+10','Media handling','kg_packed_inventory',MASS),
        row('3+9+11+12+13+14+1+2+10','Support accounts 1 to 14','tCO2_y',TONNES)]

def production(tag, ft3, density_lbft3, loading, cycle_h, cf):
    mass=ft3*density_lbft3*LB
    rate=loading*.0440095
    cycles=YEAR_H*cf/cycle_h
    out=mass*rate*cycles/1000.
    return dict(case=tag,bed_ft3=ft3,inventory_kg=mass,loading_mol_kg=loading,
                hours=cycle_h,availability=cf,cycles=cycles,t_per_y=out,
                required_kg=TONNES*1000/(rate*cycles),
                required_mol_kg=loading*TONNES/out,required_factor=TONNES/out)

def report():
    accounts=breakdown()
    dump('installed.csv',accounts)
    dump('units.csv',rates())
    ref=benchmark('replay_2019','original',60.)
    assert abs(ref['gate_per_t']-465.4)<.12
    assert abs(ref['overnight']-174686000)<5000
    scenarios=[ref,benchmark('mixed_2025','mixed'),benchmark('GDP_2025',GENERAL),
               benchmark('machinery_2025',EQUIP),benchmark('construction_2025',BUILD)]
    dump('costs.csv',scenarios)
    production_check=[production('NETL_2019_if_monolith',VOL,24,1.20,3.30,CF),
                      production('Patel_2023_monolith',370*pi*(12./2)**2*.95,24,.8,1.11,CF)]
    dump('inventory.csv',production_check)
    for r in scenarios:
        print(r['case'],*(round(r[k],3) for k in ('capital_per_t','fixed_per_t','variable_per_t','gate_per_t','capture_plus_ts_per_t')))

if __name__=='__main__':
    report()
