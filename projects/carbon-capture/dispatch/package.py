"""Match the heat allocation, delivery clock and installed chiller on the same bed."""
import argparse
import csv
from model import HERE,write
from sweep_check import test


def audit(library,paths,names):
    for path in paths:
        with (HERE/path).open() as f:
            for row in csv.DictReader(f):
                key = row.get('name',row.get('case'))
                if names and key not in names:
                    continue
                result = test(row,library,12,20,.001,True,True)
                print(key,result['pass_timed'],round(result['adjusted_USD_t'],5),flush=True)
                yield dict(case=key,**result)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('library')
    cli.add_argument('--inputs',nargs='+',default=['inputs.csv','finance_inputs.csv'])
    cli.add_argument('--cases',nargs='+')
    cli.add_argument('--prefix',default='')
    args = cli.parse_args()
    write(args.prefix+'package.csv',audit(args.library,args.inputs,args.cases))
