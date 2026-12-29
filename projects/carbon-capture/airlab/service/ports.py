"""Cost and leakage ceilings for distributed air slots on compact 218 media."""
from robust import *
from refrigeration import sites
def geometry(period,rho=1.20,mu=1.8448e-5,speed=.09422767987,gap=.001):
    L=period/2
    width=.10*period
    lateral=speed*L/gap
    vport=speed*period/width
    re=2*rho*lateral*gap/mu
    friction=6*mu*speed*L**2/gap**3
    # Assumed entrance and turning losses in addition to the path resistance.
    minor=.75*rho*(lateral*lateral+vport*vport)
    return dict(pitch_mm=period*1000,slot_mm=width*1000,rho=rho,mu=mu,
             side_m_s=lateral,inlet_m_s=vport,Re=re,friction=friction,
             minor=minor,added_Pa=2*(friction+minor),slot_m_per_m2=2./period)
def compare(row,plant):
    z,_=rebase(row)
    if z['status']!='pass':return
    dry=next(x for x in stability(row) if x['anchor']=='dry' and x['Ea_kJ_mol']==80)
    plant=replace(plant,cycle_life=min(plant.cycle_life,int(dry['cycle_to_90'])))
    r,b,old,d,k,c=calculate(row,plant,'hp','design_loop',details=True)
    if z['recovery']*b.net_product<.745:return
    # Rebuild even the old assembly for the maximum simultaneous design flow.
    area=d['installed_kg']/3.093157057
    area_active=d['active_kg']/3.093157057
    assert abs(area_active*.09422767987/d['air_max']-1)<1.e-4
    r=dict(r,full_intake=True)
    peak,dp,kp,_=one(r,b,'regional','hp')
    move=50*area_active*b.availability*float(row['n'])/(TARGET*3.6e6)
    def bill(price):
        extra=replace(b,extra_Pa=b.extra_Pa+30.)
        return one(dict(r,installed_headers=price*area,gate_motion_kWh=move),extra,'regional','hp')
    free=bill(0)[0]['at_gate']
    y,v,k2,_=bill(500.)
    slope=(y['at_gate']-free)/500.
    assert slope>0 and abs(dp['air_concurrency']-1)<1e-7
    # Dependence on equipment cost is affine for these accounts.
    check=bill(250)[0]['at_gate']
    assert abs((y['at_gate']+free)/2-check)<1e-5
    env=environment(row['site'].split('_')[0])
    net=.995-(v['kWh']*env['grid']*.001+b.embodied_kg_t+b.media_kg_kg*v['kg_used_t']+10.)*.001
    # At 298.15 K and 100 kPa. Worst event headroom per loaded square metre.
    room=float(row['room_mol_kg'])*3.093157057
    ml=room*8.314462618*298.15/100000.*1.e6
    return dict(site=row['site'],policy=row['policy'],case=b.case,old=old['at_gate'],
        installed_area_m2=area,full_air_m3s=dp['air_design'],original_concurrency=d['air_concurrency'],
        original_headers=k['air_headers']/1.e6,full_headers=kp['air_headers']/1.e6,
        full=peak['at_gate'],added_kWh=v['kWh']-dp['kWh'],motion_kWh=move,
        gate_at_0=free,gate_at_250=check,gate_at_500=y['at_gate'],gate_slope=slope,
        match_original=(old['at_gate']-free)/slope,match_full=(peak['at_gate']-free)/slope,
        twenty_pct_cut=(.8*peak['at_gate']-free)/slope,match_five=(5-free)/slope,
        gate_change_pct=100*(y['at_gate']/peak['at_gate']-1),net_at_500=net,
        net_cost_500=y['stored']/net if net>0 else None,
        max_air_ml_m2=ml,max_air_ml_m2_600s_min=ml/10.,extra_dead_mm=room*8.314462618*298.15)
def run(raw):
    for r in raw:
        for p in BASE,LEAN:
            x=compare(r,p)
            if x:yield x
if __name__=='__main__':
    save(HERE/'gap.csv',[geometry(p,*a) for p in (.025,.05,.075,.10,.20,1.) for a in [(1.2,1.8448e-5),(1.35,1.97e-5)]])
    save(HERE/'ports.csv',run(records(True)))
