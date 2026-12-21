"""PacifiCorp Phase III draft. Run python3 -B pacificorp_boundary.py path/to/2027.zip."""
from io import BytesIO
from math import fsum
from zipfile import ZipFile
import sys

from pacificorp_audit import parse_xlsb

IDS = {"MN": "341163", "SC": "342767", "HH": "342345"}
COAL = ("Coal", "Unallocated Coal", "Coal-CCUS")
GAS = ("Gas", "Coal-Conversions", "New Gas")
METRIC = .90718474
PRICE = .428  # tonnes CO2e per MWh default factor for purchases, no export credit

def read(z, design, market):
    pattern = f"PhaseIII.PRM.2606{design}.{market}.{IDS[design]}"
    name, = [k for k in z.namelist() if "/ST/" in k and pattern in k]
    wb = parse_xlsb(BytesIO(z.read(name)))
    cs = wb["Cost Summary"]
    out = {}
    for col in range(3, 23):
        yr = int(cs[4][col])
        def rows(sheet, yearcol):
            return [r for k, r in wb[sheet].items() if k and r[yearcol] == yr]
        g = {r[1]:r for r in rows("Generator_by_Category",29)}
        e = {r[2]:r for r in rows("Emissions_Summary",10)}
        ens, = rows("ENS_DumpEnergy_Shortage",8)
        t = {r[2]:r for r in rows("Market_Summary",11)}
        q = {k:r[8] for k,r in t.items()}
        q["block"] = g["Block Market Product"][5]
        h = {k:r[7] for k,r in t.items()}
        assert abs(fsum(q.values())-cs[92][col]) < 1e-7
        assert abs(fsum(h.values())+cs[93][col]) < 1e-7
        assert abs(fsum(r[17] for r in g.values())-fsum(r[9] for r in e.values())) < 1e-6
        def heat(group):
            return fsum(g[k][7]+g[k][8] for k in group)
        out[yr]=dict(mass=e["Co2"][8],coal=heat(COAL),gas=heat(GAS),
                     purchases=q,sales=h,load=cs[96][col],ens=ens[2])
        if market == "SC" and yr == 2027 and design == "MN":
            assert abs(fsum(g[k][17] for k in COAL+GAS)-e["Co2"][9]) < 1e-6
            unit = e["Co2"][9]/e["Co2"][8]  # $000 / short ton
            out[yr]["adf"] = tuple(fsum(g[k][17] for k in group)/unit/heat(group) for group in (COAL,GAS))
    return out

def test():
    with ZipFile(sys.argv[1]) as z:
        runs = {(p,s): read(z,p,s) for p in IDS for s in ("LN","MN","MM","HH","SC")}
    a,b = runs["MN","SC"][2027]["adf"]
    print("Calibrate Base MN, SC dispatch 2027 only. Short tons/BBtu coal and gas",a,b)
    def tons(x):return a*x["coal"]+b*x["gas"]
    errs = [abs(tons(x)/x["mass"]-1) for k,ann in runs.items() for yr,x in ann.items()
            if (k,yr) != (("MN","SC"),2027)]
    print("Maximum relative error over other 299 design-years",max(errs))
    for p in ("MN","SC"):
        h = runs[p,"SC"]
        for key in ("mass","purchases","sales","ens"):
            div = dict(mass=1e6/METRIC,purchases=1000,sales=1000,ens=1)[key]
            print(p,key,fsum(fsum(x[key].values()) if type(x[key]) is dict else x[key] for x in h.values())/div)
        print(p,"fuel estimate, Mt",fsum(tons(x) for x in h.values())*METRIC/1e6)
    print("SC design minus comparison, 2027-46")
    print("Against Dispatch direct_Mt delta_buy_TWh delta_sell_TWh direct_plus_buys_Mt adverse_TWh implied_intensity_SC_if_baseline_0.428")
    for p in ("MN","HH"):
        for s in ("LN","MN","MM","HH","SC"):
            m,r = runs[p,s], runs["SC",s]
            assert max(abs(m[y]["load"]+m[y]["ens"]-r[y]["load"]-r[y]["ens"]) for y in m)<1e-6
            dc = fsum(r[y]["mass"]-m[y]["mass"] for y in m)*METRIC/1e6
            def diffs(field):
                return [(r[y][field][k]-m[y][field][k])/1000 for y in m for k in m[y][field]]
            buy = diffs("purchases")
            sell = diffs("sales")
            adverse = fsum(max(k,0) for k in buy)+fsum(max(-k,0) for k in sell)
            adverse += fsum(max(r[y]["ens"]-m[y]["ens"],0) for y in m)/1000
            adjusted = dc+PRICE*fsum(buy)
            intensity = PRICE-adjusted/(fsum(fsum(x["purchases"].values()) for x in r.values())/1000)
            print(p,s,*(f"{n:.6f}" for n in (dc,fsum(buy),fsum(sell),adjusted,adverse,intensity)))

if __name__=="__main__":
    test()
