"""Three annual calendars, one investment. Seasonal chilled-water storage screen."""
import csv
from math import expm1
from functools import lru_cache
from model import HERE, FLOW, HOURS, OWN, Duty, write, POWER_CW, TOWER, circuits
from annual import RISES, RANGE, weather
from assist_heat import reprice
from reproduce import parse

YEARS = (2022, 2023, 2024)
LIFT = 3*(35-2)/275.15
HYDRAULIC = 9.80665*100*.3048/(4180*(14/1.8)*.80)
CHILLER = 500.
EFF = .95
KEEP = .999


@lru_cache(None)
def seasons(gaps):
    """Gap stress. The same local 2022 outage starts are repeated in 2023 and 2024."""
    result = []
    with (HERE.parent/'weather'/'chronology.csv').open() as f:
        rows = list(csv.DictReader(f))
    for year in YEARS:
        group = [r for r in rows if int(r['year'])==year]
        high = max(float(r['wet_C']) for r in group if r['wet_C'])
        assert [int(r['local_hour']) for r in group]==list(range(len(group)))
        import numpy as np
        good = [j for j,r in enumerate(group) if r['wet_C']]
        filled = np.interp(range(len(group)),good,[float(group[i]['wet_C']) for i in good])
        series = [max(15.6,4.8+float(r['wet_C'] or (high if gaps=='hot' else filled[j])))
                  if int(r['fixed_weekly']) else None for j,r in enumerate(group)]
        assert sum(w is not None for w in series)==HOURS
        result.append(series)
    return result


def frontier(x,duty,z,minimum,water):
    """Lower convex envelope of (cold MW, pump MW) at each water temperature."""
    if water is None:
        return [(0.,0.)],LIFT
    cond,raw,_,_ = weather(water)
    reaction = z['reaction_kW']
    peak = max(reaction, x.cold_slots*z['cold_kW'])
    other = z['rejected_GJ']*FLOW/.0036-reaction-z['pump_kW']
    aux = max(0.,other-raw)*max(0.,water-25.6)/RANGE
    pts = []
    for r in RISES:
        if r<minimum:
            continue
        inlet = x.adsorb+r/expm1(-r/z['cold_lmtd'])
        frac = min(1.,max(0.,(water-inlet)/r))
        lift = 9.80665*duty.head*.3048/(4180*r*.80)
        pump = max(0.,peak*lift-reaction*1310*.0036/TOWER)
        pts.append(((raw+aux+frac*peak)/1000,pump/1000))
    hull = []
    for u,v in sorted(pts):
        if hull and hull[-1][1]<=v:
            continue
        while len(hull)>1:
            a,b = hull[-2]
            i,j = hull[-1]
            if (v-j)*(i-a)>(j-b)*(u-i):
                break
            hull.pop()
        hull.append((u,v))
    return hull,3*(cond-2)/275.15


def simulate(x,duty,z,minimum,prices,gaps):
    """LP over each hour including outage hours. Start and finish each year empty."""
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.optimize import linprog
    valve = circuits(z['cold_kW'],1.,z['cold_kW']/z['steam_kW'],minimum,duty.head,x.beds)[0]
    base = z['subtotal']+z['peak_premium']-z['pump_kW']*POWER_CW/FLOW-z['fluid_switch']+valve
    coeff = 1000*POWER_CW/(len(YEARS)*HOURS*FLOW)
    plant,tank = 0,1
    cost = [1000*CHILLER*OWN,0.]
    limits = [(0,None)]*2
    def var(c,upper=None):
        cost.append(c)
        limits.append((0,upper))
        return len(cost)-1
    eq,le = ([],[],[],[]),([],[],[],[])
    def add(t,values,b):
        row,col,val,rhs = t
        for key,value in values.items():
            row.append(len(rhs))
            col.append(key)
            val.append(value)
        rhs.append(b)
    @lru_cache(None)
    def options(w):
        return frontier(x,duty,z,minimum,w)
    fixed = 0.
    records = []
    for season in seasons(gaps):
        prev = None
        for j,w in enumerate(season):
            pts,lift = options(w)
            if w is None:
                # During a shutdown the weather still affects chiller power.
                # Charge at the highest observed condenser temperature.
                lift = max(options(v)[1] for v in (30.5,30.2))
            gen = var(coeff*(lift+HYDRAULIC))
            state = var(0.,0. if j+1==len(season) else None)
            draw = var(coeff*HYDRAULIC)
            add(le,{gen:1,plant:-1},0.)
            add(le,{state:1,tank:-1},0.)
            # Production plus efficient discharge = direct load plus charge.
            bal = {state:1, gen:-1, draw:1/EFF-1}
            charge = {state:1, draw:1/EFF}
            if prev is not None:
                bal[prev] = charge[prev] = -KEEP
            # Nonnegative charging, and draw cannot exceed load.
            add(le,{i:-v for i,v in charge.items()},0.)
            use = {draw:1}
            if len(pts)==1:
                demand,drive = pts[0]
                fixed += coeff*drive
            else:
                mix = {}
                for cold,pump in pts:
                    weight = var(coeff*pump,1.)
                    mix[weight] = 1
                    bal[weight] = cold
                    use[weight] = -cold
                add(eq,mix,1.)
                demand = 0.
            add(le,use,demand)
            add(eq,bal,-demand)
            prev = state
            records.append((gen,state,draw))
    def matrix(t):
        row,col,val,rhs = t
        return coo_matrix((val,(row,col)),shape=(len(rhs),len(cost))).tocsr(),np.array(rhs)
    aub,bub = matrix(le)
    aeq,beq = matrix(eq)
    for usd in prices:
        limits[1] = (0,0 if usd==0 else None)
        cost[1] = 1000*usd*OWN
        sol = linprog(np.array(cost)*1e4,aub,bub,aeq,beq,bounds=limits,method='highs')
        if not sol.success:
            raise ArithmeticError(sol.message)
        residual = max(abs(aeq@sol.x-beq).max(),(aub@sol.x-bub).max())
        assert residual<2e-6
        gen,state,draw = np.array(records).T
        total = base+fixed+sol.fun/1e4
        cap = sol.x[0]*cost[0]+sol.x[1]*cost[1]
        yield dict(gaps=gaps,minimum_rise=minimum,tank_USD_kWh=usd,chiller_MW=sol.x[0],tank_MWh=sol.x[1],
                   volume_m3=sol.x[1]*3.6e6/(995*4.18*14/1.8),generated_MWh=sol.x[gen].sum()/len(YEARS),
                   withdrawn_MWh=sol.x[draw].sum()/len(YEARS),max_draw_MW=sol.x[draw].max(),
                   fixed=base,power=total-base-cap,capital=cap,total=total,max_error=residual)


def run(prefix,select,rises,prices):
    def read(name):
        with (HERE/(prefix+name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    original = {r['case']:r for r in read('duties')}
    for allocation in read('allocation'):
        case = allocation['case']
        if case not in select or float(allocation['unit'])!=2062:
            continue
        row = original[case]
        x = parse(row)
        duty = Duty(supply=22.,void=float(row['void']),product_ppm=int(row['water_ppm']))
        y = {k:float(v) for k,v in row.items() if k!='case'}
        r = {k:float(allocation[k]) for k in ('hot_GJ','gas_GJ','gas_UA')}
        z = reprice(y,r,2062,250)
        for gaps in ('hot','linear'):
          for rise in rises:
            for result in simulate(x,duty,z,rise,prices,gaps):
                print(case,rise,round(result['total'],5),round(result['tank_MWh'],1),flush=True)
                yield dict(case=case,**result)


if __name__=='__main__':
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    cli.add_argument('--cases',nargs='+',default=['year','shift'])
    cli.add_argument('--rises',nargs='+',type=float,default=[2.,4.,6.])
    cli.add_argument('--prices',nargs='+',type=float,default=[0.,30.,60.])
    args = cli.parse_args()
    write(args.prefix+'reservoir.csv',run(args.prefix,args.cases,args.rises,args.prices))
