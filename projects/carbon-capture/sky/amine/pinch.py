"""Cumulative heat matching at constant pressure, no compressor heat credit."""
from collections import defaultdict
import csv,sys
from pathlib import Path
from vapor import psat

HERE=Path(__file__).resolve().parent
MW=.0440095


def rows(name):
    with (HERE/name).open() as f:
        for row in csv.DictReader(f):
            yield {k:x if k=='design' else float(x) for k,x in row.items()}


def hgas(p,m,C):
    # Reference ideal CO2, inert and water vapor at 25 C. Liquid heat capacity
    # exceeds vapor by .0415 kJ/mol/K. Constant 44 kJ/mol latent at 25 C.
    c,w,i=m
    s=psat(C+273.15)
    l=0. if p<=s else max(0.,w-(c+i)*s/(p-s))
    return (.040*c+.029*i+.034*w)*(C-25) - l*(44.-.0415*(C-25))


def header_flow(cuts,end,levels):
    out=defaultdict(lambda:[0.,0.,0.])
    for r in cuts:
        p=max([end]+[x for x in levels if r['minimum_kPa']>=x])
        for j,k in enumerate(['CO2_mol','water_mol','inert_mol']):
            out[p][j]+=r[k]
    return out


def evaluate(a,ramps,stream,approach):
    # Ramps are spaced at 0.5 K. Demand at >=T is compared with the maximum
    # heat available above T+approach. Hot utilities may serve any lower sink.
    peak=ramps[0]
    th=peak['T_C']
    hold=a['heat_kJ']-a['heat_up_kJ']
    assert abs((peak['rich_U_kJ_kg']-ramps[-1]['rich_U_kJ_kg'])-a['heat_up_kJ'])<.0001
    assert max(max(r['rich_activity'],r['lean_activity']) for r in ramps)<1.001
    def gas(c):
        return sum(hgas(p,m,th)-hgas(p,m,min(th,max(c,30))) for p,m in stream.items())
    need,cold,without=0.,0.,0.
    for j,r in enumerate(ramps):
        C=r['T_C']
        demand=hold+peak['rich_U_kJ_kg']-r['rich_U_kJ_kg']
        rr=ramps[max(0,j-round(approach*2))]
        solid=peak['lean_U_kJ_kg']-rr['lean_U_kJ_kg']
        usable=solid+gas(C+approach)
        without=max(without,demand-solid)
        if demand-usable>need:
            need=demand-usable
            cold=C
    assert need>=hold-1e-6
    unit=a['Y']*MW*1000
    return dict(shift_K=approach,pinch_cold_C=cold,gross_GJ=a['heat_kJ']/unit,
                hold_GJ=hold/unit,available_exhaust_GJ=gas(30)/unit,
                min_if_solid_only_GJ=without/unit,min_hot_GJ=need/unit,
                extra_recovered_GJ=(without-need)/unit,
                saved_fraction=(a['heat_kJ']-need)/a['heat_kJ'],
                max_fraction_of_dry_sensible=(a['heat_kJ']-need)/a['sensible_kJ'])


def run():
    def by(name):
        d=defaultdict(list)
        for r in rows(name):d[r['design'],int(r['model'])].append(r)
        return d
    cold=by('ramps.csv')
    cuts=by('slices.csv')
    choices={r['design']:r for r in rows('settings.csv')}
    with (HERE/'pinch.csv').open('w',newline='') as f:
        w=None
        for key,x in by('assay.csv').items():
            a=x[0]
            name,v=key
            s=choices[name]
            end=3. if name=='A' else 10.
            for scheme,levels in [('one',[]),('two',[s['two']]),('three',[s['three_high'],s['three_low']])]:
                stream=header_flow(cuts[key],end,levels)
                for approach in [3.,8.,15.]:
                    row=dict(design=name,model=v,scheme=scheme,**evaluate(a,cold[key],stream,approach))
                    if not w:
                        w=csv.DictWriter(f,fieldnames=list(row),lineterminator='\n')
                        w.writeheader()
                    w.writerow({k:round(x,7) if type(x)==float else x for k,x in row.items()})


if __name__=='__main__':run()
