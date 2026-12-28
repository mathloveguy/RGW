"""Finite thermal storage. Preserve each physical history when changing its heat source."""
from series import panel,HERE,Path,sys
from summary import read,save,defaultdict,MW
from budget import evaluate
from statistics import median
def score(path):
    for task,d in zip(panel(),read(path),strict=True):
        site,m,k,u,v,p,q,cap=task
        assert (d['site'],d['type'],d['rate'],d['U'],d['valve'])==task[:5]
        y=evaluate(d)
        b='A' if m==-1 else '7269'
        for G,name in [(.3,'03'),(.6,'06'),(1.2,'12')]:
            z=dict(bed=b,site=site,k=k,setting='single' if p==q else 'split',high=p,low=q,profile=u,
                installed=G,power_W={.1:4.,.2:7.,.3:10.}[u],status=y['status'],fault=d['fault'],
                n=d['n'],hours=d['last_h'],rejected=d['reject'],extra_h=d['extra_h'],P=d['peak_P'])
            if y['status']!='pass':
                yield z;continue
            mCO2=d['credit']*MW
            z.update(kg_y=y['kg_kg_y'],recovery=y['recovery'],dry_before_reject=d['worst_dry'],
                mechanical=y['power_kWh'],gross_GJ=y['heat_GJ'],constant=y['all_kWh'],
                resin=y['resin'],face=y['face'],peak_input=d['peak_Lmin'])
            def term(k):return d[k+name]
            track=y['power_kWh']+(term('track')+d['gap_heat'])/(3.6*mCO2)
            total=y['power_kWh']+(term('paid')+d['gap_heat'])/(3.6*mCO2)
            fixed=y['resin']+y['face']
            assert total<=track+1e-5 and track<=y['all_kWh']+.001
            assert term('used')<=term('input')*.90+.0001 and abs(term('gap'))<.0001
            money=.012*(track-total)
            annual=money*y['kg_kg_y']*.001
            z.update(track=track,with_store=total,recovered_GJ=term('used')/(1000*mCO2),
                store_gain_kWh=track-total,peak_stock=term('peak'),
                partial12=fixed+.012*total,partial30=fixed+.030*total,
                limit113=1000.*(1.13-fixed)/total,limit5=1000.*(5.-fixed)/total,
                limit5_reserve=1000.*(4.-fixed)/total,limit19=1000.*(19.-fixed)/total,
                max_bank_per_kg=annual/.075,max_bank_per_kWh=annual/.075*3600/120,
                max_bank_per_m2=annual/.075*476*(.012 if m<0 else .00785677339),
                max_idle_W10=money/.012*y['kg_kg_y']*.01/8760.)
            yield z
def group(data):
    groups=defaultdict(list)
    for row in data:groups[row['bed'],row['setting'],row['profile'],row['installed']].append(row)
    for (b,s,u,g),rows in groups.items():
        r=[x for x in rows if x['status']=='pass']
        z=dict(bed=b,setting=s,profile=u,installed=g,passed=len(r),records=len(rows),
            unresolved=sum(x['status']=='unresolved' for x in rows))
        if len(r)==16:
            for field in ['constant','track','with_store','partial12','partial30','store_gain_kWh','recovered_GJ']:
                z['median_'+field]=median(x[field] for x in r)
            for field in ['limit113','limit5','limit5_reserve','limit19','max_bank_per_kg',
                          'max_bank_per_kWh','max_bank_per_m2','max_idle_W10','recovery']:
                z['min_'+field]=min(x[field] for x in r)
            z['worst12']=max(x['partial12'] for x in r)
            z['max_pressure']=max(x['P'] for x in r)
            z['max_stock']=max(x['peak_stock'] for x in r)
        yield z
if __name__=='__main__':
    data=list(score(HERE/'bank.csv'))
    save(HERE/'ledger.csv',data)
    save(HERE/'envelope.csv',list(group(data)))
