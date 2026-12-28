"""Fit unary equilibrium data without redistributing the original archive.
Usage: python3 fit.py /path/to/je3c00401_si_002.zip"""
from pathlib import Path
import csv, io, hashlib, math, sys, zipfile
import numpy as np
from vapor import psat
from scipy.special import expit
from scipy.optimize import least_squares, nnls
HERE=Path(__file__).resolve().parent
R=8.314462618
T0=298.15
URL='https://ndownloader.figshare.com/files/42637200'


def read(path):
    data=Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest()!='6d578753fbef79dadb3de9bc4880d22faa6ba8399acf9153debc4414817478c1':
        raise ValueError('Check the updated release and units before using')
    z=zipfile.ZipFile(io.BytesIO(data))
    ans={}
    for gas in ('CO2','H2O'):
        v=[]
        for f in z.namelist():
            if f.startswith('Lewatit_'+gas+'_') and f.endswith('.aif'):
                s=z.read(f).decode()
                assert '_units_pressure kPa' in s and "_units_loading 'mmol/g'" in s
                t=float(s.split('_exptl_temperature ')[1].splitlines()[0])
                lines=s.split('_adsorp_amount')[1].split('loop_')[0].strip().splitlines()
                v.extend((t,*map(float,row.split())) for row in lines if row.strip())
        ans[gas]=np.array(v).T
    return ans


def matrix(data,sites):
    t,p,_,q=data
    z,h=sites.T[:2]
    # z = log(binding coefficient at 298.15 K in 1/kPa)
    return expit(np.log(p[:,None])+z+(1000/R)*(1/t[:,None]-1/T0)*h)


def co2(data,reg=.04):
    t,p,_,q=data
    grid=np.array([(z,h) for z in np.arange(-9,10,1.) for h in np.arange(20.,151.,10.)])
    a=matrix(data,grid)
    # Regularize unused capacity, equal weight per point. No signs allowed to cancel.
    x,r=nnls(np.vstack([a,reg*np.eye(len(grid))]),np.r_[q,np.zeros(len(grid))],maxiter=10000)
    return np.column_stack([grid,x])[x>1e-6]


def water(data,b):
    t,p,_,q=data
    cap,log1,e1,k=b
    l=(1000/R)*(1/t-1/T0)
    k1,k2=p*np.exp(log1+e1*l),k*p/np.array([psat(x) for x in t])
    return cap*k1/((1-k2)*(1-k2+k1))


def waterfit(data):
    # Bound the layer extension probability over the whole sub-saturation region.
    q=data[-1]
    guess=[3.,-.3,49.,.85]
    x=least_squares(lambda b:(water(data,b)-q)/(.5+q),guess,
        bounds=([.1,-6,25,.1],[15,3,70,.99])).x
    return x


def assess(data,gas,held):
    t,p,pr,q=data
    train=t!=held
    take=t==held if held else train
    if gas=='CO2':
        s=co2(data[:,train])
        pred=matrix(data[:,take],s)@s[:,2]
        focus=p[take] < .060 if held and held<320 else p[take] >= 1.
    else:
        b=waterfit(data[:,train])
        pred=water(data[:,take],b)
        focus=p[take]/pr[take]>.30
    e=pred-q[take]
    return [gas,held if held else 'training',len(e),np.mean(e),np.mean(np.abs(e)),
            np.max(np.abs(e)),np.mean(np.abs(e[focus]))]


def write(name,first,rows):
    with (HERE/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(first.split())
        for r in rows: w.writerow([f'{v:.12g}' if isinstance(v,float) else v for v in r])


def fit(path):
    data=read(path)
    s=co2(data['CO2'])
    b=waterfit(data['H2O'])
    write('sites.csv','log_b_kPa_inv H_kJ_mol capacity_mol_kg',s)
    write('layers.csv','capacity_mol_kg log_b1 H1_kJ_mol extension',[b])
    write('errors.csv','species omitted_K n mean_error MAE max_abs_error focused_MAE',
          [assess(v,k,h) for k,v in data.items() for h in [None,*np.unique(v[0])]])
    print(len(s),'nonzero carbon populations. Water:',b)


if __name__=='__main__': fit(sys.argv[1])
