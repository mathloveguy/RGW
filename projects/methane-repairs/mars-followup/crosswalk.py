"""Check dated, wind-annotated positive examples against the frozen MARS public archive."""
from collections import defaultdict
import csv
from decimal import Decimal
from io import TextIOWrapper
import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile

# Positive examples only. Fig 5b from arXiv v3. S13–17 from ACS SI (pp S17–S21).
# Dates are UTC. Each triad is YYYY-MM-DD, satellite product prefix, wind speed in m/s.
examples = {
    'Fig5': [('2024-08-23','S2B','2.74'),('2024-09-04','S2A','4.64'),
             ('2024-09-14','S2A','3.43'),('2024-10-12','S2B','5.05')],
    'S13': [('2025-05-29','S2B','5.90')],
    'S14': [('2025-01-26','S2B','1.84'),('2025-02-20','LC09','2.38'),
            ('2025-02-25','S2B','2.17'),('2025-04-11','S2C','3.06')],
    'S15': [('2024-07-19','LC08','2.44'),('2024-08-04','LC08','2.27'),
            ('2024-08-12','S2B','1.31'),('2024-08-22','S2B','3.46')],
    'S16': [('2025-03-21','S2A','3.88'),('2025-03-25','LC08','3.33'),
            ('2025-06-07','S2C','1.84')],
    'S17': [('2024-10-09','S2B','1.11'),('2025-05-19','S2C','3.90'),
            ('2025-06-03','LC08','3.68')],
}
# Dates from the public case sheets, with dates in the paper where different.
checks = {'DZA_S_012':['2024-10-14','2024-10-15'], 'LBY_S_106':['2025-06-01'],
          'YEM_S_004':['2025-04-11','2025-04-13'], 'KAZ_S_007':['2024-10-14','2025-04-07'],
          'ARG_S_036':['2025-06-09'],'TKM_S_053':['2025-07-14'],'TKM_S_118':['2025-08-03']}
path=Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest()!='79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a':
    raise ValueError('Expected 21 December 2026 snapshot. Recheck linkage for a revised export.')
with ZipFile(path) as z, TextIOWrapper(z.open('unep_methanedata_detected_plumes.csv'),encoding='utf8') as f:
    rows=list(csv.DictReader(f))
def day(r):return r['plume_date_utc'][:10]
def sensor(r):return r['tile'].split('_')[0]
ix=defaultdict(set)
for r in rows:
    if r['wind_speed'] and sensor(r) in ('S2A','S2B','S2C','LC08','LC09'):
        ix[day(r),sensor(r),Decimal(r['wind_speed'])].add(r['source_id'])
def safe(sid):
    return sid if sid in checks or sid in ('ARG_S_014','ARG_S_010') else 'other ID'
print(len(rows), 'rows through',max(map(day,rows)))
for fig,labels in examples.items():
    keys=[ix[d,p,Decimal(w)] for d,p,w in labels]
    for (d,p,w),matches in zip(labels,keys):
        print(fig,d,p,w,len(matches),sorted(map(safe,matches)))
    assert all(len(m)==1 for m in keys)
    print(fig,'common ID',sorted(map(safe,set.intersection(*keys))))
for sid,dates in checks.items():
    group=sorted((r for r in rows if r['source_id']==sid),key=day)
    for when in dates:
        later=[r for r in group if day(r)>when]
        print(sid,'all',len(group),'last',day(group[-1]),'after',when,len(later),'rows',
              len({day(r) for r in later}),'days',sorted({day(r) for r in later}))
        if later:print('earliest database timestamp',min(r['insert_date'] for r in later))
    if sid=='TKM_S_053':
        print('later platforms',[(day(r),r['satellite']) for r in later])
    if sid in ('TKM_S_053','KAZ_S_007'):
        start,end=('2024-07-15','2025-06-03') if sid.startswith('TKM') else ('2024-07-19','2024-08-22')
        multi=[(day(r),sensor(r)) for r in group if start<=day(r)<=end and sensor(r) in ('S2A','S2B','S2C','LC08','LC09')]
        print('Sentinel-2 or Landsat within paper interval',len(multi),multi)
