"""Unseen weather years for the finite-rate controller. NASA POWER, UTC."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from datetime import datetime,timedelta
import sys,json,csv

HERE=Path(__file__).resolve().parent
SITES={'daejeon':(127.38,36.35),'phoenix':(-112.01,33.43),'singapore':(103.82,1.35),
       'london':(-.13,51.51),'delhi':(77.21,28.61)}
WEATHER='https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=T2M,RH2M,PS'
def files():
    for site,(x,y) in SITES.items():
        for year in ([2023,2025] if site in ('daejeon','phoenix','singapore') else [2023]):
            yield site,year,(WEATHER+f'&community=RE&longitude={x}&latitude={y}&start={year}0101'
                   f'&end={year}1231&format=JSON&time-standard=UTC')
def main(directory):
    directory.mkdir(exist_ok=True)
    manifest=[];weather=[]
    for site,year,url in files():
        tag=f'{site}_{year}'
        path=directory/(tag+'.json')
        if not path.exists():
            with urlopen(url,timeout=160) as response:
                raw=response.read()
            payload=json.loads(raw)
            assert 'properties' in payload
            path.write_bytes(raw)
        raw=path.read_bytes()
        payload=json.loads(raw)
        src=payload['properties']['parameter']
        assert payload['parameters']['PS']['units'].lower()=='kpa'
        valid=0
        for i in range(8760):
            stamp=(datetime(year,1,1)+timedelta(hours=i)).strftime('%Y%m%d%H')
            T,A,P=[src[k][stamp] for k in ['T2M','RH2M','PS']]
            if -80<T<70 and 0<=A<=100 and 50<P<120:
                weather.append((tag,i,T,round(A/100.,7),P))
                valid+=1
        print(tag,valid,flush=True)
        manifest.append((tag,valid,sha256(raw).hexdigest(),url))
    for name,fields,rows in [('validation','series,UTC_hour,T_C,RH_fraction,total_kPa',weather),
                             ('sources','series,hours,sha256,url',manifest)]:
        with (HERE/(name+'.csv')).open('w') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(fields.split(',')); w.writerows(rows)
if __name__=='__main__':main(Path(sys.argv[1]))
