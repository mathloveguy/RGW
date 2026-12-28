from pathlib import Path
import sys
path=Path(sys.argv[1])
print((path/'card').read_text().strip())
sites=sorted({line.split()[0] for line in (path/'seasons').read_text().splitlines()})
for law in [0,1]:
    for target,offset in [(.765,0),(.75,0),(.8,0),(.765,-5),(.765,5)]:
        for type_id in [1,-1,2,3,-2]:
            for site in sites:
                print(site,type_id,target,law,offset)
