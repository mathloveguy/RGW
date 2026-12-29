"""A prospective packing change priced using the calibrated equipment assumptions."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'lift'))
from rank import analyze,run,save,read
SITES='cairo_2025 mexico_2025 saopaulo_2025 jakarta_2025 oslo_2025 marseille_2025 perth_2025 phoenix_2025 nairobi_2025 daejeon_2025'.split()
def plan():
    for r in [.85,1.,.50]:
        for site in SITES:
            if r==.5 and site not in ('cairo_2025','phoenix_2025','jakarta_2025','mexico_2025'):continue
            yield site,(f'rate_{r}',98.,24.,6.),'dense'
def compare(rows):
    old=read(ROOT.parent/'lift'/'pump.csv')
    for r in rows:
        if r['source']!='hp' or r['tech'] not in ('transfer','DA3'):continue
        metrics=dict(site=r['site'],policy=r['policy'],tech=r['tech'],case=r['case'],
                 gate=r['gate'],energy=r['energy'],net=r['net'],spare_mL=r['leak_limit_mL_10g'])
        for p in old:
            if p['policy']!='98_24_6' or any(r[k]!=p[k] for k in ('tech','site','case','source')):continue
            for k in ['energy','gate','plant_MUSD','installed_media_t']:
                metrics[p['model']+'_change_pct_'+k]=100*(r[k]/float(p[k])-1)
        yield metrics
if __name__=='__main__':
    path=Path(sys.argv[1]).resolve()
    run(path,list(plan()),False)
    data=read(path)
    assert len(data)==24
    a,b,c,d=analyze(data)
    for name,rows in zip(('tests','damage','prices','comparison'),(a,b,c,compare(c))):
        save(ROOT/(name+'.csv'),rows)
