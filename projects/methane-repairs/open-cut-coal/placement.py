"""Value of one more gas observation under a specified Lipschitz bound.

The example uses distances on a line. Other metrics can be supplied to gain().
No field data or fit. Interval endpoints and weights are supplied by the caller.
"""
from math import dist, isfinite


def gain(bounds, targets, x, slope, error, distance=dist):
    """Return current width, guaranteed reduction and a worst feasible reading.

    bounds = iterable of (point, lower value, upper value)
    targets = iterable of (point, nonnegative weight)
    Assumes distance is a metric and dimensions are consistent.
    """
    bounds, targets = list(bounds), list(targets)
    if not bounds or not targets or not all(isfinite(v) and v >= 0 for v in (slope, error)):
        raise ValueError("Need measurements, targets, nonnegative finite slope and error")
    if any(not (isfinite(a) and isfinite(b) and a <= b) for _, a, b in bounds):
        raise ValueError("Check measurement intervals")
    if any(not isfinite(w) or w < 0 for _, w in targets) or not any(w for _, w in targets):
        raise ValueError("Need finite nonnegative weights, some positive")

    def limits(point):
        lo = max(a - slope*distance(point, j) for j, a, b in bounds)
        hi = min(b + slope*distance(point, j) for j, a, b in bounds)
        if lo > hi:
            raise ValueError("Prior observations contradict the supplied slope or intervals")
        return lo, hi

    for j, a, b in bounds:
        limits(j)
    lo_x, hi_x = limits(x)
    width = 0
    pieces = []
    for i, weight in targets:
        lo, hi = limits(i)
        width += weight*(hi-lo)
        radius = slope*distance(i, x) + error
        pieces.append((hi-radius, lo+radius, weight))

    breaks = sorted((z, w) for a, b, w in pieces for z in (a, b))
    half = sum(w for a, b, w in pieces)
    cumulative = 0
    for value, weight in breaks:
        cumulative += weight
        if cumulative >= half:
            break
    y = max(lo_x-error, min(value, hi_x+error))
    reduction = sum(w*(max(0, a-y) + max(0, y-b)) for a, b, w in pieces)
    return width, reduction, y


if __name__ == "__main__":
    anchors = [((x,), 0, 0) for x in (0, 4, 10)]
    for weights in ((.5, .5), (.8, .2), (.1, .9)):
        areas = [((2,), weights[0]), ((7,), weights[1])]
        for candidate in (2, 7):
            width, reduction, y = gain(anchors, areas, (candidate,), 1, .5)
            print(weights, "at", candidate, "width", round(width, 3),
                  "guaranteed reduction", round(reduction, 3),
                  "max remaining", round(width-reduction, 3))
    # Asymmetric hand example: f(0)=0, f(4)=2. Prior range at 2 is [0,2].
    # With a reading there accurate to 0.25 the widest remaining range is 0.5.
    assert gain([((0,), 0, 0), ((4,), 2, 2)], [((2,), 1)], (2,), 1, .25)[:2] == (2, 1.5)
