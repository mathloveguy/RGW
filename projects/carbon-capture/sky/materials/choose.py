"""Select on training only. Keep every response, including those that fail."""
from setups import cards,grid,Path,HERE,sys
from summary import read,rate,save,MW,defaultdict
from joint import state,psat,R
import math
def prop(d):
    cap,half,water,k=map(float,(d['capacity'],d['half'],d['water'],d['kinetic']))
    w80=.8*psat(298.15);co2pa=.42*(100.-w80)
    q=cap*co2pa/(half+co2pa)
    r=water*state(298.15,0.,w80,'separate')[1]
    k2=.5*k*.0239*math.exp(-9.58/(R*298.15))
    return dict(CO2=q,H2O=r,ratio=q/r,speed=k,uptake_half_min=math.log(2)/(60*k2),
                depth_mm=float(d['depth_mm']),hot=float(d['hot']),binding=float(d['binding']),
                half_Pa=half,face_velocity=float(d['depth_mm'])*.001*float(d['ratio']))
def scan(path):
    co=cards()
    g=defaultdict(list)
    for t,d in zip(grid(),read(path),strict=True):
        assert t[0]==d['id'] and t[5]==d['rate']
        i=int(t[18]);p,q=t[16:18]
        x=rate(d)
        if x['status']=='pass':
            assert d['recipe']==i and d['check_kJ_kg']<.001
            x['purchase']=x['power_kWh']+d['track06']/(3.6*d['C_out']*MW)
            assert x['purchase']<=x['all_kWh']+.001
        g[i,p,q].append(x)
    for (i,p,q),rows in g.items():
        ok=[x for x in rows if x['status']=='pass']
        z=dict(recipe=i,high=p,low=q,passed=len(ok),**prop(co[i]))
        if len(ok)==18:
            for k,tag in [(.003,'slow'),(.01,'fast')]:
                r=[x for x in rows if x['rate']==k]
                den=sum(x['kg_kg_y'] for x in r)
                def avg(field):return sum(x[field]*x['kg_kg_y'] for x in r)/den
                fixed=avg('resin')+avg('face')
                z[tag+'_E']=avg('purchase')
                z[tag+'_kg_y']=den/9
                z[tag+'_limit']=(5.-fixed)*1000/avg('purchase')
                z[tag+'_price']=fixed+.012*avg('purchase')
            z['ceiling']=min(z['fast_limit'],z['slow_limit'])
            z['worst12']=max(z['slow_price'],z['fast_price'])
        yield z
def choose(path):
    data=list(scan(path));save(HERE/'screen.csv',data)
    good=[x for x in data if 'ceiling' in x]
    lead=max(x['ceiling'] for x in good)
    chosen={}
    def take(tag,items,key='ceiling',reverse=True):
        if not items:
            print('none',tag);return
        d=sorted(items,key=lambda x:x[key],reverse=reverse)[0]
        j=(d['recipe'],d['high'])
        print(tag,*j,d['ratio'],d['ceiling'])
        if j in chosen:chosen[j]['reason']+='+'+tag
        else:chosen[j]=dict(reason=tag,**d)
    for p in (2.,6.):
        take('best_'+str(int(p)),[x for x in good if x['high']==p])
    take('balanced',[x for x in good if x['ceiling']>=.9*lead and x['speed']<=5],'ratio',False)
    take('ratio050',[x for x in good if x['ratio']<=.50])
    take('lowest_ratio',good,'ratio',False)
    for p in (2.,6.):
        take('reference',[x for x in good if x['recipe']==7269 and x['high']==p])
    save(HERE/'picks.csv',list(chosen.values()))
    print(len(good),'of',len(data),'complete settings')
if __name__=='__main__':choose(Path(sys.argv[1]))
