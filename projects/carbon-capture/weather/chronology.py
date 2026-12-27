"""Collect the checked station clock and exact starts of weekly outages."""
import argparse
from pathlib import Path
import csv
from outages import observations, optimize, transfer, HERE, RUN
from weather import ALPENA


def encode(year, values, spans):
    data = []
    for a,b in spans:
        assert b-a>=168
    for h,wet in enumerate(values):
        running = not any(a<=h<b for a,b in spans)
        data.append([year,h,'' if wet is None else wet,int(running)])
    assert sum(r[-1] for r in data)==RUN
    return data


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raw',type=Path)
    args = cli.parse_args()
    data = []
    for year in (2022,2023,2024):
        v = observations(year,ALPENA,args.raw)
        if year==2022:
            plan = optimize(v,3,168)[0]
        times = plan if year==2022 else transfer(plan,year)
        data.extend(encode(year,v,times))
        print(year,times)
    with (HERE/'chronology.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['year','local_hour','wet_C','fixed_weekly'])
        out.writerows(data)
