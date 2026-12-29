"""A different equipment estimate for small solid-sorbent TVSA units.
Use as an installation cross-check only. No integration into the NETL cases.
"""
from math import pi
import accounts as a

# Young et al., One Earth (2023), Supplement Table S1. USD 2019 thousands.
# Use published direct and installed columns. Retain EPC data for an audit.
# The optional air-source heat pump only has a published EPC price.
SOURCE = [
    ('plate contactors',760,1140,1310,a.EQUIP),
    ('blowers',433,668,768,a.EQUIP),
    ('vacuum unit 1',63.8,99.9,115,a.PUMP),
    ('vacuum unit 2',33.8,65,748,a.PUMP),
    ('gas holder',2,2,2.3,a.EQUIP),
    ('condenser set',153,242,278,a.EQUIP),
    ('switching valves',1190,1190,1370,a.EQUIP),
    ('first charge',105,105,105,a.GENERAL),
    ('building',62,166,191,a.BUILD),
    ('product compressor',1230,1310,1690,a.PUMP)]

def main():
    q=36*2.56
    area=36*30*pi*(1.24/2)**2
    mass=area*.02*(1-.4)*880
    rates=[]
    indexed={}
    for name,direct,installed,epc,index in SOURCE:
        factor=a.factor(index,'2019')
        indexed[name]=installed*1000*factor
        rates.append(dict(item=name,materials_kUSD_2019=direct,installed_kUSD_2019=installed,
                          published_EPC_kUSD_2019=epc,ratio_installed_to_materials=installed/direct,
                          ratio_EPC_to_installed=epc/installed,escalator=index,
                          installed_USD_2025=indexed[name],installed_per_tpy_2025=indexed[name]/960))
    a.dump('module.csv',rates)
    # Fit check with equivalent-model bed dimensions. Do not treat these as the exposed face.
    checks=dict(air_all_modules_m3_s=q,equivalent_bed_area_m2=area,packed_kg=mass,
                charge_USD_2019_geometry=mass*7.641,charge_USD_2019_source=105000,
                contactor_per_equivalent_plate_m2=indexed['plate contactors']/area,
                contactor_per_contact_set=indexed['plate contactors']/36,
                blower_per_nominal_air_m3_s=indexed['blowers']/q,
                blower_per_fan=indexed['blowers']/36,
                switching_per_contact_set=indexed['switching valves']/36,
                condensers_per_contact_set=indexed['condenser set']/36,
                vacuum_per_nominal_tpy=(indexed['vacuum unit 1']+indexed['vacuum unit 2'])/960,
                heat_pump_EPC_optional_USD_2025=359000*a.factor(a.EQUIP,'2019'),
                all_installed_ex_heat_source_ex_first_fill_USD_2025=sum(indexed.values())-indexed['first charge'],
                maintenance_only_if_TPC_equals_installed_USD_t=.015*(sum(indexed.values())-indexed['first charge'])/960)
    a.dump('module_dimensions.csv',[dict(metric=k,value=v) for k,v in checks.items()])
    print('Young installed ex heat source and first charge, 2025 USD:',
          round(checks['all_installed_ex_heat_source_ex_first_fill_USD_2025']))

if __name__=='__main__':
    main()
