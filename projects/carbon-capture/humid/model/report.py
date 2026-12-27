"""Re-rank the steady cases and export cost sensitivities without a process simulation."""
import csv
from collections import Counter
from paths import HERE
from cost import LOW, STUDY, read, optimum
from burden import test, cases



def write(file,rows):
    with (HERE/file).open('w',newline='') as out:
        for i,row in enumerate(rows):
            if i==0:
                writer = csv.DictWriter(out,row.keys(),lineterminator='\n')
                writer.writeheader()
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
            out.flush()


def ranked():
    for costs in (LOW,STUDY):
        groups = {}
        for x in read():
            assert abs(x['capture']-.95)<1e-7 and abs(x['error'])<=.0002001
            t = optimum(x,costs)
            t['recovery_ua'] = t.pop('ua')
            basis = (x['temp'],x['void'])
            if basis in groups and groups[basis]['subtotal']<=t['subtotal']:
                continue
            groups[basis] = dict(prices=costs.name,**x,**t)
        yield from sorted(groups.values(),key=lambda x:x['subtotal'])


if __name__ == '__main__':
    for name,key in (('grid','status'),('stress','status'),('release','status'),('header','status')):
        with (HERE/(name+'.csv')).open() as f:
            print(name,Counter(x[key] for x in csv.DictReader(f)))
    write('ranked.csv',ranked())
    write('burden.csv',(dict(test=k,**test(**args)) for k,args in cases()))
