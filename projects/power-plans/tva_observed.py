#!/usr/bin/env python3
"""Rebuild the TVA annual operating check. Python standard library."""
import argparse
import csv
from datetime import date, timedelta
import json
from math import fsum
import os
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile

EIA = "https://www.eia.gov/electricity/data/"
FILES = {
    'f923_2025.zip': (EIA+'eia923/xls/f923_2025.zip','1bff7092a86f6678c069c986829da5a23104048fc1aafb65b0776e3c904284de'),
    'f923_2026.zip': (EIA+'eia923/xls/f923_2026.zip','1ae5c1916e59afd9af9f26725d5ea7f538f644cb72143f2ceef62ef2ad72c004'),
    'Emissions2024.xlsx': (EIA+'emissions/xls/Emissions2024.xlsx','5512b0a970fcfe05a93d7cf9cf2595ced4f5ab881c424c2ce3dea08e0fdf3941')
}


def rows(path,columns=None):
    z = ZipFile(path)
    if str(path).endswith('.zip'):
        member, = [item for item in z.namelist() if 'Schedules_2_3_4_5' in item]
        z = ZipFile(BytesIO(z.read(member)))
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    strings = [''.join(t.itertext()).strip() for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    with z.open('xl/worksheets/sheet1.xml') as sheet:
        for _, row in ET.iterparse(sheet):
            if row.tag != ns+'row':
                continue
            values = {}
            for cell in row:
                col = cell.get('r').rstrip('0123456789')
                if columns and col not in columns:
                    continue
                v = cell.findtext(ns+'v')
                if v is not None:
                    values[col] = strings[int(v)] if cell.get('t')=='s' else v
            yield values
            row.clear()


CAMPD = 'https://api.epa.gov/easey/emissions-mgmt/emissions/apportioned/'
DAYS = ('2024-01-17','2025-01-22','2026-01-27')
EPA_FILES = {
    'annual-epa-2025.json': ('annual/by-facility?year=2025&stateCode=TN%7CAL%7CKY%7CMS%7CNC&page=1&perPage=500',
                             'ffad8724549e344081d1d6c038e9ba635df660f09d34767097583256a9be43a8'),
    'daily-2025-3399.json': ('daily/by-facility?beginDate=2025-01-01&endDate=2025-12-31&facilityId=3399&page=1&perPage=500',
                            'f5e16a95d0669c742654da54e1af276520a5a496cebb9392329c90851cc46589'),
}
for day,checksum in zip(DAYS,[
    '6df38ec87b776924b7c752095209ad9160ff64bdc9304540ca0afee6577218bf',
    '40f6e40280f92bc5ccc1081f9f9f969475889103f019db61cd128d0c76f1f906',
    'a738e26eafdc823f4412983f9bb6a06760bac6df71676c66aba5d430280e1411'
]):
    center = date.fromisoformat(day)
    EPA_FILES[f'daily-epa-{center.year}.json'] = (
        f'daily/by-facility?beginDate={center-timedelta(days=1)}&endDate={center+timedelta(days=1)}'
        '&facilityId=3399%7C3407&page=1&perPage=100', checksum)
MT = 0.90718474
HERE = Path(__file__).resolve().parent
PAIR = (3399,3407)


def check(condition,message):
    if not condition:
        raise ValueError(message)


def verify(folder,fetch):
    files = {**FILES, **{fn:(CAMPD+link,digest) for fn,(link,digest) in EPA_FILES.items()}}
    for name,(url,digest) in files.items():
        path = folder/name
        if fetch and not path.exists():
            folder.mkdir(parents=True,exist_ok=True)
            if name in EPA_FILES:
                url += '&api_key='+os.environ.get('EPA_API_KEY','DEMO_KEY')
            with urlopen(url,timeout=150) as response:
                raw = response.read()
            check(sha256(raw).hexdigest()==digest,f'{name} changed; review new vintage before use')
            with path.open('xb') as out:
                out.write(raw)
        check(sha256(path.read_bytes()).hexdigest()==digest,f'{name} mismatch')


def net(folder,year):
    result = defaultdict(list)
    for row in rows(folder/f'f923_{year}.zip'):
        if row.get('F') == '18642' and row['O'] in ('BIT','SUB','RC','NG','DFO'):
            check(row['CS']==str(year), 'Wrong year')
            result[int(row['A'])].append(row)
    return result


def reported(folder):
    epa = {r['facilityId']:r for r in json.loads((folder/'annual-epa-2025.json').read_bytes())['items']}
    gen = net(folder,2025)
    gas_cc = []
    gas_gt = []
    for pid,rs in sorted(gen.items()):
        fuels = {r['O'] for r in rs if float(r['CR'])!=0}
        machines = {r['N'] for r in rs if float(r['CR'])!=0}
        if not ('NG' in fuels and fuels.issubset({'NG','DFO'})):
            continue
        if machines == {'CT','CA'}:
            gas_cc.append(pid)
        elif machines == {'GT'}:
            gas_gt.append(pid)
    print(f'CC peers {gas_cc}, GT peers {gas_gt}')
    columns = ["C"+c for c in "BCDEFGHIJKLM"]
    ids_used = set(PAIR) | set(gas_cc) | set(gas_gt)
    blanks = {(pid,month) for pid in ids_used for month,k in enumerate(columns,1)
              if all(r[k]=='.' for r in gen[pid])}
    check(blanks == {(3407,2),(55269,2)}, 'Review changed plant coverage')
    with (HERE/'plant_gaps.csv').open() as f:
        gaps = {int(r['id']):r for r in csv.DictReader(f) if r['year']=='2025'
                and (int(r['id']),int(r['month'])) in blanks}
    check(set(gaps)=={3407,55269}, 'Missing EPA monthly data')
    for pid,r in gaps.items():
        check(int(r['hours'])==672 and not any(int(r[k]) for k in
              ['no_op_value','missing_co2_in_operation','op_no_gross']), 'Check EPA coverage')
        check(abs(float(r['epa_ytd_short_t'])-epa[pid]['co2Mass'])<0.001, 'Check EPA vintages')
        check(abs(fsum(float(a['CR']) for a in gen[pid])-float(r['eia_ytd_mwh']))<0.01,
              'Check EIA vintages')
    def matched(ids, key, drop):
        return fsum(epa[pid][key] - (float(gaps[pid][drop]) if pid in gaps else 0) for pid in ids)
    print('Site-month coverage matched. Drop February 2025 for Kingston and Southaven only.')
    print('2025 group: EPA gross TWh, EIA net TWh, EPA CO2 Mt, t/net MWh, EPA:EIA fuel heat')
    def group(tag,ids):
        gross = matched(ids,'grossLoad','gross_mwh')
        mwh = fsum(float(r['CR']) for pid in ids for r in gen[pid])
        tonnes = MT*matched(ids,'co2Mass','co2_short_t')
        ratio = matched(ids,'heatInput','heat_mmbtu')/fsum(float(r['CQ']) for pid in ids for r in gen[pid])
        print(f'{tag}: {gross/1e6:.5f}, {mwh/1e6:.5f}, {tonnes/1e6:.5f}, {tonnes/mwh:.5f}, {ratio:.5f}')
        return tonnes/mwh
    for pid in (*PAIR,3393,3405):
        group(epa[pid]['facilityName'],[pid])
    coal = group('CUF+KIF',PAIR)
    cc = group('Gas CC',gas_cc)
    gt = group('Gas GT',gas_gt)
    print('Gas/coal direct rate ratios for CC and GT',cc/coal,gt/coal)
    check(set(r['O'] for pid in PAIR for r in gen[pid])=={'BIT','RC','SUB','DFO'}, 'Unexpected plant fuels')
    prev = [r for r in rows(folder/'Emissions2024.xlsx') if r.get('A') in ('3399','3407')]
    print('2024 pair EIA TWh, Mt CO2:',sum(float(r['I']) for r in prev)/1e9,sum(float(r['Q']) for r in prev)/1e6)
    current = net(folder,2026)
    for pid in PAIR:
        q4 = fsum(float(r[c]) for c in ('CK','CL','CM') for r in gen[pid])
        ytd = fsum(float(r['CR']) for r in current[pid])
        print(f'{pid} Sep26 YTD provisional TWh {ytd/1e6:.5f}, FY26 net {(q4+ytd)/1e6:.5f}')
    print('Federal data and periods are not a dispatch model. Gas peers exclude mixed sites.')
    return epa, (coal,cc,gt)


def winter(folder,epa):
    for day in DAYS:
        xs = json.loads((folder/f'daily-epa-{day[:4]}.json').read_bytes())['items']
        check(len(xs)==6 and {x['facilityId'] for x in xs}==set(PAIR), 'Peak-day sample mismatch')
        print(day, 'gross MWh by plant, three days combined GWh',
              [(r['facilityName'],r['grossLoad']) for r in xs if r['date']==day],
              fsum(r['grossLoad'] for r in xs)/1000)
    mass = defaultdict(float)
    for pid in (3399,):
        xs = json.loads((folder/f'daily-2025-{pid}.json').read_bytes())['items']
        check(len(xs)==len({r['date'] for r in xs})==365 and all(r['facilityId']==pid for r in xs),'Calendar mismatch')
        for key in ('co2Mass','grossLoad'):
            check(abs(fsum(r[key] or 0 for r in xs)-epa[pid][key])<.001,f'{key} did not reconcile')
        for r in xs:
            mass[r['date']] += MT*(r['co2Mass'] or 0)
    total = fsum(mass.values())
    for count in (30,90):
        outside=fsum(sorted(mass.values())[:-count])
        print(f'Outside ANY {count} dates at least {outside/1e6:.6f} Mt CO2, {100*outside/total:.2f}%')
    return mass


def peak_demand(path,mass):
    # Optional. EIA-930 TVA.xlsx, Published Hourly Data, local dates.
    by_day = defaultdict(list)
    data=rows(path,{'A','C','F','O'})
    check(next(data)=={'A':'BA','C':'Local date','F':'Time zone','O':'Adjusted demand'},'Unexpected EIA columns')
    for r in data:
        if 'O' not in r: continue
        day=date(1899,12,30)+timedelta(days=int(float(r['C'])))
        if day.year==2025 or (day.month==1 and day.year in (2024,2026)):
            check((r['A'],r['F'])==('TVA','Central'),'Wrong utility or timezone')
            by_day[str(day)].append(float(r['O']))
    for day in DAYS:
        jan = {s:max(vals) for s,vals in by_day.items() if s.startswith(day[:7])}
        check(max(jan,key=jan.get)==day and sum(len(by_day[d]) for d in jan)==744,'Incomplete or changed peak dates')
        print(day,'January peak adjusted demand MW',jan[day])
    check(sum(len(by_day[d]) for d in mass)==8760, 'Incomplete 2025 hourly data')
    ranking=sorted(mass,key=lambda d:(-max(by_day[d]),d))
    for count in (30,90):
        check(max(by_day[ranking[count-1]])>max(by_day[ranking[count]]),'Tied threshold')
        dates=set(ranking[:count])
        broad={(date.fromisoformat(d)+timedelta(days=j)).isoformat() for d in dates for j in (-1,0,1)} & set(mass)
        for pool in (dates,broad):
            outside=fsum(mass[d] for d in mass if d not in pool)
            print(f'Top {count}, {len(pool)} dates removed, rest {outside/1e6:.6f} Mt CO2, {100*outside/fsum(mass.values()):.2f}%')


def comparison(path,rates):
    with path.open() as f:
        rows25 = [r for r in csv.DictReader(f) if r['case'] in ('1A','1C') and 2032<=int(r['year'])<=2034]
    check(len(rows25)==6,'Missing IRP proxies')
    def delta(key):
        return fsum((1 if r['case']=='1C' else -1)*float(r[key]) for r in rows25)
    coal,cc,gt = rates
    up,down = delta('coal_twh'),-delta('gas_twh')
    print('1C-1A coal TWh, gas TWh, direct Mt', up,-down,delta('direct_co2_t')/1e6)
    print('Toy 2-rate break-even gas t/MWh, proxy delta Mt at CC, GT rates', coal*up/down,coal*up-cc*down,coal*up-gt*down)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=HERE)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--demand',type=Path,help='EIA-930 TVA.xlsx, Published Hourly Data')
    parser.add_argument('--annual',type=Path)
    args=parser.parse_args()
    verify(args.folder,args.fetch)
    epa,rates=reported(args.folder)
    mass=winter(args.folder,epa)
    if args.demand:
        peak_demand(args.demand,mass)
    if args.annual:
        comparison(args.annual,rates)
