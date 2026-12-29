"""Match the hot-rate coefficient at 98 C in two constant set-point trials."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'lift'))
from challenge import run,read
def sites():
    return [r['site'] for r in read(HERE.parent/'lift'/'long.csv') if r['model']=='218' and r['policy']=='98_24_6']
if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),[(s,('112_same',112.,60.,18.),'218') for s in sites()],False)
