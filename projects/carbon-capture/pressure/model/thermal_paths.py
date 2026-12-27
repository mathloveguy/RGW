"""Optional separate utility switching and finite cold approach in stationary beds."""
from math import ceil, log, pi
from switching import bank, FIXED, FLOW, POWER, REFERENCE_VOLUME, UPLIFT, write


def utility(rise=2.,speed=3.,bore_mm=300,head_ft=85.):
    # Price only the reaction-side supply and collection paths.
    duty=808.70878254*1.002300984*(61.85530939+47*.0352)
    da={200:597,250:982,300:1690,400:3835}
    cold=duty/(995*4.18*rise)
    branches=ceil(cold/9/(pi/4*(bore_mm*.001)**2*speed))
    wc=branches*2*24*da[bore_mm]*1.1274*255.009/300.275
    steam=duty/2110.6
    inlet=bank(steam/2.613/6,2.613,300,'lean',30.,0.)
    drain=bank(steam/916.07/6,916.07,300,'lean',speed,0.)
    hc=24*(inlet[0]+drain[0])
    lmtd=rise/log(4/(4-rise))
    ua=duty*(1/lmtd-1/4)
    switch=(wc+hc)*UPLIFT
    paid=1310*duty*.0036/585
    need=cold*995*9.80665*head_ft*.3048/(1000*.8)
    pump=max(0.,need-paid)*POWER/FLOW
    # Require enough active material in thermal contact at 143.1 W/kg/K.
    capacity=143.1*REFERENCE_VOLUME*320*(9/24)/1000
    return dict(rise=rise,head_ft=head_ft,liquid_speed=speed,cold_bore_mm=bore_mm,duty_kW=duty,
                water_m3_s=cold,steam_kg_s=steam,cold_valves=2*24*branches,
                supply=f'{inlet[1]}x{inlet[2]}',drain=f'{drain[1]}x{drain[2]}',
                hot_valves=24*(inlet[1]+drain[1]),wc=wc,hc=hc,switch_installed=switch,
                switch_t=switch*FIXED,lmtd=lmtd,extra_UA=ua,extra_thermal_t=300*ua*FIXED,
                contact_limit=capacity,required=duty/lmtd,contact_ok=duty/lmtd<=capacity,
                pump_paid_kW=paid,pump_need_kW=need,delta_pump_t=pump,
                usd_t=(switch+300*ua)*FIXED+pump)


def search():
    for h in (0.,10.,20.,40.,60.,85.):
        yield min((x for rise in range(10,400) for d in (200,250,300,400)
                   if (x:=utility(rise/100,3.,d,h))['contact_ok']),
                  key=lambda x:x['usd_t'])


if __name__=='__main__':
    write('thermal_minima.csv',search())
    write('thermal_paths.csv',(utility(r,s,d) for r in (1.,2.,3.)
                              for s in (2.,3.,4.) for d in (200,250,300,400)))
