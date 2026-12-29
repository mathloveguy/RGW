"""Matched mass, purge and heat transfer requirements. Necessary design screens only."""
from pathlib import Path
from math import log,exp,sqrt
import csv,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'sites'))
from design import PC,PW,DESIGN,R,T
def save(name,rows):
    rows=list(rows)
    with open(HERE/name,'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(v,'.10g') if isinstance(v,float) else v for k,v in r.items()})
DATA={218:(6.498229111,.09422767987,85.69885705),7269:(7.85677339,.07798069136,89.60414027)}
def purge(V,c,p,max_purity=.995):
    kin=.00009
    pressure=(100000-PC-PW)*.001
    coef=V/(R*T)+kin
    def leg(z):return z*(1+log(101.325/z))
    # p is the residual inert partial pressure, kPa.
    end_mol=p*coef
    return dict(Pa_inert=1000*p,residual_mol_kg=end_mol,ideal_inert_kJ_kg=(leg(pressure)-leg(p))*R*T*coef,
        time_inert_s=log(pressure/p)*coef*R*T/.005,
        carbon_min_995=end_mol*max_purity/(1-max_purity),max_end_kPa=c*(1-max_purity)/max_purity/coef,
        gross_dry_fraction=c/(c+end_mol),permitted_leak_mL_10g=1.e4*(c*(1-max_purity)/max_purity-end_mol)*R*T/100)
def panel(t,w=.0002,g=.0005,n=6,density=220,design_power=1000.,kair=.0306,
          h=300.,ks=.10,skin=.000033,service=.00005):
    # Preserve previous active face loading and dry feed rate. Add hardware outside the wall mass.
    depth,u,hot=DATA[t]
    loading=476*depth*.001
    C,W,half,p50,H=DESIGN[t]
    lam=1.8448e-5
    L=loading/(density*w/(w+g))
    fraction=g/(g+w)
    speed=u/fraction
    dp=12*lam*L*speed/g**2
    # One shared sealed heat exchange plane per n pitches, plus equivalent water passage.
    plate_area=1/(density*w*n)
    wall_Al=plate_area*skin*2710
    fluid=plate_area*service*1000
    face_factor=1+(skin+service)/(n*(w+g))
    qhalf=design_power*density*w*n/2
    resistance=w/ks+g/kair
    Tmax=qhalf*(1/h+n*resistance/4)
    Ueff=design_power/Tmax
    gas=(w+g)/(density*w)-1/1123.1+.002/loading
    old=1/476-1/1123.1+.002/loading
    cp=(wall_Al*.899+fluid*4.18)
    ph=p50*exp((1/T-1/(hot+273.15))*H/R)
    mon=C*(1+p50/PC)
    ref_hot=mon*1500/(1500+ph)
    delta=C-ref_hot
    return dict(target=t,sheet_um=w*1e6,gap_um=g*1e6,interval=n,rho=density,aperture_fraction=fraction,
                heat_power_W_kg=design_power,slit_density=kg_in(w,g,density),flow_path_mm=L*1000,face_factor=face_factor,
                face_m2_kg=face_factor/loading,channel_speed=speed,channel_Re=1.168826479*speed*2*g/lam,
                dp_Pa=dp,dp_kWh_t=dp*1e6/44.0095/(PC/(1000*R*T))/.745/.65/3.6e6,
                panel_kg_m2=loading,area_m2_kg=plate_area,Al_kg_kg=wall_Al,fluid_kg_kg=fluid,
                heat_capacity_added=cp,extra_heat_kJ_kg=cp*(hot-25),peak_K=Tmax,conductance_W_K_10g=.01*Ueff,
                old_L_kg=old*1000,free_L_kg=gas*1000,hot_P50=ph,equilibrium_q_at_1p5=ref_hot,
                ideal_swing=delta,plate_heat_GJ_t=cp*(hot-25)/delta/.0440095/1000,
                flow_min_half=loading*C*.5/(u*(PC/(1000*R*T))*.745*60),
                dense_heat_USD_t=cp*(hot-25)/delta/.0440095/1000*5.3764648472)
def kg_in(w,g,r):return r*w/(w+g)
def cases():
    for t in DATA:
        for w in [100,200,400]:
            for g in [250,500,1000]:
                for n in [2,4,6,8,10,16]:
                    yield panel(t,w*1.e-6,g*1.e-6,n)
def evacuate():
    for target in DATA:
        b=panel(target)
        for tag,z in [('reference',b['old_L_kg']),('slit',b['free_L_kg'])]:
            for p in [.25,.5,1.,1.5]:
                for c in [.75,1.,1.5,2.,b['ideal_swing']]:
                    result=purge(z*.001,c,p)
                    yield dict(target=target,design=tag,gas_L_kg=z,product_mol_kg=c,**result)
if __name__=='__main__':
    save('slits.csv',cases());save('purge.csv',evacuate())
    save('stress.csv',(dict(gas_conductivity=k,contact=h,**panel(t,n=n,kair=k,h=h))
        for t in DATA for n in [4,6,8] for k in [.015,.0306] for h in [100.,300.,600.]))
