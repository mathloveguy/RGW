"""Do the ten flags correspond to independently logged repairs the following month?"""
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import re
import subprocess
import sys
from rank import read,score,choose


def normalize(s):
    # Keep suffixes exactly. Do not infer e.g. that 84 and 84R refer to one meter.
    key=re.sub(r'^(?:EPGEWWH|EPGEWH|EPLGEWH)', 'H',s.replace(' ',''))
    return re.sub(r'^(?:EPLGEW|EPLGW|GEW|EW)', '',key).lstrip('0')


def logs(report,year):
    start,end,expected={2022:(90,91,53),2023:(80,81,50)}[year]
    pages=subprocess.check_output(['pdftotext','-layout','-f',str(start),'-l',str(end),str(report),'-']).decode()
    events=[]
    for line in pages.splitlines():
        row=re.search(r'^\s*(.*?)\s+(\d+/\d+/202[23])\s+',line)
        if row:
            date=datetime.strptime(row[2],'%m/%d/%Y')
            assert year==date.year
            events.append((year*12+date.month-1,normalize(row[1])))
    assert len(events)==expected,len(events)
    return events


def main(past,latest,report22,report23):
    history=read(past)
    for k,v in read(latest).items():
        history.setdefault(k,{}).update(v)
    monthly=defaultdict(list)
    for year,path in [(2022,report22),(2023,report23)]:
        for month,key in logs(path,year):
            monthly[month].append(key)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['repair_month','log_rows','unique_labels','eligible','matched','reference','latest_drop','one_month_drop','random_expectation'])
    for m in range(2022*12,2024*12):
        ranks=score(history,m-1)
        ids=defaultdict(list)
        for name,r in ranks.items():
            ids[normalize(name)].append(name)
            r['one_month_drop']=r['first']-r['latest']
        labels=set(monthly[m])
        repaired={ids[key][0] for key in labels if len(ids[key])==1}
        hits=[len(set(choose(ranks,k,10))&repaired) for k in ('reference','latest_drop','one_month_drop')]
        out.writerow([f'{m//12}-{m%12+1:02}',len(monthly[m]),len(labels),len(ranks),len(repaired),*hits,
                      round(len(repaired)*10/len(ranks),4)])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
