"""Screen two specific internal heat donors even if perfectly useful at all times."""
from collections import defaultdict
from allowance import read,dump,REF,MW
def boundaries():
    train=next(x for x in read('recovery/best.csv') if x['mode']=='none')
    power=float(train['power'])
    diff=float(train['rejection'])-.95*power
    direct=next(x for x in read('recovery/stages.csv') if int(x['i'])==0 and int(x['j'])==50)
    assert abs(float(direct['rejection'])-.95*float(direct['power'])-diff)<.00001
    w=float(next(x for x in read('physics/fluids.csv') if x['C']=='25')['CO2_1atm_to_15MPa_kWh_t'])
    return power,diff,w

def study():
    actual,dh,w=boundaries()
    bills=[b for b in read('purchase/allowance.csv') if b['case']=='light_cap65']
    assert len(bills)==32
    for x,b in zip(read('skin/skin.csv'),bills,strict=True):
        assert x['site']==b['site'] and x['rate']==b['k']
        n=float(x['credit'])
        y=float(x['delivered'])/n
        assert y>=1
        q=float(b['heat'])
        c=float(x['cool'])/(3.6*MW*n)
        m=float(b['resistance'])-q-actual*y
        f=float(b['fixed'])
        extra=max(0.,q-c-y*(dh+w))
        purge_reset=(float(x['cold_duty'])+float(x['gap_heat']))/(3.6*MW*n)
        for p in (4.,12.,30.):
            non=f+p*(m+w*y)/1000.
            unit=min(p,p/5+1000*.075*REF/7884)
            base=non+unit*q/1000
            bed=non+unit*max(0.,q-c)/1000
            both=non+unit*extra/1000
            assert both<=bed<=base
            # Best hypothetical incremental donor after giving both prior donors away.
            room=(4.-non)*1000/unit
            yield dict(arm=int(b['arm']),site=x['site'],rate=float(x['rate']),p=p,ratio=y,
                       fixed_aux_kWh=m,compression=w*y,fixed=f,fixed_bill=non,heat=q,
                       bed_cooling=c,compressor_cooling=(dh+w)*y,net_heat=extra,
                       unit_per_MWh=unit,none=base,bed=bed,both=both,
                       purge_reset=purge_reset,both_free_reset=both-p*purge_reset/1000,
                       additional_to_4=max(0.,extra-room) if room>=0 else '',
                       room_4=room,capital_limit4=((4.-non)*1000/extra-p/5)*7884/75 if extra else '',
                       bed_fraction_5=(q-(5.-non)*1000/unit)/c if c else '',
                       recovery_fraction_5=(q-(5.-non)*1000/unit)/(c+(dh+w)*y))
if __name__=='__main__':
    data=list(study())
    dump('reuse.csv',data)
    groups=defaultdict(list)
    for x in data:groups[x['arm'],x['p']].append(x)
    panel=[]
    for (i,p),s in groups.items():
        assert len(s)==16
        worst=max(s,key=lambda r:r['both'])
        row=dict(arm=i,p=p,limiting=worst['site'],rate=worst['rate'],
                 above4=sum(r['both']>4 for r in s),above5=sum(r['both']>5 for r in s))
        for k in ('fixed_bill','none','bed','both','both_free_reset','bed_fraction_5','recovery_fraction_5'):
            row[k+'_max']=max(t[k] for t in s)
        row['capital_limit4_min']=min(t['capital_limit4'] for t in s)
        panel.append(row)
    dump('reuse_summary.csv',panel)
