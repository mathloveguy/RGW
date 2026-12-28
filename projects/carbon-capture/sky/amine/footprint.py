"""Operational emissions screens. A positive residual is not a removal credit."""
import csv
from score import HERE,save,BASE,RESEARCH,CRF


def exposure(rows):
    for r in rows:
        if not r['site'].startswith('daejeon'): continue
        p=BASE if r['case']==BASE.name else RESEARCH
        power=sum(float(r[k]) for k in ('dense_kWh_t','fan_kWh_t','three_kWh_t'))
        q=float(r['net_GJ_t'])
        for label,grid,heat in [('historical_plus_boiler',.4173,56.1/.90),
                                ('illustrative_low',.040,8.)]:
            emitted=power*grid+q*heat
            residual=1.-emitted/1000.
            yield dict(site=r['site'],model=r['model'],case=p.name,design=r['design'],
                       window=r['basis'],assumption=label,electricity_kWh_t=power,heat_GJ_t=q,
                       electric_kg_t=power*grid,thermal_kg_t=q*heat,
                       after_energy_t_per_t=residual,
                       margin_to_90pct_kg_t=100.-emitted,
                       ceiling_kg_GJ_for_90pct=(100.-power*grid)/q,
                       subtotal_per_residual=float(r['subtotal'])/residual if residual>0 else None)


def finance(rows):
    # Same budget and price within each row. Isolate replacement from all
    # non-media charges. Ignore discounting as in the annual screen.
    for r in rows:
        if r['basis']!='expanded':continue
        p=BASE if r['case']==BASE.name else RESEARCH
        rate=float(r['kg_kg_y'])/1000
        y=float(r['cycles_y'])
        rest=float(r['subtotal'])-float(r['media_USD_t'])
        for target in [5.,19.]:
            money=target-rest
            years=7.64/(money*rate) if money>0 else None
            yield dict(site=r['site'],model=r['model'],case=p.name,design=r['design'],
                       target=target,excluding_media=rest,
                       kg_output_before_replacement_at_7_64=7640./money if money>0 else None,
                       required_full_yield_years=years,
                       required_full_yield_cycles=years*y if years else None,
                       unpaid_before_heat=float(r['subtotal'])-float(r['heat_USD_t']))


if __name__=='__main__':
    with (HERE/'annual.csv').open() as f: data=list(csv.DictReader(f))
    save(HERE/'balance.csv',exposure(data))
    save(HERE/'service_life.csv',finance(data))
