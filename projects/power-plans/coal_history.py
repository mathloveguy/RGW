#!/usr/bin/env python3
"""Rebuild the 2022-25 chronological record. No network calls. See BRIDGER.md."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from math import fsum
from collections import defaultdict
import csv
import gzip
import io
import json
import argparse

from tva_hours import EPOCH, SNAPSHOT
from tva_observed import rows

OPEN_METEO = "https://archive-api.open-meteo.com/v1/archive?latitude=41.7378&longitude=-108.7875&start_date=2022-01-01&end_date=2026-01-01&hourly=wind_speed_100m,shortwave_radiation&models=era5&wind_speed_unit=ms&timezone=GMT&timeformat=unixtime&elevation=nan"
PREVIOUS = "https://archive-api.open-meteo.com/v1/archive?latitude=41.7378&longitude=-108.7875&start_date=2006-01-01&end_date=2022-01-01&hourly=wind_speed_100m,shortwave_radiation&models=era5&wind_speed_unit=ms&timezone=GMT&timeformat=unixtime&elevation=nan"
CEMS = "https://zenodo.org/records/24649313"
EIA = "https://www.eia.gov/electricity/data/eia923/"
CROSS = "https://github.com/USEPA/camd-eia-crosswalk/releases/download/v0.3/epa_eia_crosswalk.csv"
HASHES = {
    "cross.csv": "b9ff8cefb585acaddfdaebd4f32cb3d3ee165a65d08a81baeccb636707c4b0ac",
    "eia8602025.zip": "2b27929d26cc1da9ad6a530da1cac6718cd8496098ee560c4d47cfffd96d08ba",
    "PACE.xlsx": "d7cad91698257c21268898b3cd7a3a00ec2134ee15515d44e26a89fa20248bab",
    "TVA.xlsx": SNAPSHOT,
    "f923_2022.zip": "2f030b7da3802b9310ecd93ef98014890d3519e6d1db55e5a49173121e5e82e4",
    "f923_2023.zip": "f96326c003bcdc0534144718c96fa8c31f803190e92b936b97d210db27acc557",
    "f923_2024.zip": "272055f2d748f6486fc3076abd5a40ec736dbff45458bdb4c895761278c50f2b",
    "f923_2025.zip": "1bff7092a86f6678c069c986829da5a23104048fc1aafb65b0776e3c904284de",
    "epacems-2022.zip": "5b0cb296a3b7b7aee1f21ae63ea8ffef835ca1ea565eab7645da03373ca2676f",
    "epacems-2023.zip": "ac5fbc489f6b9fa174321ff179bc88dddf93f41585381ebb7eb3a6117b57374d",
    "epacems-2024.zip": "f1a4f2e3523c2e45b7ea027ce76574fc4af8ef87b4648a7310a88490f150f9d5",
    "epacems-2025.zip": "74f437d9f77da6a9941442cb817e427c9a884856397d7797b3ab1d8393a829f9",
}
YEARS = range(2022,2026)
START = datetime(2022,1,1)
HOURS = [START+timedelta(hours=i) for i in range(35064)]
UNITS = {("8066","BW73"):3, ("8066","BW74"):4, ("3399","1"):1, ("3399","2"):2}

def check(ok,msg):
    if not ok:
        raise ValueError(msg)

def verify(folder):
    for name,h in HASHES.items():
        digest=sha256()
        with (folder/name).open('rb') as f:
            for buf in iter(lambda:f.read(2**20),b""):
                digest.update(buf)
        check(digest.hexdigest()==h,"Review changed data release "+name)
    with (folder/'cross.csv').open(encoding='utf-8-sig') as f:
        mapping={(r['CAMD_PLANT_ID'],r['CAMD_UNIT_ID']):r['EIA_GENERATOR_ID']
                 for r in csv.DictReader(f) if r['CAMD_PLANT_ID'] in ('8066','3399')}
        for code,u in UNITS.items():
            check(mapping[code]==str(u),code)
    with ZipFile(folder/'eia8602025.zip') as z:
        owners=rows(BytesIO(z.read('4___Owner_Y2025.xlsx')),set('CFHN'))
        shares={r['F']:float(r['N']) for r in owners if r.get('C')=='8066' and r['H']=='PacifiCorp'}
        check(all(shares[g]==.6667 for g in ('3','4')),shares)

def netrows(path):
 with ZipFile(path) as a:
  member,=[n for n in a.namelist() if 'Schedules_2_3_4_5' in n and n.endswith('.xlsx')]
  x=BytesIO(a.read(member))
 with ZipFile(x) as z:
  sheets=ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets')
  rel,=[e.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id') for e in sheets if 'Page 4 Generator' in e.get('name','')]
  tgt,=[e.get('Target') for e in ET.fromstring(z.read('xl/_rels/workbook.xml.rels')) if e.get('Id')==rel]
  strings=[''.join(t.itertext()).strip() for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
  with z.open('xl/'+tgt) as f:
   ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
   for _,r in ET.iterparse(f):
    if r.tag!=ns+'row':continue
    d={}
    for c in r:
     col=c.get('r').rstrip('0123456789')
     v=c.findtext(ns+'v')
     if v is not None:d[col]=strings[int(v)] if c.get('t')=='s' else v
    yield d
    r.clear()

def read_net(folder):
    totals={}
    for year in YEARS:
        for r in netrows(folder/f'f923_{year}.zip'):
            if r.get('A')!='8066' or r.get('L') not in ('3','4'):
                continue
            u=int(r["L"])
            values=[float(r[k]) for k in 'OPQRSTUVWXYZ']
            check(len(values)==12 and abs(fsum(values)-float(r['AA']))<1 and min(values)>=0,
                  f"Monthly net MWh {year} {u}")
            for month,value in enumerate(values,1):
                key=(year,month,u)
                check(key not in totals,key)
                totals[key]=value
    check(len(totals)==96,"Incomplete EIA generator months")
    return totals

def grid(path,ba):
    # UTC hour ending to local standard hour beginning, ignoring civil DST throughout.
    header={'A':'BA','B':'UTC time','O':'Adjusted demand','BG':'Adjusted WND Gen','BE':'Adjusted SUN Gen'}
    if ba=='TVA':
        del header['BG'],header['BE']
    records={}
    it=rows(path,set(header))
    check(next(it)==header,"EIA hourly headers")
    for r in it:
        if not r:
            continue
        hour=EPOCH+timedelta(hours=round(float(r['B'])*24)-(8 if ba=='PACE' else 7))
        if hour.year in YEARS:
            check(r["A"]==ba and hour not in records,hour)
            records[hour]=tuple(int(r[k]) for k in list(header)[2:])
    check(sorted(records)==HOURS,ba)
    return records

def weather(path,hours=HOURS):
    data=json.loads(path.read_text())
    check(data['utc_offset_seconds']==0 and data['latitude']==41.75 and
          data['longitude']==-108.75 and data['hourly_units']['wind_speed_100m']=='m/s',
          "ERA5 metadata")
    series=data['hourly']
    timestamps=series["time"]
    vals={datetime.fromtimestamp(t,tz=timezone.utc).replace(tzinfo=None)-timedelta(hours=7):j
          for j,t in enumerate(timestamps)}
    # Wind is instantaneous. Irradiance is the mean over the preceding hour.
    return {t:(float(series['wind_speed_100m'][vals[t]]),
               float(series['shortwave_radiation'][vals[t]+1])) for t in hours}

def plants(path):
    reports={}
    with ZipFile(path) as z:
        for name in sorted(z.namelist()):
            with z.open(name) as f:
                hdr=next(csv.reader([next(f).decode()]))
                check([hdr[i] for i in (2,3,6,7,8,9,15)] ==
                      ["Facility ID","Unit ID","Date","Hour","Operating Time",
                       "Gross Load (MW)","CO2 Mass (short tons)"],"Changed CEMS headers")
                for r in csv.reader(line.decode() for line in f if
                                    line.startswith((b'"TN","Cumberland",3399,',b'"WY","Jim Bridger",8066,'))):
                    u=UNITS.get((r[2],r[3]))
                    if not u:
                        continue
                    dt=datetime.fromisoformat(r[6])+timedelta(hours=int(r[7]))
                    t=float(r[8])
                    check((dt,u) not in reports and (t==0 or r[9] and r[15]),(dt,u))
                    reports[dt,u]=(round(t*float(r[9] or 0),5),float(r[15] or 0),t)
    return reports


def combine(generation,net,east,wx):
    gross=defaultdict(float)
    for (dt,u),v in generation.items():
        if u in (3,4):
            gross[dt.year,dt.month,u]+=v[0]
    rates={}
    for k,mwh in net.items():
        check(gross[k]>0 or mwh==0,(k,mwh))
        rates[k]=mwh/gross[k] if gross[k] else 0
    print('Gross-to-net nonzero monthly ratios',min(v for v in rates.values() if v),max(rates.values()))
    yield ['hour_mst','n3_mwh','n4_mwh','u3_co2_short_t','u4_co2_short_t','pace_load_mw',
           'pace_wind_mw','pace_solar_mw','wind_100m_ms','ghi_wm2']
    for t in HOURS:
        mwh=[round(generation[t,u][0]*rates[t.year,t.month,u],6) for u in (3,4)]
        yield [t.isoformat(timespec='hours'),*mwh,generation[t,3][1],generation[t,4][1],*east[t],*wx[t]]

def cumberland(generation,tva):
    """Cumberland production on days with peak system loads. No inference of reserve credit."""
    for case in [(2022,12),(2024,1),(2025,1)]:
        dt=max((t for t in HOURS if (t.year,t.month)==case),key=lambda t:tva[t][0])
        print('CST peak',dt,tva[dt][0],*[generation[dt,u][0] for u in (1,2)])
    for y in YEARS:
        hours=[t for t in HOURS if t.year==y]
        tw=sorted(hours,key=lambda t:-tva[t][0])[:100]
        def both(t):return min(generation[t,u][0] for u in (1,2))>0
        print(y,'common hours, common in top 100, CO2 (Mt)',
              sum(map(both,hours)),sum(map(both,tw)),
              round(fsum(generation[t,u][1] for t in hours for u in (1,2))*.90718474e-6,4))

def main(folder,target):
    verify(folder)
    net=read_net(folder)
    east=grid(folder/'PACE.xlsx','PACE')
    tva=grid(folder/'TVA.xlsx','TVA')
    wx=weather(folder/'bridger.json')
    generation={}
    for y in YEARS:
        generation.update(plants(folder/f'epacems-{y}.zip'))
    check(len(generation)==4*len(HOURS),"Incomplete EPA series")
    cumberland(generation,tva)
    before=[datetime(2006,1,1)+timedelta(hours=i) for i in range(16*8766)]
    old_weather=weather(folder/'previous.json',before)
    records=list(combine(generation,net,east,wx))
    for y in YEARS:
        output=fsum(r[1]+r[2] for r in records[1:] if r[0].startswith(str(y)))
        expected=fsum(v for k,v in net.items() if k[0]==y)
        check(abs(output-expected)<.01,"Net annual sum")
        print("Jim Bridger 3+4",y,expected)
    # Capture the weather observations, ignoring the API's variable generation time.
    prefix=[[t.isoformat(timespec='hours'),*['']*7,*old_weather[t]] for t in before]
    text=io.StringIO(newline='')
    csv.writer(text,lineterminator='\n').writerows([records[0],*prefix,*records[1:]])
    with target.open('xb') as f:
        f.write(gzip.compress(text.getvalue().encode(),mtime=0))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('target',type=Path)
    args=ap.parse_args()
    main(args.folder,args.target)
