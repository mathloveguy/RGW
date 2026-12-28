"""Rescore annual histories with their own bed depth. Supply follows actual heat duty."""
from setups import *
from summary import MW,save,read,defaultdict,median
from budget import evaluate
from choose import prop
def records():
    co=cards()
    for task,d in zip(panel(),read(HERE/'histories.csv'),strict=True):
        site,m,k,g,j,p,q,cap=task[:8]
        assert (site,m,k,g,j)==(d['site'],d['type'],d['rate'],d['U'],d['valve'])
        i=int(task[8])
        # Only gas and energy fields from the common assessor. Recalculate all
        # assigned ownership costs at the actual selected bed thickness.
        e=evaluate(d)
        r=dict(recipe=i,high=p,low=q,site=site,k=k,status=e['status'],
            fault=d['fault'],last_h=d['last_h'],cycles=d['n'],reject=d['reject'])
        if e['status']=='pass':
            body=e['kg_kg_y'];face=body*.001*476.*float(co[i]['depth_mm'])
            standing=.30*1000./(5*body)+.075*5.*1000./face
            eng=7.64*1000./(2*body)+.075*30.*1000./face
            kg=d['credit']*MW
            work=e['power_kWh']
            track=work+(d['track06']+d['gap_heat'])/(3.6*kg)
            store=work+(d['paid06']+d['gap_heat'])/(3.6*kg)
            r.update(kg_kg_y=body,kg_m2_y=face,recovery=e['recovery'],dry=d['worst_dry'],
                heat=e['heat_GJ'],power=work,total=track,with_store=store,standing=standing,
                uniform=e['all_kWh'],max_P=d['peak_P'],max_Lmin=d['peak_Lmin'],
                subtotal12=standing+.012*track,subtotal30=standing+.030*track,
                tariff5=(5.-standing)*1000/track,tariff19=(19.-standing)*1000/track,
                tariff113=(1.13-standing)*1000/track,reserve1=(4.-standing)*1000/track,
                annual_price_12=eng+.012*track,annual_price_30=eng+.030*track)
            for budget,price in [(5,12),(10,12),(19,30)]:
                key=f'media5y_budget{budget}_price{price}'
                r[key]=(budget-.001*price*track-.075*5.*1000./face)*body*.005
            assert store<=track+1.e-6 and track<=e['all_kWh']+.001
        yield r

def report(rows):
    data=defaultdict(list)
    for d in rows:data[d['recipe'],d['high']].append(d)
    for (i,p),r in data.items():
        good=[d for d in r if d['status']=='pass']
        z=dict(recipe=i,high=p,low=r[0]['low'],passed=len(good),histories=len(r),**prop(cards()[i]))
        if len(good)==16:
            for k in ('tariff5','tariff19','tariff113','reserve1','media5y_budget5_price12',
                      'media5y_budget10_price12','media5y_budget19_price30'):
                z['min_'+k]=min(d[k] for d in r)
            for k in ('subtotal12','subtotal30','annual_price_12','annual_price_30','total','max_P'):
                z['worst_'+k]=max(x[k] for x in r)
            for k in ('subtotal12','subtotal30','kg_kg_y','total','with_store','heat','power','uniform'):
                z['median_'+k]=median(x[k] for x in r)
            z['min_kg_kg_y']=min(x['kg_kg_y'] for x in r)
        yield z
if __name__=='__main__':
    r=list(records())
    save(HERE/'seasons.csv',r)
    save(HERE/'joint.csv',list(report(r)))
