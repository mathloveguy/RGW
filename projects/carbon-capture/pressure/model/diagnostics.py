"""Readouts and checks for the evidence in ENDURANCE.md. Run with python3 -B diagnostics.py."""
from math import exp, isclose, log
from statistics import median
from endurance import (contacts, budget, limit, SECS, HOURS, MASS, TONNES, Q, MAX_Q,
                       CYCLES, BURDEN, TARGET, FLOW, BASE, RATE, CRF, PRICE)


def measurements():
    # WO 2026/105065 A1, Fig. 1, p. 45. Long side rendered at 2340 px then
    # rotated clockwise. Vertical centers of 0 and 35% gridlines and first bar tops.
    print('loss at first station, %', [(1261-y)*35/(1261-610) for y in (714,646)])
    print('accelerated hours, average seconds if 3500 h', 600000*20/3600, 3500*3600/600000)
    # Siegelman, Chem Sci 2022, SI Fig. S62. Source image extracted with
    # pdfimages -f 53 -l 53 -png ee2.pdf chart. Image 928 x 770 pixels.
    # Axis x0,x600 = 131.5,895.0. y0,y50 = 584.4,55.4. Green stroke
    # centers at y=161 (40 bar) and y=563 (2 bar), first ten descents.
    high = [169.5, 202.5, 232.5, 266, 306.5, 355.5, 412.5, 471, 526.5, 594.5]
    low = [179, 210.5, 242.5, 281.5, 327, 381.5, 440, 496.5, 561.5, 621.5]
    times = [(b-a)*600/(895-131.5) for a,b in zip(high,low)]
    print('40 to 2 bar, minutes', [round(t,1) for t in times])
    print('medians, first and last three', median(times[:3]), median(times[-3:]))


def checks():
    # Water balance from humid/model/tandem.py at 66 bar. Quantities per wet kiln mol.
    gross, co2, heel = 1.0023009839728256, .3072478031794893, .0012974962489707951
    z = .0352
    w = z*.95*.3075*gross + heel
    y = w/(.633 + co2 + w)
    p_in = co2/(.633 + co2 + w)
    print('inlet xW, RH at 34 C, xC', y, y/.05325077622, p_in)
    print('mean outlet ideal water pressure, CO2 pressure', 66*z/(1+z),66/(1+z))
    # Pure CO2 hot fugacity proxy from humid/results/states.csv. No 20% drive margins.
    scale = (1/307.15 - 1/418.15)/.008314462618
    print('min isostere rich end kJ/mol', log(59.66923968/p_in)/scale)
    print('35.04 kJ/mol dry isostere, bar fugacity', p_in*exp(35.04*scale))
    print('hours total, hot contact', SECS*CYCLES/3600, contacts(0)[1]*CYCLES/3600)
    print('t CO2 per kg, gross and delivered', CYCLES*Q*44.0095/1e6,
          TONNES*budget(SECS)['years']/MASS)
    print('required swing of 600k cycles for equal reaction count, mol/kg', Q*CYCLES/600000)
    allowance = limit(10*HOURS*3600/CYCLES)
    fade = 1 - (1-allowance)**(1000/CYCLES)
    print('constant fractional loss, % per 1000 cycles', fade*100)
    assert isclose((1-fade)**(CYCLES/1000), 1-allowance)
    # Fig. 8. The same experiment is plotted in Fig. S36. No species split.
    graph_change = 10.13 * (1-(1-allowance)**(160/CYCLES))
    print('160-cycle shift at proportional fade, g/100g, pixels', graph_change, 75*graph_change)
    print('all-CO2 equivalent of 9.99 g/100g, mol/kg', 9.99*10/44.0095)
    assert 0 < 75*graph_change < .04
    # Concentration is in conditioned gas delivered to the bed, not the raw stack.
    capture = .95*.3075*gross/co2
    gas = Q*CYCLES/(p_in*capture)
    # A check via total throughput per mole of kiln gas.
    assert isclose(gas, Q*CYCLES*(.633+co2+w)/(.95*.3075*gross))
    # Equal working swing, same cycle time in each section. First cut 14 points of 95.
    first = 14/95
    threshold = MAX_Q*allowance/gas*1e9
    print('lifetime feed mol/kg, challenge mol/kg at 1 ppm, front loading',
          gas, gas*1e-6, gas*1e-6/first)
    print('ppb equivalent irrevocable loss, uniform or confined to first section',
          threshold, threshold*first)
    print('fraction trapped at 30 ppm for 1:1 loss, uniform or first section',
          threshold/30000, threshold*first/30000)
    print('equilibrium limit after 21% loss, mol/kg', MAX_Q*(1-.21))
    assert MAX_Q*(1-.21)<Q
    # Independent replacement intervals. Each section buys an initial lot only once.
    main = budget(SECS)
    early = budget(SECS, years_limit=3500/HOURS)
    premium = early['media'] - main['media']
    print('additional cost for 1% every 3500 hours, max share after 0.25', premium*.01,
          (main['left']-.25)/premium)
    assert isclose(premium, 5.0472934, abs_tol=1e-6)


def ceilings():
    # With s seconds per cycle and n lots, media = b*s*sum(exp(-j*d*s), j=0..n-1).
    # s/(1-exp(-d*s)) and (1-exp(-n*d*s)) are increasing. Check only lot changes.
    a = TARGET-BASE
    b = FLOW*PRICE*CRF/TONNES
    d = CYCLES*log(1+RATE)/(3600*HOURS)
    # The residual divided by s falls between lot changes. In the derivative, the
    # positive term is at most b/(d*s^2), by 2*sinh(x/2)>=x at x=d*s.
    assert a > b/d
    seconds = [SECS] + [30*HOURS*3600/(CYCLES*n) for n in (3,2,1)]
    options = [budget(s) for s in seconds]
    for n, s, point in zip((4,3,2,1), seconds, options):
        assert point['lots']==n and s>=SECS
        assert isclose(point['media'], b*s*(1-exp(-n*d*s))/(1-exp(-d*s)))
        print(n,'lots: s, media, allowed USD/m3',s,point['media'],point['USD_per_m3'])
    assert min(options, key=lambda r:r['media']) == options[1]
    assert max(options, key=lambda r:r['USD_per_m3']) == options[0]
    # Shell screen at the fresh 66 bar reference. Inputs from the vessel sensitivity.
    # Carbon steel 0.284 lb/in3, differential 6.5 MPa, 140 MPa stress index.
    bare = 2*6.5/140*.284/.0254**3*1.889
    charged = bare*MASS/320*BURDEN/TONNES
    lasting = budget(SECS,cycles=1_000_000)
    print('bare USD/m3, USD/t, total at 210k and no renewals',
          bare,charged,options[0]['subtotal']+charged,lasting['subtotal']+charged)
    assert lasting['subtotal']+charged > TARGET
    # Reconstruct the 101D sensitivity from the SSLW ratio of two vessel prices.
    # Interpret reference price as 2005 USD per pair and weight as 52,000 lb each.
    h = 6.5/140
    weight = MASS/320*2*h*.284/.0254**3*(1+h/2)*(1+.8/3)
    ppi05 = sum((157.5,159.6,160.3,161,160.9,161.9,162.8,163.1,163.2,163.5,164.4,164.7))/12
    def discounted_shell(s,n=24):
        w = weight/n*(s/SECS)
        assert 1000 <= w <= 920000
        mult = (w/52000)**(.18255+.02297*log(w*52000))
        return (51375/2)*(317.907/ppi05)*mult*n*1.18*BURDEN/TONNES
    low = discounted_shell(SECS)
    assert isclose(low,.29228657,abs_tol=1e-8)
    max_price = PRICE*(a-low)/options[0]['media']
    with_four = budget(SECS,cycles=9.99999*HOURS*3600/SECS)
    with_three = budget(SECS,cycles=10*HOURS*3600/SECS)
    print('low 24-module total at 210k, near 10 years and at 10 years, max USD/kg',
          options[0]['subtotal']+low, with_four['subtotal']+low,
          with_three['subtotal']+low, max_price)
    print('combined favorable lower estimate with 210k cycles',options[1]['subtotal']+low)
    assert with_four['subtotal']+low > TARGET > with_three['subtotal']+low
    assert options[1]['subtotal']+low>TARGET
    # Gas switching model, size rows at 66 bar with two extra branches. Dated, undated.
    # One million valve cycles per assembly. This assumption is independent of media life.
    for n, dated, undated in ((8,.58570334,.30125469),(24,.72858557,.40219782)):
        print('discounted totals at', n, 'modules for 4,3,2,1 lots',
              [row['subtotal']+discounted_shell(row['seconds'],n) for row in options
               if weight/n*row['seconds']/SECS<=920000])
        for valves in (dated,undated):
            shell = discounted_shell(SECS,n)
            subtotal = options[0]['subtotal'] + shell + valves
            available = TARGET - BASE - shell - valves
            print(n,'USD/t shell, switching, subtotal with media, room for media, max USD/kg',
                  shell,valves,subtotal,available,
                  PRICE*available/options[0]['media'] if available>0 else 'none')


if __name__ == '__main__':
    measurements()
    checks()
    ceilings()
