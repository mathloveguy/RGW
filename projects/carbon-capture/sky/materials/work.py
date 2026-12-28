"""Hold the chosen capture history fixed. Relax conversion losses one at a time."""
from setups import HERE,csv
from summary import read,save,MW,median,defaultdict
from score import DENSE
def records():
    with (HERE/'seasons.csv').open() as f:
        for x,d in zip(csv.DictReader(f),read(HERE/'histories.csv'),strict=True):
            if x['high']!='6' or x['status']!='pass':continue
            kg=d['credit']*MW
            F=d['fan']/(3.6*kg)
            W=d['vacuum']/(3.6*kg)
            Z=DENSE*d['delivered']/d['credit']
            H=d['track06']/(3.6*kg)
            gap=d['gap_heat']/(3.6*kg)
            E=F+W/.70+Z/.75+H+gap
            B=float(x['standing'])
            assert abs(E-float(x['total']))<.001 and d['site']==x['site']
            z=dict(recipe=int(x['recipe']),site=x['site'],k=d['rate'],fan=F,wet=W/.70,
                   dense=Z/.75,source=H,gap=gap,charge=B)
            for level,dense in [('receiver',0),('delivery',1)]:
                mech=F+W/.70+Z/.75*dense
                rev=.70*F+W+Z*dense
                goal=(5-B)/.012
                for label,q in [('normal',mech+H+gap),('heat_only',mech+H/2+gap),
                                ('all_ideal',rev+H/2),('no_heat',mech+gap)]:
                    z[level+'_'+label]=q
                    z[level+'_'+label+'_cost']=.012*q+B
                if goal>mech+gap:z[level+'_eta_required']=.5*H/(goal-mech-gap)
                z[level+'_ceiling_work']=goal
                z[level+'_percent_cut']=100*(1-(goal-mech-gap)/H)
            yield z
if __name__=='__main__':
    rows=list(records())
    save(HERE/'work.csv',rows)
    groups=defaultdict(list)
    for r in rows:groups[r['recipe']].append(r)
    for i,group in groups.items():
        print(i)
        for k in ('fan','wet','dense','source','gap','receiver_normal_cost','delivery_normal_cost',
                  'receiver_heat_only_cost','delivery_heat_only_cost','receiver_all_ideal_cost',
                  'delivery_all_ideal_cost','delivery_percent_cut','delivery_eta_required'):
            s=[x[k] for x in group if k in x]
            if s:print(k,len(s),*(round(x,3) for x in (min(s),median(s),max(s))))
