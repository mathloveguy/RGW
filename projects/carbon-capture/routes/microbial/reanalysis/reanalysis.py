#!/usr/bin/env python3
"""Field-level re-analysis of the Timmermann 2025 field trial (test M1).
WRITTEN BEFORE THE DATA FILE WAS OBTAINED: it is the analysis plan in code.
Needs data/field_trial_dataset.xlsx = "Field trial dataset.xlsx" from
https://zenodo.org/records/15215207 (CC BY 4.0), md5 below. No network.
Usage: python3 -I -B reanalysis.py      writes results.csv, fields.csv, verdict.csv, ledger.csv
No options. The first run on the checksum-matched file is the registered one; a run after any
edit is exploratory.
Standard library only, fixed seed. Column names follow the record's summary PDF; the
workbook layout was not seen, so the reader stops with a message rather than guess."""
import csv, hashlib, itertools, math, os, random, re, statistics as st, sys, zipfile
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "data", "field_trial_dataset.xlsx")
# What the published article reports (section 3.3): points and mean Delta CCE (%) per arm, and fields per arm.
# If the reader does not get these back, its assumptions about the workbook are wrong: no verdict.
PAPER = {"MP1": (23, .57, 8), "UTC": (24, .15, 6)}
MD5 = "cc63f6677a6d716b88487292534b442a"          # shown on the record page [S]
K = 0.305*1.33*1e4/100*44.01/100.09               # t CO2/ha per 1 % CaCO3 equivalent [D on S]
SEED, NBOOT = 20261231, 20000
# Decision rule, revised 31 Dec 2026 before any data were seen (t CO2/ha/y, field-level difference):
GO, NEED = 2.0, 4.8                               # go if L90 >= GO; stop for the $5 question if U90 < NEED [D in parent note]

# ---------------------------------------------------------------- reading the workbook
def workbook(path):
    """{sheet: rows of cell values}, as plain data (no formulas run, no DTDs)"""
    z = zipfile.ZipFile(path)
    if sum(i.file_size for i in z.infolist()) > 5e7: sys.exit("workbook unexpectedly large")
    def xml(n):
        b = z.read(n)
        if b"<!DOCTYPE" in b or b"<!ENTITY" in b: sys.exit("unexpected DTD in "+n)
        return ET.fromstring(b)
    tag = lambda e: e.tag.rsplit("}", 1)[-1]
    text = lambda e: "".join(t.text or "" for t in e.iter() if tag(t) == "t")
    names = z.namelist()
    shared = [text(e) for e in xml("xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in names else []
    rel = {e.get("Id"): e.get("Target") for e in xml("xl/_rels/workbook.xml.rels")}
    out = {}
    for s in xml("xl/workbook.xml").iter():
        if tag(s) != "sheet": continue
        rid = next(v for k, v in s.attrib.items() if k.endswith("}id"))
        t = rel[rid].lstrip("/"); t = t if t.startswith("xl/") else "xl/"+t
        rows = []
        for r in xml(t).iter():
            if tag(r) != "row": continue
            row = {}
            for c in r:
                m = re.match(r"[A-Z]+", c.get("r", ""))
                if not m: sys.exit("cell without address")
                col = 0
                for ch in m.group(): col = col*26+ord(ch)-64
                v = next((x.text for x in c if tag(x) == "v"), None)
                if c.get("t") == "s" and v is not None: v = shared[int(v)]
                elif c.get("t") == "inlineStr": v = text(c)
                if v is not None and v.strip(): row[col] = v.strip()
            rows.append(row)
        out[s.get("name")] = rows
    return out
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.replace("\u0394", "delta").replace("\u2206", "delta").lower())
def num(s):
    try: x = float(s)
    except (TypeError, ValueError): return None
    return x if math.isfinite(x) else None
def tables(rows, need):
    """records below each header row that holds all the needed column names"""
    for i, r in enumerate(rows):
        h = {}
        for c in sorted(r): h.setdefault(norm(r[c]), c)
        if all(n in h for n in need):
            return [{n: q.get(c) for n, c in h.items()} for q in rows[i+1:]]
    return []
def arm(s):
    s = norm(s or "")
    return "MP1" if s.startswith("mp1") else "UTC" if s.startswith("utc") or "control" in s else None
def load(path):
    wb = workbook(path)
    print("sheets:", {k: len(v) for k, v in wb.items()})
    cce = {}                                       # sample ID -> CCE %
    # Reader repair, 31 Dec 2026, after the first run stopped. Real layout: one row per point; "CCE (%)" is in that row
    # twice (after Pre Plant ID and after Post Harvest ID); the change is headed "Delta CCE (PH-PP)"; summary rows follow.
    for rows in wb.values():
        for i, r in enumerate(rows):
            h = {c: norm(r[c]) for c in sorted(r)}
            if not {"pointid", "preplantid", "postharvestid", "deltaccephpp"} <= set(h.values()): continue
            col = lambda n, after=0: next(c for c, v in h.items() if v == n and c > after)
            r[col("deltaccephpp")] = "Delta CCE"
            # the point block ends at the first row with no Point ID, Field ID and Treatment
            del rows[next((j for j in range(i+1, len(rows)) if not any(rows[j].get(col(n)) for n in ("pointid", "fieldid", "treatment"))), len(rows)):]
            for q in rows[i+1:]:
                for c in (col("preplantid"), col("postharvestid")):
                    k, x = q.get(c), num(q.get(col("cce", c)))
                    if not k or x is None: continue
                    if k in cce and abs(cce[k]-x) > 1e-9: sys.exit(f"sample ID {k} has two different CCE values.")
                    cce[k] = x
            break
    for rows in wb.values():
        for q in tables(rows, ["pointid", "cce"]):
            i, x = q["pointid"], num(q["cce"])
            if not i or x is None: continue
            if i in cce and abs(cce[i]-x) > 1e-9: sys.exit(f"sample ID {i} has two different CCE values. Adapt load() to the real layout.")
            cce[i] = x
    found = []
    skipped = 0
    for name, rows in wb.items():
        pts = []
        for q in tables(rows, ["fieldid", "treatment", "deltacce"]):
            d, a = num(q["deltacce"]), arm(q["treatment"])
            if d is None:
                if q["deltacce"] is None: skipped += bool(q["fieldid"]); continue
                if norm(q["deltacce"]) in ("", "na", "nan", "nd"): skipped += 1; continue
                if not q["fieldid"] or a is None: continue             # units or note row
                sys.exit(f"text in a Delta CCE cell: {q['deltacce']!r}. Adapt load() to the real layout.")
            if a is None or not q["fieldid"]:                          # e.g. merged cells or other treatment labels
                sys.exit(f"a numeric Delta CCE has Field ID {q['fieldid']!r} and Treatment {q['treatment']!r}. Adapt load() to the real layout.")
            pts.append(dict(field=q["fieldid"], arm=a, gain=d, stratum=q.get("stratum"),
                base=cce.get(q.get("preplantid")), post=cce.get(q.get("postharvestid")),
                number=q.get("pointnumber")))
        if pts: found.append((name, pts))
    if len(found) != 1: sys.exit(f"need exactly one sheet with Field ID, Treatment, Delta CCE; found {[n for n, _ in found]}. Adapt load() to the real layout.")
    name, pts = found[0]
    print("point data from sheet", name, len(pts), "points;", sum(p["base"] is not None for p in pts), "with baseline;", skipped, "rows skipped for a blank Delta CCE")
    if not any(p["base"] is not None for p in pts): sys.exit("no pre-planting CCE could be matched to any point. Adapt load() to the real layout.")
    both = [p for p in pts if p["base"] is not None and p["post"] is not None]; bad = 0
    for p in both:                                 # the stated change must equal after - before
        if abs(p["post"]-p["base"]-p["gain"]) > .02: bad += 1; print("  WARNING Delta CCE does not equal post - pre:", p)
    if not both or bad > .1*len(both): sys.exit("Delta CCE cannot be confirmed as post minus pre in the same unit (sign, unit or ID matching). Adapt load() to the real layout.")
    return pts

# ---------------------------------------------------------------- statistics
def tcdf(t, v):
    x = v/(v+t*t); a, b = v/2, .5
    def cf(a, b, x):
        c, d = 1., 1/(1-(a+b)*x/(a+1)); h = d
        for m in range(1, 400):
            e = m*(b-m)*x/((a+2*m-1)*(a+2*m)); d = 1/(1+e*d); c = 1+e/c; h *= d*c
            e = -(a+m)*(a+b+m)*x/((a+2*m)*(a+2*m+1)); d = 1/(1+e*d); c = 1+e/c; h *= d*c
            if abs(d*c-1) < 1e-13: break
        return h
    if x >= 1: return .5
    f = math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log(1-x))
    I = f*cf(a, b, x)/a if x < (a+1)/(a+b+2) else 1-f*cf(b, a, 1-x)/b
    return 1-I/2 if t > 0 else I/2
def tq(p, v):
    lo, hi = -200., 200.
    for _ in range(100):
        m = (lo+hi)/2
        lo, hi = (m, hi) if tcdf(m, v) < p else (lo, m)
    return lo
def tres(d, se, v):
    """estimate, 90 % and 95 % intervals, one-sided 90 % lower bound, two-sided p"""
    return dict(est=d, l90=d-tq(.95, v)*se, h90=d+tq(.95, v)*se, l95=d-tq(.975, v)*se,
                h95=d+tq(.975, v)*se, low=d-tq(.9, v)*se, p=2*(1-tcdf(abs(d/se), v)))
def welch(a, b):
    x, y = st.variance(a)/len(a), st.variance(b)/len(b)
    return tres(st.fmean(a)-st.fmean(b), math.sqrt(x+y), (x+y)**2/(x*x/(len(a)-1)+y*y/(len(b)-1)))
def permute(a, b):
    """exact two-sided permutation of field labels (3,003 ways for 8 + 6)"""
    z = a+b; n, T, o = len(a), sum(z), abs(st.fmean(a)-st.fmean(b)); hit = tot = 0
    if math.comb(len(z), n) > 2e6: sys.exit("too many permutations")
    for c in itertools.combinations(z, n):
        s = sum(c); tot += 1; hit += abs(s/n-(T-s)/(len(z)-n)) >= o-1e-12
    return hit/tot, tot
def ols(X, y):
    """least squares by normal equations: coefficients, standard errors, residual df"""
    k = len(X[0]); A = [[sum(r[i]*r[j] for r in X) for j in range(k)]+[float(i == j) for j in range(k)] for i in range(k)]
    for i in range(k):
        q = max(range(i, k), key=lambda r: abs(A[r][i])); A[i], A[q] = A[q], A[i]
        A[i] = [v/A[i][i] for v in A[i]]
        for r in range(k):
            if r != i: A[r] = [u-A[r][i]*v for u, v in zip(A[r], A[i])]
    inv = [r[k:] for r in A]; g = [sum(r[i]*v for r, v in zip(X, y)) for i in range(k)]
    b = [sum(inv[i][j]*g[j] for j in range(k)) for i in range(k)]
    s2 = sum((v-sum(c*u for c, u in zip(b, r)))**2 for r, v in zip(X, y))/(len(y)-k)
    return b, [math.sqrt(s2*inv[i][i]) for i in range(k)], len(y)-k
def corr(x, y):
    return st.correlation(x, y) if len(x) > 2 and len(set(x)) > 1 and len(set(y)) > 1 else float("nan")

def power(g, sig, v):
    """P(go), P(stop by U90) for true gain g and true standard error sig, averaging over the
    chance error in the estimated standard error (v df). Ignores the starting-carbonate clause."""
    phi = lambda x: .5*math.erfc(-x/math.sqrt(2)); t = tq(.9, v); n = 4000; go = stop = tot = 0
    for i in range(n):
        s = 4*(i+.5)/n                             # estimated / true standard error
        w = math.exp((v-1)*math.log(s)-v*s*s/2+v/2); h = t*s*sig
        tot += w; stop += w*phi((NEED-h-g)/sig); go += w*(1-phi((max(GO+h, NEED-h)-g)/sig))
    return go/tot, stop/tot
def show_power(sig, v):
    out = []
    for g in (0, 2, 4.8, 7.5):
        a, b = power(g, sig, v); out.append((g, a, b))
        print(f"  true gain {g:3.1f} t/ha/y: go {a:.0%}, stop {b:.0%}, hold {1-a-b:.0%}")
    return out

# ---------------------------------------------------------------- cost (parent microbial.py, restated)
ACRE = 0.40469; PAY = 10/ACRE+.1*3/ACRE; SAMPLE = 2*(15+400/20+20); PROG = 600*173.47+2*2080*93.65
CASES = {"central": (9.10/ACRE, PAY, 2., .15, .85), "best-defensible": (2./ACRE, 3/ACRE, 1., .10, .95)}
VAR = (K*.17)**2*23+(K*.10)**2*24                  # the parent's point variances
def cost(case, D):
    i, p, s, oh, nf = CASES[case]
    m = min(2*10**(k/100)*SAMPLE/1e6+5*min(1, .5244*math.sqrt(.04+VAR/10**(k/100)/D**2)) for k in range(20, 700))
    return ((i+p+s)/D+m+PROG/1e6+.25)*(1+oh)/nf, nf

def main():
    if len(sys.argv) > 1: sys.exit("this script takes no options")
    if not os.path.exists(FILE):                   # expected state for now: exit status 0, nothing written
        print("data file absent: data/field_trial_dataset.xlsx\nNo result exists until it is supplied. See README.md.")
        print("Expected power, if the field-level standard error is 4.5 t/ha/y with 12 df [D on A, parent note at correlation 0.3]:"); show_power(4.5, 12); return
    if hashlib.md5(open(FILE, "rb").read()).hexdigest() != MD5: sys.exit("checksum differs from the record page")
    P = load(FILE); F = {}
    for p in P: F.setdefault(p["field"], []).append(p)
    if any(len({p["arm"] for p in v}) > 1 for v in F.values()): sys.exit("a field holds both treatments: use a within-field analysis instead")
    names = sorted(F, key=lambda f: (F[f][0]["arm"], f)); R = []
    for t, (np_, mean, nf_) in PAPER.items():
        v = [p["gain"] for p in P if p["arm"] == t]; got = (len(v), st.fmean(v) if v else float("nan"), sum(F[f][0]["arm"] == t for f in F))
        if not (got[0] == np_ and got[2] == nf_ and abs(got[1]-mean) <= .015):
            sys.exit(f"the article's figures are not reproduced for {t}: read {got[0]} points, mean {got[1]:.3f} % CCE, {got[2]} fields; article {np_}, {mean}, {nf_}. No verdict. Find out why before changing anything, and record the change.")
    if min(sum(F[f][0]["arm"] == t for f in F) for t in ("MP1", "UTC")) < 2: sys.exit("fewer than two fields in an arm: no field-level test is possible")
    def add(method, unit, r, n):
        R.append([method, unit, n]+[f"{r[k]*s:.3f}" if r.get(k) is not None else "" for s in (1, K) for k in ("est", "l90", "h90", "l95", "h95", "low")]+[f"{r['p']:.4f}" if r.get("p") is not None else ""])
    pts = lambda a, k="gain": [p[k] for p in P if p["arm"] == a]
    fm = {f: st.fmean(p["gain"] for p in F[f]) for f in names}
    fa = lambda a, d=fm: [d[f] for f in names if F[f][0]["arm"] == a and f in d]
    n = lambda a, b: f"{len(a)} MP1 + {len(b)} UTC"
    A, B = pts("MP1"), pts("UTC"); a, b = fa("MP1"), fa("UTC")
    for k, v in (("MP1", A), ("UTC", B)): print(f"{k}: gain {st.fmean(v):.3f} +/- {st.stdev(v)/len(v)**.5:.3f} % CCE, {len(v)} points (paper: {'0.57 +/- 0.17, 23' if k == 'MP1' else '0.15 +/- 0.10, 24'})")
    add("Welch, paper's approach", "point", welch(A, B), n(A, B))
    main_ = welch(a, b); add("Welch on field means (PRIMARY)", "field", main_, n(a, b))
    pp, tot = permute(a, b); add(f"exact permutation, {tot} arrangements", "field", dict(est=main_["est"], p=pp), n(a, b))
    rng = random.Random(SEED); q = []
    for _ in range(NBOOT):
        q.append(st.fmean(rng.choices(a, k=len(a)))-st.fmean(rng.choices(b, k=len(b))))
    q.sort(); g = lambda u: q[int(u*(NBOOT-1))]
    add("cluster bootstrap, percentile", "field", dict(est=main_["est"], l90=g(.05), h90=g(.95), l95=g(.025), h95=g(.975), low=g(.1)), n(a, b))
    # variance components, fields nested in treatment
    N, k = len(P), len(F); ssw = sum((p["gain"]-fm[p["field"]])**2 for p in P)
    ssb = sum(len(F[f])*(fm[f]-st.fmean(A if F[f][0]["arm"] == "MP1" else B))**2 for f in names)
    msb, msw = ssb/(k-2), ssw/(N-k) if N > k else float("nan")
    n0 = (N-sum(sum(len(F[f])**2 for f in names if F[f][0]["arm"] == t)/len(v) for t, v in (("MP1", A), ("UTC", B))))/(k-2)
    icc = (msb-msw)/(msb+(n0-1)*msw); deff = 1+(n0-1)*max(0, icc)
    print(f"within-field correlation {icc:.3f} (ANOVA estimate, may be negative); mean size {n0:.2f}; design effect {deff:.2f}")
    R.append(["within-field correlation (ANOVA)", "field", k, f"{icc:.3f}"]+[""]*12); R.append(["design effect", "field", k, f"{deff:.3f}"]+[""]*12)
    loo = [(f, welch([fm[g] for g in names if g != f and F[g][0]["arm"] == "MP1"], [fm[g] for g in names if g != f and F[g][0]["arm"] == "UTC"])) for f in names if sum(F[g][0]["arm"] == F[f][0]["arm"] for g in names) > 2]
    for f, r in loo: add("leave out field "+f, "field", r, k-1)
    # starting carbonate
    bm = {f: st.fmean(p["base"] for p in F[f]) for f in names if all(p["base"] is not None for p in F[f])}
    explains = None
    if len(bm) == k:
        add("baseline difference", "field", welch(fa("MP1", bm), fa("UTC", bm)), k)
        print("correlation of gain with baseline: points", *(f"{t} {corr(pts(t, 'base'), pts(t)):.2f}" for t in ("MP1", "UTC")), f"; fields {corr([bm[f] for f in names], [fm[f] for f in names]):.2f}")
        c, se, v = ols([[1., float(F[f][0]["arm"] == "MP1"), bm[f]] for f in names], [fm[f] for f in names])
        adj = tres(c[1], se[1], v); add("field means adjusted for baseline", "field", adj, k)
        # fixed in advance [A]: there is a gain, adjustment removes at least half of it (or reverses it), and its lower bound is <= 0
        explains = main_["est"] > 0 and adj["low"] <= 0 and adj["est"] <= .5*main_["est"]
    else: print("baseline not matched for every point: the starting-carbonate rule cannot be applied")
    low, up = main_["low"]*K, (2*main_["est"]-main_["low"])*K
    # stop is tested first: a gain shown to be below NEED cannot reach $5 even if it is above GO
    verdict = "stop for the $5 question" if up < NEED or explains else "go" if low >= GO and explains is False else "hold"
    print(f"VERDICT {verdict}: one-sided 90% bounds L90 {low:.2f}, U90 {up:.2f}; two-sided 95% interval {main_['l95']*K:.2f} to {main_['h95']*K:.2f} t CO2/ha/y")
    print(f"claim not established by its own data (L90 <= 0): {low <= 0}; starting carbonate explains gain: {explains}")
    va, vb = st.variance(a)/len(a), st.variance(b)/len(b)
    sig, dof = math.sqrt(va+vb)*K, (va+vb)**2/(va*va/(len(a)-1)+vb*vb/(len(b)-1))
    print(f"power at the observed field-level standard error {sig:.2f} t/ha/y, {dof:.1f} df (starting-carbonate clause ignored):")
    pw = show_power(sig, dof)
    save("verdict.csv", [["item", "value"], ["verdict", verdict], ["claim_not_established_by_its_own_data", low <= 0],
        ["starting_carbonate_explains_gain", "not testable" if explains is None else explains], ["L90_tCO2_per_ha_y", f"{low:.3f}"], ["U90_tCO2_per_ha_y", f"{up:.3f}"],
        ["lo95_tCO2_per_ha_y", f"{main_['l95']*K:.3f}"], ["hi95_tCO2_per_ha_y", f"{main_['h95']*K:.3f}"], ["field_level_standard_error_tCO2_per_ha_y", f"{sig:.3f}"], ["df", f"{dof:.2f}"]]
        +[[f"probability_{w}_if_true_gain_{g}", f"{x:.3f}"] for g, p, q_ in pw for w, x in (("go", p), ("stop", q_))])
    U = ("pct_CCE", "tCO2_per_ha_y")
    save("results.csv", [["method", "unit_of_analysis", "n"]+[f"{h}_{u}" for u in U for h in ("estimate", "lo90", "hi90", "lo95", "hi95", "one_sided_90_lower")]+["p_two_sided"]]+R)
    save("fields.csv", [["field", "treatment", "n_points", "strata", "baseline_mean_pct_CCE", "gain_mean_pct_CCE", "gain_sd_pct_CCE", "gain_mean_tCO2_per_ha"]]+[[f, F[f][0]["arm"], len(F[f]), len({p["stratum"] for p in F[f]}), f"{bm[f]:.3f}" if f in bm else "", f"{fm[f]:.3f}", f"{st.stdev(p['gain'] for p in F[f]):.3f}" if len(F[f]) > 1 else "", f"{fm[f]*K:.2f}"] for f in names])
    L = [["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]]
    for lab, D in (("field-level estimate", main_["est"]*K), ("one-sided 90% lower bound", low)):
        for case in CASES:
            x, nf = cost(case, D) if D > 0 else (None, CASES[case][4])
            print(f"cost, {lab} {D:.2f} t/ha/y, {case}: "+(f"${x:.1f} per net t" if x else "no removal, cost unbounded"))
            L.append(["microbial", f"{case} inputs at {lab}, {D:.2f} t CO2/ha/y", "AI re-analysis of seller's field data", 2025, f"{x*nf:.1f}" if x else "", nf, f"{x:.1f}" if x else "unbounded", "", "A if silicate-sourced; otherwise not removal", "1 (programme size assumed)", "inoculant; farmer payment; staff; sampling; levy; forfeited uncertain tonnes; overhead", "research and strain development; proof of cation source; buffer pool", "true net uptake per hectare", "zenodo15215207; timmermann2025; parent note", "D on S, A"])
    save("ledger.csv", L)
def save(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f: csv.writer(f, lineterminator="\n").writerows(rows)
if __name__ == "__main__": main()
