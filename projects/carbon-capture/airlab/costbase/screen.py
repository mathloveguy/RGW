"""Independent dimensional and budget checks for Rev. 1 case 1-EB."""
from math import log, sqrt
import accounts as a
import revised as r

D = r.DUTY['1-EB']
ELECTRIC = .08510
TARGET = 5.
BUDGET = a.TONNES*TARGET
R = 8.314462618  # kPa m3 per kmol K

def flow():
    # Compare a literal reading of Ex. 2-2 to the older diameter in Ex. 5-6.
    rho = 1.2
    viscosity = 1.7894e-5
    superficial = 8.14*a.FT
    depth = .95*a.FT
    pore = superficial/.65
    implied = sqrt(32*viscosity*pore*depth/295.5)
    result=[]
    for source,d in [('as_printed',.048*a.FT),('original_report',.0048*a.FT),
                     ('fit_to_295_5_Pa',implied)]:
        result.append(dict(diameter=source,diameter_mm=d*1000,
                           superficial_m_s=superficial,interstitial_m_s=pore,
                           Re_superficial=superficial*d*rho/viscosity,
                           Re_interstitial=pore*d*rho/viscosity,
                           laminar_extrapolation_Pa=32*viscosity*pore*depth/d**2))
    return result

def suction():
    # Conditional illustrations. No purge, no leakage or other gas.
    pressure=40.
    ratio=100./pressure
    total_in=2726.
    carbon=total_in*.112
    result=[]
    for temp_c in (91.,29.):
        k=temp_c+273.15
        if temp_c==91.:
            moles=total_in
        else:
            saturation=100*10**(5.40221-1838.675/(k-31.737))
            moles=carbon/(1-saturation/pressure)
        volume=moles*R*k/pressure
        required=moles*R*k*log(ratio)/3600
        result.append(dict(temp_C=temp_c,inlet_kPa=pressure,outlet_kPa=pressure*ratio,
                           gas_flow_kmol_h=moles,gas_CO2_mol_fraction=carbon/moles,
                           upstream_water_removed_kg_h=(total_in-moles)*18.01528,
                           actual_m3_s_inlet=volume/3600,isothermal_fixed_vapor_kW=required,
                           ratio_to_385kW=required/D['vacuum_kW']))
    return result

def void_air():
    # Illustrative void inventory at 15 C and standard sea-level pressure.
    # Initial voids at feed composition, complete mixing of carry-over gas with
    # desorbed product. A real design must specify the composition at switching.
    void_m3=r.FILL_FT3*a.FT**3*.65
    dry_inert=1-.01014-.00042
    inert_kmol=void_m3*101.325/(R*288.15)*dry_inert
    cycles=r.HOURS/1.11
    carbon=(a.TONNES+D['vent_t_y'])/(cycles*.0440095)
    for target in (.95,.99,.9995):
        allowed=carbon*(1-target)/target
        yield dict(dry_CO2_target=target,void_m3=void_m3,cycles_per_year=cycles,
                   released_CO2_kmol_cycle=carbon,initial_dry_inert_kmol_cycle=inert_kmol,
                   dry_CO2_if_all_retained=carbon/(carbon+inert_kmol),
                   maximum_inert_kmol_cycle=allowed,
                   minimum_void_inert_rejection=max(0.,1-allowed/inert_kmol))

def limits():
    # All ceilings considered one at a time, all unmentioned items free.
    f=a.AS_SPENT*a.FCR
    # This annual factor includes capital recovery of capital-linked startup
    # expenses, maintenance, supervision of maintenance, insurance and taxes.
    gross_up=1+.02+.005+.15+.027+.5*.0076*1.25+.0114/(12*a.CF)
    annual=f*gross_up+.0076*1.25+.02+.0114
    shift_cost=(41*a.factor(a.LABOR,r.BASE))*1.30*a.YEAR_H*1.25*(1+f*.5)
    one_utility=1+f/(12*a.CF)
    c=r.price('1-EB')
    q=D['air_kg_h']/(1.2*3600)
    eta=q*895/1000/D['fan_kW']
    face_area=r.FACE
    intensity=c['power_kWh_t']
    dp=895*BUDGET/(D['fan_kW']*r.HOURS*ELECTRIC)
    extra=flow()[-1]
    diameter=extra['diameter_mm']*sqrt(295.5/dp)
    return {
        'annual_plant_charge_per_TPC':annual,
        'TPC_cap_USD':BUDGET/annual,
        'TPC_ratio_vs_installed':BUDGET/annual/c['installed_tpc'],
        'shell_only_per_total_face_USD_m2':BUDGET/annual/face_area,
        'TPC_per_vessel_USD':BUDGET/annual/370,
        'shift_position_USD_y':shift_cost,
        'equivalent_continuous_positions':BUDGET/shift_cost,
        'electricity_bill_only_kWh_t':TARGET/ELECTRIC,
        'electricity_with_startup_kWh_t':TARGET/ELECTRIC/one_utility,
        'power_only_ceiling_USD_MWh':TARGET/intensity*1000,
        'zero_net_threshold_kgCO2e_MWh':1.e6/intensity,
        'gas_HHV_USD_GJ':a.GAS_USD_GJ,
        'gas_only_GJ_t':TARGET/a.GAS_USD_GJ,
        'air_m3_s':q,
        'air_m3_t':q*3600*r.HOURS/a.TONNES,
        'wire_to_air_efficiency_implied':eta,
        'fan_only_pressure_cap_Pa_same_efficiency':dp,
        'fan_only_min_diameter_mm_no_header_loss':diameter,
        'fan_only_remaining_wall_area_fraction':extra['diameter_mm']/diameter,
        'fan_only_pressure_cap_Pa_perfect':895*BUDGET/(D['fan_kW']*r.HOURS*ELECTRIC*eta),
        'purchased_water_kgal_day':478.*60*24*.50/1000,
        'electricity_bill_compression_USD_t':D['compression_kW']*r.HOURS/a.TONNES*ELECTRIC,
        'compression_bill_ceiling_USD_MWh':BUDGET/(D['compression_kW']*r.HOURS)*1000,
        'media_reference_USD_kg':c['medium_USD_kg'],
        'working_kgCO2_kg_cycle':.8*.0440095}

def media():
    # Dedicated media-only thresholds, including working stock for 60 days of
    # fresh feed, first fill, startup, online replacement and media disposal.
    f=a.AS_SPENT*a.FCR
    first=r.FILL_FT3
    n=a.factor(a.GENERAL,r.BASE)
    reference=100*n*first
    for life in (1.,3.,5.,10.,25.,float('inf')):
        speed=1./life
        makeup_factor=speed*a.CF
        future=makeup_factor+f*speed/12
        unit_factor=f*(1+speed/6.)+future
        disposal=.86*n*first*future
        allowed=(BUDGET-disposal)/unit_factor
        yield dict(operating_years='none_replaced' if speed==0 else life,
                   online_cycles=life*a.YEAR_H/1.11 if speed>0 else '',
                   annual_multiplier_on_first_fill=unit_factor,
                   reference_charge_per_t=(reference*unit_factor+disposal)/a.TONNES,
                   disposal_included_per_t=disposal/a.TONNES,
                   maximum_first_fill_USD=allowed,maximum_USD_kg=allowed/r.MASS)

def transport():
    # Visual read to about $5/t. No interpolation. Figure gives 2023 USD/t at each flow.
    shared=(2.07+8.32)*a.factor(a.GENERAL,'2018')
    price=r.price('1-EB')['gate_per_t']
    strict=r.price('1-EB',fcr=.08/(1-1.08**-25),calendar=True,reserve=.10/25)['gate_per_t']
    cases=[(100000,(15,65,115,520)),(1000000,(10,20,25,75))]
    for tonnes,trace in cases:
        for miles,amount in zip((0,50,100,500),trace):
            ts=amount*a.factor(a.GENERAL,r.BASE)
            same_size=tonnes==a.TONNES
            yield dict(route='dedicated',pipeline_miles=miles,CO2_t_y=tonnes,
                       basis=2023,approximate_source_USD_t=amount,TS_2025_USD_t=ts,
                       mixed_gate_plus_TS_per_t=price+ts if same_size else None,
                       strict_gate_plus_TS_per_t=strict+ts if same_size else None)
    yield dict(route='legacy_large_stream_proxy',pipeline_miles=None,CO2_t_y=None,
               basis=2018,approximate_source_USD_t=10.39,TS_2025_USD_t=shared,
               mixed_gate_plus_TS_per_t=price+shared,strict_gate_plus_TS_per_t=strict+shared)

def run():
    results=limits()
    a.dump('thresholds.csv',[dict(metric=k,value=v) for k,v in results.items()])
    a.dump('media.csv',list(media()))
    a.dump('transport.csv',list(transport()))
    a.dump('vacuum.csv',suction())
    a.dump('hydraulics.csv',flow())
    a.dump('void_air.csv',list(void_air()))
    print('At 100 kt/y and $5/t, isolated ceilings for installed cost, staffed positions and purchased electricity:',
          *(round(results[k],3) for k in ('TPC_cap_USD','equivalent_continuous_positions',
                                       'electricity_bill_only_kWh_t')))

if __name__=='__main__':
    run()
