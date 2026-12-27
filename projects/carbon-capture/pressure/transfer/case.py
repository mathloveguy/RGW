"""Reproduce the selected case directly, without rerunning the optimization grid."""
from csv import DictWriter
from pathlib import Path
from pair import H,L,TH,TC,Q,Z,G,E,heats,weights,cuts,step,bar,shift
from steps import endpoint,run,cap
from phase import slack
from allocate import schedule
from minimize import one,result

grid=[30,31,33,34,36,37,39,41,43,45,48,51]

def save(name,rows):
    with Path(name).open('w',newline='') as out:
        wr=DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)

def main():
    extra=sum(w*slack(h,H*i/10000,.5) for h,i,w in zip(heats,grid,weights))
    assert extra>0.
    rows=[]
    sample=[]
    for k,h,i,w in zip(cuts,heats,grid,weights):
        d=H*i/10000
        r=one(h,i,extra,nq=4)
        add,rh,rl=endpoint(h,d,'law')
        path=run(h,d=d,c_ads='law',feeds=schedule,quota=r['quota'],return_path=True)
        tri=TH
        for _ in range(6):
            tri-=(E(H-d,tri)+add.energy(tri)-E(H-d,TH)-add.energy(TH)+r['high_gap'])/(cap(H-d,tri)+add.cap(tri))
        if k==cuts[0] or k==cuts[-1]:
            for j,(n,m,t,t2,high,low,dp) in enumerate(path):
                sample.append(dict(cut=k,contact=j+1,donor_mol=n,receive_mol=m-d,
                    sent_mol=n-m,donor_in_C=t-273.15,donor_out_C=t2-273.15,
                    receiver_in_C=low-273.15,receiver_out_C=high-273.15,
                    donor_in_bar=bar(n,t),receiver_in_bar=bar(m-d,low),
                    donor_out_bar=bar(m,t2),receiver_out_bar=bar(n-d,high),head_bar=dp))
        trial=step(H-d,h)-tri
        assert trial>.5
        rows.append(dict(cut=k,weight=w,h=h,f=i/10000,D=d,contacts=len(path),heat_quota=r['quota'],
           receiver_pretrim_C=tri-273.15,terminal_clearance_K=trial,heat_high=rh,
           heat_low=rl,trim_high=r['high_gap'],trim_low=r['low_gap'],
           sensible=r['sensible'],recovered_product=r['extra_q'],specific_UA=r['u'],
           seconds_excl_gas=r['seconds'],minimum_K=r['dt'],minimum_dew_bar=r['dew']))
    save('branches.csv',rows)
    save('examples.csv',sample)
    result(grid,nq=4)

if __name__=='__main__': main()
