"""Heat and work in the same opportunity-cost test, USD per gross tonne."""
from pathlib import Path
import csv
HERE=Path(__file__).resolve().parent

def results():
    with (HERE/'minimum.csv').open() as f:
        for r in csv.DictReader(f):
            if float(r['ppm'])!=420. or float(r['recovery'])!=.745:continue
            air=float(r['celsius'])
            if air not in (15,25,35):continue
            S=float(r['separation_kWh_t'])
            C=float(r['compression_kWh_t'])
            for hot in (65.,95.,110.,120.):
                phi=1.-(air+273.15)/(hot+273.15)
                for money in (.5,1.,2.,3.5):
                    electric=30./1000.
                    q=.0036*S/phi
                    unit=min(electric,money*.0036/phi)
                    split=S*unit+C*electric/.75
                    yield dict(air_C=air,hot_C=hot,Carnot_factor=phi,price_USD_GJ=money,
                               heat_only_min_GJ_to_1atm=q,tariff_parity_USD_GJ=phi*electric/.0036,
                               reversible_integrated_USD=(S+C)*unit,
                               separation_then_compressor_USD=split,
                               remaining_for_all_else_USD=5.-split)


if __name__=='__main__':
    with (HERE/'exergy.csv').open('w',newline='') as f:
        w=None
        for d in results():
            if not w:
                w=csv.DictWriter(f,fieldnames=list(d),lineterminator='\n')
                w.writeheader()
            w.writerow({k:round(x,8) for k,x in d.items()})
