"""Reject heat and size remaining utility allowances. USD November 2022 per original t."""
from tandem import design, C, D, CO2, H2O, K, PRESS, R_GAS, saturation
from cost import M, FLOW, ELEC, ANNUITY, CCF, TARGET
from burden import RATIO, AUX

COOLING_DUTY = 585/FLOW                           # CM95-B6, GJ/t
COOLING_OVERNIGHT = 14799000*671212/480070       # proportional account 9
CAPITAL = COOLING_OVERNIGHT*ANNUITY
UPKEEP = CAPITAL*RATIO/CCF
KILN = (CO2*4.8338043+H2O*4.0902706+.6052*3.5056079+.0278*3.5877943)/C/M
DENSE = 11.4312874/M


def chilling(t):
    """Additional duty below 30 C for raw gas saturated at 30 C, GJ/t."""
    if t>=30.:
        return 0.
    start = D*saturation(303.15)/(1-saturation(303.15))
    w = saturation(t+273.15)
    retained = D*w/(1-w)
    return (.032*(D+retained)*(30-t)+(start-retained)*43.80036
            +(H2O-retained)*.07533*(30-t))/(C*M)


def account(x,t=20.,dp=1000.,eta=.70,carnot_fraction=None):
    """Fan penalty for the specified equivalent drop at raw gas flow, active cooler duty."""
    # Carbon and water discharged in both drains, gas exit and lean gas at 40 C.
    drain = H2O-x['tail_water']-x['feed_water']-x['product_water']-C*x['water_ppm']/(1e6-x['water_ppm'])
    # Estimate the split for sensible cooling of drain below 30 C.
    ps = min(H2O,saturation(t+273.15))
    inlet = ps/(1-ps)*(D-x['feed_drain'])
    condensation = (44.1373434*drain+.07533*(30-t)*(H2O-inlet))/(C*M)
    # Simplified heat rejection from the steady whole-plant first law.
    feed = K/C * R_GAS*313.15/PRESS
    fan = dp*feed/(1000*eta*FLOW)
    cold = chilling(t)
    chiller = 0.
    if cold>0 and carnot_fraction:
        cop = carnot_fraction*(t+273.15-5)/(35-(t-5))
        chiller = cold/(cop*.0036)
    cool = x['heat_GJ_t']+KILN+DENSE+condensation+.0036*(x['power']/ELEC+fan+chiller)
    scale = cool/COOLING_DUTY
    variable = scale*AUX
    hardware = scale*(CAPITAL+UPKEEP)
    minimum = x['heat_GJ_t']/COOLING_DUTY*AUX
    subtotal = x['partial']+(fan+chiller)*ELEC
    assert 0<scale<1
    return dict(heat_rejection=cool,scale=scale,condensing=condensation,
                cooling_variable=variable,cooling_capital_upkeep=hardware,
                cold_GJ_t=cold,chill_cost=chiller*ELEC,fan_cost=fan*ELEC,
                heat_only_shared=x['partial']+minimum,
                shared=subtotal+variable,including_cooling=subtotal+variable+hardware,
                cooling_room=TARGET-subtotal,unpriced=TARGET-(subtotal+variable+hardware))


if __name__=='__main__':
    print('B6 GJ/t, proportionate USD/t variable, equipment and upkeep',COOLING_DUTY,
          AUX,CAPITAL,UPKEEP)
    print('kiln, compression endpoint enthalpy change GJ/t',KILN,DENSE)
    for n,p in ((5,28),(12,32)):
        x = design(p,.036,n)
        print(n, x['partial'],account(x),account(x,carnot_fraction=1/3))
