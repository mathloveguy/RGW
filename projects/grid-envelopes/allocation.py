"""Replay DCOA 3 arithmetic, then apply the separate, synthetic R1 export constraint."""

from fractions import Fraction as F

from verify import check_inputs, decimal, enclosure


FORECAST = (700, 4800, 8000)
SERVICE = tuple(min(x, 1500) for x in FORECAST)
TOTAL = 10000
R = F("0.15")
LIMIT = 3*(230+2*3)/R  # R1 export theorem with B = rho = 1


def published():
    remaining = TOTAL-sum(SERVICE)
    shares = (F(4, 5)*remaining, F(1, 5)*remaining)
    spare = shares[0] - (FORECAST[1]-SERVICE[1])
    if shares != (5040, 1260) or spare != 1740:
        raise ArithmeticError("Review Tables 31 and 32")
    return (SERVICE[0], FORECAST[1], SERVICE[2]+shares[1]+spare)


def show(label, watts):
    if not all(a <= x <= b for a, x, b in zip(SERVICE, watts, FORECAST)):
        raise ArithmeticError("Forecast or service bound")
    score = sum(F(x, cap) for x, cap in zip(watts, FORECAST))/3
    print(label, tuple(map(int, watts)), "total W", sum(watts), f"FES {float(score):.4%}")


def point(watts, passes):
    check_inputs(0, max(watts), 230, R, 1, 1)
    lo, hi = enclosure(tuple(x*R/230**2 for x in watts), F(230), F(1))
    if (passes and hi > 1) or (not passes and lo <= 1):
        raise ArithmeticError("Check point verdict")
    print("Dispatch W", tuple(map(int, watts)), f"N in [{decimal(lo)}, {decimal(hi, up=True)}] V")


if __name__ == "__main__":
    old = published()
    clipped = tuple(min(x, LIMIT) for x in old)
    adjusted = (clipped[0], clipped[1], TOTAL-sum(clipped[:2]))
    if sum(old) != TOTAL or adjusted != (700, 4720, 4580) or max(adjusted) > LIMIT:
        raise ArithmeticError("Recheck transfer")
    show("Reported", old)
    show("Clip", clipped)
    show("Transfer", adjusted)
    point(old, True)
    point((0, old[1], 0), False)
    point(adjusted, True)
    print("Resistance thresholds in ohms:", F(708, max(old)), F(2*708, TOTAL-FORECAST[0]))
