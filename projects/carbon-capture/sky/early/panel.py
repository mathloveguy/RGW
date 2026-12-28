from set import parameters,HERE,csv,modes
def panel():
    with (HERE.parent/'relay/sources.csv').open() as f:
        sites=[d['series'] for d in csv.DictReader(f)]
    for k in (.003,.010):
        for m in (-1,1):
            for site in sites:
                for j in [1,3,0,2,4,5]:
                    yield site,m,k,.30,j+10
if __name__=='__main__':
    print(*parameters())
    for x in panel():print(*x)
