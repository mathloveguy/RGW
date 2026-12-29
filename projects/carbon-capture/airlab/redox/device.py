"""Conditional N5-dGA material, contactor, energy and purchase tests. Standard library."""
from math import log,pi
from pathlib import Path
import csv
from traces import save,XC,XW,VM,MASS

HERE = Path(__file__).resolve().parent
def read(name):
    with (HERE/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
obs = {(r['case'],r['stop']):r for r in read('integrals.csv')}
check = {r['item']:float(r['value']) for r in read('checks.csv')}
def get(name,when='95pct',item='conditional_mol_kg'):
    return float(obs[name,when][item])
M = 44.0095  # g/mol
MW = 18.01528
T = 298.15
R = 8.314462618
C = 420e-6*(1e5-.8*3169.929339)/(R*T)  # ordinary humid air in mol/m3
Q = check['Fig3A_wet_mean']
W = Q*.13*M/MW
Q95 = get('up_wet_C')
W95 = get('up_water')
ACTIVE = .45
RELEASE = .95
ETA = .65
RATE = .07
CRF = RATE/(1-(1+RATE)**-25)
PRICE = .0851  # 2025 USD/kWh
REF = 59.  # USD/kg, paper Table 8 rounded
COST = REF*1.0921067404 # 2022 to 2025 general deflator
NOM = .745 # fraction of inlet carbon delivered
K = log(2)/(60*9.452968174)
CYC = 8760*.98/12
BASE = 1000000/M # mol per tonne
RHO_COL = MASS*.001/(pi*.0046**2*.06/4)
TARGETS = {218:(2.361344975,1.616980805),7269:(2.511459652,.4799048421)}

def budgets():
    for key,q,w in [('Table2',Q,W),('breakthrough_95',Q95,W95),
                    ('Fig3A_plus_breakthrough_W',Q,W95),
                    ('release_only_proxy',get('release_C','end'),get('release_water','end'))]:
        for recipe,(a,b) in TARGETS.items():
            fmin = a/q
            fmax = min(1.,b/w)
            yield dict(basis=key,target=recipe,active_C=q,active_W=w,ratio=q/w,
                       active_fraction_low=fmin,active_fraction_high=fmax,
                       interval_possible=int(fmin<=fmax),q_at_45pct=ACTIVE*q,w_at_45pct=ACTIVE*w,
                       min_CO2_fraction_retained_at_45pct=a/(ACTIVE*q),
                       max_support_W_at_45pct=(b-ACTIVE*w)/(1-ACTIVE),
                       max_W_per_kg_active=b*q/a,water_divisor_required=max(1.,a*w/(b*q)),
                       water_blank_equivalent_s=max(0,w-b*q/a)*MASS*60*VM/(1000*XW)
                       if 'breakthrough' in key else '')

def checks():
    Cnom = 9.48*1000*Q*RELEASE/BASE # t CO2/cycle
    # Extrapolate the authors' laboratory masses and charges to a kg of dry, finished solid.
    per_kg = .333/.000020
    def item(name,v,u):
        return dict(item=name,value=v,unit=u)
    for tag,density in [('from_qV',52.6/Q),('reply_1',35),('reply_2',27),('tube',RHO_COL)]:
        yield item('density_'+tag,density,'kg/m3')
        yield item('volume_for_4000_actual_'+tag,4000*BASE/(CYC*Q*RELEASE*density),'m3')
    for name,v,u in [
       ('W_from_ratio',W,'mol/kg'),('required_dry_for_local_support',Q-W,'mol/kg'),
       ('min_CO2_gain_per_water', (Q-check['Fig3A_dry_mean'])/W, 'molar'),
       ('W_integral_offset_to_Table2',(W95-W)*MASS*60*VM/(1000*XW),'s'),
       ('W_residual_per_s_at_65mg',1000*XW/VM/(MASS*60),'mol/kg'),
       ('extra_gas_volume_equivalent_to_Table2_correction',(W95-W)*MASS*VM/XW,'mL_STP'),
       ('carbon_input_limit_50pct',Q*.5*MASS*VM/(1000*XC),'min'),
       ('hot_loss_as_written',.027*4.71e-4*10/.0025+1.40*9.97e-5*45/.01,'W'),
       ('t95_if_mean_power_held',.64*60*check['Fig3D_release_t95_per_g']/(Q*RELEASE*M),'GJ/t'),
       ('CO2_heat_alone',60.7/M,'GJ/t'),
       ('Table2_and_W95_exchange',42*(W95-W)/(Q*RELEASE*M),'GJ/t_if_both_released'),
       ('gross_output_12h',Cnom*CYC,'t/y'),
       ('needed_for_4000_actual',4000*BASE/(1000*Q*RELEASE*CYC),'t_sorbent'),
       ('needed_for_4000_nameplate',4000*BASE/(1000*Q*RELEASE*730),'t_sorbent'),
       ('max_cycle_time_for_4000_actual',8760*.98*Cnom/4000,'h'),
       ('Table8_stock_finance_2025',COST*CRF*BASE/(Q*RELEASE*CYC),'USD/t'),
       ('Table8_full_uptake_cycles_for_5_USD',COST*BASE/(5*Q*RELEASE),'cycles'),
       ('Table8_same_if_replaced_at_500',COST*BASE/(Q*RELEASE*500),'USD/t_undiscounted'),
       ('Table8_price_by_components',.333*160+.667*4.148+3,'USD2022/kg'),
       ('Table8_price_reindexed',COST,'USD2025/kg'),
       ('TEPA_contact_bath',per_kg*.025,'L/kg_product'),
       ('ethanol_contact_after_grafting',per_kg*.17,'L/kg_product'),
       ('TEPA_return_required_if_all_3_on_loss',1-3/(4.148*(per_kg*.025*.998-.667)),'fraction'),
       ('W_max_clock_s_for_0.1',.1*MASS*60*VM/(1000*XW),'s'),
       ('N_equiv_nominal',.667*1000/189.3*5,'mol/kg'),
       ('N_utilization_if_neat_TEPA',Q/(.667*1000/189.3*5),'CO2/N'),
       ('Ar_volume_per_t_if_10_sccm',10*check['Fig3D_release_t95_per_g']*BASE/(Q*RELEASE)*.001,
         'm3_STP/t'),
       ('peak_dry_C_upper',get('release_C','end','x_max')/(1-get('release_water','end','x_max')),
        'mole_fraction'),
       ('fan_dp_max_if_alone',5/PRICE*ETA*3.6e6*C*NOM/BASE,'Pa'),
       ('air_per_t',BASE/(C*NOM),'actual_m3/t')]:
        yield item(name,v,u)

def support():
    # Replace graphene by a lower-cost active scaffold. Keep stoichiometry and processing tariff only as hypotheses.
    deflator=1.0921067404
    volume=.667/(.333*.998) # L/kg dry support = cm3/g
    noncarrier=4.148*.667+3
    for retention in (1,.9,.8,.7,.6,.5):
        for share in (1.,.50):
            amount=Q*retention*RELEASE/BASE
            allowable=5*share*amount*CYC/CRF/deflator
            yield dict(capacity_retention=retention,share_of_5_USD=share,uptake=Q*retention,
                uptake_if_45pct=ACTIVE*Q*retention,TEPA_cc_g_carrier=volume,
                pore_cc_g_at_80pct_fill=volume/.8,min_m2_g_for_50nm=volume*1000/50,
                min_m2_g_for_10nm=volume*1000/10,
                total_allowed_2022_USD_kg=allowable,max_2022_USD_kg_scaffold=(allowable-noncarrier)/.333,
                cycles_if_free_scaffold_no_finance=noncarrier*deflator/(5*share*amount),
                cycles_if_amine_only_no_finance=4.148*.667*deflator/(5*share*amount))

def electrochemical():
    norm=.22 # GJ m2 yr per tonne squared, applies to the cited operating point only
    for market,price in (('US',PRICE),('New Mexico',.0585),('Korea',.1275969)):
        a=norm*price/.0036
        yield dict(market=market,USD_kWh=price,max_kJ_mol=5/price*3600/BASE,
                   BCC_retained_min_fraction_218=TARGETS[218][0]/6.2,
                   BCC_retained_min_fraction_7269=TARGETS[7269][0]/6.2,
                   norm_power_cost_per_unit_rate=a,max_t_m2_y_if_5=5/a,
                   rate_at_best_face_price=5/(2*a),max_installed_USD_m2=25/(4*a*CRF),
                   implied_rate_if_complete_reversible=191.9732*.0036/norm)

def repricing():
    # Mechanical sensitivity on the paper's costs. Substitute electricity once.
    # All capacity factors refer to the 4,000 t/y nameplate.
    deflator = 1.0921067404
    grid = 770.9*.45359237/.958
    for ref in ('solar PV','wind'):
        row = 'Fig5D_ESA-'+ref+'_'
        cc = check[row+'CAPEX']
        fixed = check[row+'Fixed OPEX']
        service = check[row+'Transport & Stroage']
        for cf in (.98,.90):
            for x0 in (0.,.0176):
                f = deflator*(1-x0)
                cap = cc*f*.98/cf
                om = fixed*f*.98/cf
                ts = service*f
                need = 4000*BASE/(730*Q*RELEASE)
                stock_gap = COST*(need-9480)*CRF/(4000*cf)
                for mode in ('paper_aux', 'fan_only_aux'):
                    aux = .99/.0036 if mode=='paper_aux' else 780*BASE/(C*NOM*ETA*3.6e6)
                    power = 3.4/.0036 + aux
                    net = 1-grid*power/1e6
                    gross = cap+om+ts+stock_gap+power*PRICE
                    yield dict(Fig5D_anchor=ref,source_net_deduction_assumed=x0,uptime=cf,
                        aux=mode,kWh_t=power,nonvariable_capital=cap,nonvariable_OM=om,
                        transport_storage=ts,extra_active_initial_capital=stock_gap,power=power*PRICE,
                        USD_gross=gross,t_after_grid=net,USD_after_grid=gross/net)

def energy():
    peak_dry = get('release_C','end','x_max')/(1-get('release_water','end','x_max'))
    fan_ideal = 780*BASE/(C*NOM*3.6e6)
    for case,kw in [('Shu_lab_cell',537*BASE/3600),('Hou_BCC_cell',95.6*BASE/3600),
                    ('Shen_regeneration_basis',3.40/.0036),('Shen_aux_basis',.99/.0036),
                    ('Shen_both_bases',(3.40+.99)/.0036),('Shen_CO2_heat_only',60.7*BASE/3600),
                    ('tube_fan_ideal',fan_ideal),('tube_fan_eta65',fan_ideal/.65),
                    ('release_polish_ideal_infinitesimal',-log(peak_dry)*R*T*BASE/3.6e6),
                    ('reversible_dry_air_plus_compression',191.9732)]:
        yield dict(basis=case,kWh_t=kw,US_2025=PRICE*kw,NewMexico_2025=.0585*kw,
                   Korea_2025=.1275969*kw,power_ceiling_at_5_USD_MWh=5000/kw)

# Optimistic upper envelope on delivered throughput. During adsorption x is the
# fraction of a fresh Q occupied. k is the fastest allowed local rate here.
A=.80
def tau(s):
    if s<=1-A:
        return A/s
    if s>=1:
        return -log(1-A)
    return (1-s)/s+log(s/(1-A))

def root(f,lo,hi):
    assert f(lo)>=0 and f(hi)<=0
    for i in range(65):
        mid=(lo+hi)/2
        if f(mid)>0:lo=mid
        else:hi=mid
    return (lo+hi)/2
BETA = A*RELEASE*Q/BASE # delivered t/kg/cycle
S_MAX=root(lambda s:A*RELEASE/(s*tau(s))-NOM,1-A,1.)
def case(rho,reset,exponent):
    # exponent is the power of v in pressure loss when L is proportional to v.
    cycle_calendar = 8760*3600*.9
    delta = K*reset*60
    def cycles(s):
        return K*cycle_calendar/(tau(s)+delta)
    def bill(s):
        return COST*CRF/(cycles(s)*BETA)
    m=exponent
    record = dict(active_kg_m3=rho,reset_min=reset,dp_velocity_power=m-1,
                  active_min_USD_t=bill(S_MAX),v_ceiling_for_2mm=S_MAX*K*rho*Q*.002/C,
                  budget_ever_positive=int(bill(S_MAX)<5))
    if bill(S_MAX)>=5:return record
    # d(ln affordable face price)/d(ln s) multiplied by positive remaining budget.
    def slope(s):
        z=1. if s<=1-A else (1-s)/(s*tau(s))
        b=5-bill(s)
        return -b + z*(b/m+tau(s)/(tau(s)+delta)*(b+(1+1/m)*bill(s)))
    s=S_MAX if slope(S_MAX)>=0 else root(slope,1.e-5,S_MAX)
    r=A*RELEASE/(s*tau(s))
    h=C/(s*K*rho*Q) # L=h*v
    P=PRICE*13000*h*BASE/(3.6e6*ETA*C*r)
    v=((5-bill(s))/((m+1)*P))**(1/m)
    Y=cycles(s)*BETA*rho*h*v
    assert 0 < v < 1 and r>=NOM-1e-12
    face=5-bill(s)-P*v**m
    record.update(s=s,delivered_fraction=r,ads_min=tau(s)/(60*K),v_m_s=v,
        depth_mm=1000*h*v,loss_Pa=13000*h*v**m,cycles_year=cycles(s),t_m2_year=Y,
        active_USD_t=bill(s),fan_USD_t=P*v**m,face_USD_t=face,
        max_bare_face_USD_m2=face*Y/CRF,max_serviced_face_USD_m2=face*Y/(CRF+.0295),
        cost_if_only_500_cycles_USD_t=COST/(500*BETA),
        contact_time_s=h,mass_25mm_coupon_mg=1e6*rho*h*v*.025**2,
        flow_25mm_coupon_L_min=.025**2*v*60000)
    return record

if __name__=='__main__':
    save('material.csv',budgets())
    save('reconciliation.csv',checks())
    save('power.csv',energy())
    save('prices.csv',repricing())
    save('redox.csv',electrochemical())
    save('support.csv',support())
    # Short resets first so all optional columns exist in the first row.
    save('device.csv',(case(r,t,j) for r in (52.6/Q,27.,35.,RHO_COL)
         for t in (30.,check['Fig3D_release_t95'],65.,120.) for j in (2,3)))
