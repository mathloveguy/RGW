"""Join climate screens and transfer the 2023 layout choice without 2025 re-selection."""
import csv
from weather_io import HERE, GLOBE, output

def records(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def comparison():
    with (GLOBE/'points.csv').open() as f:
        sites=list(csv.DictReader(f))
    flat={r['series']:r for r in records('fibre')}
    folded={r['series']:r for r in records('pleat') if r['trial']=='selected'}
    e={(r['series'],r['medium']):r for r in records('envelope')}
    tests=records('preheat')
    pre={r['series']:r for r in tests if r['plan']}
    raw={r['series']:r for r in tests if r['treatment']=='ambient'}
    any45={r['series']:r for r in tests if r['treatment']=='45'}
    for site in sites:
        s=site['station']
        train=s+'_2023'
        plain=raw[train]['valid']=='1'
        alt=train in pre
        if plain and (not alt or float(pre[train]['vs_ambient_USD_t'])<=0.):
            choice='ambient'
        elif alt:
            choice=pre[train]['treatment']
        else:
            choice='no qualified option'
        combined=dict(**site,control=flat[train]['control'],selected_2023=choice)
        for year in ('2023','2025'):
            key=s+'_'+year
            baseline=flat[key]
            fold=folded.get(key,{})
            p=pre.get(key,{})
            assert (fold.get('pass_all','0')==raw[key]['valid'])
            picked=raw[key] if choice=='ambient' else p
            accepted=picked.get('valid')=='1'
            price='trial_total_USD_t' if choice=='ambient' else 'plan_USD_t'
            heat='heat_MWh_t' if choice=='ambient' else 'plan_MWh_t'
            row=dict(ceiling_Fiban_1atm_USD_kg=e[key,'Fiban scenario']['ATM_5y_USD_kg_if_D100'],
                     ceiling_218_1atm_USD_kg=e[key,'218 scenario']['ATM_5y_USD_kg_if_D100'],
                     ambient_slots=baseline['slots'], flat_recovery=baseline['recovery'],
                     ambient_valid=raw[key]['valid'], ambient_fold_recovery=fold.get('recovery'),
                     ambient_fold_kg_kg_y=fold.get('kg_kg_y'),
                     ambient_flat_basic_USD_t=baseline.get('component_USD_t') if raw[key]['valid']=='1' else None,
                     ambient_fold_basic_USD_t=fold.get('component_USD_t'),
                     ambient_fold_heated_USD_t=raw[key].get('trial_total_USD_t') if raw[key]['valid']=='1' else None,
                     max45_slots=any45[key]['slots'], max45_valid=any45[key]['valid'],
                     preheat_C=p.get('treatment'), preheat_slots=p.get('slots'),
                     preheat_heated_USD_t=p.get('plan_USD_t'), selected_valid=int(accepted))
            if accepted:
                row.update(selected_slots=picked['slots'],selected_recovery=picked['recovery'],
                           selected_purity_lower=picked['purity_lower'],
                           selected_kg_kg_y=picked['kg_kg_y'], selected_kg_face_m2_y=picked['kg_face_m2_y'],
                           selected_water_m3_t=picked['water_m3_t'], selected_heat_MWh_t=picked[heat],
                           selected_heated_USD_t=picked[price])
            combined.update({k+'_'+year:v for k,v in row.items()})
        yield combined

if __name__=='__main__':
    output('comparison.csv',comparison())
