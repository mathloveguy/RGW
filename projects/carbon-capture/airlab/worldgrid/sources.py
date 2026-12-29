"""Stream public sources into small CC BY 4.0 extracts. Read README.md for attribution.

Rebuild one input explicitly with e.g. python3 -B sources.py annual.
Reruns fetch mutable publisher releases. Run in a copy for a new vintage.
"""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
YEAR = 2025
URL = {
    'annual': 'https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv',
    'monthly': 'https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv',
    'losses': 'https://api.worldbank.org/v2/country/all/indicator/EG.ELC.LOSS.ZS?date=2020:2025&format=json&per_page=2000',
    'gb': 'https://api.carbonintensity.org.uk/intensity/{start}/{stop}',
}
INTENSITY = 'Emissions intensity (gCO2e/kWh)'
GEN = 'Generation (TWh)'
MT = 'Emissions (MtCO2e)'
SOURCES = {'Coal': 'coal_pct', 'Gas': 'gas_pct', 'Hydro': 'hydro_pct',
           'Bioenergy': 'bioenergy_pct', 'Other fossil': 'other_fossil_pct'}

def write(name, rows):
    if not rows:
        raise ValueError('empty extract')
    with (ROOT/name).open('w', newline='', encoding='utf-8') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def read(name):
    with (ROOT/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def stream(url, audit):
    # Consume data line by line. A failed request raises before replacing any CSV.
    digest = hashlib.sha256()
    length = 0
    with subprocess.Popen(['curl', '-fsSL', '--max-time', '180', '--proto', '=https', url],
                          stdout=subprocess.PIPE) as proc:
        for raw in proc.stdout:
            digest.update(raw)
            length += len(raw)
            yield raw.decode('utf-8-sig')
        if proc.wait():
            raise OSError(f'failed download for {url}')
    audit.append(dict(source=url, fetched_utc=datetime.now(timezone.utc).date().isoformat(),
                      bytes=length, sha256=digest.hexdigest()))

def ember(key, audit):
    annual = key=='annual'
    table = defaultdict(dict)
    latest = {}
    for row in csv.DictReader(stream(URL[key], audit)):
        area = row['Area']
        if row['Area type']!='Country or economy' and area!='World':
            continue
        date = row['Year'] if annual else row['Date']
        year = int(date[:4])
        if year>YEAR or (not annual and year!=YEAR):
            continue
        source = row['Electricity source']
        if source=='Total generation':
            latest[area] = max(year,latest.get(area,0))
        # Keep the latest three years plus a last older row for any lagged series.
        if annual and year<YEAR-3 and source!='Total generation':
            continue
        if source not in {'Total generation','Net imports','Demand'} and source not in SOURCES:
            continue
        if not annual and source!='Total generation':
            continue
        k = (row['ISO 3 code'],area,date)
        record = table[k]
        if source=='Total generation':
            if 'generation_twh' in record:
                raise ValueError(f'repeated total for {k}')
            record.update(generation_twh=row[GEN], emissions_mtco2e=row[MT],
                          generation_kgco2e_mwh=row[INTENSITY])
        elif source=='Net imports':
            record['net_imports_twh'] = row[GEN]
        elif source=='Demand':
            record['demand_twh'] = row[GEN]
        elif source in SOURCES:
            record[SOURCES[source]] = row['Share of generation (%)']
    out = []
    for (code,area,date),r in sorted(table.items()):
        if 'generation_twh' not in r:
            continue
        if annual and int(date)<YEAR-2 and int(date)!=latest[area]:
            continue
        base = dict(code=code, area=area, year=date) if annual else dict(code=code, month=date[:7])
        cols = ['generation_twh','emissions_mtco2e','generation_kgco2e_mwh']
        if annual:
            cols += ['net_imports_twh','demand_twh',*SOURCES.values()]
        elif area=='World':
            continue
        out.append(dict(base,**{f:r.get(f,'') for f in cols}))
    if not out or len(latest)<40:
        raise ValueError('invalid geography coverage')
    return out

def losses(audit):
    table = {}
    meta, data = json.loads(''.join(stream(URL['losses'],audit)))
    if meta['pages']!=1 or len(data)!=meta['total']:
        raise ValueError('incomplete World Bank extract')
    years = {r['code']:int(r['year']) for r in sorted(read('annual.csv'),key=lambda x:x['year']) if r['code']}
    for row in data:
        code = row['countryiso3code']
        if code not in years or row['value'] is None:
            continue
        year = int(row['date'])
        if year>years[code] or (code in table and year<=table[code]['loss_year']):
            continue
        table[code] = dict(code=code, loss_year=year, loss_pct_output=round(row['value'],6),
                           wdi_updated=meta['lastupdated'])
    return [table[k] for k in sorted(table)]

def gb(audit):
    start = datetime(YEAR,1,1)
    stop = datetime(YEAR+1,1,1)
    point = start
    result = {}
    stamp = '%Y-%m-%dT%H:%MZ'
    while point<stop:
        end = min(point+timedelta(days=29), stop)
        url = URL['gb'].format(start=point.strftime(stamp), stop=end.strftime(stamp))
        for row in json.loads(''.join(stream(url,audit)))['data']:
            t = datetime.strptime(row['from'], stamp)
            if not point<=t<end:
                continue
            if t in result or t.minute not in (0,30) or datetime.strptime(row['to'],stamp)-t!=timedelta(minutes=30):
                raise ValueError(f'bad interval at {t}')
            result[t] = row['intensity']['actual']
        point = end
    groups = defaultdict(list)
    for t,x in sorted(result.items()):
        if x is not None:
            groups[t.month,t.hour].append(float(x))
    if len(groups)!=12*24:
        raise ValueError('missing GB month/hour group')
    return [dict(month=f'{YEAR}-{m:02d}',utc_hour=h,half_hours=len(vals),
                 actual_estimate_gco2_kwh=round(sum(vals)/len(vals),6))
            for (m,h),vals in sorted(groups.items())]

def build(key):
    audit = []
    if key in ('annual','monthly'):
        rows = ember(key,audit)
    elif key=='losses':
        rows = losses(audit)
    elif key=='gb':
        rows = gb(audit)
    else:
        raise ValueError('choose annual, losses, monthly or gb')
    write(key+'.csv',rows)
    meta = ROOT/'manifest.json'
    all_sources = json.loads(meta.read_text()) if meta.exists() else {}
    all_sources[key] = audit
    meta.write_text(json.dumps(all_sources,indent=2,sort_keys=True)+'\n')
    print(key, len(rows),'records')

if __name__=='__main__':
    build(sys.argv[1])
