"""Programmatic cross-batch inventory and deduplication checker for OSS audits.

Scans:
  - projects/grid-computation/oss-audits/patches/*.patch (Batch 1)
  - projects/grid-computation/oss-audits-2/patches/*.patch (Batch 2)
  - projects/grid-computation/oss-audits-3/*/patches/*.patch (Batch 3, incl.
    any future flagship-grid-deep / flagship-pv-thermal-deep subdirs once populated)

Reports:
  - Total patches / reproducers per batch and subdir
  - Every source file path touched by >1 patch across ALL batches/subdirs
  - Exact hunk line-range overlaps on shared (repo, file) pairs (separating
    true duplicate bugs from disjoint bugs in the same file)
  - Repo-level overlap across batches (same repository audited in >1 subdir)

Read-only: never modifies any audit files or external repositories.
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Explicit prefix/stem -> canonical GitHub repo mapping for every audited bug ID.
# Extend this map when new flagship deep audits land.
REPO_MAP: dict[str, str] = {
    # Batch 1
    "pypsa_": "PyPSA/PyPSA",
    "pandapower_": "e2nIEE/pandapower",
    "pvlib_": "pvlib/pvlib-python",
    "oemof_": "oemof/oemof-solph",
    "pandapipes_": "e2nIEE/pandapipes",
    "atlite_": "PyPSA/atlite",
    "ochre_": "NatLabRockies/OCHRE",
    # Batch 2
    "linopy_": "PyPSA/linopy",
    "tespy_": "oemof/tespy",
    "calliope_": "calliope-project/calliope",
    "rdtools_": "NatLabRockies/rdtools",
    "floris_": "NatLabRockies/floris",
    # Batch 3 — climate-iam
    "fair_": "OMS-NetZero/FAIR",
    "pyam_": "IAMconsortium/pyam",
    "tsam_": "FZJ-IEK3-VSA/tsam",
    "emaps_": "electricitymaps/electricitymaps-contrib",
    # Batch 3 — renewables-bat
    "wpl_": "wind-python/windpowerlib",
    "foxes_": "FraunhoferIWES/foxes",
    "dem_": "oemof/oemof-demand",
    "therm_": "oemof/oemof-thermal",
    # Batch 3 — grid-systems
    "fine_": "FZJ-IEK3-VSA/FINE",
    "dhnx_": "oemof/dhnx",
    "urbs_": "tum-ens/urbs",
    "veragrid_": "SanPen/VeraGrid",
    # Batch 3 — natlab-hybrids
    "blast_": "NatLabRockies/BLAST-Lite",
    "hopp_": "NatLabRockies/HOPP",
    "flasc_": "NatLabRockies/flasc",
    "sf_": "pvlib/solarfactors",
    # Batch 3 — emissions-tools
    "primap_": "primap-community/primap2",
    "oscm_": "openscm/openscm-units",
    "temoa_": "TemoaProject/temoa",
    "nom_": "IAMconsortium/nomenclature",
    # Batch 3 — grid-data-ops
    "egret_": "grid-parity-exchange/Egret",
    "switch_": "switch-model/switch",
    "otoole_": "OSeMOSYS/otoole",
    "gridstatus_": "gridstatus/gridstatus",
    # Batch 3 — grid-flex-data
    "ENTSOE-": "fboerman/entsoe-py",
    "PGM-": "PowerGridModel/power-grid-model",
    "XCLIM-": "Ouranosinc/xclim",
    "CL-": "citylearn-project/CityLearn",
    # Batch 3 — climate-indices
    "SCMDATA-": "openscm/scmdata",
    "PVAN-": "pvlib/pvanalytics",
    "BVF-": "NatLabRockies/bifacialvf",
    # Batch 3 — macro-energy
    "ppm_": "PyPSA/powerplantmatching",
    "prescient_": "grid-parity-exchange/Prescient",
    "powersimdata_": "Breakthrough-Energy/PowerSimData",
    "pypower_": "rwl/PYPOWER",
    # Batch 3 — pv-wind-oa
    "OPENOA-": "NatLabRockies/OpenOA",
    "PVDEG-": "NatLabRockies/PVDegradationTools",
    "BRAD-": "NatLabRockies/bifacial_radiance",
    "SDT-": "NatLabRockies/solar-data-tools",
    # Batch 3 — risk-iam-storage
    "CYDETS-": "oemof/cydets",
    "DEMAND-": "oemof/oemof-demand",
    "CLIMADA-": "CLIMADA-project/climada_python",
    "IXMP4-": "iiasa/ixmp4",
    # Batch 3 — flagship-grid-deep & pypsaeur-sector-heat
    "PYPSAEUR-": "PyPSA/pypsa-eur",
    "PYPSA-": "PyPSA/PyPSA",
    "PP-": "e2nIEE/pandapower",
    # Batch 3 — flagship-pv-thermal-deep, flagship-core-deep & bonus-fixes
    "OEMOF-": "oemof/oemof-solph",
    "PANDAPIPES-": "e2nIEE/pandapipes",
    "PVLIB-": "pvlib/pvlib-python",
    "FLORIS-": "NatLabRockies/floris",
    "EGRET-": "grid-parity-exchange/Egret",
    # Batch 3 — flagship-buildings-thermal-deep
    "OCHRE-": "NatLabRockies/OCHRE",
    "ATLITE-": "PyPSA/atlite",
    "TESPY-": "oemof/tespy",
    "CALLIOPE-": "calliope-project/calliope",
    # Batch 3 — flagship-opt-pv-deep
    "LINOPY-": "PyPSA/linopy",
    "RDTOOLS-": "NatLabRockies/rdtools",
    "FINE-": "FZJ-IEK3-VSA/FINE",
    "DHNX-": "oemof/dhnx",
}

DIFF_HEADER_RE = re.compile(r"^diff --git a/(.+?) b/(.+)$")
HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def infer_repo(bug_id: str) -> str:
    for prefix, repo in sorted(REPO_MAP.items(), key=lambda kv: -len(kv[0])):
        if bug_id.startswith(prefix):
            return repo
    return f"UNKNOWN({bug_id})"


def is_test_path(path: str) -> bool:
    parts = [p.lower() for p in Path(path).parts]
    name = parts[-1]
    return (
        "tests" in parts
        or "test" in parts
        or name.startswith("test_")
        or name.endswith("_test.py")
    )


def parse_patch(patch_path: Path) -> dict:
    text = patch_path.read_text(encoding="utf-8", errors="replace")
    cur_file: str | None = None
    hunks: list[tuple[str, int, int]] = []
    for line in text.splitlines():
        if line.startswith("diff --git "):
            m = DIFF_HEADER_RE.match(line)
            cur_file = m.group(2) if m else None
        elif line.startswith("+++ b/"):
            cur_file = line[6:].strip()
        elif line.startswith("@@ "):
            m = HUNK_RE.match(line)
            if m and cur_file:
                start = int(m.group(1))
                count = int(m.group(2) or "1")
                end = start + max(count - 1, 0)
                hunks.append((cur_file, start, end))
    src_hunks = [h for h in hunks if not is_test_path(h[0])]
    test_hunks = [h for h in hunks if is_test_path(h[0])]
    return {
        "src_files": sorted({h[0] for h in src_hunks}),
        "test_files": sorted({h[0] for h in test_hunks}),
        "src_hunks": src_hunks,
        "test_hunks": test_hunks,
    }


def ranges_overlap(r1: tuple[int, int], r2: tuple[int, int]) -> bool:
    return max(r1[0], r2[0]) <= min(r1[1], r2[1])


def collect_records() -> tuple[list[dict], dict[str, dict]]:
    records: list[dict] = []
    summary: dict[str, dict] = {}

    for batch, rel in [("batch1", "oss-audits"), ("batch2", "oss-audits-2")]:
        d = ROOT / rel
        patches = sorted((d / "patches").glob("*.patch"))
        repros = sorted(d.glob("repro_*.py"))
        summary[rel] = {"batch": batch, "patches": len(patches), "repros": len(repros)}
        for p in patches:
            parsed = parse_patch(p)
            records.append(
                {
                    "batch": batch,
                    "subdir": rel,
                    "bug_id": p.stem,
                    "repo": infer_repo(p.stem),
                    "patch_path": str(p.relative_to(ROOT)),
                    **parsed,
                }
            )

    b3 = ROOT / "oss-audits-3"
    for sub in sorted(b3.iterdir()):
        if not sub.is_dir() or sub.name == "__pycache__" or sub.name.startswith("impact_benchmarks"):
            continue
        pdir = sub / "patches"
        rdir = sub / "repros"
        patches = sorted(pdir.glob("*.patch")) if pdir.is_dir() else []
        repros = sorted(rdir.glob("*.py")) if rdir.is_dir() else []
        label = f"oss-audits-3/{sub.name}"
        summary[label] = {
            "batch": "batch3",
            "patches": len(patches),
            "repros": len(repros),
            "complete": (sub / "README.md").is_file() and len(patches) > 0,
        }
        for p in patches:
            parsed = parse_patch(p)
            records.append(
                {
                    "batch": "batch3",
                    "subdir": label,
                    "bug_id": p.stem,
                    "repo": infer_repo(p.stem),
                    "patch_path": str(p.relative_to(ROOT)),
                    **parsed,
                }
            )

    return records, summary


def main() -> int:
    records, summary = collect_records()
    as_json = "--json" in sys.argv

    unknown = [r for r in records if r["repo"].startswith("UNKNOWN(")]
    by_repo_file: dict[tuple[str, str], list[dict]] = defaultdict(list)
    by_repo_subdirs: dict[str, set[str]] = defaultdict(set)
    by_repo_count: dict[str, int] = defaultdict(int)

    for r in records:
        by_repo_subdirs[r["repo"]].add(r["subdir"])
        by_repo_count[r["repo"]] += 1
        for sf in r["src_files"]:
            by_repo_file[(r["repo"], sf)].append(r)

    multi_subdir_repos = {
        repo: sorted(subs) for repo, subs in sorted(by_repo_subdirs.items()) if len(subs) > 1
    }

    shared_src_files: list[dict] = []
    overlapping_hunks: list[dict] = []
    cross_subdir_overlaps: list[dict] = []

    for (repo, sf), items in sorted(by_repo_file.items()):
        if len(items) < 2:
            continue
        entries = []
        for it in items:
            rngs = [(s, e) for f, s, e in it["src_hunks"] if f == sf]
            entries.append({"subdir": it["subdir"], "bug_id": it["bug_id"], "ranges": rngs})
        shared_src_files.append({"repo": repo, "file": sf, "entries": entries})

        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]
                ra = [(s, e) for f, s, e in a["src_hunks"] if f == sf]
                rb = [(s, e) for f, s, e in b["src_hunks"] if f == sf]
                hit = [(x, y) for x in ra for y in rb if ranges_overlap(x, y)]
                if hit:
                    rec = {
                        "repo": repo,
                        "file": sf,
                        "a": f"{a['subdir']}/{a['bug_id']}",
                        "b": f"{b['subdir']}/{b['bug_id']}",
                        "overlapping_ranges": hit,
                        "cross_subdir": a["subdir"] != b["subdir"],
                    }
                    overlapping_hunks.append(rec)
                    if a["subdir"] != b["subdir"]:
                        cross_subdir_overlaps.append(rec)

    payload = {
        "total_patches": len(records),
        "unique_repos": len(by_repo_count),
        "unknown_ids": [r["bug_id"] for r in unknown],
        "summary": summary,
        "repo_counts": dict(sorted(by_repo_count.items())),
        "multi_subdir_repos": multi_subdir_repos,
        "shared_src_files": shared_src_files,
        "overlapping_hunks": overlapping_hunks,
        "cross_subdir_overlaps": cross_subdir_overlaps,
    }

    if as_json:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Total patches: {payload['total_patches']} across {payload['unique_repos']} unique repos")
    if unknown:
        print("WARNING unknown bug prefixes:", payload["unknown_ids"])
    print("\n=== Subdir inventory ===")
    for name, info in summary.items():
        flag = ""
        if info["batch"] == "batch3" and not info.get("complete", False):
            flag = " [in-flight / empty]"
        print(f"  {name:40s} patches={info['patches']:3d} repros={info['repros']:3d}{flag}")

    print("\n=== Repos audited in >1 subdir ===")
    if not multi_subdir_repos:
        print("  (none)")
    for repo, subs in multi_subdir_repos.items():
        print(f"  {repo}: {subs}")

    print(f"\n=== Shared (repo, source_file) pairs ({len(shared_src_files)}) ===")
    for item in shared_src_files:
        print(f"  {item['repo']} :: {item['file']}")
        for e in item["entries"]:
            print(f"    - {e['subdir']} / {e['bug_id']}  {e['ranges']}")

    print(f"\n=== Overlapping source-file hunks ({len(overlapping_hunks)}) ===")
    for ov in overlapping_hunks:
        tag = " [CROSS-SUBDIR DUPLICATE CANDIDATE!]" if ov["cross_subdir"] else " [same-subdir adjacent/overlap]"
        print(f"  {ov['repo']} :: {ov['file']}{tag}")
        print(f"    {ov['a']}  vs  {ov['b']}  ranges={ov['overlapping_ranges']}")

    print(f"\nCross-subdir hunk overlaps: {len(cross_subdir_overlaps)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
