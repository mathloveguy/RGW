#!/usr/bin/env python3
"""Reproduce every route note and merge their ledgers. Standard library only.

    python3 verify_all.py        (from any working directory)

A "note" is any folder below routes/ that holds a .py script (other than this
one) or a ledger.csv. New folders are picked up automatically. A folder with a
script and no ledger.csv is normal: its script is tested and nothing is merged.
A script that exits 0 and rewrites no CSV (for example a re-analysis waiting for
a data file) is reported as `ran, wrote no CSV`: it did not fail, and no output
was compared.

Reproduction: for each script the routes/ tree is copied to a temporary
directory (so relative layout is preserved), the script runs there with
`python3 -B`, and every CSV it rewrites is compared byte for byte with the
committed file. The note folders are never written to. CSVs a script does not
rewrite are not tested by this. Every script in a folder is run. A CSV that
differs only in line endings is reported as `line endings only`, apart from a
real difference.

Known stops (optional hand-kept input known_stops.csv: note, script, exit_code,
message_contains, status, reason). A script whose exit code and output match an
entry is reported as `stops by design` (a registered stop, such as a
pre-registered analysis ending in no verdict) or `needs a data file` (an input
that is not redistributed is absent, so committed outputs were not re-derived);
neither counts as failed, but a CSV it rewrites that differs is still `differs`.
The temporary copy includes such a data file when it exists locally.

Outputs, written beside this file:
  ledger.csv    all note ledgers, with `note`, `row_in_note` and parsed numbers
  summary.csv   one row per note
  ledger_thresholds.csv  mechanical listing of ledger rows by cost threshold.
                It is NOT a supply estimate; do not quote it as supply.

Readings: partial cost, paper case, stacked best case, not durable, not air
origin, range end, and not removal (the note rules that the row is not a removal
at all, for example an avoided emission; it outranks the other readings).
The reading outside subject marks every row of a route the study does not count
(for example plant carbon); such rows are never listed and never read as a pass.
Three more readings mark rows that are not cost estimates: baseline (a current
cost), floor, not a cost, and design if it works, paper. Such rows stay in
ledger.csv but are left out of the threshold listing, the "at or below" counts and
the cost columns of summary.csv. Every "(T3)" variant needs one of them.

The 20 % target (S20) is a ratio to today's cost in the same situation, so it has
its own listing in ledger_thresholds.csv (ratio_threshold filled, dollar threshold
empty): every "steady expected (S20)" row takes its ratio from its note's
ratios.csv (low end of a range, high end in ratio_high) and one row is kept per
(note, place). meets_20pct is `yes` only if the whole range is at or below 20 %
(counting every note's range for that design and site) and the design is not
research only; `low end only` and `research only` are not passes and add nothing
to the cumulative scale. The target figure is the expected cost in a stable state.

Row flags (optional input row_flags.csv: note, route, variant, row_in_note,
reading, reason) add `reading` and `reading_reason` to ledger.csv. A flag is
matched on note + route + variant; row_in_note only separates duplicates. A
flag that matches no row, a flag on a row no longer at or below $5 (unless its
optional keep_above_5 column is `yes`), and a row at or below $5 with no flag,
are warned.

Superseded rows (optional hand-kept input superseded.csv: note, row_in_note,
superseded_by, reason, and optionally route, variant). A row that was rebuilt or
reconciled elsewhere keeps its original figures; ledger.csv marks it in
`superseded_by`. Entries are matched on note + route + variant when those are
given (row_in_note separates duplicates), else on note + row_in_note. Entries
matching no row are warned. summary.csv and ledger_thresholds.csv report both
`as written` (all rows) and `current` (rows not superseded). "Current" means
not listed in that file; it does not mean the row is right or checked.

Parsing (original text is kept unchanged in ledger.csv):
  number, range `a-b` / `a to b` / `a-over b` (low end used for "lowest"),
  inequality `<N`, `<=N`, `>N`, `>=N` (N used; `>N` does not meet a threshold
  equal to N), each optionally followed by one comment in parentheses.
  Anything else is missing and counted in the report. A scale given only as
  an upper bound (`<N`, `<=N`) is missing.

Threshold listing (mechanical, not supply). Rows flagged `partial cost`,
`not air origin` or `not removal` are excluded; only flagged rows can be excluded, and flags are
kept only for rows at or below $5. Rows need a parsed net cost and a parsed scale. Many rows are
alternatives for the same physical resource (favorable and central variants of
one route), so they are not added: for each threshold one row is taken per
(note, route) pair, the cheapest variant that meets the threshold (ties: the
smaller scale). The total is an upper bound on overlap-free supply ONLY IF
routes in different notes do not draw on the same resource, which this script
cannot know (several notes do study the same resources). It also includes
lower-bound, partial-cost, stacked-best-case and point-source rows exactly as
the notes recorded them; read the variant and evidence_class columns. Basis
years are mixed and are not escalated here. Scale is the low end of the stated
range; cost is the low end of the stated range.

Subsets: all; durability_A (durability_class is A, not A/B or B-C);
measured_or_documented (tag is S or S/D or starts "S (", or evidence_class
says measured, contract, transaction, actual spending, reported, field data or
survey; rows whose evidence_class says assumed, assumptions, no field test or
model calibrated are excluded). The last subset is a text match, not a review.

Exit status is non-zero only if a script failed to run; a known stop is not a
failure.
"""
import csv
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SELF = Path(__file__).name
# aerate_t3 and korea_sites_t3 import other notes; wider_t3 reads target3/situations.csv
# The _s20 notes import earlier notes (iceland2_s20 imports iceland_s20, sites2_s20
# imports mineral_s20, as does newmine_s20; searock_s20 imports rock_sea_t3; vented_s20 imports asu_s20, iceland3_s20 imports
# iceland_s20; iceland4_s20 imports iceland3_s20, iceland5_s20 imports iceland4_s20,
# towers_s20 imports iceland3_s20; iceland6_s20 imports iceland4_s20, newmine2_s20
# imports newmine_s20 and mineral_s20); stable20
# reads the ratios.csv of the _s20 notes and standing_s20/standing.csv.
RUN_LAST = ("aerate_t3", "korea_sites_t3", "iceland_s20", "iceland2_s20", "texas_s20",
            "korea_s20", "mineral_s20", "sites2_s20", "newmine_s20", "newmine2_s20", "searock_s20", "asu_s20", "vented_s20",
            "iceland3_s20", "iceland4_s20", "iceland5_s20", "iceland6_s20", "towers_s20", "lngcold_s20", "operating_s20", "wollastonite_s20", "limesea_s20", "brucite_sea_s20", "biogenic_s20", "standing_s20", "stable20", "target3", "wider_t3")
S20_PREFIX = "steady expected (S20)"  # the 20 % target figure; a cost estimate
S20_RATIO = 0.2
TIMEOUT = 1800  # seconds per script (newmine_s20 has needed 890 on a loaded machine)
KNOWN_STATUSES = ("stops by design", "needs a data file")
STATUS_ORDER = ("failed", "differs", "line endings only", *KNOWN_STATUSES,
                "reproduced", "ran, wrote no CSV")

COMMON = ("route variant evidence_class basis_year gross_cost_usd_per_t net_factor "
          "net_cost_usd_per_net_t lowest_credible_usd_per_net_t durability_class "
          "scale_mt_per_yr_at_that_cost items_included items_missing binding_constraint "
          "source_keys tag").split()
PARSED = ["net_cost_low", "net_cost_high", "lowest_credible_low",
          "scale_low_mt", "scale_high_mt", "measured_or_documented",
          "reading", "reading_reason",
          "superseded_by"]
THRESHOLDS = (5, 10, 20, 50, 100, 200)
# Rows that are not cost estimates: a current cost is a baseline, a floor is not a
# cost, and "if it works" is a design figure that leaves failure out.
NOT_COST = ("baseline", "floor, not a cost", "design if it works, paper", "withdrawn")
# A route outside the study's subject (class "outside subject ..." in its note's
# ratios.csv, for example plant carbon) is never a pass: its rows carry this
# reading and are left out of every listing, like rows that are not costs.
OUTSIDE = "outside subject"
LEFT_OUT = NOT_COST + (OUTSIDE,)
T3_PREFIXES = ("current cost (T3)", "floor (T3)", "if it works (T3)")
READINGS = ("partial cost", "paper case", "stacked best case", "not durable",
            "not air origin", "range end", "not removal") + LEFT_OUT
EXCLUDED = ("partial cost", "not air origin", "not removal") + LEFT_OUT

NUM = r"-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:e[+-]?\d+)?"
RANGE = re.compile(rf"({NUM})(?:\s*(?:-|\u2013|to|-over)\s*({NUM}))?")
INEQ = re.compile(rf"(<=|>=|<|>)\s*({NUM})")


def parse(text):
    """Return (low, high, operator) or None. high is None if open above."""
    t = (text or "").strip()
    t = re.sub(r"\s+\([^()]*\)$", "", t)
    val = lambda s: float(s.replace(",", ""))
    m = INEQ.fullmatch(t)
    if m:
        op, v = m[1], val(m[2])
        return (v, v if op[0] == "<" else None, op)
    m = RANGE.fullmatch(t)
    if m:
        lo = val(m[1])
        hi = val(m[2]) if m[2] else lo
        if "-over" in t:
            hi = None
        if hi is not None and hi < lo:
            return None
        return (lo, hi, "")
    return None


def meets(p, threshold):
    return p is not None and (p[0] < threshold if p[2] == ">" else p[0] <= threshold)


def fmt(v):
    return "" if v is None else f"{v:.10g}"


def at_or_below(row, limit=5):
    """Either cost column is at or below `limit`, including text that starts so."""
    for c in ("net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t"):
        text = (row.get(c) or "").strip()
        p = parse(text)
        if p:
            if meets(p, limit):
                return True
        else:
            m = re.match(rf"(?:<=|<)?\s*({NUM})", text)
            if m and float(m[1].replace(",", "")) <= limit:
                return True
    return False


def apply_flags(merged):
    """Set reading/reading_reason from row_flags.csv; return warnings."""
    warnings = []
    for r in merged:
        r["reading"] = r["reading_reason"] = ""
    path = ROOT / "row_flags.csv"
    if not path.exists():
        return ["row_flags.csv not found"]
    with open(path, newline="", encoding="utf-8-sig") as f:
        for flag in csv.DictReader(f):
            key = tuple((flag.get(c) or "").strip() for c in ("note", "route", "variant"))
            hits = [r for r in merged
                    if (r["note"], r.get("route", "").strip(), r.get("variant", "").strip()) == key]
            if len(hits) > 1:
                hits = [r for r in hits if str(r["row_in_note"]) == flag.get("row_in_note")]
            if len(hits) != 1:
                warnings.append(f"flag matches no row: {' | '.join(key)}")
                continue
            if flag.get("reading") not in READINGS:
                warnings.append(f"unknown reading {flag.get('reading')!r}: {' | '.join(key)}")
            if not at_or_below(hits[0]) and (flag.get("keep_above_5") or "") != "yes":
                warnings.append(f"flag on a row that is not at or below $5: {' | '.join(key)}")
            hits[0]["reading"] = flag.get("reading") or ""
            hits[0]["reading_reason"] = flag.get("reason") or ""
    return warnings


def apply_superseded(merged):
    """Set superseded_by from superseded.csv; return warnings."""
    warnings = []
    for r in merged:
        r["superseded_by"] = ""
    path = ROOT / "superseded.csv"
    if not path.exists():
        return ["superseded.csv not found"]
    with open(path, newline="", encoding="utf-8-sig") as f:
        for e in csv.DictReader(f):
            note, num = (e.get("note") or "").strip(), (e.get("row_in_note") or "").strip()
            text = tuple((e.get(c) or "").strip() for c in ("route", "variant"))
            hits = [r for r in merged if r["note"] == note]
            if any(text):
                hits = [r for r in hits
                        if (r.get("route", "").strip(), r.get("variant", "").strip()) == text]
            if len(hits) > 1 or not any(text):
                hits = [r for r in hits if str(r["row_in_note"]) == num]
            if len(hits) != 1:
                warnings.append(f"superseded entry matches no row: {note} row {num}")
                continue
            by = (e.get("superseded_by") or "").strip()
            if not by or not (ROOT / by).is_dir():
                warnings.append(f"superseded_by is not a folder: {note} row {num}: {by!r}")
            hits[0]["superseded_by"] = by
    return warnings


def s20_ratios(merged):
    """Give each "steady expected (S20)" row its ratio to today's cost in the same
    situation, read from the same note's ratios.csv; return warnings."""
    warnings, cache = [], {}

    def low(text):
        m = re.match(rf"\s*({NUM})", text or "")
        return float(m[1].replace(",", "")) if m else None

    def high(text):
        m = re.match(rf"\s*{NUM}\s*(?:-|\u2013|to)\s*({NUM})", text or "")
        return float(m[1].replace(",", "")) if m else low(text)

    for r in merged:
        variant = r.get("variant", "")
        if r["note"].endswith("_s20") and not variant.startswith(T3_PREFIXES + (S20_PREFIX, "expected (E20)")):
            warnings.append(f"unknown variant in an S20 note: {r['note']} row {r['row_in_note']}")
        # "with pilot gate" rows keep only draws that pass an assumed pilot; their
        # notes took that reading out of figure (c), so they get no ratio
        if not variant.startswith(S20_PREFIX) or "with pilot gate" in variant:
            continue
        if r["reading"] == "withdrawn":
            continue  # its note withdrew the reading: no ratio, never a pass
        if r["reading"] in NOT_COST:
            warnings.append(f"S20 target row flagged as not a cost: {r['note']} row {r['row_in_note']}")
        if r["note"] not in cache:
            path = ROOT / r["note"] / "ratios.csv"
            with open(path, newline="", encoding="utf-8-sig") as f:
                cache[r["note"]] = list(csv.DictReader(f))
        outside = any((q.get("class") or "").startswith(OUTSIDE) for q in cache[r["note"]])
        if outside != (r["reading"] == OUTSIDE):
            warnings.append(f"outside-subject flag and ratios.csv class disagree: {r['note']} row {r['row_in_note']}")
        if outside:
            continue  # no ratio: it cannot be listed against the target
        if r.get("net_cost_usd_per_net_t") == "no net removal":
            continue  # nothing is removed, so there is no cost to compare
        cost = low(r.get("net_cost_usd_per_net_t"))
        scale = low(r.get("scale_mt_per_yr_at_that_cost"))
        hits = [q for q in cache[r["note"]] if cost is not None and low(q.get("steady_expected")) == cost]
        text = r.get("route", "") + " " + variant
        # a design marked "[against ...]" uses another current cost and drops out
        for test in (lambda q: q["place"].split(" (")[0] in text, lambda q: q["design"] in text,
                     lambda q: q["design"].split(" [")[0] in text,
                     lambda q: scale and abs((low(q["net_t_per_year"]) or 0) / 1e6 - scale) <= 0.02 * scale):
            narrowed = [q for q in hits if test(q)]
            hits = narrowed or hits
        found = {(low(q["ratio_steady_expected"]), low(q["current_cost_usd_per_net_t"]), q["place"],
                  high(q["ratio_steady_expected"]), "[research only]" in q["design"]) for q in hits}
        if len({f[:2] for f in found}) != 1:
            warnings.append(f"S20 row has no single ratios.csv row: {r['note']} row {r['row_in_note']}")
            continue
        r["_ratio"], r["_c0"], r["_place"] = sorted(found, key=str)[0][:3]
        r["_ratio_high"] = max(f[3] for f in found)
        r["_research"] = any(f[4] for f in found)
        r["_same"] = (r["_place"].split(" (")[0],
                      {q["design"].split(" [")[0] for q in hits}.pop())
    # The same design at the same site may carry a range in one note and a single
    # figure in another: the range governs.
    rated = [r for r in merged if "_same" in r]
    worst = {}
    for r in rated:
        worst[r["_same"]] = max(worst.get(r["_same"], 0), r["_ratio_high"])
    for r in rated:
        r["_ratio_high"] = worst[r["_same"]]
    return warnings


def is_measured(row):
    ev = (row.get("evidence_class") or "").lower()
    tag = (row.get("tag") or "").strip()
    if re.search(r"assum|no field test|model calibrated", ev):
        return False
    return (tag in ("S", "S/D") or tag.startswith("S (") or bool(re.search(
        r"measured|contract|transaction|actual spending|reported|field data|survey", ev)))


def find_notes():
    notes = {}
    for dirpath, dirs, files in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__" and not d.startswith("."))
        d = Path(dirpath)
        if d == ROOT:
            continue
        scripts = sorted(f for f in files if f.endswith(".py") and f != SELF)
        if scripts or "ledger.csv" in files:
            notes[d.relative_to(ROOT).as_posix()] = scripts
    return dict(sorted(notes.items()))


def first_diff(a, b):
    la, lb = a.split(b"\n"), b.split(b"\n")
    for i in range(max(len(la), len(lb))):
        x = la[i] if i < len(la) else None
        y = lb[i] if i < len(lb) else None
        if x != y:
            show = lambda s: "<no line>" if s is None else s.decode("utf-8", "replace")[:160]
            return f"line {i + 1}: committed {show(x)!r} / regenerated {show(y)!r}"
    return "bytes differ"


def load_known_stops(notes):
    """Read known_stops.csv; return (entries, warnings)."""
    path = ROOT / "known_stops.csv"
    if not path.exists():
        return [], []
    entries, warnings = [], []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for e in csv.DictReader(f):
            e = {k: (v or "").strip() for k, v in e.items() if k is not None}
            name = f"{e.get('note')}/{e.get('script')}"
            if e.get("script") not in notes.get(e.get("note"), []):
                warnings.append(f"known stop matches no script: {name}")
            elif e.get("status") not in KNOWN_STATUSES or not e.get("message_contains"):
                warnings.append(f"known stop ignored (bad status or empty message): {name}")
            else:
                entries.append(e)
    return entries, warnings


def reproduce(note, script, stops):
    """Return (status, detail, number of CSVs rewritten)."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "routes"
        try:
            shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns("__pycache__", ".*"))
            for p in work.rglob("*.csv"):
                # old modification time marks "not yet rewritten"; the access time
                # stays current so a temporary-file cleaner leaves the copy alone
                os.utime(p, (time.time(), 0))
        except (OSError, shutil.Error) as e:
            return "failed", f"copy failed (folder changing?): {str(e)[:160]}", 0
        try:
            run = subprocess.run([sys.executable, "-B", script], cwd=work / note,
                                 capture_output=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return "failed", f"timed out after {TIMEOUT} s", 0
        output = (run.stdout + run.stderr).decode("utf-8", "replace")
        stop = next((e for e in stops
                     if e["note"] == note and e["script"] == script
                     and e.get("exit_code") == str(run.returncode)
                     and e["message_contains"] in output), None)
        if run.returncode != 0 and not stop:
            err = run.stderr.decode("utf-8", "replace").strip().splitlines()
            return "failed", err[-1] if err else f"exit {run.returncode}", 0
        written = sorted(p for p in work.rglob("*.csv") if p.stat().st_mtime > 1)
        problems, endings = [], []
        for p in written:
            rel = p.relative_to(work)
            orig = ROOT / rel
            if not orig.exists():
                problems.append(f"{rel}: not committed")
                continue
            a, b = orig.read_bytes(), p.read_bytes()
            if a == b:
                continue
            norm = lambda x: x.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            if norm(a) == norm(b):
                endings.append(str(rel))
            else:
                problems.append(f"{rel}: {first_diff(norm(a), norm(b))}")
        if problems:
            return "differs", "; ".join(problems), len(written)
        if endings:
            return "line endings only", ", ".join(endings), len(written)
        if stop:
            return stop["status"], stop.get("reason", ""), len(written)
        if not written:
            return "ran, wrote no CSV", "exit 0; nothing to compare", 0
        return "reproduced", "", len(written)


def write(name, header, rows):
    with open(ROOT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n", restval="")
        w.writeheader()
        w.writerows(rows)


def main():
    notes = find_notes()
    print(f"{len(notes)} note folders")

    status, failed = {}, False
    stops, stop_warnings = load_known_stops(notes)
    # Summaries of other notes run last. Every script runs in its own copy of the
    # committed tree, so a summary that lags an input shows as `differs` in any order.
    order = sorted(notes, key=lambda n: RUN_LAST.index(n) + 1 if n in RUN_LAST else 0)
    for note in order:
        scripts = notes[note]
        results = []
        for script in scripts:
            st, detail, n = reproduce(note, script, stops)
            results.append(st)
            failed |= st == "failed"
            print(f"  {st:10s} {note}/{script} ({n} CSVs rewritten) {detail}")
        status[note] = next((s for s in STATUS_ORDER if s in results), "no script")

    merged, extras, unparsed, problems, no_ledger = [], [], [], [], []
    for note in notes:
        path = ROOT / note / "ledger.csv"
        if not path.exists():
            no_ledger.append(note)
            continue
        try:
            with open(path, newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                header = reader.fieldnames or []
                rows = list(reader)
        except (OSError, UnicodeError, csv.Error) as e:
            problems.append(f"{note}: ledger.csv unreadable: {e}")
            continue
        missing = [c for c in COMMON if c not in header]
        extra = [c for c in header if c not in COMMON]
        if missing or extra:
            problems.append(f"{note}: missing {missing}, extra {extra}")
        extras += [c for c in extra if c not in extras and c not in ["note", "row_in_note"] + PARSED]
        for i, raw in enumerate(rows, 1):
            if None in raw:
                problems.append(f"{note} row {i}: more cells than header")
            row = {k: (v or "") for k, v in raw.items() if k is not None}
            p = {c: parse(row.get(c)) for c in
                 ("net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t",
                  "scale_mt_per_yr_at_that_cost")}
            for c, v in p.items():
                if v is None and row.get(c, "").strip():
                    unparsed.append((note, i, c, row[c]))
            cost, low, scale = p.values()
            if scale and scale[2].startswith("<"):
                unparsed.append((note, i, "scale_mt_per_yr_at_that_cost",
                                 row["scale_mt_per_yr_at_that_cost"]))
                scale = None
            row.update(note=note, row_in_note=i,
                       net_cost_low=fmt(cost and cost[0]), net_cost_high=fmt(cost and cost[1]),
                       lowest_credible_low=fmt(low and low[0]),
                       scale_low_mt=fmt(scale and scale[0]), scale_high_mt=fmt(scale and scale[1]),
                       measured_or_documented="yes" if is_measured(row) else "no")
            row["_cost"], row["_low"], row["_scale"] = cost, low, scale
            merged.append(row)

    warnings = stop_warnings + apply_flags(merged) + apply_superseded(merged)
    warnings += s20_ratios(merged)
    header = ["note", "row_in_note"] + COMMON + extras + PARSED
    write("ledger.csv", header, [{k: r.get(k, "") for k in header} for r in merged])

    summary = []
    for note in notes:
        rs = [r for r in merged if r["note"] == note]
        est = [r for r in rs if r["reading"] not in LEFT_OUT]
        costs = [r["_cost"][0] for r in est if r["_cost"]]
        lows = [r["_low"][0] for r in est if r["_low"]]
        uniq = lambda c: "; ".join(sorted({r.get(c, "").strip() for r in rs} - {""}))
        summary.append({
            "note": note, "ledger_rows": len(rs),
            "rows_with_parsed_net_cost": len(costs),
            "lowest_net_cost_usd_per_net_t": fmt(min(costs, default=None)),
            "median_net_cost_usd_per_net_t": fmt(statistics.median(costs) if costs else None),
            "lowest_lowest_credible_usd_per_net_t": fmt(min(lows, default=None)),
            "rows_net_cost_le_5": sum(meets(r["_cost"], 5) for r in est),
            "rows_lowest_credible_le_5": sum(meets(r["_low"], 5) for r in est),
            "durability_classes": uniq("durability_class"),
            "basis_years": uniq("basis_year"),
            "rows_le_5_unflagged": sum(at_or_below(r) and not r["reading"] for r in est),
            "reproduction": status[note]})
        cur = [r for r in est if not r["superseded_by"]]
        summary[-1].update({
            "rows_current": sum(not r["superseded_by"] for r in rs),
            "lowest_net_cost_current": fmt(min((r["_cost"][0] for r in cur if r["_cost"]), default=None)),
            "lowest_lowest_credible_current": fmt(min((r["_low"][0] for r in cur if r["_low"]), default=None)),
            "rows_net_cost_le_5_current": sum(meets(r["_cost"], 5) for r in cur),
            "rows_lowest_credible_le_5_current": sum(meets(r["_low"], 5) for r in cur)})
    if summary:
        write("summary.csv", list(summary[0]), summary)

    subsets = (
        ("all", lambda r: True),
        ("durability_A", lambda r: re.fullmatch(r"A(\s*\[A\])?", r.get("durability_class", "").strip())),
        ("measured_or_documented", lambda r: r["measured_or_documented"] == "yes"),
    )
    frontier, totals = [], {}
    for basis, name, keep in [(b, n, k) for b in ("as written", "current") for n, k in subsets]:
        for t in THRESHOLDS:
            best = {}
            for r in merged:
                if basis == "current" and r["superseded_by"]:
                    continue
                if r["reading"] in EXCLUDED or not (
                        r["_scale"] and meets(r["_cost"], t) and keep(r)):
                    continue
                key = (r["note"], r.get("route", ""))
                rank = (r["_cost"][0], r["_scale"][0], r["row_in_note"])
                if key not in best or rank < best[key][0]:
                    best[key] = (rank, r)
            chosen = sorted(best.values(), key=lambda x: (x[0], x[1]["note"]))
            total = 0.0
            for n, (rank, r) in enumerate(chosen, 1):
                total += rank[1]
                frontier.append({
                    "rows_basis": basis, "superseded_by": r["superseded_by"],
                    "subset": name, "threshold_usd_per_net_t": t, "order": n,
                    "note": r["note"], "row_in_note": r["row_in_note"],
                    "route": r.get("route", ""), "variant": r.get("variant", ""),
                    "net_cost_low": fmt(rank[0]), "scale_low_mt": fmt(rank[1]),
                    "cumulative_scale_mt_per_yr": fmt(total),
                    "durability_class": r.get("durability_class", ""),
                    "evidence_class": r.get("evidence_class", ""),
                    "reading": r["reading"]})
            if not chosen:
                frontier.append({"rows_basis": basis, "subset": name, "threshold_usd_per_net_t": t, "order": 0,
                                 "cumulative_scale_mt_per_yr": "0"})
            totals[basis, name, t] = (total, len(chosen))
    # The 20 % target is a ratio, which no dollar threshold expresses. It is listed
    # separately: threshold_usd_per_net_t is empty and ratio_threshold is filled.
    for basis, name, keep in [(b, n, k) for b in ("as written", "current") for n, k in subsets]:
        best = {}
        for r in merged:
            if basis == "current" and r["superseded_by"]:
                continue
            if r.get("_ratio") is None or r["_ratio"] > S20_RATIO or r["reading"] in EXCLUDED \
                    or not (r["_scale"] and keep(r)):
                continue
            key = (r["note"], r["_place"])
            rank = (r["_ratio_high"] > S20_RATIO, r["_ratio"], r["_cost"][0], r["row_in_note"])
            if key not in best or rank < best[key][0]:
                best[key] = (rank, r)
        total = 0.0
        chosen = sorted(best.values(), key=lambda x: (x[0], x[1]["note"]))
        for n, (rank, r) in enumerate(chosen, 1):
            full = r["_ratio_high"] <= S20_RATIO and not r["_research"]
            total += r["_scale"][0] if full else 0  # only a full pass adds
            if r["_ratio_high"] > S20_RATIO:
                verdict, remark = "low end only", ("Meets 20 % at the low end of its range only; "
                                                   "does not meet the target.")
            elif r["_research"]:
                verdict, remark = "research only", ("At or below 20 %, but research only: not "
                                                    "permitted beyond research; not a pass.")
            else:
                verdict, remark = "yes", "Meets 20 % over its whole range."
            remark = "Target figure: expected cost in a stable state. " + remark
            frontier.append({
                "meets_20pct": verdict, "ratio_high": fmt(r["_ratio_high"]),
                "target_note": remark,
                "rows_basis": basis, "superseded_by": r["superseded_by"], "subset": name, "order": n,
                "note": r["note"], "row_in_note": r["row_in_note"], "route": r.get("route", ""),
                "variant": r.get("variant", ""), "net_cost_low": fmt(r["_cost"][0]),
                "scale_low_mt": fmt(r["_scale"][0]), "cumulative_scale_mt_per_yr": fmt(total),
                "durability_class": r.get("durability_class", ""),
                "evidence_class": r.get("evidence_class", ""), "reading": r["reading"],
                "ratio_threshold": fmt(S20_RATIO), "current_cost_usd_per_net_t": fmt(r["_c0"]),
                "ratio_to_current": fmt(r["_ratio"])})
        if not chosen:
            frontier.append({"rows_basis": basis, "subset": name, "order": 0,
                             "cumulative_scale_mt_per_yr": "0", "ratio_threshold": fmt(S20_RATIO)})
    write("ledger_thresholds.csv", ["rows_basis", "subset", "threshold_usd_per_net_t", "order", "note", "row_in_note",
                           "route", "variant", "net_cost_low", "scale_low_mt",
                           "cumulative_scale_mt_per_yr", "durability_class", "evidence_class",
                           "reading", "superseded_by", "ratio_threshold",
                           "current_cost_usd_per_net_t", "ratio_to_current", "ratio_high",
                           "meets_20pct", "target_note"],
          frontier)

    print(f"\n{len(merged)} merged ledger rows")
    print(f"No ledger.csv, so nothing to merge (not an error): {', '.join(no_ledger) or 'none'}")
    print("Column problems:" if problems else "Column problems: none")
    for p in problems:
        print("  " + p)
    print(f"Unparsed non-empty cells (treated as missing): {len(unparsed)}")
    for note, i, c, text in unparsed:
        print(f"  {note} row {i} {c}: {text!r}")
    for r in merged:
        if r.get("variant", "").startswith(T3_PREFIXES) and r["reading"] not in LEFT_OUT:
            warnings.append(f"T3 row without a not-a-cost flag: {r['note']} row {r['row_in_note']}")
    estimates = [r for r in merged if r["reading"] not in LEFT_OUT]
    print(f"Rows flagged as not a cost estimate (left out of the listings): {len(merged) - len(estimates)}")
    print("Rows at or below $5 (net cost or lowest credible):")
    for r in estimates:
        if at_or_below(r):
            print(f"  {r['note']} row {r['row_in_note']}: net {r.get('net_cost_usd_per_net_t') or '-'}"
                  f" / low {r.get('lowest_credible_usd_per_net_t') or '-'}"
                  f" | {r['reading'] or 'NO FLAG'} | {r.get('variant', '')}")
    unflagged = sum(at_or_below(r) and not r["reading"] for r in estimates)
    if unflagged:
        warnings.append(f"{unflagged} rows at or below $5 carry no flag")
    for limit in (5, 10):
        for basis, rs in (("as written", estimates),
                          ("current", [r for r in estimates if not r["superseded_by"]])):
            low = [r for r in rs if at_or_below(r, limit)]
            by = {}
            for r in low:
                by[r["reading"] or "no flag"] = by.get(r["reading"] or "no flag", 0) + 1
            print(f"Rows at or below ${limit}, {basis}: {len(low)} {by}")
    print("Current rows at or below $10 with no flag:")
    for r in estimates:
        if at_or_below(r, 10) and not r["superseded_by"] and not r["reading"]:
            print(f"  {r['note']} row {r['row_in_note']}: net {r.get('net_cost_usd_per_net_t') or '-'}"
                  f" / low {r.get('lowest_credible_usd_per_net_t') or '-'} | {r.get('variant', '')}")
    for w in warnings:
        print("WARNING: " + w)
    counts = {}
    for note, scripts in notes.items():
        counts[status[note]] = counts.get(status[note], 0) + 1
    print(f"Notes by reproduction status: {counts}; ledgers merged: "
          f"{len({r['note'] for r in merged})}; rows: {len(merged)}")
    print("Mechanical threshold listing, Mt CO2/yr (rows); NOT a supply estimate:")
    for basis in ("as written", "current"):
        for name, _ in subsets:
            print(f"  {basis}, {name}: " + ", ".join(
                f"<=${t}: {totals[basis, name, t][0]:.6g} ({totals[basis, name, t][1]})"
                for t in THRESHOLDS))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
