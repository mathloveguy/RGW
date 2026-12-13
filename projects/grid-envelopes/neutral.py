"""Independent numerical replay. Solve the receiving neutral's two real equations."""

from cmath import exp
from math import sqrt

PHASES = (1, complex(-0.5, -sqrt(3)/2), complex(-0.5, sqrt(3)/2))


def replay(powers, s=230., r=0.4, rho=1., source=PHASES, phase_r=None):
    """Positive power exports. Return the neutral, phase-to-neutral phasors and N."""
    e = tuple(s * a for a in source)
    rn = rho*r
    resistances = (r,)*3 if phase_r is None else phase_r
    if not len(powers) == len(e) == len(resistances) == 3:
        raise ValueError("Expected three phases")

    def legs(neutral):
        result = []
        for p, phase, resistance in zip(powers, e, resistances):
            d = phase - neutral
            gain = (1 + sqrt(1 + 4*resistance*p/abs(d)**2))/2
            result.append(d*gain)
        return result

    def balance(neutral):
        currents = [p/v.conjugate() for p, v in zip(powers, legs(neutral))]
        return neutral + rn*sum(currents)

    n = 0j
    for _ in range(10):
        mismatch = balance(n)
        if abs(mismatch) < 1e-13:
            break
        step = 1e-4
        dx = (balance(n + step) - balance(n - step))/(2*step)
        dy = (balance(n + 1j*step) - balance(n - 1j*step))/(2*step)
        det = (dx.conjugate()*dy).imag
        n -= complex((mismatch.conjugate()*dy).imag, (dx.conjugate()*mismatch).imag)/det
    else:
        raise ArithmeticError("Neutral balance failed")

    v = legs(n)
    # Recompute currents from actual conductor drops, then check power and KCL.
    i = [(load+n-slack)/resistance for load, slack, resistance in zip(v, e, resistances)]
    err = max(abs(load*amp.conjugate()-p) for load, amp, p in zip(v, i, powers))
    kcl = abs(sum(i) + n/rn) if rn else abs(n)
    if not (err < 1e-8 and kcl < 1e-10 and all(200 <= abs(a) <= 260 for a in v)):
        raise ArithmeticError("Residual or voltage check failed")
    seq = abs(sum(volts*a for volts, a in zip(v, PHASES)))/3
    return n, v, seq, err, kcl


if __name__ == "__main__":
    n, v, seq, err, kcl = replay((-1300, -1300, 1300))
    print(f"Neutral to ground (V): {n:.10f}")
    print("Phase to neutral (V):", *(f"{x:.10f}" for x in v))
    print(f"Max complex power error: {err:.3g} VA, neutral mismatch: {kcl:.3g} A")
    print(f"Negative sequence: {seq:.13f} V")
    assert 1.5234702146 < seq < 1.5234702147
    for rho in (0, 1):
        print(f"860 W, rho={rho}: {replay((-860, -860, 860), rho=rho)[2]:.13f} V")
    for resistances in [(0.4,)*3, (0.38, 0.40, 0.42)]:
        seq = replay((-850, -850, 850), phase_r=resistances)[2]
        print(f"850 W, R={resistances}: {seq:.13f} V")
    corner = (856.60045, -856.60045, -856.60045)
    phase = exp(2.0943951024j)
    for name, u in [("120 degrees", PHASES), ("printed radians", (1, phase.conjugate(), phase))]:
        offset = (replay(corner, source=u)[2]-1)*1e12
        print(f"{name}: {offset:+.2f} pV from the limit")
