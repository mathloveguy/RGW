"""Consolidate 2024 weather. Each grid record is an interval in UTC."""
import csv, json, math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
EPOCH=datetime(2024,1,1)
N=8784
SITES=['daejeon','phoenix','singapore']


def svp(t):
    """Pa over water, Magnus form for near-ambient work."""
    return 611.2*math.exp(17.62*t/(243.12+t))


def station(path):
    valid=defaultdict(set)
    with path.open() as f:
        for d in csv.DictReader(f):
            dt=datetime.fromisoformat(d['DATE'])-EPOCH
            if d['REPORT_TYPE']!='FM-12' or dt.total_seconds()%3600:
                continue
            assert d['STATION']=='47133099999'
            (t,ft),(td,fd)=[d[k].split(',') for k in ('TMP','DEW')]
            if ft not in '15' or fd not in '15': continue
            t,td=int(t)/10,int(td)/10
            if not (-45<=td<=t<=55): continue
            valid[dt//timedelta(hours=1)].add((t,round(100*svp(td)/svp(t),3)))
    result={h:next(iter(p)) for h,p in valid.items() if len(p)==1}
    print('Daejeon FM-12 records',len(result))
    return result


def phx():
    with (HERE.parent/'wind/hours.csv').open() as f:
        return {int(d['hour'])+7:(float(d['dry_C']),float(d['RH_pct']))
                for d in csv.DictReader(f) if d['station']=='PHX'}


def prepare(directory):
    obs={'daejeon':station(directory/'dae_station.csv'),'phoenix':phx(),'singapore':{}}
    with (HERE/'year.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['site','UTC_hour','T_C','RH_pct','pressure_kPa','GHI_Wh_m2',
                      'station_T_C','station_RH_pct'])
        for name in SITES:
            g=json.loads((directory/(name+'.json')).read_text())
            assert g['header']['time_standard']=='UTC'
            d=g['properties']['parameter']
            for i in range(N):
                stamp=(EPOCH+timedelta(hours=i)).strftime('%Y%m%d%H')
                vals=[d[k][stamp] for k in ('T2M','RH2M','PS','ALLSKY_SFC_SW_DWN')]
                t,h,p,s=vals
                assert -45<t<55 and 0<h<=100 and 80<p<110 and 0<=s<=1350
                out.writerow([name,i,*vals,*obs[name].get(i,('',''))])


if __name__=='__main__':
    prepare(Path(sys.argv[1]))
