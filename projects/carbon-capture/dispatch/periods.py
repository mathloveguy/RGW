"""Price chilled-water capacity and outage constraints on the joint designs."""
import argparse
import csv
from plant_cost import hours, shutdown, choices
from assist_heat import reprice
from integrated import CASES
from reproduce import parse
from model import HERE, Duty, HEAT, STEAM, LIMIT, write


def tables(prefix):
    def rows(file):
        with (HERE/(prefix+file+'.csv')).open() as f:
            return list(csv.DictReader(f))
    def num(row):
        return {k:float(v) for k,v in row.items() if k in ('hot_GJ','gas_GJ','gas_UA')}

    raw = {r['case']:r for r in rows('duties')}
    for allocation in rows('allocation'):
        case = allocation['case']
        if float(allocation['unit'])!=2062:
            continue
        row = raw[case]
        x = parse(row)
        y = {k:float(v) for k,v in row.items() if k!='case'}
        duty = Duty(supply=22.,void=y['void'],product_ppm=int(y['water_ppm']))
        r = num(allocation)
        z = reprice(y,r,2062,250)
        debit = HEAT*(max(0.,r['hot_GJ']+r['gas_GJ']-STEAM)-max(0.,r['hot_GJ']-STEAM))
        for year in (2022,2023,2024):
            for rule in ('even','coolest','one','weekly','fixed_weekly','weekly_known'):
                if rule=='fixed_weekly' and year==2022:
                    continue
                if rule in ('even','coolest'):
                    n = hours('MI',year,rule)
                elif rule=='weekly_known':
                    n = shutdown('MI',year,'weekly',gaps=False)
                else:
                    n = shutdown('MI',year,rule)
                for opt in choices(x,duty,z,n):
                    yield dict(case=case,year=year,rule=rule,water_max=max(n),
                               hours=sum(n.values()),**opt,full_overlap=opt['cost']+debit,
                               overlap_allowed=int(r['hot_GJ']+r['gas_GJ']<=LIMIT))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    args = cli.parse_args()
    write(args.prefix+'periods.csv',tables(args.prefix))
