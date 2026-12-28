"""Align German day-ahead hours to NASA POWER using the supplied timestamps."""
from pathlib import Path
from datetime import datetime,UTC
import csv,sys,json,hashlib
from urllib.request import urlopen
HERE=Path(__file__).resolve().parent
SOURCE={
'market':'https://api.energy-charts.info/price?bzn=DE-LU&start=2024-01-01&end=2024-12-31',
'berlin':'https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=T2M,RH2M,PS&community=RE&longitude=13.405&latitude=52.52&start=20231231&end=20241231&format=JSON&time-standard=UTC'}
def load(folder,name):
    p=folder/(name+'.json')
    if not p.exists():
        with urlopen(SOURCE[name],timeout=120) as f:p.write_bytes(f.read())
    print(name,hashlib.sha256(p.read_bytes()).hexdigest())
    return json.loads(p.read_bytes())
def pair(folder):
    market=load(folder,'market')
    assert 'CC BY 4.0' in market['license_info'] and market['unit']=='EUR / MWh'
    berlin=load(folder,'berlin')['properties']['parameter']
    times=market['unix_seconds']
    assert len(times)==8784 and all(y-x==3600 for x,y in zip(times,times[1:]))
    with (HERE/'clock.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('series,hour,T_C,RH_fraction,total_kPa,utc,EUR_per_MWh'.split(','))
        for j,(stamp,p) in enumerate(zip(times,market['price'],strict=True)):
            key=datetime.fromtimestamp(stamp,UTC).strftime('%Y%m%d%H')
            t,h,b=[berlin[k][key] for k in ['T2M','RH2M','PS']]
            assert -70<t<55 and 0<=h<=100 and 60<b<115
            w.writerow(['berlin',j,t,round(h*.01,7),b,key,p])
    sys.path.insert(0,str(HERE.parent/'heatpump'))
    from arm import schedule
    with (folder/'berlin.in').open('w') as f:
        for case in schedule():
            if case[0]=='daejeon_2023' and int(case[4]) in (7269,4005) and case[2]!=1:
                print('berlin',*case[1:],file=f)
if __name__=='__main__':pair(Path(sys.argv[1]))
