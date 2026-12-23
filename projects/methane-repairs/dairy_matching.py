"""Sharp matching sensitivity for the California dairy pass table. See DAIRY_TIMING.md."""

import csv
import sys
from collections import defaultdict
from fractions import Fraction
from math import lcm

import numpy as np
from scipy.optimize import linear_sum_assignment

from dairy_timing import cohort, require


def graph(data, ratio, by_site):
    # Require agreement on every recorded feature of the pass. Equal missing
    # threshold flags are allowed here and removed in the reported sensitivity.
    groups = defaultdict(lambda: ([], []))
    for v in data:
        key = v["day"], v["county"], v["cloud"], v["pod50"]
        groups[key][v["group"] == "none"].append(v)
    choices = defaultdict(list)
    for left, right in groups.values():
        for a in left:
            for b in right:
                m, n = a["mature"], b["mature"]
                if 100 * max(m, n) > ratio * min(m, n):
                    continue
                key = (
                    (a["cid"], b["cid"])
                    if by_site
                    else ((a["cid"], a["day"]), (b["cid"], b["day"]))
                )
                choices[key].append((abs(m - n), a["hit"] - b["hit"]))
    edges = {}
    for k, visits in choices.items():
        gaps, delta = zip(*visits)
        require(len(set(gaps)) == 1 and (by_site or len(visits) == 1), "repeated herd or date")
        edges[k] = (gaps[0], Fraction(sum(delta), len(visits)))
    return edges


def verify(weights, matching):
    """An equal-weight integer vertex cover proves maximum weight."""
    left = {i: j for i, j in matching}
    right = {j: i for i, j in matching}
    require(
        len(left) == len(right) == len(matching) and matching <= weights.keys(), "invalid matching"
    )
    # For a matched i, set u_i=w_ij-v_j. Unmatched vertices have zero price.
    # Propagate v_k >= v_j + w_ik - w_ij until all dual edges are covered.
    v = dict.fromkeys((j for _, j in weights), 0)
    for _ in range(len(v) + 1):
        changed = False
        for (i, k), w in weights.items():
            need = w
            if i in left:
                j = left[i]
                need += v[j] - weights[i, j]
            if v[k] < need:
                v[k] = need
                changed = True
        if not changed:
            break
    u = {i: weights[i, j] - v[j] for i, j in matching}
    require(min(u.values()) >= 0 and min(v.values()) >= 0, "negative price")
    require(all(u.get(i, 0) + v[j] >= w for (i, j), w in weights.items()), "uncovered edge")
    require(sum(u.values()) + sum(v.values()) == sum(weights[e] for e in matching), "duality gap")


def extreme(edges, nearest, direction):
    rows = {x: i for i, x in enumerate(sorted({x for x, _ in edges}))}
    cols = {x: i for i, x in enumerate(sorted({x for _, x in edges}))}
    m = min(len(rows), len(cols))
    unit = lcm(*(d.denominator for _, d in edges.values()))
    # A single additional match beats the whole range of herd mismatch.
    # A one-cow improvement then beats the full range of detection outcomes.
    count = 1 + (m * max(g for g, _ in edges.values()) if nearest else 0)
    tie = 2 * m * unit + 1
    weights = {}
    for (a, b), (gap, score) in edges.items():
        scaled = score * unit
        require(scaled.denominator == 1, "common denominator")
        w = (count - (gap if nearest else 0)) * tie + direction * int(scaled)
        weights[rows[a], cols[b]] = w
    require(min(weights.values()) > 0 and m * max(weights.values()) < 2**53, "solver range")
    matrix = np.zeros((len(rows), len(cols) + len(rows)), dtype=np.int64)
    for e, w in weights.items():
        matrix[e] = w
    ii, jj = linear_sum_assignment(matrix, maximize=True)
    selected = {(int(i), int(j)) for i, j in zip(ii, jj) if matrix[i, j]}
    verify(weights, selected)
    chosen = [e for e in edges if (rows[e[0]], cols[e[1]]) in selected]
    return len(chosen), sum(edges[e][0] for e in chosen), sum(edges[e][1] for e in chosen)


def results(name, data, ratio, by_site):
    edges = graph(data, ratio, by_site)
    low, high, close_low, close_high = [
        extreme(edges, pref, sign) for pref in (False, True) for sign in (-1, 1)
    ]
    n = low[0]
    require(
        n == high[0] == close_low[0] == close_high[0] and close_low[1] == close_high[1],
        "objectives",
    )
    delta = [s[2] for s in (low, high, close_low, close_high)]
    require(delta[0] <= delta[2] <= delta[3] <= delta[1], "ordering")
    return [
        name,
        ratio,
        "site" if by_site else "pass",
        len(edges),
        n,
        close_low[1],
        *delta,
        *(f"{float(v * 100 / n):.4f}" for v in delta),
    ]


def main():
    data = [r for r in cohort() if r["group"] in ("digester", "none")]
    require(len(data) == 1178, "baseline")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "sample",
            "max_ratio_pct",
            "unit",
            "edges",
            "matched",
            "min_total_herd_gap",
            "low_sum",
            "high_sum",
            "near_low_sum",
            "near_high_sum",
            "low_pp",
            "high_pp",
            "near_low_pp",
            "near_high_pp",
        ]
    )
    samples = [
        ("all", data, [110, 120, 125, 150]),
        ("omit_20261111", [r for r in data if str(r["day"]) != "2026-11-11"], [125]),
        ("reported_pod", [r for r in data if r["pod50"] is not None], [125]),
        ("omit_lcfs_matches", [r for r in data if not r["cert"]], [125]),
    ]
    for name, records, ratios in samples:
        for cap in ratios:
            for site in (False, True):
                writer.writerow(results(name, records, cap, site))


if __name__ == "__main__":
    main()
