"""Optional DSS-Extensions replay. All quantities in SI units outside DSS commands."""

from cmath import exp
from math import pi, sqrt

from dss import DSS

PHASES = (1, complex(-.5, -sqrt(3)/2), complex(-.5, sqrt(3)/2))
ANGLES = (0, -120, 120)
DEG = 57.29577951  # DSS C-API 0.14.5, Shared/DSSUcomplex.pas
EQUAL = (.4,)*3
MIXED = (.38, .40, .42)


def sequence(volts):
    return abs(sum(u*v for u, v in zip(PHASES, volts)))/3


def solve(angles, resistances, free, powers=None):
    commands = ["clear", "new circuit.replay", "disable vsource.source"]
    for j, (r, a) in enumerate(zip(resistances, angles), 1):
        commands.append(f"new vsource.v{j} phases=1 bus1=rx.{j} bus2=rx.0 "
                        f"basekv=0.23 pu=1 angle={a} r1={r} x1=0 r0={r} x0=0")
    if free:
        commands.append("new reactor.leg phases=1 bus1=rx.4 bus2=rx.0 x=0 r=0.4")
    if powers is not None:
        for j, p in enumerate(powers, 1):
            commands.append(f"new load.p{j} phases=1 bus1=rx.{j}.{4 if free else 0} "
                            f"conn=wye model=1 kv=0.23 kw={-p/1000} kvar=0 "
                            "vminpu=0.80 vmaxpu=1.20 rneut=-1")
    commands.extend(("set controlmode=off tolerance=1e-13 maxiterations=100", "solve"))
    for line in commands:
        DSS.Text.Command = line
    circuit = DSS.ActiveCircuit
    if not circuit.Solution.Converged:
        raise ArithmeticError("Local solve failed")
    raw = circuit.AllBusVolts
    nodes = dict(zip(circuit.AllNodeNames, map(complex, raw[::2], raw[1::2])))
    n = nodes["rx.4"] if free else 0j
    return n, [nodes[f"rx.{j}"]-n for j in (1, 2, 3)]


def check(label, angles, powers, free, resistances):
    zero, e = solve(angles, resistances, free)
    predicted = [230*exp(1j*(360+a)/DEG) for a in angles]
    if abs(zero) > 1e-10 or max(abs(x-y) for x, y in zip(e, predicted)) > 1e-10:
        raise ArithmeticError("Unexpected source. Check the engine revision")
    n, v = solve(angles, resistances, free, powers)
    i = [(w+n-x)/r for w, x, r in zip(v, e, resistances)]
    err = max(abs(w*k.conjugate()-p) for w, k, p in zip(v, i, powers))
    kcl = abs(sum(i)+n/.4) if free else 0
    if not (err < 1e-8 and kcl < 1e-10 and all(200 <= abs(w) <= 260 for w in v)):
        raise ArithmeticError("Power, current or voltage check failed")
    current = f", {kcl:.3g} A" if free else ""
    print(f"{label}: {sequence(e):.5g} V open, {sequence(v):.13f} V loaded, "
          f"residuals {err:.3g} VA{current}")
    print(f"  n={n:.12f} V, phase to neutral (V)", *(f"{w:.12f}" for w in v))
    return sequence(v)


if __name__ == "__main__":
    print(DSS.Version)
    corrected = tuple((360+a)*pi/180*DEG - 360 for a in ANGLES)
    boundary = 856.60045
    # Expected N for ideal angles, and side of 1 V for native DSS angles.
    tests = [
        ((-860, -860, 860), False, EQUAL, .9971858028461, True),
        ((-860, -860, 860), True, EQUAL, 1.0039974996175, False),
        ((-850, -850, 850), True, EQUAL, .9922392767105, True),
        ((-850, -850, 850), True, MIXED, 1.0036957316817, False),
        ((-1300, -1300, 1300), True, EQUAL, 1.5234702146654, False),
        ((boundary, -boundary, -boundary), True, EQUAL, .9999999997176, False),
        ((-boundary, boundary, -boundary), True, EQUAL, .9999999997176, True),
        ((-boundary, -boundary, boundary), True, EQUAL, .9999999997176, True),
    ]
    for powers, free, resistances, ideal, raw_pass in tests:
        print(powers, "free" if free else "fixed", resistances)
        raw = check("native", ANGLES, powers, free, resistances)
        adjusted = check("compensated", corrected, powers, free, resistances)
        if abs(adjusted-ideal) > 1e-11 or abs(raw-ideal) > 5e-8 or (raw <= 1) != raw_pass:
            raise ArithmeticError("Unexpected negative sequence")
