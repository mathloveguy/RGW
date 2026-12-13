"""Point replay using DSS-Extensions and raw IEEE sequence codes. No interval logic."""
from hashlib import sha256
from math import sqrt
from pathlib import Path
import sys
from zipfile import ZipFile

from dss import DSS

from eu_case import WHEELS, loads, packaged, require, rows, snapshot, source


def command(text):
    DSS.Text.Command = text


def feeder(z):
    command("clear")
    command("set defaultbasefrequency=50")
    command("new circuit.eu phases=3 bus1=hv basekv=11 pu=1.05 isc3=3000 isc1=5 x1r1=4")
    command("new transformer.tr phases=3 windings=2 buses=(hv,1.1.2.3.0) conns=(delta,wye) "
            "kvs=(11,0.416) kvas=(800,800) xhl=4 %loadloss=0.4 %noloadloss=0 %imag=0 ppm_antifloat=0")
    names = {}
    for j, r in enumerate(rows(z, "LineCodes", 1)):
        names[r["Name"]] = f"c{j}"
        command(f"new linecode.c{j} nphases=3 units=km r1={r['R1']} x1={r['X1']} "
                f"r0={r['R0']} x0={r['X0']} c1=0 c0=0")
    for r in rows(z, "Lines", 1):
        command(f"new line.{r['Name']} phases=3 bus1={r['Bus1']} bus2={r['Bus2']} "
                f"linecode={names[r['LineCode']]} length={r['Length']} units=m")
    for name, (bus, ph, _) in loads(z).items():
        command(f"new load.{name} phases=1 bus1={bus}.{ph+1}.0 conn=wye model=1 kv=0.23 "
                "kw=0 kvar=0 vminpu=0.75 vmaxpu=1.25")
    command("set controlmode=off maxiterations=100 tolerance=1e-11")


def run(values, scale, phases):
    for name, (bus, p, kw, kvar) in values.items():
        f = scale if "ABC"[p] in phases else 0
        command(f"edit load.{name} kw={f*float(kw):.15g} kvar={f*float(kvar):.15g}")
    command("solve")
    circuit = DSS.ActiveCircuit
    require(circuit.Solution.Converged, "DSS did not converge")
    raw = circuit.AllBusVolts
    nodes = dict(zip(circuit.AllNodeNames, map(complex, raw[::2], raw[1::2]), strict=True))
    volts = {(bus, phase): abs(nodes[f"{bus}.{phase+1}"]) for bus in range(1, 907) for phase in range(3)}
    require(min(volts.values()) > 230*0.75 and max(volts.values()) < 230*1.25, "outside PQ band")
    return volts


def replay(z, wheel):
    feeder(z)
    base = loads(z)
    ieee = {name: (bus, p, kw[566], float(kw[566])*sqrt(39)/19) for name, (bus, p, kw) in base.items()}
    pp = packaged(wheel, 566)
    ref, _, _ = snapshot(z, 566)
    for label, values in (("IEEE", ieee), ("packaged", pp)):
        v = run(values, 1, "ABC")
        error = max(abs(x-float(ref[str(bus)]["DHL"[p]])) for (bus, p), x in v.items())
        print(label, "max deviation from IEEE peak snapshot (V)", f"{error:.7f}")
        for m, phases, target in [(1.6, "B", (639, 1)), (2.0, "AB", (604, 2))]:
            v = run(values, m, phases)
            print(label, m, phases, "minimum, maximum, target pu",
                  *(round(x*sqrt(3)/416, 9) for x in (min(v.values()), max(v.values()), v[target])))


    # Mixed power factor. First let LOAD29 alone on A draw its full
    # allowance, then run with every A customer using one fifth.
    for m, common in ((1.515, False), (1.5265, True)):
        case = {}
        for name, (bus, p, kw, kvar) in ieee.items():
            if name == "LOAD29":
                kvar = 0.75*float(kw)
            f = 1 if p == 1 else 0
            if p == 0:
                f = 0.2 if common else int(name == "LOAD29")
            case[name] = (bus, p, f*kw, f*kvar)
        v = run(case, m, "ABC")
        print("mixed", m, "639B pu", round(v[639, 1]*sqrt(3)/416, 9))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 eu_dss.py European_LV_Test_Feeder_v2.zip pandapower.whl")
    wheel = Path(sys.argv[2])
    print(DSS.Version, "pandapower", WHEELS[sha256(wheel.read_bytes()).hexdigest()])
    with source(Path(sys.argv[1])) as z, ZipFile(wheel) as w:
        replay(z, w)
