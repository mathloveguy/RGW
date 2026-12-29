"""Sparse benzylic graft alternative, mass and aperture necessary conditions."""
from resin import T218, T7269, TAR, C, M, N, EPS, PEI, YEAR, LIFE, IDLE, BZ, EG, s, write
from resin import geometry, speed_screen, economics, drop, PRICES as EPOXIDE_PRICES

# Dry mass balance for one kg after wash. Pure monomers, ideal conversion.
SITES = .026 * N
S0 = 1 - PEI + .03646*SITES
BASE = .04*SITES
SALT = .05844*SITES
WATER = .01802*SITES
CHLORIDE = SITES / S0
VBC = .15262*SITES
MIX = (S0 - VBC)/(.9*.10415 + .1*.13019)
STY, DVB = .9*MIX*.10415, .1*MIX*.13019
k = 1/1.5


def tethering(mn, p):
    # For X = M_i/M_n distributed Gamma(k, rate=k), p is the fraction
    # of attachments able to sample chain N independently.
    z = p*.026*mn/43.069
    cap = (1 + 1/k)*z
    out = dict(Mn_g_mol=mn, effective_fraction=p, independent_links_at_unit_feed=z,
               asymptotic_retained_over_goal=cap, possible=cap>1)
    if cap <= 1:
        return dict(**out, PEI_feed_dry_kg=None, retained_fraction=None)
    lo, hi = 1., 100.
    for _ in range(60):
        r = (lo+hi)/2
        if r*(1-(1+z/r/k)**(-1-k)) < 1:
            lo = r
        else:
            hi = r
    assert abs(hi*(1-(1+z/hi/k)**(-1-k))-1) < 1e-9
    return dict(**out, PEI_feed_dry_kg=PEI*hi, retained_fraction=1/hi)


def interface(vp, pore_nm, reach_nm):
    """Optimistic accessible polymer fraction beside long cylindrical pores."""
    exposed = min(1.,1.05*vp*((1+2*reach_nm/pore_nm)**2-1))
    area = 4e3*vp/pore_nm
    local = VBC/(S0*exposed)
    mol = local/.15262
    fraction = mol/(mol+(1-local)/.106754) if local<=1 else None
    return dict(bare_mL_g=vp, bare_nm=pore_nm, reach_nm=reach_nm,
                area_m2_g=area, tethers_nm2=CHLORIDE*602.214076/area,
                exposed_fraction=exposed, local_VBC_mass_min=local,
                local_VBC_mole_min=fraction,
                min_reach_for_all_nm=pore_nm/2*((1+1/(1.05*vp))**.5-1))


def envelope(t, vp, wet, anchors, por=.20):
    # Fixed total dry kg. Vp mL/g precursor, wet mL/g adsorbate,
    # minimum connected gas void por, common 1.05 g/mL skeleton.
    needed = t.q * M + .018015*t.water
    bare = vp - por*(vp + 1/1.05)
    k_mass = (1 - (S0 if anchors else s))/PEI
    wmax = (bare-wet*needed)/(k_mass*(bare + 1/1.05))
    qref = .130/M*PEI/.50
    wmin = PEI*t.q/qref
    if not anchors:
        assert abs(k_mass - 1 - (134.18*BZ+174.20*EG)/43.069) < 1e-10
    return dict(target=t.name, chemistry='tether' if anchors else 'epoxide',
                bare_mL_g=vp, sorbate_displacement_mL_g=wet, open_void=por,
                dry_PEI_max=wmax, PEI_min_at_Hua25=wmin, CO2_eff_min=t.q*.043069/wmax,
                nonempty_under_Hua=wmax >= wmin)


def price(label, pei, solids, support, base, process, passed):
    dry = tethering(10000,.60)['PEI_feed_dry_kg']
    cost = (dry*pei/solids + S0*support + BASE*base + process)/passed
    return dict(case=label, PEI_USD_kg=pei, PEI_solids=solids, support_USD_kg=support,
                NaOH_USD_kg=base, processing_per_kg_before_rejection=process,
                pass_fraction=passed, kg_feed_dry_per_kg=(S0+dry+BASE)/passed,
                USD_finished_kg=cost)


PRICES = [price('PEI_plus_support',22,1,3,0,0,1),
          price('illustration',22,.95,5.25,1,1.5,.90),
          price('price_break',4,1,1,1,.50,.95)]


def threshold(t, case, vp):
    # Necessary support price in the chosen bed. No diffusion penalty,
    # maximum bead diameter and perfect capture.
    p = geometry(t,vp,29.5,0,S0)
    sec = p['bed_kg_m3']*t.depth*t.q/(t.speed*C)
    fan = drop(t,1.25)[1]
    cap = (5-fan)*LIFE*t.q*M/(1000*(IDLE+sec))
    max_support = case['support_USD_kg'] + (
        cap-case['USD_finished_kg'])*case['pass_fraction']/S0
    return dict(target=t.name, case=case['case'], bare_mL_g=vp,
                min_fan_USD_t=fan, kg_kg_y_cap=YEAR*t.q*M/(IDLE+sec),
                max_price_kg=cap, max_support_dry_USD_kg=max_support)


def cost_window(t, case, vp):
    """Maximum dry PEI loading conditional on zero diffusion and all listed costs."""
    is_tether = 'support_USD_kg' in case
    shape = envelope(t, vp, 1, is_tether)
    K = (1-(S0 if is_tether else s))/PEI
    support = case['support_USD_kg' if is_tether else 'PS_dry_USD_kg']
    intercept = (support + case['processing_per_kg_before_rejection'])/case['pass_fraction']
    slope = (case['USD_finished_kg'] - intercept)/PEI
    assert slope > 0
    budget = (5-drop(t,1.25)[1])*LIFE*t.q*M/1000
    feed0 = 1000*(1-EPS)*t.depth*t.q/((vp+1/1.05)*t.speed*C)

    def bought(w):
        return (intercept+slope*w)*(IDLE+feed0/(1-K*w))

    lo,hi = 0.,1/K
    for _ in range(55):
        w = (hi+lo)/2
        if bought(w) <= budget:
            lo = w
        else:
            hi = w
    joint = min(lo,shape['dry_PEI_max'])
    # eta here means CO2 per nominal N. At given eta, price ceiling on wet PEI.
    need = shape['PEI_min_at_Hua25']
    cap = budget/(IDLE+feed0/(1-K*need))
    retention = tethering(10000,.60)['retained_fraction'] if is_tether else case['coat_retention']
    maxprice = case['PEI_USD_kg'] + ((cap-intercept-slope*need)*case['pass_fraction']*
                                     case['PEI_solids']*retention/need)
    return dict(target=t.name, chemistry=shape['chemistry'], case=case['case'],
                bare_mL_g=vp, PEI_cap_cost_only=lo, PEI_cap_swollen_void=shape['dry_PEI_max'],
                PEI_min_Hua25=need, required_eff_cost_void=t.q*.043069/joint if joint else None,
                nonempty_at_Hua25=joint>=need, PEI_price_cap_Hua25_excl_void=maxprice)


def supply(t, case, vp, recovery=.765, power=85.10, warranty=16000):
    """Relax diffusion and use the minimum pressure over the allowed bead sizes."""
    is_tether = 'support_USD_kg' in case
    geom = geometry(t,vp,29.5,0,S0 if is_tether else s)
    price_kg = case['USD_finished_kg']
    seconds_per_mol = geom['bed_kg_m3']*t.depth/(C*t.speed*recovery)
    fan = drop(t,1.25)[1] * power/(TAR*recovery)
    cycles = min(warranty,LIFE/(IDLE+seconds_per_mol*t.q))
    rate = LIFE*M*(5-fan)/1000
    margin = rate-price_kg*seconds_per_mol
    budget = (5-fan)*cycles*t.q*M/1000
    retained = tethering(10000,.60)['retained_fraction'] if is_tether else case['coat_retention']
    pei_cap = case['PEI_USD_kg'] + (
        budget-price_kg)*case['pass_fraction']*case['PEI_solids']*retained/PEI
    return dict(target=t.name, chemistry='tether' if is_tether else 'epoxide',
        case=case['case'], bare_mL_g=vp, recovery=recovery, USD_MWh=power,
        warranty=warranty, max_cycles=cycles, min_fan=fan,
        min_media_fan=fan+1000*price_kg/(cycles*t.q*M),
        price_cap_kg=budget, PEI_price_cap_kg=pei_cap,
        price_cap_continuous_kg=rate/seconds_per_mol,
        finite_q_in_relaxation=margin>0, min_q_if_feasible=max(
            1000*price_kg/(warranty*M*(5-fan)), price_kg*IDLE/margin) if margin>0 else None)


def main():
    assert abs(S0 + PEI + BASE - SALT - WATER - 1) < 1e-12
    assert abs(STY + DVB + VBC - S0) < 1e-12
    print('Support kg, sites mol, Cl mmol/g:',S0,SITES,CHLORIDE)
    print('Styrene, DVB, VBC kg:',STY,DVB,VBC)
    print('Mole fractions:',.9*MIX/(MIX+SITES),.1*MIX/(MIX+SITES),SITES/(MIX+SITES))
    print('NaOH, NaCl, net water kg:',BASE,SALT,WATER)
    print('Min effective fraction for 95% retention at Mn 10k:',
          k*(.05**(-1/(k+1))-1)*43.069/(.95*.026*10000))
    write('tethers.csv',(tethering(mn,p) for mn in (600,1800,10000) for p in (.3,.6,1.)))
    write('window.csv',(envelope(t,v,w,j) for t in (T218,T7269) for j in (False,True)
                        for v in (1.22,1.90) for w in (0.,1.)))
    write('tether_costs.csv',PRICES)
    write('limits.csv',(threshold(t,c,v) for t in (T218,T7269) for v in (1.22,1.90) for c in PRICES))
    write('cost_window.csv',(cost_window(t,c,v) for t in (T218,T7269) for v in (1.22,1.90)
        for c in EPOXIDE_PRICES + PRICES if c['case'] in ('PEI_plus_support','illustration','price_break')))
    write('supply.csv',(supply(t,c,v) for t in (T218,T7269) for v in (1.22,1.90)
        for c in EPOXIDE_PRICES + PRICES if c['case'] in ('PEI_plus_support','illustration','price_break')))
    pores = [(1.22,29.5),(1.90,29.5),(1.90,100.)]
    write('interface.csv',(interface(v,d,r) for v,d in pores for r in (1.,3.,5.)))
    cases = [(t,geometry(t,v,d,w,S0)) for t in (T218,T7269) for v,d in pores for w in (0,1)]
    write('tether_transport.csv',(speed_screen(t,p) for t,p in cases))
    write('tether_trade.csv',(economics(t,p,c) for t,p in cases for c in PRICES))


if __name__ == '__main__':
    main()
