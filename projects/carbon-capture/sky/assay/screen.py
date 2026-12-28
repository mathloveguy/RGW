"""Propagate reported intervals through the phase-zero joint material check."""
from sizing import data,csv,Path,sys
from collections import defaultdict
from math import isfinite
import re
KEYS='material lot specimen reviewed CO2_lo CO2_hi H2O_lo H2O_hi half_min_lo half_min_hi'.split()
def assess(path):
    groups=defaultdict(list)
    seen=set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        if r.fieldnames!=KEYS:raise ValueError('wrong columns')
        for d in r:
            if None in d or not all(d.values()):raise ValueError('incomplete record')
            name,lot,i,ok=[d[x] for x in KEYS[:4]]
            if i in seen or not all(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]*',s) for s in (name,lot,i)):
                raise ValueError('invalid label or duplicate specimen')
            seen.add(i)
            if ok not in ('YES','NO'):raise ValueError('unknown review code')
            a=[float(d[k]) for k in KEYS[4:]]
            if not all(isfinite(v) and v>=0 for v in a) or any(x>y for x,y in zip(a[::2],a[1::2])) or a[4]<=0:
                raise ValueError('invalid bounds')
            groups[name,lot].append((ok,*a))
    if not groups:raise ValueError('no measurement records')
    for (name,lot),rows in groups.items():
        for r in data():
            C,W,T=map(float,(r['CO2'],r['H2O'],r['uptake_half_min']))
            yes=sum(c>=C and w<=W and t<=T for _,c,_,_,w,_,t in rows)
            no=sum(c<C or w>W or t>T for _,_,c,w,_,t,_ in rows)
            status='HOLD'
            if len(rows)>=2 and all(s[0]=='YES' for s in rows):
                if yes==len(rows):status='FIT_REMAINING_PROPERTIES'
                elif no==len(rows):status='DIFFERENT_RESPONSE'
            yield dict(material=name,lot=lot,target=r['recipe'],samples=len(rows),within=yes,miss=no,
                       ambiguous=len(rows)-yes-no,decision=status)
if __name__=='__main__':
    try:
        if len(sys.argv)!=3:raise ValueError('use screen.py samples.csv new_screen.csv')
        rows=list(assess(Path(sys.argv[1])))
        with Path(sys.argv[2]).open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader();w.writerows(rows)
    except (OSError,ValueError) as e:sys.exit('HOLD | '+str(e))
