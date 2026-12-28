"""Offline paired screen for a reviewed atmospheric DAC experiment. No device I/O."""
from pathlib import Path
import argparse,csv,math,statistics,sys
from collections import defaultdict
PHASES=('air','purge','rise','tail','cool')
PORTS=('in','exhaust','vent','product')
KEYS=['block','side','cycle']
METERS=[p+'_'+k for p in PORTS for k in ('wet_mmol_s','water_molfrac','dry_co2_ppm')]
RAW=KEYS+['phase','start_s','end_s']+METERS+['total_W','bed_C','chamber_kPa','header_kPa','cond_C','pre_L_min']
ERR='u_feed u_uptake u_product u_loss u_delta u_purity_ppm u_water u_J u_seconds'.split()
META=KEYS+['arm','cartridge','lot','source','assignment_ref','review_ref','approved','dry_g','face_cm2',
          'delta_C','delta_water','drain_water','lost_liquid_C']+ERR
K=44.0095e-9 # tonnes per mmol
SECS=365*86400*.90
ELEC=30/3.6e9 # $ per joule
DENSE=61.99102695/.70*.030
def need(ok,msg):
    if not ok:raise ValueError(msg)
def number(v):
    a=float(v);need(math.isfinite(a),'missing or nonfinite measurement')
    return a
def write(path,fields,rows):
    with Path(path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:format(v,'.11g') if isinstance(v,float) else v for k,v in r.items()})
def read(path,fields):
    with path.open(encoding='utf-8-sig',newline='') as f:
        w=csv.DictReader(f)
        need(w.fieldnames==fields,'wrong header in '+path.name)
        for d in w:
            need(None not in d and all(v and v.strip() for v in d.values()),f'incomplete {path.name} line {w.line_num}')
            yield d
def key(d):return tuple(d[k] for k in KEYS)
class Meter:
    def __init__(self):
        self.end=0.;self.J=0.;self.phase=-1
        self.dur=defaultdict(float);self.b=defaultdict(float)
        self.peak=0.;self.qmax=0.;self.degrees=-1e6
    def add(self,row,arm):
        a,b=map(number,[row['start_s'],row['end_s']])
        dt=b-a
        need(abs(a-self.end)<1e-6 and dt>0,'overlap, gap, or nonpositive interval')
        phase=row['phase'];i=PHASES.index(phase)
        need(i in (self.phase,self.phase+1),'unexpected phase order')
        self.phase=i;self.end=b;self.dur[phase]+=dt
        x={k:number(row[k]) for k in METERS+RAW[-6:]}
        need(x['total_W']>=0 and x['chamber_kPa']>0 and x['pre_L_min']>=0 and x['header_kPa']>=0,
             'invalid electrical, pressure or flow reading')
        self.J+=dt*x['total_W']
        if i in (2,3):
            desired=(12. if i==2 else 2.) if arm=='H' else 4.5
            self.b['header_error']=max(self.b['header_error'],abs(x['header_kPa']/desired-1))
            if x['pre_L_min']>0 and x['chamber_kPa']+1.e-6<1.05*x['header_kPa']:
                self.b['opening_violation']=1
            self.qmax=max(self.qmax,x['pre_L_min'])
            self.peak=max(self.peak,x['chamber_kPa'])
            self.degrees=max(self.degrees,x['bed_C'])
        for p in PORTS:
            v,w,c=(x[p+'_'+k] for k in ('wet_mmol_s','water_molfrac','dry_co2_ppm'))
            need(v>=0 and 0<=w<1 and 0<=c<=1e6,'invalid flow or composition')
            if p in ('in','exhaust'):
                need(phase=='air' or v==0,'air port outside intake')
                need((v>0)==(x['in_wet_mmol_s']>0),'unpaired air port flow')
            if p=='product':need(i>=2 or not v,'product recorded before heating')
            if p=='in' and v:self.b['inlet_error']=max(self.b['inlet_error'],abs(c-420))
            self.b[p]+=dt*v*(1-w)*c/1e6
            self.b[p+'_dry']+=dt*v*(1-w)
            self.b[p+'_water']+=dt*v*w
    def score(self,row,demo):
        need(self.phase==4,'incomplete cycle')
        m={k:number(row[k]) for k in META[META.index('dry_g'):]}
        need(min(m[k] for k in ERR)>0 and min(m[k] for k in ('lost_liquid_C','drain_water'))>=0,
             'positive uncertainties and nonnegative liquid amounts required')
        need(m['dry_g']>0 and m['face_cm2']>0,'invalid bed dimensions')
        b=self.b;F=b['in'];U=F-b['exhaust'];G=b['product'];L=b['vent']+m['lost_liquid_C']
        d=m['delta_C'];res=U-G-L-d
        w=b['product_water']+b['vent_water']+m['drain_water']
        rw=b['in_water']-b['exhaust_water']-w-m['delta_water']
        purity=G/b['product_dry'] if b['product_dry'] else 0.
        need(F>0 and self.end>m['u_seconds'],'unusable feed or clock')
        lo=max(0.,min(G-m['u_product']+min(0.,d-m['u_delta']),
            U-m['u_uptake']-L-m['u_loss']-max(0.,d+m['u_delta'])))
        hi=max(0.,min(G+m['u_product']+min(0.,d+m['u_delta']),
            U+m['u_uptake']-max(0.,L-m['u_loss'])-max(0.,d-m['u_delta'])))
        need(lo<=hi,'inverted credit bounds')
        pur=purity-m['u_purity_ppm']*1e-6;rec=lo/(F+m['u_feed'])
        u_balance=sum(m[k] for k in ('u_uptake','u_product','u_loss','u_delta'))
        c_bound=abs(res)+u_balance
        w_bound=abs(rw)+m['u_water']
        flags=[]
        if row['approved']!=('DEMO' if demo else 'YES') or row['source']!=('synthetic' if demo else 'outdoor'):
            flags.append('review')
        if pur<.995:flags.append('purity')
        if rec<.745:flags.append('recovery')
        if c_bound>.02*G or abs(res)>u_balance:flags.append('carbon')
        if w_bound>.05*w or abs(rw)>m['u_water']:flags.append('water')
        if abs(m['dry_g']-10)>.1 or abs(m['face_cm2']-17.51)>.35:flags.append('geometry')
        if b['opening_violation'] or self.qmax<=0:flags.append('withdrawal')
        if b['inlet_error']>5 or b['header_error']>.05 or self.qmax>3.03:flags.append('conditions')
        if any(abs(self.dur[p]-900)>1 for p in ('rise','tail')) or self.dur['cool']<899:flags.append('time')
        fixed=(m['dry_g']*.001*7.64/2+m['face_cm2']*.0001*.075*30)/SECS
        low=max(0.,self.J-m['u_J'])*ELEC+(self.end-m['u_seconds'])*fixed
        high=(self.J+m['u_J'])*ELEC+(self.end+m['u_seconds'])*fixed
        return dict(**{k:row[k] for k in KEYS+['arm','source']},feed=F,uptake=U,gas=G,loss=L,
            delta=d,carbon_residual=res,water_residual=rw,carbon_bound=c_bound,water_bound=w_bound,
            low_mmol=lo,high_mmol=hi,purity=purity,purity_low=pur,recovery_low=rec,
            seconds=self.end,electric_J=self.J,peak_C=self.degrees,peak_kPa=self.peak,peak_L_min=self.qmax,
            bill_low=low,bill_high=high,status='|'.join(flags) or 'passes_cycle_screen')
def reduce(paths,demo=False):
    manifest={};series={};identity={};ids=set()
    for row in read(paths/'manifest.csv',META):
        k=key(row);pair=k[:2]
        need(k not in manifest and row['arm'] in ('H','O'),'duplicate/invalid arm')
        marker=tuple(row[c] for c in ('arm','cartridge','lot','assignment_ref','dry_g','face_cm2'))
        if pair in identity:need(identity[pair]==marker,'changing cartridge, dimensions, assignment or lot')
        else:
            need(row['cartridge'] not in ids,'cartridge used twice')
            ids.add(row['cartridge']);identity[pair]=marker
        manifest[k]=row;series[k]=Meter()
    expected={(str(i),s,str(j)) for i in range(1,13) for s in ('L','R') for j in range(1,4)}
    need(set(manifest)==expected,'expected 12 paired blocks with 3 scores per side')
    for row in read(paths/'trace.csv',RAW):
        k=key(row);need(k in series,'unassigned interval')
        series[k].add(row,manifest[k]['arm'])
    cycles=[m.score(manifest[k],demo) for k,m in series.items()]
    pairs=[]
    for i in map(str,range(1,13)):
        l,r=(identity[i,s] for s in ('L','R'))
        need(l[0]!=r[0] and l[2:4]==r[2:4],'mismatched lot, arm or randomization record')
        chosen=[d for d in cycles if d['block']==i]
        valid=all(d['status']=='passes_cycle_screen' for d in chosen)
        z=dict(block=i,source='synthetic' if demo else 'outdoor',valid=valid,
              O_low='',O_high='',H_low='',H_high='',saving_lower='',win=False)
        if valid:
            for arm in ('O','H'):
                sub=[d for d in chosen if d['arm']==arm]
                def total(k):return sum(d[k] for d in sub)
                z[arm+'_low']=total('bill_low')/(K*total('high_mmol'))+DENSE
                z[arm+'_high']=total('bill_high')/(K*total('low_mmol'))+DENSE
            z['saving_lower']=z['O_low']-z['H_high']
            z['win']=z['saving_lower']>1.
        pairs.append(z)
    return cycles,pairs
def report(root,output,demo=False):
    output.mkdir(exist_ok=False)
    cycles,pairs=reduce(root,demo)
    for name,rows in [('cycles',cycles),('pairs',pairs)]:write(output/(name+'.csv'),list(rows[0]),rows)
    valid=sum(d['valid'] for d in pairs)
    wins=sum(d['win'] for d in pairs)
    decision='HOLD'
    if valid==12 and wins>=10:decision='REVIEW NEXT EXPERIMENT'
    if demo:decision='SYNTHETIC ONLY | '+decision
    notes=[decision,f'Valid pairs {valid}/12. Lower savings above $1/t in {wins}/12.']
    if valid==12:
        v=[d['saving_lower'] for d in pairs]
        notes.append(f'Lower dollar savings per tonne, min {min(v):.3f}, median {statistics.median(v):.3f}, max {max(v):.3f}.')
    notes.append('Partial comparison only. No verified capture price, safety decision or approval to operate.')
    result='\n'.join(notes)+'\n'
    (output/'decision.txt').write_text(result)
    print(result,end='')
    return valid,wins
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run',type=Path)
    parser.add_argument('new_output',type=Path)
    a=parser.parse_args()
    try:report(a.run,a.new_output)
    except (ValueError,OSError,KeyError,OverflowError) as e:
        sys.exit('HOLD | '+str(e))
