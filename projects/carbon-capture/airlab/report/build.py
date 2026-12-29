"""Bundle the annual study into a self-contained, offline calculator."""
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parents[1]
def read(path):
    with (ROOT/path).open() as f:return list(csv.DictReader(f))
def data():
    points={r['station']:r for r in read('globe/points.csv')}
    windows={r['station']:r for r in read('globe/windows.csv') if r['window']=='extended' and r['year']=='2025'}
    places={}
    for r in read('globe/floors.csv'):
        if r['year']!='2025':continue
        s=r['station'];w=windows[s];p=points[s]
        places[s]=dict(label=p['example'],iso=p['iso3'],climate=p['stratum'],hours=int(w['hours']),
                       temp=float(w['air_C_avg']),pc=float(w['year_pCO2_median']),air=float(w['avg_m3_t_at745']),
                       power=float(r['tariff']),gas=float(r['gas']) if r['gas'] else None,grid=float(r['grid']),
                       year=r['grid_year'],kind=r['signal'],area=r['price_area'],floor=float(r['easy_e_min']))
    fees={r['pipeline_miles']:float(r['TS_2025_USD_t']) for r in read('costbase/transport.csv')
          if r['CO2_t_y']=='100000' and r['route']=='dedicated'}
    status={};sheet={}
    for r in read('service/matched.csv'):
        status[r['site'].split('_')[0]+'/'+r['policy']]=[r['status'],float(r['dry']),float(r['recovery'])]
    fields='gate net grid_kWh gas_GJ energy tariff grid utility_factor gate_per_media_USD_kg material_USD_kg grid_limit qualify finished plant_MUSD capital fixed maintenance water consumables chemistry_spend monitoring retirement charges media_use compressor_kWh hot_GJ blowdown_m3 free_immortal_no_meter'.split()
    for r in read('service/costs.csv'):
        key='/'.join([r['site'].split('_')[0],r['policy'],r['case'],r['source'],r['age']])
        y={k:float(r[k]) for k in fields}
        assert abs(y['gate']-sum(y[k] for k in fields[14:22])-y['energy'])<1.e-4
        assert abs((y['grid_limit']-y['grid'])*y['grid_kWh']*1.e-6-y['net'])<1.e-7
        assert key not in sheet
        sheet[key]=[round(y[k],8) for k in fields]
    assert len(places)==42 and len(status)==84 and set(fees)=={'0','50','100','500'}
    return dict(places=places,fees=fees,status=status,columns=fields,rows=sheet)
if __name__=='__main__':
    shell=(ROOT/'report'/'view.html.in').read_text()
    payload=json.dumps(data(),separators=(',',':'),allow_nan=False).replace('</','<\\/')
    (ROOT/'regions.html').write_text(shell.replace('/*DATA*/',payload))
