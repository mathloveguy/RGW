#!/usr/bin/env python3
"""Read-only policy-compliance checker for local Batch 3 PR/issue drafts.

Scans workspace/agy/oss_3/*/pr_drafts/*.md and reports metadata-only compliance
flags (zero raw draft prose emitted, zero modifications to any files, zero
external network calls).

Usage:
    python3 projects/grid-computation/oss-audits-3/check_pr_drafts.py
    python3 projects/grid-computation/oss-audits-3/check_pr_drafts.py --json
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DRAFT_ROOT = ROOT / "workspace" / "agy" / "oss_3"

# Complete prefix -> canonical GitHub repo slug across all 17 Batch 3 dirs.
REPO_MAP: dict[str, str] = {
    # climate-iam
    "fair_": "OMS-NetZero/FAIR",
    "pyam_": "IAMconsortium/pyam",
    "tsam_": "FZJ-IEK3-VSA/tsam",
    "emaps_": "electricitymaps/electricitymaps-contrib",
    # renewables-bat
    "wpl_": "wind-python/windpowerlib",
    "foxes_": "FraunhoferIWES/foxes",
    "dem_": "oemof/oemof-demand",
    "therm_": "oemof/oemof-thermal",
    # grid-systems
    "fine_": "FZJ-IEK3-VSA/FINE",
    "dhnx_": "oemof/dhnx",
    "urbs_": "tum-ens/urbs",
    "veragrid_": "SanPen/VeraGrid",
    # natlab-hybrids
    "blast_": "NatLabRockies/BLAST-Lite",
    "hopp_": "NatLabRockies/HOPP",
    "flasc_": "NatLabRockies/flasc",
    "sf_": "pvlib/solarfactors",
    # emissions-tools
    "primap_": "primap-community/primap2",
    "oscm_": "openscm/openscm-units",
    "temoa_": "TemoaProject/temoa",
    "nom_": "IAMconsortium/nomenclature",
    # grid-data-ops
    "egret_": "grid-parity-exchange/Egret",
    "switch_": "switch-model/switch",
    "otoole_": "OSeMOSYS/otoole",
    "gridstatus_": "gridstatus/gridstatus",
    # grid-flex-data
    "ENTSOE-": "fboerman/entsoe-py",
    "PGM-": "PowerGridModel/power-grid-model",
    "XCLIM-": "Ouranosinc/xclim",
    "CL-": "citylearn-project/CityLearn",
    # climate-indices
    "SCMDATA-": "openscm/scmdata",
    "PVAN-": "pvlib/pvanalytics",
    "BVF-": "NatLabRockies/bifacialvf",
    # macro-energy
    "ppm_": "PyPSA/powerplantmatching",
    "prescient_": "grid-parity-exchange/Prescient",
    "powersimdata_": "Breakthrough-Energy/PowerSimData",
    "pypower_": "rwl/PYPOWER",
    # pv-wind-oa
    "OPENOA-": "NatLabRockies/OpenOA",
    "PVDEG-": "NatLabRockies/PVDegradationTools",
    "BRAD-": "NatLabRockies/bifacial_radiance",
    "SDT-": "NatLabRockies/solar-data-tools",
    # risk-iam-storage
    "CYDETS-": "oemof/cydets",
    "DEMAND-": "oemof/oemof-demand",
    "CLIMADA-": "CLIMADA-project/climada_python",
    "IXMP4-": "iiasa/ixmp4",
    # flagship-grid-deep
    "PYPSAEUR-": "PyPSA/pypsa-eur",
    "PYPSA-": "PyPSA/PyPSA",
    "PP-": "e2nIEE/pandapower",
    # flagship-pv-thermal-deep
    "OEMOF-": "oemof/oemof-solph",
    "PANDAPIPES-": "e2nIEE/pandapipes",
    "PVLIB-": "pvlib/pvlib-python",
    "FLORIS-": "NatLabRockies/floris",
    # flagship-bt-deep
    "OCHRE-": "NatLabRockies/OCHRE",
    "ATLITE-": "PyPSA/atlite",
    "TESPY-": "oemof/tespy",
    "CALLIOPE-": "calliope-project/calliope",
    # flagship-core-deep & bonus-fixes
    "EGRET-": "grid-parity-exchange/Egret",
    # flagship-opt-pv-deep
    "LINOPY-": "PyPSA/linopy",
    "RDTOOLS-": "NatLabRockies/rdtools",
    "FINE-": "FZJ-IEK3-VSA/FINE",
    "DHNX-": "oemof/dhnx",
}

# Policy & branch metadata grounded in Batch 1-3 READMEs / FRESHNESS_AND_DEDUP.md.
REPO_RULES: dict[str, dict] = {
    "PyPSA/PyPSA": {"class": "strict_ai", "target": "master", "gate": "Open PR #2287 strict AI rules + vouching (#2186); human-written description"},
    "PyPSA/pypsa-eur": {"class": "strict_ai", "target": "master", "gate": "doc/contributing.md:65-87 bans automated PRs; human-written + doc/release_notes.md bullet"},
    "PyPSA/atlite": {"class": "strict_ai", "target": "master", "gate": "docs/contributing/ai.md (#567) bans automated PRs; human-written description"},
    "PyPSA/powerplantmatching": {"class": "strict_ai", "target": "master", "gate": "docs/ai.md bans automated PRs; human-written, MIT consent, release notes"},
    "PyPSA/linopy": {"class": "strict_ai", "target": "master", "gate": "AGENTS.md: '> [!NOTE]' AI banner + '<details>' logs + human replies"},
    "FZJ-IEK3-VSA/tsam": {"class": "strict_ai", "target": "develop", "gate": "AGENTS.md: AI note banner + human-written intent + no agent review replies; 7 golden CSV diffs"},
    "Ouranosinc/xclim": {"class": "strict_ai", "target": "main", "gate": "AI_POLICY.md/AGENTS.md: human-drafted PR text, Assisted-by trailer, no AI edits to CI/docs/dotfiles"},
    "CLIMADA-project/climada_python": {"class": "strict_ai", "target": "develop", "gate": "AI_POLICY.md (#1342): zero LLM co-author tags; full GIS CI pending"},
    "fboerman/entsoe-py": {"class": "strict_ai", "target": "master", "gate": "CONTRIBUTING.md: no AI walls of text; prohibits offline tests (fold into live tests)"},
    "pvlib/pvlib-python": {"class": "strict_ai", "target": "main", "issue_first": True, "gate": "AGENTS.md: 4-line zero-heading issue first; await invite before PR"},
    "SanPen/VeraGrid": {"class": "conditional", "target": "devel", "issue_first": True, "gate": "Issue first; rebase onto devel"},
    "TemoaProject/temoa": {"class": "conditional", "target": "unstable", "issue_first": True, "gate": "Issue first for significant changes; Conventional Commits, ruff, mypy; target unstable"},
    "IAMconsortium/nomenclature": {"class": "conditional", "target": "main", "gate": "Check open issue #628 (LLM guidelines) before PR"},
    "PowerGridModel/power-grid-model": {"class": "conditional", "target": "main", "dco": True, "gate": "DCO sign-off (git commit -s); --cov-fail-under=95"},
    "citylearn-project/CityLearn": {"class": "t3_latent", "target": "master", "dco": True, "gate": "DCO (git commit -s); no assistant paths/logs; latent (0 callers today)"},
    "NatLabRockies/solar-data-tools": {"class": "permissive", "target": "main", "gate": "ruff==0.9.6 gate"},
    "iiasa/ixmp4": {"class": "permissive", "target": "main", "gate": "Full DB/API pytest not yet run (SQLAlchemy/psycopg/litestar)"},
    "NatLabRockies/bifacialvf": {"class": "permissive", "target": "main", "gate": "BVF-02 golden fixture TRACKED_ENDTOEND_GTIFRONT update needs sign-off"},
    "FZJ-IEK3-VSA/FINE": {"class": "permissive", "target": "develop", "gate": "FINE-07 test_ramping_constraints.py + FINE-09 test_etl_NPV golden updates"},
    "e2nIEE/pandapower": {"class": "permissive", "target": "develop", "gate": "Target develop; changelog under [upcoming release]; Google docstrings"},
    "e2nIEE/pandapipes": {"class": "permissive", "target": "develop", "gate": "Target develop"},
    "oemof/oemof-solph": {"class": "permissive", "target": "dev", "gate": "Target dev"},
    "oemof/tespy": {"class": "permissive", "target": "dev", "gate": "Target dev; docs/whats_new/* entry"},
    "oemof/dhnx": {"class": "permissive", "target": "dev", "gate": "Target dev; pre-existing example_01/_02 caveats"},
    "oemof/oemof-demand": {"class": "permissive", "target": "dev", "gate": "Target dev; skip DEM-01 (use DEMAND-01); tox check"},
    "NatLabRockies/OCHRE": {"class": "permissive", "target": "dev", "gate": "Target active dev branch (default HEAD is main); link issue"},
    "NatLabRockies/OpenOA": {"class": "permissive", "target": "develop", "gate": "Target develop"},
    "electricitymaps/electricitymaps-contrib": {"class": "permissive", "target": "master", "gate": "AGENTS.md public-visibility hygiene; AGPL-3.0"},
    "wind-python/windpowerlib": {"class": "t3_inactive", "target": "dev", "gate": "Inactive >2.8 yr"},
    "oemof/oemof-thermal": {"class": "t3_inactive", "target": "dev", "gate": "Inactive >1.5 yr"},
    "switch-model/switch": {"class": "t3_inactive", "target": "master", "gate": "Inactive >1.4 yr; solver check"},
    "OSeMOSYS/otoole": {"class": "t3_inactive", "target": "master", "gate": "Inactive >2 yr"},
    "pvlib/solarfactors": {"class": "t3_inactive", "target": "main", "gate": "Low cadence (~11 mo)"},
    "Breakthrough-Energy/PowerSimData": {"class": "t3_inactive", "target": "develop", "gate": "Inactive >3.3 yr"},
}

NON_DEFAULT_TARGETS = {
    "SanPen/VeraGrid": "devel",
    "TemoaProject/temoa": "unstable",
    "NatLabRockies/OpenOA": "develop",
    "CLIMADA-project/climada_python": "develop",
    "NatLabRockies/OCHRE": "dev",
    "e2nIEE/pandapower": "develop",
    "e2nIEE/pandapipes": "develop",
    "FZJ-IEK3-VSA/tsam": "develop",
    "FZJ-IEK3-VSA/FINE": "develop",
    "oemof/oemof-solph": "dev",
    "oemof/tespy": "dev",
    "oemof/dhnx": "dev",
    "oemof/oemof-demand": "dev",
    "wind-python/windpowerlib": "dev",
    "oemof/oemof-thermal": "dev",
    "Breakthrough-Energy/PowerSimData": "develop",
}

COAUTHOR_AI_RE = re.compile(
    r"co-authored-by:[^\n]*(claude|gemini|gpt|openai|anthropic|codex|copilot|llm|antigravity|agent|ai\b|bot\b)",
    re.IGNORECASE,
)
ASSISTED_BY_RE = re.compile(r"assisted-by:", re.IGNORECASE)
LOCAL_PATH_RE = re.compile(
    r"(/Users/|/tmp/|GoogleDrive|human_action_request\.md|workspace/agy/)",
    re.IGNORECASE,
)
REPO_REL_REF_RE = re.compile(r"projects/grid-computation/", re.IGNORECASE)
AI_BANNER_RE = re.compile(r">\s*\[!NOTE\]\s*\n>\s*The following content was generated by AI\.", re.IGNORECASE)
DETAILS_RE = re.compile(r"<details>", re.IGNORECASE)
OFFLINE_TEST_RE = re.compile(r"(test_[^\s`]*offline|offline\s+test)", re.IGNORECASE)
DCO_RE = re.compile(r"(signed-off-by|git commit -s|\bDCO\b)", re.IGNORECASE)
HEADING_RE = re.compile(r"^#{1,6}\s+", re.MULTILINE)
POLICY_QUOTE_MARKERS = {
    "PyPSA/pypsa-eur": "Fully automated agentic submissions are not appropriate!",
    "PyPSA/atlite": "Fully automated agentic submissions are not appropriate!",
}
DUPLICATE_SKIP_STEMS = {"dem_01_dwd_try_missing_geopandas"}


def infer_repo(stem: str) -> str:
    for prefix, repo in sorted(REPO_MAP.items(), key=lambda kv: -len(kv[0])):
        if stem.startswith(prefix):
            return repo
    return f"UNKNOWN({stem})"


def check_draft(wave: str, path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    stem = path.stem
    repo = infer_repo(stem)
    rule = REPO_RULES.get(repo, {"class": "permissive", "target": "default", "gate": ""})
    lines = text.splitlines()
    nonempty_lines = [ln for ln in lines if ln.strip()]
    flags: list[str] = []

    has_coauthor_ai = bool(COAUTHOR_AI_RE.search(text))
    has_assisted_by = bool(ASSISTED_BY_RE.search(text))
    has_local_path = bool(LOCAL_PATH_RE.search(text))
    has_repo_rel_ref = bool(REPO_REL_REF_RE.search(text))
    has_ai_banner = bool(AI_BANNER_RE.search(text))
    has_details = bool(DETAILS_RE.search(text))
    has_offline_test = bool(OFFLINE_TEST_RE.search(text))
    has_dco = bool(DCO_RE.search(text))
    heading_count = len(HEADING_RE.findall(text))
    char_len = len(text)

    if has_coauthor_ai:
        flags.append("COAUTHOR_AI_TAG")
    if has_local_path:
        flags.append("CONTAINS_LOCAL_PATH")
    if has_repo_rel_ref:
        flags.append("CONTAINS_REPO_RELATIVE_REF")
    if stem in DUPLICATE_SKIP_STEMS:
        flags.append("DUPLICATE_SKIP_USE_DEMAND_01")

    expected_branch = NON_DEFAULT_TARGETS.get(repo)
    mentions_target_branch = True
    if expected_branch is not None:
        branch_pat = re.compile(rf"\b{re.escape(expected_branch)}\b")
        mentions_target_branch = bool(branch_pat.search(text))
        if not mentions_target_branch:
            flags.append(f"MISSING_TARGET_BRANCH({expected_branch})")

    if repo == "PyPSA/linopy":
        if not (lines and lines[0].strip().startswith("> [!NOTE]") and has_ai_banner):
            flags.append("MISSING_LINOPY_AI_BANNER")
        if not has_details:
            flags.append("MISSING_LINOPY_DETAILS_TAG")

    if repo in POLICY_QUOTE_MARKERS:
        if POLICY_QUOTE_MARKERS[repo] not in text:
            flags.append("MISSING_VERBATIM_POLICY_WARNING")

    if repo == "pvlib/pvlib-python":
        if heading_count > 0:
            flags.append(f"PVLIB_HAS_HEADINGS({heading_count})")
        # Allow a trailing review-attestation checkbox line in addition to <=4 content lines.
        if len(nonempty_lines) > 5:
            flags.append(f"PVLIB_TOO_LONG({len(nonempty_lines)}_lines)")

    if repo == "Ouranosinc/xclim":
        if not has_assisted_by:
            flags.append("XCLIM_MISSING_ASSISTED_BY_NOTE")

    if repo == "fboerman/entsoe-py" and has_offline_test:
        flags.append("ENTSOE_REFERENCES_OFFLINE_TEST")

    if rule.get("dco") and not has_dco:
        flags.append("MISSING_DCO_REMINDER")

    if repo == "citylearn-project/CityLearn" and has_local_path:
        flags.append("CITYLEARN_LOCAL_PATH_FORBIDDEN")

    return {
        "wave": wave,
        "draft": path.name,
        "stem": stem,
        "repo": repo,
        "policy_class": rule["class"],
        "target_branch": expected_branch or rule.get("target", "default"),
        "lines": len(lines),
        "nonempty_lines": len(nonempty_lines),
        "headings": heading_count,
        "chars": char_len,
        "has_coauthor_ai": has_coauthor_ai,
        "has_assisted_by": has_assisted_by,
        "has_ai_banner": has_ai_banner,
        "has_details": has_details,
        "has_dco_note": has_dco,
        "has_local_path": has_local_path,
        "has_repo_rel_ref": has_repo_rel_ref,
        "mentions_target_branch": mentions_target_branch,
        "flags": flags,
    }


def main() -> int:
    records: list[dict] = []
    wave_counts: dict[str, int] = {}

    for wave_dir in sorted(DRAFT_ROOT.iterdir()):
        if not wave_dir.is_dir():
            continue
        pdir = wave_dir / "pr_drafts"
        drafts = sorted(pdir.glob("*.md")) if pdir.is_dir() else []
        wave_counts[wave_dir.name] = len(drafts)
        for d in drafts:
            records.append(check_draft(wave_dir.name, d))

    unknown = [r["draft"] for r in records if r["repo"].startswith("UNKNOWN(")]
    flag_counts: Counter[str] = Counter()
    by_flag: dict[str, list[str]] = defaultdict(list)
    by_repo_class: Counter[str] = Counter()
    by_repo_count: Counter[str] = Counter()

    for r in records:
        by_repo_class[r["policy_class"]] += 1
        by_repo_count[r["repo"]] += 1
        for f in r["flags"]:
            flag_counts[f] += 1
            by_flag[f].append(f"{r['wave']}/{r['draft']}")

    payload = {
        "total_drafts": len(records),
        "total_waves": len(wave_counts),
        "pending_waves": [w for w, c in wave_counts.items() if c == 0],
        "unique_repos": len(by_repo_count),
        "unknown_drafts": unknown,
        "wave_counts": wave_counts,
        "policy_class_draft_counts": dict(by_repo_class),
        "flag_counts": dict(sorted(flag_counts.items())),
        "flagged_items": {k: sorted(v) for k, v in sorted(by_flag.items())},
        "records": records,
    }

    if "--json" in sys.argv:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Total drafts scanned: {payload['total_drafts']} across {payload['total_waves']} wave dirs ({payload['unique_repos']} unique repos)")
    print(f"Pending/empty wave dirs: {payload['pending_waves']}")
    print(f"Unmapped drafts: {len(unknown)} {unknown}")
    print("\n=== Wave Draft Counts ===")
    for w, c in wave_counts.items():
        tag = " [PENDING]" if c == 0 else ""
        print(f"  {w:28s} {c:3d}{tag}")
    print("\n=== Draft Counts by Policy Class ===")
    for k, v in sorted(by_repo_class.items()):
        print(f"  {k:20s} {v:3d}")
    print("\n=== Compliance Flag Summary (draft count per flag) ===")
    for k, v in sorted(flag_counts.items()):
        print(f"  {k:40s} {v:3d}")
    print("\n=== Per-Repo Flag Details ===")
    for k, items in sorted(by_flag.items()):
        print(f"  [{k}] ({len(items)}): {', '.join(items[:8])}{' ...' if len(items) > 8 else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
