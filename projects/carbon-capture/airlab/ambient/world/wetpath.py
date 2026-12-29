"""Alternative water response. Use observed large wet water displacements, without crediting extra CO2."""
import csv
from math import log
from contact import H, FIT, interp, integral, baseline, gab, toth
from weather_io import HERE, traces, output
from preheat import run
from fold import choose, reduce, design
from replay import calc

# Nominal p in Pa at 100 kPa total pressure and illustrative water displacement in mol/kg.
KNOTS={25:((14.8,3.10),),45:((8.5,.38),(19.9,3.26))}
def offset(t):
    return interp(t, KNOTS[25][-1][1], KNOTS[45][-1][1])

def check():
    for t,knots in KNOTS.items():
        fit=FIT[t][1]
        cap=gab(t,.80)-(baseline(t,.80)-baseline(t,.15))/H
        p,g=knots[-1]
        q=toth(p,fit)
        gap=integral(4700.,fit)-integral(p,fit)-q*log(4700./p)
        deficit=g*log(.895/.80)
        assert cap>g and gab(t,.80)-g>FIT[t][-1]*gab(t,.15)
        assert gap>deficit
        for pk,gk in knots:
            yield dict(T_C=t,knot_Pa=pk,knot_q=toth(pk,fit),knot_g=gk,
                       limit_g=cap,plateau_g=g,low_q_penalty=gap,
                       largest_credit=deficit,wet_water_80=gab(t,.80)-g)

def mark(rows):
    chosen={}
    for r in rows:
        if int(r['year'])==2023 and int(r['valid']):
            trial=(float(r['trial_total_USD_t']), r['treatment'])
            site=r['station']
            if site not in chosen or trial<chosen[site]:
                chosen[site]=trial
    for r in rows:
        r['alt_selection']=int(chosen[r['station']][1]==r['treatment'])
    return rows

def replay():
    def rows(name):
        with (HERE/name).open() as f:
            return list(csv.DictReader(f))
    picked=rows('choice.csv')[0]
    params=float(picked['gap_mm']),float(picked['depth_mm'])
    warmer={r['series']:r['treatment'] for r in rows('preheat.csv') if r['plan']}
    trial={r['station']:r['selected_2023'] for r in rows('comparison.csv')}
    old={r['series']:r for r in rows('pleat.csv') if r['trial']=='selected'}
    out=[]
    packed=[]
    for meta,a in traces():
        series=meta['series']
        arm=trial[meta['station']]
        if arm=='no qualified option':
            continue
        cases=[None] if series in old else []
        if series in warmer:
            cases.append(int(warmer[series]))
        for c in cases:
            row=run(meta,a,c,params,offset)
            row['original_selection']=int(arm==row['treatment'])
            out.append(row)
        if series in old:
            flat=calc(a,displacement=offset)[0]
            data=reduce(a,offset)
            packed.append((meta,data,flat,{i:h for i,h in enumerate(a) if 25<=h.c<=45}))
    train=[(x,b['component_USD_t']) for meta,x,b,a in packed if meta['year']==2023]
    worst,gap,depth=choose(train)
    comparisons=[]
    for meta,x,b,eligible in packed:
        from preheat import BAD
        a=[eligible.get(i,BAD) for i in range(8760)]
        fixed=design(x,*params)
        reselect=design(x,gap,depth)
        thermal=run(meta,a,None,(gap,depth),offset)
        assert b['passes_inventory'] and fixed['pass_all']
        comparisons.append(dict(**meta,base_stack_USD_t=float(old[meta['series']]['component_USD_t']),
                                alt_flat_USD_t=b['component_USD_t'],alt_stack_USD_t=fixed['component_USD_t'],
                                alt_stack_water_m3_t=fixed['water_m3_t'],alt_stack_pass=fixed['pass_all'],
                                reselected_gap_mm=gap,reselected_depth_mm=depth,
                                worst_training_ratio=worst,reselected_pass=reselect['pass_all'],
                                reselected_USD_t=reselect['component_USD_t'],
                                reselected_thermal_USD_t=thermal['trial_total_USD_t'],
                                reselected_water_m3_t=thermal['water_m3_t'],
                                reselected_heat_MWh_t=thermal['heat_MWh_t'],
                                reselected_recovery=reselect['recovery'],
                                reselected_purity=reselect['purity_lower']))
    output('displacement.csv',mark(out))
    output('resize.csv',comparisons)

if __name__=='__main__':
    output('coupling.csv',check())
    replay()
