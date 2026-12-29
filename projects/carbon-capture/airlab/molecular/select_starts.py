"""Retain actual gas starting points and compute GFN2-xTB normal modes on those minima."""
from pathlib import Path
import sys,shutil
from relax import chosen
from modes import process
if __name__=='__main__':
    src,dst,spectrum=map(Path,sys.argv[1:4])
    for f in (dst,spectrum):f.mkdir(exist_ok=True,parents=True)
    for pair in sys.argv[4:]:
        for selected in chosen(src,pair):
            key=selected['key']
            for ext in ['.xyz','.json']:
                shutil.copyfile(src/(key+ext),dst/(key+ext))
            process(dst,spectrum,0,dst/(key+'.json'))
