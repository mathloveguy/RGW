"""Clean water and air rig. Check conservation and two dimensionless targets."""
import csv
import math
import sys


def assess(row):
    litres,seconds,fall,loss,output=(float(row[k]) for k in
        ('litres','seconds','fall_mm','extra_loss_mm','bus_Wh'))
    if not all(math.isfinite(x) for x in (litres,seconds,fall,loss,output)):
        raise ValueError('Nonfinite reading')
    if min(litres,seconds,fall)<=0 or not 0<=loss<fall or output<0:
        raise ValueError('Check recorded units and head')
    available_J=litres*9.81*(fall-loss)/1000
    efficiency=output*3600/available_J
    if efficiency>1:
        raise ValueError('Export exceeds hydraulic energy. Check measurement boundary.')
    return dict(trial=row['trial'], loss_fraction=round(loss/fall,4),
                net_hydraulic_W=round(available_J/seconds,4),
                bus_W=round(output*3600/seconds,4), net_efficiency=round(efficiency,4),
                meets_targets=loss/fall<=.25 and efficiency>=.65)


if __name__=='__main__':
    with open(sys.argv[1],newline='',encoding='utf-8-sig') as f:
        data=[assess(r) for r in csv.DictReader(f)]
    if not data:
        raise SystemExit('No readings. Record a separate row for each clean-water interval.')
    writer=csv.DictWriter(sys.stdout,fieldnames=list(data[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
