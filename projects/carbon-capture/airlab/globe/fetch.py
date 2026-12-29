"""Sequential public NASA POWER point queries. Reuse previous weather when possible."""
import sys,os,json,csv,time,gzip,hashlib
from datetime import datetime,timedelta
from urllib.request import urlopen
from pathlib import Path
HERE=Path(__file__).resolve().parent
SKY=Path(os.getenv('AIR_STUDY',HERE.parents[1]/'sky'))
def read(file):
    with open(file) as f:return list(csv.DictReader(f))
def urls(station,year):
    return (f"https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=T2M,RH2M,PS"
            f"&community=RE&longitude={float(station['longitude'])}&latitude={float(station['latitude'])}"
            f"&start={year}0101&end={year}1231&format=JSON&time-standard=UTC")
def prior():
    tags={r['series']:r for r in read(SKY/'relay/sources.csv')}
    data={t:[] for t in tags}
    for r in read(SKY/'relay/validation.csv'):
        data[r['series']].append([r['T_C'],r['RH_fraction'],r['total_kPa']])
    return tags,data
def source(station,year,cache):
    tag=station['station']+'_'+str(year)
    url=urls(station,year)
    path=cache/(tag+'.json')
    if not path.exists():
        for i in range(3):
            try:
                time.sleep(4+25*i)
                with urlopen(url,timeout=120) as r:
                    raw=r.read()
                v=json.loads(raw)
                assert 'properties' in v and v['parameters']['PS']['units'].lower()=='kpa'
                path.write_bytes(raw)
                break
            except Exception as e:
                print(tag,'retry',i,type(e).__name__,str(e)[:100],flush=True)
                if i==2:raise
    raw=path.read_bytes()
    v=json.loads(raw)
    assert v['parameters']['PS']['units'].lower()=='kpa'
    x=v['properties']['parameter']
    rows=[];missing=0
    for i in range(8760):
        slot=(datetime(year,1,1)+timedelta(hours=i)).strftime('%Y%m%d%H')
        c,a,p=[x[k].get(slot,-999.) for k in ('T2M','RH2M','PS')]
        if not (-80<c<70 and 0<=a<=100 and 50<p<120):
            rows.append((-999.,-999.,-999.));missing+=1
        else:rows.append((c,round(a/100.,7),p))
    return dict(series=tag,hours=8760-missing,sha256=hashlib.sha256(raw).hexdigest(),url=url),rows
def build(cache,years):
    cache.mkdir(exist_ok=True,parents=True)
    tags,old=prior()
    info=[];result=['series,UTC_hour,T_C,RH_fraction,total_kPa\n']
    for year in years:
        assert year in (2023,2025)
        for s in read(HERE/'points.csv'):
            tag=s['station']+'_'+str(year)
            if tag in tags:source_info,rows=tags[tag],old[tag]
            else:
                try:source_info,rows=source(s,year,cache)
                except Exception:
                    print('skipping',tag,flush=True)
                    if len(info)<2:raise
                    continue
            assert len(rows)==8760
            source_info['source']='previous' if tag in tags else 'new'
            info.append(source_info)
            for i,(t,r,p) in enumerate(rows):result.append(f'{tag},{i},{t},{r},{p}\n')
            print(len(info),tag,source_info['hours'],flush=True)
    with (HERE/'manifest.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(info[0]),lineterminator='\n')
        w.writeheader();w.writerows(info)
    (HERE/'weather.csv.gz').write_bytes(gzip.compress(''.join(result).encode(),compresslevel=6,mtime=0))
if __name__=='__main__':build(Path(sys.argv[1]),list(map(int,sys.argv[2:])))
