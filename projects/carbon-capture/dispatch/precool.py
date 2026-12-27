"""Retarget the same bed format to a warmer raw-gas precooler."""
import argparse
import csv
from model import HERE,prepare,write
from sweep_check import test


def cost(prefix,library,names):
    with (HERE/(prefix+'package.csv')).open() as f:
        base = {r['case']:r for r in csv.DictReader(f)}
    for src in (prefix+'inputs.csv','finance_inputs.csv'):
        with (HERE/src).open() as f:
            for r in csv.DictReader(f):
                key = r.get('case',r.get('name'))
                if key not in names:
                    continue
                for t in (20.,22.,23.5,25.):
                    inp = dict(r,precool=t)
                    first = base[key]
                    now = test(inp,library,12,20,.001,True,True) if t!=20 else first
                    def num(k):
                        return float(now[k])
                    f,w,g,_,_,_,dry,_ = prepare(int(r['ppm']),t)
                    diff = float(first['adjusted_USD_t'])-num('adjusted_USD_t')
                    print(key,t,round(num('adjusted_USD_t'),5),int(now['pass_timed']),flush=True)
                    yield dict(case=key,precool_C=t,pass_timed=int(now['pass_timed']),
                               dry_USD_t=dry,CO2_in=f,gross=g,hot_GJ=num('hot_duty'),
                               net=num('varying_net'),inert=num('inert_ppm'),ppm=r['ppm'],
                               void_slack=num('slack_L_kg'),kg=num('kg'),chill_MW=num('peak_MW'),
                               chill_USD_t=num('chiller'),priced=num('adjusted_USD_t'),saving=diff)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('library')
    cli.add_argument('--prefix',default='')
    cli.add_argument('--cases',nargs='+',default=['shift','block'])
    a=cli.parse_args()
    write(a.prefix+'precool.csv',cost(a.prefix,a.library,a.cases))
