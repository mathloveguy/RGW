"""Interval screen for one E wall at a time. Input CSV contracts in README.md."""
import csv
import math
import sys
from collections import defaultdict

C0, W0, T = 2.361344975, 1.616980805, 9.452968174  # 218, mol/kg and min
MC, MW = 44.0095, 18.01528  # ug / umol
KEY = "source id stage common_ok timing_ok endpoint_ok".split()
BASE = "mass_mg mass_err_mg zero_ppm gain_frac fixed_umol clock_s transport_umol".split()
END = ("gain_mg grav_err_mg C_cut C_divert C_left W_out W_left "
       "err_C_each err_W_each eq_C eq_W").split()
TRACE = "source id sec dry_mol_min loaded_umol_min blank_umol_min".split()
OUT = ("source id stage decision reason peak_pct blank_umol A_lo A_hi gas_lo gas_hi "
       "C_lo C_hi W_lo W_hi C_out_lo C_out_hi C_cut_lo C_cut_hi W_out_lo W_out_hi").split()


def rows(path, keys):
    with open(path, newline="", encoding="utf-8-sig") as file:
        data = csv.DictReader(file)
        if data.fieldnames != keys:
            raise ValueError(f"{path} needs header {','.join(keys)}")
        for row in data:
            if None in row or None in row.values() or not row["id"].strip():
                raise ValueError(f"Malformed row {data.line_num} in {path}")
            yield row


def nums(row, keys):
    values = tuple(float(row[k]) for k in keys)
    if not all(map(math.isfinite, values)):
        raise ValueError("Nonfinite input")
    return values


def screen(row, trace):
    source, name, stage, common, timing, endpoint = (row[k] for k in KEY)
    full = stage == "FULL"
    if (source not in ("SYNTHETIC", "MEASURED") or stage not in ("EARLY", "FULL")
            or common not in ("YES", "NO") or timing not in ("YES", "NO")
            or endpoint not in (("YES", "NO") if full else ("",))
            or not full and any(row[k] for k in END)):
        raise ValueError("Check source, stage, review flags and endpoint fields")
    m, dm, zero, gain, fixed = nums(row, BASE[:5])
    untimed = timing == "NO" and not any(row[k] for k in BASE[5:])
    clock, trans = (0., 0.) if untimed else nums(row, BASE[5:])
    ml, mh, dt = m - dm, m + dm, clock / 60
    if (min(ml, dm, zero, gain, fixed) <= 0 or gain >= 1 or dt >= T
            or not untimed and min(dt, trans) <= 0):
        raise ValueError("Need positive bounded mass, errors and valid timing")
    if len(trace) < 2 or trace[0][0] != 0 or trace[-1][0] / 60 < T + dt:
        raise ValueError("Trace must start at zero and cover timing bracket")
    points = []
    for sec, flow, loaded, blank in trace:
        if flow <= 0 or points and sec / 60 <= points[-1][0]:
            raise ValueError("Check flow and increasing timestamps")
        points.append((sec / 60, flow, loaded - blank, blank))

    def integral(stop):
        n = b = gas = absolute = floor = 0.
        consistent = True
        for (t, f, r, z), (u, g, s, y) in zip(points, points[1:]):
            h = min(stop, u) - t
            w = h / (u - t)
            end = r + w * (s - r)
            n += h * (r + end) / 2
            b += h * (z + w * (y - z) / 2)
            gas += h * (f + w * (g - f) / 2)
            absolute += h * (abs(r) + abs(end)) / 2
            err = gas * zero + absolute * gain + fixed
            floor = max(floor, n - err - trans)
            consistent &= floor <= n + err + trans
            if stop <= u:
                break
        return n - err, n + err, b, consistent

    al = max(0., integral(T - dt)[0] - trans)
    ah = integral(T + dt)[1] + trans
    gl, gh, blank, consistent = integral(points[-1][0])
    peak = max(r / (420 * f) for _, f, r, _ in points)
    rate_ok = timing == "YES" and peak <= 0.1
    metrics = [100 * peak, blank, al, ah, gl, gh]

    def result(label, reason):
        if not all(map(math.isfinite, metrics)):
            raise ValueError("Nonfinite derived value")
        printed = [f"{v:.10g}" for v in metrics]
        if not rate_ok or common != "YES":
            printed[2:4] = ["", ""]
        return [source, name, stage, label, reason] + printed

    hold = "INDETERMINATE"
    if common != "YES" or full and endpoint != "YES":
        return result(hold, "review")
    if gh < 0 or rate_ok and (al > ah or not consistent):
        return result(hold, "trace_conflict")
    if not full:
        if not rate_ok:
            return result(hold, "rate_unverified")
        if 2 * ah < ml * C0:
            return result("REJECT", "C_or_time")
        return result(hold, "need_endpoint")

    mass, dg, cut, divert, left, water, retained, dc, dw, ec, ew = nums(row, END)
    if min(dg, dc, dw, ec, ew) <= 0:
        raise ValueError("Need positive endpoint errors")
    if min(cut, divert, left) < -dc or min(water, retained) < -dw:
        return result(hold, "negative_channel")
    g0, g1 = 1000 * (mass - dg), 1000 * (mass + dg)
    pl, ph = max(0., cut - dc), cut + dc
    ol, oh = pl + max(0., divert - dc), ph + divert + dc
    vl, vh = max(0., water - dw), water + dw
    wl, wh = vl + max(0., retained - dw), vh + retained + dw
    cl, ch = max(gl, ol + max(0., left - dc)), min(gh, oh + left + dc)
    cl, ch = max(cl, (g0 - MW * wh) / MC), min(ch, (g1 - MW * wl) / MC)
    wl, wh = max(wl, (g0 - MC * ch) / MW), min(wh, (g1 - MC * cl) / MW)
    if cl > ch or wl > wh:
        return result(hold, "closure_conflict")
    c0, c1 = max(0., cl - ec, al if rate_ok else 0.), ch + ec
    if c0 > c1:
        return result(hold, "trace_vs_end")
    w0, w1 = max(0., wl - ew), wh + ew
    metrics.extend([c0/mh, c1/ml, w0/mh, w1/ml,
                    ol/mh, oh/ml, pl/mh, ph/ml, vl/mh, vh/ml])
    misses = []
    if c1 < ml * C0:
        misses.append("C")
    if w0 > mh * W0:
        misses.append("W")
    if rate_ok and 2 * ah < c0:
        misses.append("time")
    if misses:
        return result("REJECT", "+".join(misses))

    # Can even the most favorable C and W share one dry mass?
    cap = 2 * ah if rate_ok else c1
    best_c = min(ch, cap + ec)
    best_w = max(wl, (g0 - MC * best_c) / MW)
    if max(ml, (best_w - ew) / W0) > min(mh, cap / C0, (best_c + ec) / C0):
        return result("REJECT", "joint")
    if not rate_ok:
        return result(hold, "rate_unverified")
    if c0 >= mh * C0 and w1 <= ml * W0 and 2 * al >= c1:
        return result("PASS_SCREEN", "wet_three_only")
    return result(hold, "overlap")


def run(records, trace, output):
    groups = defaultdict(list)
    for row in rows(trace, TRACE):
        groups[row["source"], row["id"]].append(nums(row, TRACE[2:]))
    results = []
    for row in rows(records, KEY + BASE + END):
        key = row["source"], row["id"]
        if key not in groups:
            raise ValueError(f"Missing trace or duplicate record {key}")
        try:
            data = screen(row, groups.pop(key))
        except ValueError as error:
            raise ValueError(f"{key}: {error}") from error
        results.append(data + [""] * (len(OUT) - len(data)))
    if not results or groups:
        raise ValueError("Empty run or orphan traces")
    csv.writer(output, lineterminator="\n").writerows([OUT, *results])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 -B screen.py records.csv trace.csv > results.csv")
    run(*sys.argv[1:], sys.stdout)
