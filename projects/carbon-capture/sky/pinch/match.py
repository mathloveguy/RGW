"""Optimistic passive matching of binned heat intervals. No equipment control."""
import csv,math,sys
from collections import defaultdict
from pathlib import Path
FIELDS='run,packet,side,coldest_C,hottest_C,low_J,high_J,reviewed'.split(',')
def group(path):
    seen=set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        rr=csv.DictReader(f)
        if rr.fieldnames!=FIELDS:raise ValueError('Use the exact thermal.csv headings')
        for r in rr:
            if None in r or not all(v and v.strip()==v for v in r.values()):raise ValueError('Incomplete row or unexpected field')
            key=r['run'],r['packet']
            if key in seen:raise ValueError('Duplicate packet')
            seen.add(key)
            if r['reviewed']!='YES' or r['side'] not in ('demand','donor'):raise ValueError('Check review and side')
            a,b,l,h=(float(r[k]) for k in FIELDS[3:7])
            if not all(map(math.isfinite,(a,b,l,h))) or a<=-273.15 or a>b or l<0 or h<l:
                raise ValueError('Invalid temperature or heat interval')
            yield r['run'],r['side'],a,b,l,h
def limits(data,delta):
    # Relax temperature and amount in the direction most favorable to useful reuse.
    issue=defaultdict(float);supply=defaultdict(float)
    demand_hi=0.
    for side,a,b,l,h in data:
        if side=='demand':issue[a]+=l;demand_hi+=h
        else:supply[b-delta]+=h
    if not issue or not supply or sum(issue.values())<=0:raise ValueError('Need both sides and positive minimum demand')
    d=s=missing=0.;level=''
    for t in sorted(set(issue)|set(supply),reverse=True):
        d+=issue[t];s+=supply[t]
        if d-s>missing:missing=d-s;level=t
    return dict(gap_K=delta,demand_low_J=d,demand_high_J=demand_hi,donor_high_J=s,
                unmatched_at_least_J=missing,limiting_C=level,
                passive_fraction_at_most=max(0.,min(1.,1-missing/demand_hi,s/d)))
def main(src,out):
    bins=defaultdict(list)
    for name,*row in group(src):bins[name].append(row)
    if not bins:raise ValueError('Empty template')
    results=[dict(run=name,**limits(data,a)) for name,data in bins.items() for a in (0,3,6)]
    with out.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0].keys()),lineterminator='\n')
        w.writeheader();w.writerows(results)
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('python3 -B match.py measured.csv new_results.csv')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
