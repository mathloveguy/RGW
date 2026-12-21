#!/usr/bin/env python3
"""Matched comparisons from the 55 PacifiCorp 2027 draft Phase III ST runs.

Run offline, or use --archive ZIP --csv NEW.csv to regenerate from PacifiCorp.
"""
import argparse
from csv import DictReader, DictWriter
from hashlib import sha256
from io import BytesIO
from math import fsum, isclose
from pathlib import Path
from zipfile import ZipFile
from pacificorp_audit import (ST_PATTERNS, ST_MATRIX_SM, ELIGIBLE_11, parse_xlsb,
                               DISCOUNT_RATE, MN_PHASE3_DETAIL)

URL = "https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027%20IRP%20Draft%20Workpapers.zip"
HASH = "405e307bba5aea0eb1e7d6e372fae5edb042f5df23d2a52f777a32546da63d66"
SOURCE = Path(__file__).with_name("pacificorp_annual.csv")
YEARS = range(2027,2047)
FUTURES = ("LN","MN","MM","HH","SC")
REGIONS = ("4 Corners","COB","MidC","MidC OR","Mead","Mona","NOB","Palo Verde","WyomingE")
BUYS = ["buy_"+s.replace(" ","_") for s in REGIONS] + ["block"]
SALES = ["sell_"+s.replace(" ","_") for s in REGIONS]
MT = .90718474/1e6

def close(x,y,where,tol=1e-5):
    if not isclose(x,y,rel_tol=1e-10,abs_tol=tol):
        raise ValueError(f"{where}: {x} vs {y}")

def outputs(archive,design,future):
    pattern=ST_PATTERNS[design]
    if isinstance(pattern,tuple):
        pattern=pattern[0 if future=="MN" else 1]
    key=pattern.format(S=future)
    name,=[s for s in archive.namelist() if "/ST/" in s and key in s and s.endswith(".xlsb")]
    w=parse_xlsb(BytesIO(archive.read(name)))
    c=w["Cost Summary"]
    close(c[1][2],DISCOUNT_RATE,"discount rate")
    for i,label in [(69,"Total System Cost"),(103,"CO2 Price Curve"),(92,"Market Purchases"),
                    (93,"Market Sales"),(96,"Load (GWh)"),(64,"Block Products")]:
        if c[i][1].strip()!=label:
            raise ValueError((name,i,label,c[i][1]))
    def raw(sheet):
        return [r for i,r in w[sheet].items() if i>0]
    for year in YEARS:
        col=year-2024
        close(c[4][col],year,"year")
        value=lambda row: c[row][col]
        close(value(69),fsum(value(j) for j in (6,15,25,29,33,46,55,61,64,65)),"cost")
        emission,=[r for r in raw("Emissions_Summary") if r[10]==year and r[2]=="Co2"]
        en,=[r for r in raw("ENS_DumpEnergy_Shortage") if r[8]==year]
        gen={r[1]:r for r in raw("Generator_by_Category") if r[29]==year}
        block=gen["Block Market Product"][5]
        coal_heat=fsum(gen[k][7]+gen[k][8] for k in ("Coal","Unallocated Coal","Coal-CCUS"))
        close(fsum(gen[k][5] for k in ("Coal","Unallocated Coal","Coal-CCUS")),
              value(81)+value(82),"coal GWh")

        markets=[r for r in raw("Market_Summary") if r[11]==year]
        hubs={r[2].split(".___.")[-1]:r for r in markets}
        if sorted(hubs)!=sorted(REGIONS) or len(markets)!=len(hubs):
            raise ValueError("Unexpected markets")
        buys=[hubs[k][8] for k in REGIONS]+[block]
        sales=[hubs[k][7] for k in REGIONS]
        close(fsum(buys),value(92),"purchases")
        close(fsum(sales),-value(93),"sales")
        close(emission[9]/1000,value(103),"direct CO2 price line")
        close(en[3]/1000,value(42),"ENS cost")
        close(value(95)-value(96),value(97),"balance residual")
        yield dict(design=design,future=future,year=year,st_musd=value(69),
                   co2_price_musd=value(103),market_musd=value(61)+value(64),
                   build_musd=value(72),co2_short_t=emission[8],ens=en[2],shortage=en[6],
                   load=value(96),balance=value(97),coal=value(81),ccus=value(82),
                   conversions=value(83),gas=value(88),solar=value(89),wind=value(90),
                   wind_existing=gen["Wind"][5],wind_existing_mw=gen["Wind"][28],
                   converted_mw=gen["Coal-Conversions"][28],coal_bbtu=coal_heat,
                   efficiency=value(85),other=value(91),purchase=value(92),sale=-value(93),
                   **dict(zip(BUYS+SALES,buys+sales)))


def rebuild(archive_path,target):
    digest=sha256()
    with archive_path.open("rb") as f:
        for chunk in iter(lambda:f.read(2**20),b""):
            digest.update(chunk)
    if digest.hexdigest()!=HASH:
        raise ValueError("Different archive. Review publication vintage and run IDs.")
    with ZipFile(archive_path) as z:
        records=[r for d in ELIGIBLE_11 for f in FUTURES for r in outputs(z,d,f)]
    with target.open("x",newline="",encoding="utf8") as f:
        writer=DictWriter(f,fieldnames=list(records[0]),lineterminator="\n")
        writer.writeheader()
        for r in records:
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in r.items()})

def load(path):
    data={(d,f):[] for d in ELIGIBLE_11 for f in FUTURES}
    with path.open(encoding="utf8") as fp:
        for row in DictReader(fp):
            key=row.pop("design"),row.pop("future")
            data[key].append({k:float(v) for k,v in row.items()})
    for (d,f),rows in data.items():
        if [r["year"] for r in rows]!=list(YEARS):
            raise ValueError((d,f,"Incomplete chronology"))
        close(pv(rows,"st_musd"),ST_MATRIX_SM[d][f],"Published ST",1e-3)
        if f=="MN":
            close(total(rows,"co2_short_t"),MN_PHASE3_DETAIL[d][15],"MN tons",.05)
            close(total(rows,"ens"),MN_PHASE3_DETAIL[d][4],"MN ENS",1e-3)
    return data

def total(rows,key):
    return fsum(r[key] for r in rows)

def pv(rows,key):
    return fsum(r[key]/(1+DISCOUNT_RATE)**(r["year"]-2026) for r in rows)

def delta(case,base):
    return [{k:(v if k=="year" else v-b[k]) for k,v in c.items()} for c,b in zip(case,base)]

def adverse(change):
    shifts=fsum(max(0,r[k]) if k in BUYS else max(0,-r[k]) for k in BUYS+SALES for r in change)
    return (shifts+fsum(max(r["ens"],0) for r in change))/1000


def coal_adjustment(base,sc):
    """Add fuel to SC using MN's coal intensity on SC generation. No redispatch."""
    factor=102.7184040198579 # short tons per BBtu, see pacificorp_boundary.py
    return [(b["coal_bbtu"]*(s["coal"]+s["ccus"])/(b["coal"]+b["ccus"])-s["coal_bbtu"])*factor*MT
            for b,s in zip(base,sc)]

def report(data):
    for f in FUTURES:
        base=data["Base MN",f]
        sc=data["Base SC",f]
        hh=data["Base HH",f]
        ch=delta(sc,base)
        alt=delta(hh,base)
        cut=-total(ch,"co2_short_t")*MT
        pv_cut=-pv(ch,"co2_short_t")*MT
        adj_cut=cut-.428*total(ch,"purchase")/1000
        hh_cut=-total(alt,"co2_short_t")*MT-.428*total(alt,"purchase")/1000
        charge=pv(ch,"co2_price_musd")
        cost=pv(ch,"st_musd")
        market=pv(ch,"market_musd")
        room=adverse(ch)
        print(f"\n{f}   Base SC minus Base MN")
        print("Direct Mt, purchases, sales, coal, gas+conversions (TWh)",
              *(round(n,4) for n in (-cut,total(ch,"purchase")/1000,total(ch,"sale")/1000,
                                     total(ch,"coal")/1000,(total(ch,"gas")+total(ch,"conversions"))/1000)))
        print("0.428 proxy cut, fraction of HH, adverse TWh, break-even common max t/MWh",
              *(round(n,4) for n in (adj_cut,adj_cut/hh_cut,room,cut/room)))
        print("ST, price, market, rest, ex-price ($M), repricing ($/PV metric tonne)",
              *(round(n,3) for n in (cost,charge,market,cost-charge-market,cost-charge,(cost-charge)/pv_cut)))
        print("ENS GWh MN/SC/HH, SC-MN total, gross annual increases, max |load+ENS delta|, max |balance delta|",
              *(round(n,6) for n in (total(base,"ens"),total(sc,"ens"),total(hh,"ens"),total(ch,"ens"),
                                     fsum(max(0,r["ens"]) for r in ch),max(abs(r["load"]+r["ens"]) for r in ch),
                                     max(abs(r["balance"]) for r in ch))))
        print("Years with |ENS change| > 0.1 GWh",[(int(r["year"]),round(r["ens"],3)) for r in ch if abs(r["ens"])>.1])
        print("Direct Mt cut by period 27-29/30-34/35-39/40-46",
              *(round(-total(part,"co2_short_t")*MT,3) for part in (ch[:3],ch[3:8],ch[8:13],ch[13:])))
        adj=coal_adjustment(base,sc)
        print("Fixed MN coal rate: SC cut all years, early 3, post-2029",
              *(round(-total(c,"co2_short_t")*MT-fsum(a),3)
                for c,a in [(ch,adj),(ch[:3],adj[:3]),(ch[3:],adj[3:])]))
        nn=delta(data["No New Gas",f],base)
        print("NNG minus MN: direct Mt, wind TWh, existing wind TWh, ENS GWh",
              *(round(n,4) for n in (total(nn,"co2_short_t")*MT,total(nn,"wind")/1000,
                                     total(nn,"wind_existing")/1000,total(nn,"ens"))))
        print("2030 and 2044 ENS differences",ch[3]["ens"],ch[17]["ens"])
        print("Lower direct and lower ST vs MN", [d for d in ELIGIBLE_11
                    if total(data[d,f],"co2_short_t")<total(base,"co2_short_t") and
                    pv(data[d,f],"st_musd")<pv(base,"st_musd")])
    for d in ELIGIBLE_11:
        for category in ("wind_existing_mw","converted_mw"):
            spreads=[max(data[d,f][i][category] for f in FUTURES)-
                     min(data[d,f][i][category] for f in FUTURES) for i in range(20)]
            if max(spreads)>.001:
                print("Capacity spread",d,category,max(spreads),"years",sum(x>.001 for x in spreads))
        def gap(other,f):
            return pv(data[d,f],"st_musd")-pv(data[other,f],"st_musd")
        regret=max(max(gap(other,f) for other in ELIGIBLE_11) for f in FUTURES)
        ex=max(max(gap(other,f)-pv(data[d,f],"co2_price_musd")+pv(data[other,f],"co2_price_musd")
                   for other in ELIGIBLE_11) for f in FUTURES)
        print(d,"worst ST regret as filed/ex price $M",round(regret,2),round(ex,2))

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive",type=Path,help=URL.replace("%","%%"))
    ap.add_argument("--csv",type=Path,default=SOURCE)
    args=ap.parse_args()
    if args.archive:
        rebuild(args.archive,args.csv)
    report(load(args.csv))
