"""Independent one-hour coupon checks and ideal utility floors."""
from math import exp,log
from weather_io import Hour, sat, R, P_ATM, MC, MW, G, K, output
from contact import inventory,wet
from fibre import AREA_MASS,FILL,VOLUME,CUT,dry_eq,drying
from fold import HEADER, LIP, SHIFT, MAX_VOLUME, binary, D, hydraulics, dew
from condense import credit

def coupon(c):
    h=Hour(c,.13,100000.,sat(273.15+c))
    alpha=.90
    qd,qr=dry_eq(h),wet(c)
    loaded=(qd+(1-alpha)*qr)/(2-alpha)
    released=(alpha/(2-alpha))*(qd-qr)
    w=inventory(c,.80+SHIFT/h.ps)-inventory(c,.15)
    gap,length=.001,.0095
    volume=VOLUME+HEADER+gap/(FILL*D)
    void=volume*CUT/(R*h.k)
    out=released-void
    driving=drying(h,released,w,1.)
    low,high,linear,quad=hydraulics(gap,length)
    speed=driving['face_m_s']/low
    pressure=linear*speed+quad*speed**2
    pw=.80*h.ps+SHIFT
    p=LIP+pw
    flux=AREA_MASS/(2*3600.)
    jc=flux*released
    jw=flux*(w+MAX_VOLUME*pw/(R*h.k))
    delta=p*jc/(jw-jc)
    for ends in (1,2):
        half=length/ends
        geom=half**2/gap+D/(2*.20)
        critical=log((CUT+delta)/(LIP+delta))*binary(h.k)/((jw-jc)*geom)
        predicted=(LIP+delta)*exp(2*(jw-jc)*geom/binary(h.k))-delta
        # Direct midpoint integration of dp_CO2/dx for the twofold peak.
        # One sheet shared by two adjacent channels, per-wall flux jc, jw.
        pc=LIP
        for L,section in ((half,'slit'),(D/2,'fibre')):
            steps=128
            dx=L/steps
            def slope(x,y):
                z=2*(half-x)/gap if section=='slit' else 1/.20
                return z*2*((jw-jc)*y+p*jc)/binary(h.k)
            for i in range(steps):
                x=i*dx
                pc+=dx*slope(x+dx/2, pc+dx*slope(x,pc)/2)
        assert abs(pc-predicted)<.02
        yield dict(T_C=c,ends=ends, area_cm2=.010/AREA_MASS*10000,void_mL=volume*1.e4,
                   dry_loaded_mmol=10*loaded, void_lost_mmol=10*void, product_mmol=10*out,
                   product_g=10*out*MC, wet_charge_g=10*(w+void*.8*h.ps/CUT)*MW,
                   dry_air_L_min=driving['air_m3']*10/(60*low), dry_Pa=pressure,
                   gas_mouth_CO2_Pa=LIP, gas_mouth_RH=pw/h.ps, critical_peak=critical,
                   deepest_CO2_Pa_at_twofold=predicted,
                   deepest_RH_at_twofold=(p-predicted)/h.ps,
                   nominal_dew_difference_K=h.k-dew(pw),
                   UA_80pct_W_K_per_10g=.8*(45*w-60*released)/(360*(h.k-dew(pw))))

def floor():
    for name,p in (('folded lip',LIP),('flat',CUT),('all vapor head at 45 C',CUT+.8*sat(318.15))):
        demand=G+K*log(P_ATM/p)
        yield dict(route=name, ceiling_Pa=p, min_electric_kWh_t=demand, low_power_USD_t=demand*.0585,
                   US_USD_t=demand*.0851, power_limit_if_alone=5000/demand)

if __name__=='__main__':
    output('test.csv',(r for c in (25.,35.,45.) for r in coupon(c)))
    output('floor.csv',floor())
    example=Hour(40.,.13,100000.,sat(313.15))
    output('trap.csv',[credit(example,22.,.30)])
