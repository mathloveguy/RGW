"""Extract initial (unadjusted) gas readings from four Muskego filings."""
import csv
import hashlib
from collections import Counter
from datetime import datetime
from pathlib import Path
import re
import subprocess
import sys

def read(file):
    versions={'5c6b66e3a18fd0dac0ab74a80361e8f2bbd7fc76cce6d667228ef8211d6c03bf':('102','137',3817,1698),
              'c10c1c1fb004cff3194088da60de2af5852b59f261c2c79fd0123bdc15781855':('93','120',2718,1286),
              'f729dbdce66086e764939c92c1f89ba8c39a96a9a18f14da9724efca52af706b':('15','29',1322,603),
              '937a08d8b45a63138f957e552e0797d99af5953482e4dec661afab15d03ef90b':('83','112',2697,1228)}
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    if digest not in versions:
        raise ValueError('Unexpected report. Verify pagination, scope, table headings and units.')
    start,end,total,adjusted=versions[digest]
    document=subprocess.check_output(['pdftotext','-layout','-f',start,'-l',end,str(file),'-']).decode()
    count=Counter()
    rows=[]
    for page in document.split('\f'):
        if not page.strip():
            continue
        assert 'Gas Extraction Report' in page and 'scfm' in page
        for line in page.splitlines():
            if not re.search(r'/202[1-4] +\d+:\d+',line):
                continue
            r=line.split()
            if '/' in r[3]:
                assert r[1:3]==['IW','3']
                r.pop(2)
            if r[4]=='ADJ':
                count['adjusted']+=1
                continue
            if r[0] in ('O2Calibr','GasCalib','EPLBLOUT','EPLBLWIN','EPLLCO54'):
                count['other']+=1
                continue
            if '---' in (r[4],r[10]):
                count['missing']+=1
                continue
            date=datetime.strptime(' '.join(r[2:4]),'%m/%d/%Y %H:%M')
            assert abs(sum(map(float,r[4:8]))-100)<1 and 0<=float(r[4])<=100
            assert float(r[10])>=0
            rows.append((r[0],date.isoformat(timespec='minutes'),r[10],r[4]))
    assert len(rows)+sum(count.values())==total and count['adjusted']==adjusted
    assert len({(x[0],x[1]) for x in rows})==len(rows)
    return rows,count

if __name__=='__main__':
    records=[]
    for file in sys.argv[1:-1]:
        cohort,counts=read(Path(file))
        print(counts,len(cohort),len(set(r[0] for r in cohort)))
        records.extend(cohort)
    with Path(sys.argv[-1]).open('w',newline='') as dest:
        w=csv.writer(dest,lineterminator='\n')
        w.writerow(['well','timestamp','gas_scfm','methane_pct'])
        w.writerows(records)
