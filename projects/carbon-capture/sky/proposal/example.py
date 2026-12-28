"""Synthetic path and an independent corrupted-cycle case. No experimental observations."""
from pathlib import Path
import tempfile
from reduce import RAW,META,KEYS,PORTS,PHASES,write,report
HERE=Path(__file__).resolve().parent

def create(folder,bad=False):
    folder.mkdir()
    rows=[];samples=[]
    for i in range(1,13):
        for side in ['L','R']:
            arm='H' if (side=='L')==(i%2==1) else 'O'
            for cycle in [1,2,3]:
                ident=dict(zip(KEYS,[i,side,cycle]))
                rows.append(dict(**ident,arm=arm,cartridge=f'SIM-{i}-{side}',lot='SIM',
                    source='synthetic',assignment_ref='SIM',review_ref='SIM',approved='DEMO',
                    dry_g=10.,face_cm2=17.51,delta_C=(.02 if bad=='residual' and i==1 and cycle==2 and side=='L' else 0.),delta_water=0.,drain_water=35.,lost_liquid_C=0.,
                    u_feed=.004,u_uptake=.004,u_product=.004,u_loss=.001,u_delta=.002,
                    u_purity_ppm=100,u_water=.2,u_J=2.,u_seconds=.25))
                t=0.
                for label,dt in zip(PHASES,[7200.,15.,900.,900.,900.]):
                    hot=label in ('rise','tail')
                    x=dict(**ident,phase=label,start_s=t,end_s=t+dt,total_W=(
                        (5800.+(0. if arm=='H' else 220.)+i)/(7200+15+2700)),
                        bed_C=100. if hot else 25.,chamber_kPa=19. if hot else 100.,
                        header_kPa=((12. if label=='rise' else 2.) if arm=='H' else 4.5) if hot else 0.,
                        cond_C=30.,pre_L_min=1. if hot else 0.)
                    def put(p,carbon,water,dry):
                        x[p+'_wet_mmol_s']=(water+dry)/dt
                        x[p+'_water_molfrac']=water/(water+dry) if water+dry else 0.
                        x[p+'_dry_co2_ppm']=carbon*1.e6/dry if dry else 0.
                    for p in PORTS:put(p,0.,0.,0.)
                    if label=='air':
                        put('in',15.12,570,36000.)
                        put('exhaust',3.78,531.,36000-11.34)
                    if label=='purge':put('vent',.001,0.,1.)
                    if hot:
                        purity=.98 if bad is True and i==1 and cycle==2 and side=='L' else .999
                        put('product',11.339/2.,2.,11.339/(2*purity))
                    t+=dt
                    samples.append(x)
    write(folder/'manifest.csv',META,rows);write(folder/'trace.csv',RAW,samples)

if __name__=='__main__':
    for name,fields in [('manifest.csv',META),('trace.csv',RAW)]:
        if not (HERE/name).exists():write(HERE/name,fields,[])
    with tempfile.TemporaryDirectory() as f:
        p=Path(f)
        for flag,wanted in [(False,(12,12)),(True,(11,11)),('residual',(11,11))]:
            src=p/str(flag)
            create(src,flag)
            got=report(src,p/('results'+str(flag)),True)
            if got!=wanted:raise ValueError((got,wanted))
