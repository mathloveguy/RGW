"""Re-evaluate each saved monotone price schedule without trusting an optimizer."""
from screen import read,save,defaultdict
P=4.
def inputs():
    x,=read('year.csv')
    f=next(d for d in read('../purchase/reuse.csv') if d['site']==x['site'] and d['rate']==x['rate'] and d['p']=='4' and d['arm']=='7269')
    fixed=float(f['fixed'])+P*float(f['fixed_aux_kWh'])/1000
    ratio=float(x['delivered'])/float(x['credit'])
    scale=3.6*.0440095*float(x['credit'])
    demand=[];bed=[]
    for r in read('heat.csv'):
        t=int(r['celsius'])
        if float(r['donor']):bed.append((t,float(r['donor'])/scale))
        for k,v in r.items():
            if k.startswith('v') and float(v):demand.append((t,int(k[1:])/50,float(v)/scale))
    assert abs(sum(q for t,c,q in demand)-float(f['heat']))<.0001
    assert abs(sum(q for t,q in bed)-float(f['bed_cooling']))<.0001
    edges=[]
    for e in read('../recovery/stages.csv'):
        donors=[(int(k[1:]),float(q)*ratio) for k,q in e.items() if k.startswith('C') and q]
        edges.append((int(e['i']),int(e['j']),float(e['power'])*ratio,donors,float(e['T_C'])))
    return fixed,demand,bed,edges
def optpath(edges,price,approach,limit):
    last={0:(0.,0.,[0],[])}
    def cost(g):return sum(q*price.get(t-approach,0.) for t,q in g)
    candidates=[]
    arcs=[(i,j,w,donors,P*w-cost(donors)) for i,j,w,donors,T in edges if T<=limit]
    for _ in range(8):
        best={}
        for i,j,w,g,charge in arcs:
            if i not in last:continue
            a,b,path,heat=last[i]
            if j in best and best[j][0]<=a+charge:continue
            best[j]=(a+charge,b+w,path+[j],heat+g)
        if 50 in best:candidates.append(best[50])
        last=best
    return min(candidates,key=lambda r:r[0])
def evaluate(fixed,demand,bed,edges,price,approach,limit):
    assert list(price)==list(range(132)) and min(price.values())>=0
    assert list(price.values())==sorted(price.values()) and max(price.values())<=P
    pathcost,power,path,g=optpath(edges,price,approach,limit)
    take=sum(q*min(c,price[t]) for t,c,q in demand)
    sink=sum(q*price.get(t-approach,0.) for t,q in bed)
    credit=sum(q*price.get(t-approach,0.) for t,q in g)
    assert abs(P*power-credit-pathcost)<1.e-6
    lower=fixed+(take-sink+pathcost)/1000
    return dict(approach=approach,stage_limit=limit,fixed=fixed,demand=take/1000,
                bed_credit=sink/1000,power=power*P/1000,compression_credit=credit/1000,
                lower=lower,margin5=5-lower,path=' '.join(map(str,path)))
if __name__=='__main__':
    args=inputs()
    sched=defaultdict(dict)
    for r in read('weights.csv'):sched[int(r['approach']),int(r['stage_limit'])][int(r['C'])]=float(r['weight'])
    assert len(sched)==6
    save('verified.csv',[evaluate(*args,price,a,l) for (a,l),price in sched.items()])
