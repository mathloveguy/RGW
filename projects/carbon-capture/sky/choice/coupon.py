"""Post-selection, matched coupon illustration for the proposed experiment."""
from select_pressure import parameters,choices,Path,HERE,sys,save,read,rate
def runs():
    z=choices()
    for k in (.01,.003):
        for j,kind in enumerate(('O','H','L')):
            a,b=z['A',int(kind!='H')]
            cap=12. if kind=='L' else 3.
            yield [j+(3 if k==.003 else 0),-1,1,25,.5,k,.30,10,0,20,.5,1,3,2,1,cap,a,b]
def score():
    out=[]
    for case,d in zip(runs(),read(HERE/'coupon.csv'),strict=True):
        assert d['id']==case[0]
        x=rate(d)
        assert x['status']=='pass'
        out.append(dict(arm='OHL'[int(d['id'])%3],k=d['rate'],high=case[-2],low=case[-1],
            cap=d['preCap'],air_h=d['air_h'],gas_g=d['C_out']*.440095,water_g=d['W_out']*.1801528,
            recovery=x['recovery'],purity=x['purity'],fraction_early=d['early_C']/d['C_out'],
            T_dip=d['dip_C'],max_P=d['max_P'],peak_W=d['peak_W'],cool_W=0.3*(d['final_C']-25),
            pre_peak=d['pre_peak_Lmin'],peak_Lmin=d['peak_Lmin'],suction_L=d['volume_L'],
            added_air_mL=(d['C_out']*.005/.995-d['I_out'])*.01*24789.57,
            kg_y=x['kg_kg_y'],power=x['power_kWh'],heat=x['heat_GJ'],
            aux_J=(d['fan']+(d['work']+d['purgeW'])/.60)*10.,
            duty_J=(d['warm']+d['hold'])*10.,as_heat=x['gross_heat_subtotal'],
            as_hp=x['electric_subtotal_30'],as_resistance=x['power_kWh']*.03+x['heat_GJ']/.0036*.03+
                x['face']+x['resin'],gap=d['check_kJ_kg']))
    save(HERE/'prediction.csv',out)
if __name__=='__main__':
    if len(sys.argv)>1:score()
    else:
        print(*parameters())
        for d in runs():print(*d)
