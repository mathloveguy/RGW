"""Site densities and required dry, wet and hydrated-site responses. No property is fitted here."""
from pathlib import Path
from math import log,exp,pi
import csv
HERE=Path(__file__).resolve().parent
CL=.03545
HCL=.03646
H2O=.01801528
T=298.15
R=.008314462618
PW=3169.929339*.80
PC=(100000-PW)*.000420
DESIGN={7269:(2.511459652,.4799048421,5.294572536,6.973217785,107.1541134),
       218:(2.361344975,1.616980805,9.452968174,9.707865665,114.505578)}
AMINE={'E':.06010,'P':.07413,'G':.10218,'T':.08815}
CARRIER={'A93':(.2190,.002,2.40),'B90':(.2130,.006,4.40),'C85':(.2040,.005,2.20),
         'B90H':(.0750,.004,585)}
# Fractions of original halides consumed as single tethers and double link ends.
# Remainder as OH. Last two entries are active polymer fraction and usable site fraction.
SCENARIO={'ideal':(1,0,1,1),'proposal':(.90,.05,.96,.85),'difficult':(.70,.20,.90,.65)}
def save(name,rows):
    rows=list(rows)
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with open(HERE/name,'w',newline='') as f:
        w=csv.DictWriter(f,keys,lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:format(x,'.10g') if isinstance(x,float) else x for k,x in r.items()})
def bill(wt,pair,mode):
    single,double,active,available=SCENARIO[mode]
    F=wt/CL
    solo=single*F
    bridge=double*F/2
    hydroxyl=(1-single-double)*F
    consume=(solo+bridge)*AMINE[pair]
    polymer=1.+consume+hydroxyl*H2O-HCL*F
    mass=polymer/active
    NaOH=.039997*F
    salt=.058443*F
    assert abs(1+consume+NaOH-(polymer+salt+H2O*(solo+2*bridge)))<.0001
    return dict(mol_Cl=F,single_mol=solo,bridges_mol=bridge,OH_mol=hydroxyl,
        diamine_kg=consume,NaOH_kg=NaOH,NaCl_kg=salt,formed_water_kg=H2O*(solo+2*bridge),
        polymer_kg=polymer,added_frame_kg=mass-polymer,finished_kg=mass,
        N_mol_kg=2*(solo+bridge)/mass,mono_mol_kg=solo/mass,
        accessible=available*solo/mass,amine_kg_kg=consume/mass,carrier_kg_kg=1./mass)
def screen():
    for carrier,(w,sd,A) in CARRIER.items():
        for code in AMINE:
            for scenario in SCENARIO:
                row=bill(w,code,scenario)
                yield dict(carrier=carrier,pair=code,scenario=scenario,**row,
                    lower_sites=bill(w-sd,code,scenario)['accessible'],
                    upper_sites=bill(w+sd,code,scenario)['accessible'],
                    support_handles_nm2=row['mol_Cl']*602.214076/A)
def limits(M,target):
    C,W,t,p,h=DESIGN[target]
    y=C/M
    z=W/C
    out=dict(target=target,accessible=M,carbon_fraction=y,
             impossible=int(y>=1),water_per_carbon=z,max_affinity_gain=1/(1-z),
             min_dry_heterogeneous=max(0,C-W),co2_half_min=t,k_s=log(2)/(60*t),
             original_half_Pa=p,original_site_requirement=C*(1+p/PC),
             original_heat_kJ_mol=h)
    if y>=1:return out
    dy=(C-W)/(M-W)
    out.update(min_dry_identical=dy*M,carbon_half_Pa=PC*(1-y)/y,
               free_C_threshold_kJ_mol=-R*T*log(y/(1-y)*1e5/PC),
               dry_G_limit=-R*T*log(dy/(1-dy)*1e5/PC),
               conditional_water_min_G=-R*T*log(z/(1-z)*1e5/PW))
    return out
def linked(M,target,hb=0.,outside=0.):
    C,W,*_=DESIGN[target]
    budget=(W-outside-(M-C)*hb)/C
    r=dict(target=target,accessible=M,base_hydrated=hb,background_water=outside,
           available_for_C=budget,impossible=int(budget<0 or M<C))
    if 0<budget<1 and C<M:
        r['G_water_C_min']=-R*T*log(budget/(1-budget)*1e5/PW)
        r['G_water_B_at_hb']=(-R*T*log(hb/(1-hb)*1e5/PW)) if hb>0 else None
        r['max_gain']=(1-hb)/(1-budget)
        r['min_dry_C']=M*C/(C+(M-C)*r['max_gain'])
    return r
def mass_limits(rows):
    for r in rows:
        if r['carrier']!='B90':continue
        for t in DESIGN:
            d=limits(r['accessible'],t)
            yield dict(pair=r['pair'],scenario=r['scenario'],**d,minimum_C_per_N=DESIGN[t][0]/r['N_mol_kg'],
                       maximum_W_per_N=DESIGN[t][1]/r['N_mol_kg'])
def hydration(rows):
    for r in rows:
        if r['carrier']=='B90' and r['scenario']=='proposal':
            for t in DESIGN:
                for hb in (0.,.05,.10,.20,.40):
                    for w in (0.,.10,.25,.50):
                        yield dict(pair=r['pair'],**linked(r['accessible'],t,hb,w))
def thickness():
    def half(x):
        return 1.-8./pi**2*sum(exp(-j*j*pi*pi*x/4)/(j*j) for j in range(1,120,2))
    lo,hi=.001,2.
    for _ in range(60):
        mid=(lo+hi)/2
        if half(mid)>.5:hi=mid
        else:lo=mid
    for t,(C,W,h,_,__) in DESIGN.items():
        for L in (.1,.25,.5,1.,2.,5.,10.,25.,50.,100.):
            yield dict(target=t,half_wall_um=L,dimensionless_half=hi,
                       min_diffusivity_m2_s=hi*(L*1e-6)**2/(60*h))
if __name__=='__main__':
    rows=list(screen())
    save('grafts.csv',rows)
    save('limits.csv',mass_limits(rows))
    save('hydration.csv',hydration(rows))
    save('diffusion.csv',thickness())
