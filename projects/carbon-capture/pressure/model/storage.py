"""Water accumulator sensitivity, energy and discharge-area screens only. No vessel design."""
from math import pi, acos, sqrt
from common import write, read, OWN, TARGET, HOURS
from vessel import vessel

def liquid():
    from CoolProp.CoolProp import PropsSI as prop
    for f in (1.,.8,.7,.6):
        k=273.15+145+6.04*f
        def state(which,dry=0):
            return prop(which,'T',k,'Q',dry,'Water')
        yield dict(f=f,t=k-273.15,p=state('P')/1e5,h=state('H')/1000,
                  latent=(state('H',1)-state('H'))/1000,rho=state('D'))


def chord(fill):
    """Fraction of diameter at a flat interface for a circular cross-section."""
    a,b=0.,1.
    for i in range(52):
        c=(a+b)*.5
        if (acos(c)-c*sqrt(1-c*c))/pi>1-fill:
            a=c
        else: b=c
    return sqrt(1-c*c)


def costs():
    states={float(r['f']):{k:float(v) for k,v in r.items()} for r in read('water')}
    upper=states[1.]
    for line in read('pulse'):
        x={k:float(v) for k,v in line.items()}
        f=x['throttle']
        low=states[f]
        kg=x['buffer_GJ']*1e6/(upper['h']-low['h'])
        volume=kg/upper['rho']
        # Allow a full 90% working liquid fraction. Also stress larger disengagement area.
        needed=(x['reaction_peak_MW']-x['average_MW'])*1000/low['latent']*3600/(220*low['p'])
        for frac in (1.,.5):
            # At frac 1 the remaining temperature difference just sustains the selected rate.
            dh=(upper['h']-low['h'])*frac
            trials=[]
            for n in range(1,25):
                for fill in (.5,.6,.7,.8,.85,.9):
                    scale=n*3*chord(fill)
                    total=volume/frac/fill
                    area=scale*(total/(n*.75*pi))**(2/3)
                    required=total*max(1.,(needed/area)**1.5)
                    try:
                        z=vessel(upper['p'],required,n=n,density=1.)
                    except ValueError: continue
                    trials.append((z['installed'],required,n,fill,z['usd_t']))
            price,liters,count,fill,rate=min(trials)
            yield dict(throttle=f,retention=x['retain'],void=x['void'],m=int(x['m']),fraction=frac,
                avg_MW=x['average_MW'],peak_MW=x['reaction_peak_MW'],buffer=x['buffer_GJ'],
                kg_min=kg/frac,latent=low['latent'],surface_min=needed,storage_m3=liters,
                units=count,water_fraction=fill,installed=price,usd_t=rate,subtotal=x['total'],
                with_buffer=x['total']+rate,remaining_USD=(TARGET-x['total']-rate)/OWN,
                cycles=30*HOURS*3600*x['units']/x['seconds'])


if __name__=='__main__':
    import sys
    if '--water' in sys.argv: write('water',liquid())
    write('storage',costs())
