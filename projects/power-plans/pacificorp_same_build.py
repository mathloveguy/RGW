"""Which resources differ between two PacifiCorp draft 2027 build plans?

Reads the "Portfolio Data" sheet of final-phase (PhaseIII) LT workbooks from the draft workpapers ZIP.
The first file is compared with each of the others. Link and file names are in PACIFICORP_SAME_BUILD.md.
  python3 pacificorp_same_build.py HunterRetire.xlsb NoKU1.xlsb [BaseMN.xlsb ...]
"""
import sys
from pacificorp_audit import parse_xlsb


def plan(path):
    """(name, category) -> {year: (installed MW, MW built, units retired)}"""
    out = {}
    for i, r in parse_xlsb(path)["Portfolio Data"].items():
        if i and r.get(3) and isinstance(r.get(5), float):
            out.setdefault((r[3], r[4]), {})[int(r[5])] = tuple(r.get(c) or 0.0 for c in (7, 10, 9))
    return out


first = plan(sys.argv[1])
for path in sys.argv[2:]:
    other = plan(path)
    differ = {}
    for key in first.keys() | other.keys():
        a, b = first.get(key, {}), other.get(key, {})
        years = [y for y in sorted(a.keys() | b.keys())
                 if any(abs(p - q) > 1e-6 for p, q in zip(a.get(y, (0, 0, 0)), b.get(y, (0, 0, 0))))]
        if years:
            differ[key] = years
    print(f"\n{sys.argv[1].split('/')[-1]} against {path.split('/')[-1]}: "
          f"{len(differ)} of {len(first.keys() | other.keys())} resources differ")
    if len(differ) <= 20:
        for key in sorted(differ, key=lambda k: k[1]):
            y = differ[key][0]
            print(f"  {key[1]:22s} {key[0]:45s} from {y}: installed "
                  f"{first.get(key, {}).get(y, (0,))[0]:.1f} / {other.get(key, {}).get(y, (0,))[0]:.1f} MW")
