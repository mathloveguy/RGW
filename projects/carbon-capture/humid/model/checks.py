"""Feed, laboratory control and economic cross-checks. No external libraries."""
from math import exp, isclose, log, pi
from dataclasses import replace
from front import Bed, saturation, equilibrium, uptake, R
from cost import (M, LOW, TARGET, ANNUAL, POWER, U_HIGH, STUDY, FLOW,
                  original, K, HEAT, STEAM, ELEC, CCF)

W = 18.01528


def feed(y, w):
    """One mole of raw wet gas. 1 bar, 40 C, cooler drain without CO2 loss."""
    ps = saturation(313.15)
    product = .95*y
    retained = min(w, (1-w)*ps/(1-ps))
    taildry = 1-w-product
    excess = max(0, retained-taildry*ps/(1-ps))
    return (y/(1-w+retained), retained/(1-w+retained)/ps, 1000*W*(w-retained)/(M*product),
            excess/product, retained/product)


def control():
    # Approximate centers of the black normalized CO2 flow markers, native Fig 7.
    # Origin (218,1032), tick (1370,432) = (250 bed volumes,1).
    pix = [(218,1032), (798,1032), (817,775), (837,611), (856,570), (876,544),
           (895,525), (914,514), (934,504), (953,497), (973,488), (992,480),
           (1012,474), (1031,473), (1051,470), (1070,468), (1089,464), (1109,460),
           (1128,459), (1148,452), (1167,452), (1186,453), (1206,445), (1225,446),
           (1245,448), (1264,443), (1283,442), (1303,440), (1323,442), (1342,438),
           (1361,436), (1381,438), (1400,438), (1420,433), (1439,434), (1458,433), (1478,434)]
    curve = [((x-218)*250/1152,(1032-y)/600) for x,y in pix]
    def collected(t):
        result = 0
        for (a,u), (b,v) in zip(curve,curve[1:]):
            if t <= a:
                break
            length = min(b,t)-a
            result += length*(1-u-length*(v-u)/(b-a)/2)
        return result
    lo, hi = 0, curve[-1][0]
    full = collected(hi)
    for _ in range(50):
        cut = (lo+hi)/2
        if collected(cut) > .95*cut:
            lo = cut
        else:
            hi = cut
    v = pi*(.18*2.54/2)**2*5.25*2.54
    print('Wet Fig 7 bed volumes at 95%, full area, scaled capacity, direct full nominal')
    print(cut, full, collected(cut)/full*3., full*v*.15/22.414/.63)
    # Dry lab bed only. V in cm3, 10 standard cm3/min, T=313.15 K.
    tau = v/(10/22.414/60*R*313.15*10)
    tr = []
    c = Bed(ua=-1, co2=.15, water=0., initial=0., bulk=.63/v*1000, tau=tau, goal=.5)
    result = uptake(c, tr)
    bv = [next(t*10/(60*v) for t,g,cap in tr if g>=p) for p in (.1,.5,.9)]
    print('Dry calculated full, 10,50,90% breakthrough in bed volumes', result['q'], *bv)
    print('Dry equilibrium 40 C .15 bar, 100 C 1 bar, 120 C 1 bar, 140 C 9 bar')
    print(*(sum(equilibrium(p,t+273.15)) for p,t in [(.15,40),(1,100),(1,120),(9,140)]))
    assert abs(result['q']-2.7) < .03


def checks():
    print('cooler: xCO2 RH drain_kg/t min_z_no_tail_drain max_z')
    for name,y,w in [('kiln',.3075,.0595),('slip_A',.18,.02),('slip_B',.22,.04),
                     ('raw_A',.18,.11),('raw_B',.18,.15),('raw_C',.18,.18)]:
        print(name, *(round(v,6) for v in feed(y,w)))
    ps = saturation(313.15)
    zmin, zmax = feed(.3075,.0595)[-2:]
    assert isclose(zmax,.0595/(.3075*.95))
    assert isclose((.0595-.3075*.95*zmin)/(1-.3075*.95*(1+zmin)),ps)
    before = saturation(303.15)/9
    print('ideal wet ppm and kg/t at 30C, 9 bar',before*1e6,before/(1-before)*1000*W/M)
    print('500 ppm kg/t', .0005/.9995*1000*W/M)
    hot = 2.125*9/(10*R*413.15)
    inert = 2.125*.633/(10*R*313.15)
    print('hot pure CO2 void and initial inert mol/kg',hot,inert)
    for q in (2.42, .92, .72453749, .65063257):
        n = log(inert/(.00047/.9995*q))
        gas = 2.125/(10*R*313.15)
        print('q, inert rejection if 30 ppm water, allowed CO2 loss at exhaustive uptake,',
              'mixed purge volumes, CO2 fed to purge, vented at initial .3075 CO2',
              q, 1-.00047/.9995*q/inert, q*(1/.95-1),n,gas*n,
              gas*(n-(1-.3075)*(1-exp(-n))))
    print('9 bar dry baseline, plus min/max native water')
    for s in (LOW, replace(STUDY,u=U_HIGH)):
        print(s.name, original(s), original(s,zmin)['subtotal'], original(s,zmax)['subtotal'])
    dry = original()
    assert abs(dry['power']-POWER[9]*ELEC)<1e-8
    assert abs(dry['heat']-(dry['duty']-STEAM)*HEAT)<1e-8
    assert abs(dry['kg']-K*360/2.42)<1e-8
    print('six stage cross-check kWh/t', (1457+1241+976+604+421+247)*8760/1e6)
    print('7.0m indexed exchanger purchase, installation and pressure block million USD',
          *(dry[k]*ANNUAL/CCF/1e6 for k in ['fabricated','installation','compression','dryer']))
    print('Target before all else USD/t',TARGET, 'Annual t',ANNUAL, 'full t/h', FLOW)


if __name__ == '__main__':
    checks()
    control()
