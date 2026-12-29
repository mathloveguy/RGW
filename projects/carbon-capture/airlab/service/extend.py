"""Same two packing programs on the other 32 locations. Do not optimize on test sites."""
from match import run,sites,HERE,read,Path,sys
def program(key):
    params={'98':('98_24_6',98.,24.,6.),'112':('112_same',112.,60.,18.)}[key]
    tags=sorted(r['series'] for r in read(HERE.parent/'globe'/'manifest.csv')
                if r['series'].endswith('_2025') and r['series'] not in sites())
    assert len(set(tags))==len(tags)==32
    return [(tag,params,'218') for tag in tags]
if __name__=='__main__':run(Path(sys.argv[2]).resolve(),program(sys.argv[1]),False)
