"""Prioritize historical meter records to review. Does not forecast recovered methane."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import re
from statistics import median
from collections import defaultdict


def read(path, method='first'):
    grouped = defaultdict(lambda: defaultdict(list))
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ['well','timestamp','gas_scfm','methane_pct']:
            raise ValueError('Use the supplied four columns in order')
        seen=set()
        for i,r in enumerate(reader,2):
            name = r['well']
            if None in r or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,48}', name):
                raise ValueError(f'Invalid record at {i}')
            tm = datetime.strptime(r['timestamp'],'%Y-%m-%dT%H:%M')
            if (name,tm) in seen:
                raise ValueError(f'Duplicate reading at {i}')
            seen.add((name,tm))
            flow,pct = float(r['gas_scfm']),float(r['methane_pct'])
            if not (0<=flow<=1e6 and 0<=pct<=100):
                raise ValueError(f'Check units at {i}')
            grouped[name][tm.year*12+tm.month-1].append((tm,flow*pct/100))
    def collapse(series):
        if method=='first':
            return min(series)[1]
        return median(x for _,x in series)
    return {k:{m:collapse(v) for m,v in months.items()} for k,months in grouped.items()}


def score(history, cutoff, baseline=3):
    # Reference uses the prior months, leaving the latest two readings out.
    periods = range(cutoff-baseline-1,cutoff+1)
    cohort={k:v for k,v in history.items() if all(m in v for m in periods)}
    if len(cohort)<2:
        raise ValueError('Too few complete histories for comparison')
    base={k:median(h[m] for m in list(periods)[:-2]) for k,h in cohort.items()}
    # Subtract the common monthly change. The median ratio limits leverage
    # of very large meters. Never compare a station to itself.
    out={}
    for k,h in cohort.items():
        def drift(t):
            ratios=[v[t]/base[j] for j,v in cohort.items() if j!=k and base[j]>0]
            if len(ratios)<1:raise ValueError('No positive peer reference')
            return median(ratios)
        ref=base[k]
        deficits=[ref*drift(t)-h[t] for t in [cutoff-1,cutoff]]
        out[k]=dict(reference=ref,first=h[cutoff-1],latest=h[cutoff],
            latest_drop=ref-h[cutoff],two_visit=min(ref-h[cutoff-1],ref-h[cutoff]),
            peer_adjusted=min(deficits),average_drop=ref-(h[cutoff-1]+h[cutoff])/2)
    return out


def choose(scores,key,k):
    return sorted(scores,key=lambda i:(-scores[i][key],i))[:k]


def audit(history,cutoff,baseline,k,method):
    scores=score(history,cutoff,baseline)
    # No filtering with held-out information. Missing observations get no value.
    future={w:h[cutoff+1] for w,h in history.items() if cutoff+1 in h}
    gap={w:max(0,x['reference']-future[w]) if w in future else 0 for w,x in scores.items()}
    ideal=sum(sorted(gap.values(),reverse=True)[:k])
    total=sum(gap.values())
    for key in ('reference','latest_drop','average_drop','two_visit','peer_adjusted'):
        selected=choose(scores,key,k)
        v=sum(gap[w] for w in selected)
        yield [f'{cutoff//12}-{cutoff%12+1:02}',method,baseline,len(scores),len(scores.keys()-future.keys()),
               k,key,round(v,3),round(total,3),round(ideal,3),sum(gap[w]>0 for w in selected),
               sum(w not in future for w in selected)]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('month',help='Last known month YYYY-MM')
    p.add_argument('out',type=Path)
    p.add_argument('--visits',type=int,default=10)
    p.add_argument('--baseline',type=int,default=3)
    p.add_argument('--rule',choices=['latest_drop','two_visit','average_drop','peer_adjusted'],default='latest_drop')
    p.add_argument('--method',choices=['first','median'],default='first')
    args=p.parse_args()
    if not (1<=args.baseline<=36 and 1<=args.visits<=10000):
        p.error('Check baseline length and number of visits')
    t=datetime.strptime(args.month,'%Y-%m')
    ids=read(args.input,args.method)
    scores=score(ids,t.year*12+t.month-1,args.baseline)
    with args.out.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['well','review_rank',*next(iter(scores.values())).keys()])
        for n,well in enumerate(choose(scores,args.rule,args.visits),1):
            x=scores[well]
            if x[args.rule]>0:
                w.writerow([well,n,*[round(i,3) for i in x.values()]])
    print('Complete histories',len(scores),'incomplete or outside window',len(ids)-len(scores))


if __name__=='__main__':
    main()
