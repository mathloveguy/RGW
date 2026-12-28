"""Rebuild the small site sample. See README.md for source and limits."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import json
from urllib.request import urlopen

HERE=Path(__file__).resolve().parent
POINTS={'daejeon':(127.38,36.35),'phoenix':(-112.01,33.43),'singapore':(103.82,1.35)}
PARAMS='T2M,RH2M,PS,WS10M,ALLSKY_SFC_SW_DWN'
BASE='https://power.larc.nasa.gov/api/temporal/hourly/point?parameters='+PARAMS
NCEI='https://noaa-global-hourly-pds.s3.amazonaws.com/2024/47133099999.csv'


def url(site):
    x,y=POINTS[site]
    return (BASE+f'&community=RE&longitude={x}&latitude={y}&start=20240101&end=20241231'
           '&format=JSON&time-standard=UTC')


def pull(p,u):
    if not p.exists():
        with urlopen(u,timeout=120) as response:
            s=response.read()
        p.write_bytes(s)
    print(p.name,sha256(p.read_bytes()).hexdigest(),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    parser.add_argument('names',nargs='+')
    a=parser.parse_args()
    for n in a.names:
        if n=='isd':
            pull(a.directory/'dae_station.csv',NCEI)
        else:
            pull(a.directory/(n+'.json'),url(n))
