"""Amount and channel diagnostics for experiments. No kinetic performance granted."""
from design import *
def charges():
    for name,mass in AMINE.items():
        # 0.25 g of recovered dry B90 per coupon batch
        F=.25*.213/CL # mmol
        for eq in [3,10]:
            charge=F*eq*mass
            prices={'E':25/.450,'P':46/.445,'G':240/.4,'T':428/.43}
            r=bill(.213,name,'proposal')
            yield dict(pair=name,handle_mmol=F,equivalents=eq,free_diamine_g=charge,
                bare_reagent_USD_kg=prices[name],charge_only_USD=prices[name]*charge/1000,
                stoichiometric_charge_USD_kg_finished=r['amine_kg_kg']*prices[name],
                expected_dry_g=.25*r['finished_kg'],N_percent=1.40067*r['N_mol_kg'],
                ACN_reference_ml=.25*50,net_diamine_g=.25*r['diamine_kg'],NaCl_g=.25*r['NaCl_kg'])
def gaps():
    v=.10
    mu=1.85e-5
    c=PC/(R*T*1000)
    rho=1.16
    eff=.65
    removal=.50
    cost=.0851
    q=DESIGN[218][0]
    for w in [.1,.2,.4]:
        for a in [.25,.50,1.00]:
            for r in [150,220,350]:
                L=.020;phi=a/(a+w);gap=a*.001
                u=v/phi
                dh=2*gap
                P=12*mu*L*u/gap**2
                m=r*L*(1-phi)
                # Filling time from empty at constant capture fraction. All cells in parallel.
                tau=m*q/(c*v*removal)
                per_t=1e6/44.0095/(c*removal)
                yield dict(full_wall_mm=w,gap_mm=a,wall_bulk_kg_m3=r,open_fraction=phi,channel_velocity=u,
                    Re=rho*u*dh/mu,dp_clean_Pa=P,dry_kg_m2=m,mmol_at_capacity_20mm_square=m*q*.4,
                    coupon_g=m*.4,feed_min_to_fill_at_50pct=tau/60,
                    kWh_t_core=P*per_t/(eff*3.6e6),USD_t_core=P*per_t*cost/(eff*3.6e6))
def pores():
    mu=1.85e-5
    for p in [5,10,25,50,100]:
        for length in [.2,8,20]:
            yield dict(pore_um=p,depth_mm=length,dp_reference_Pa=32*mu*.1/.8*(length*.001)/(p*1e-6)**2)
if __name__=='__main__':
    save('lab_charges.csv',charges())
    save('channels.csv',gaps())
    save('pores.csv',pores())
