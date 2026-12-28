"""Generate the constant-condition sweep and comparison schedule."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'choice'))
from select_pressure import panel as selected,parameters
def panel():
    for u in (.2,.3,.1):
        for site,m,k,_,j,p,q,cap in selected():
            if cap==3.:yield site,m,k,u,j,p,q,cap
if __name__=='__main__':
    print(*parameters())
    for c in panel():print(*c)
