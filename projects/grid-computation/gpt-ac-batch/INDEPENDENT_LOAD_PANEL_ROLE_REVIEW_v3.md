# Review of the role-bound panel integration successor

## Decision

**PASS for the frozen v3 metadata correction.** The explicit role checks close the independently reproduced v2 omission. The corrected wrapper captures all 712 distinct required data paths, including the true outage7 candidate, and compares the inner consumed hash for each named role with both its outer snapshot and declared role hash. The mathematical kernels, all 178 case records and their source/control/candidate/domain bytes remain unchanged.

| Reviewed artifact | SHA256 |
|---|---|
| V3 execution manifest | `16dd0a245f395b822eb7e4d7f1a3e62a0986d063128cae309e4ec9b46fca08b8` |
| V3 integrated wrapper | `61f600bf2d4bc210d450cb19cf8c84ff713bccfb31387e494e9c20b4f0a926c5` |
| Preserved v2 execution manifest | `b910ae6daac1117310b076e46ba881225d9221e3b4cd93e6aec54ca1ba1d931d` |
| Preserved original integration review | `6cb53fa41828f3022e6e356bd1f82ffba288042b60b73cd1eec6d53683de7004` |

This is a focused successor review. It includes fresh base and outage7 leaf proofs and actual accepted-inner input-window tests. It does not substitute for the separately planned complete replay from an actually extracted portable package.

## Reproduced predecessor issue and its scope

The parent discovered that v2 accepted an altered outage7 declaration whose candidate role was an exact copy of its domain role. I independently reproduced it in `reproduce_v2.py`. The comparison used normalized absolute snapshot paths and confirmed that the true candidate was absent from the altered outer snapshot. A fresh real fixed7 proof still consumed its original hard-pinned candidate and passed. All four old outer role comparisons and the original mathematical fingerprint also passed.

That is a metadata/snapshot/inventory completeness defect. A builder using the declared roles as its complete runtime-file inventory could omit the true candidate. It does not produce a false AC theorem: the special inner checker independently pins and reads its true candidate, and the original frozen v2 declaration maps every role correctly. The original independent 178-case physical replay therefore remains valid. `CORRECTION.md` qualifies the earlier general assurance while preserving the original evidence and all author files.

## Why the successor closes the omission

Before capturing inputs, v3 requires exactly the four roles `source`, `controls`, `candidate` and `domain`, with each entry consisting of a file and hash. The four resolved paths must be distinct. For outage7, the entire role map must equal a literal role-to-path/hash table. The table is also cross-checked against the unchanged hard-pinned fixed7 verifier's input set. The candidate path and hash are therefore required in their specific role rather than merely being members of an unordered allowed-input set.

After capture, role-specific hashes are checked again. Resolved data paths cannot be reused across roles or scenarios. Generic leaf arguments are constructed from the explicit four-role tuple. After either kind of leaf proof, each role's consumed input hash must equal its outer captured hash and its declared hash, and the returned aggregate record names the consumed roles. Final byte-equality checks are retained.

For the special leaf, these checks establish that every file it is known to read is already present in the outer capture under its correct role. For a generic leaf, its four actual arguments come from those same captured roles. The previously reviewed source/domain/coverage and mathematical-fingerprint checks remain in place.

I read the full v2-to-v3 code diff. The only execution changes are the new role schema, explicit special-case mapping, path-uniqueness checks and consumed-role records, along with the edition identifier. Independent comparison confirms that all 178 complete case records are identical and the other 23 inherited execution-module hashes are identical. No source limit, control, uncertainty endpoint, predictor, correction radius or mathematical acceptance criterion changes.

## Focused verification

`audit_v3.py` independently compares the old and new case records and execution dependencies, enumerates every required path, checks actual outer membership using resolved absolute paths, and verifies hashes against both the manifest and current bytes. It finds exactly 712 distinct required data paths and confirms the actual outage7 candidate is included.

The audit runs 25 rejection checks in each of normal and optimized Python modes:

- All twelve ways to alias one special-case input role to another are rejected.
- All six pairwise role swaps, which retain four distinct paths, are rejected by the explicit role map.
- All four missing-role cases and an extra-role case are rejected.
- Two actual successful-inner A→B→A changes, one candidate and one domain, are rejected by the outer role-specific consumed-hash comparison.

The A→B→A tests write only private copies used by the first generic case. After the outer captures A, the real inner verifier consumes and accepts B, and A is restored before returning. The successor still rejects. Thus the new metadata hardening preserves the prior protection against a changed inner snapshot; the tests do not merely fabricate a rejection record.

Fresh base and outage7 equation/physical proofs pass in both normal and optimized execution. Their independently recomputed mathematical fingerprints match the frozen expectations, and all four actual consumed hashes for each leaf match their outer captures. No author file is modified. Results are retained in `V3_AUDIT_normal.json` and `V3_AUDIT_optimized.json`, with private fixtures and actual leaf proof outputs.

## Reporting and remaining gate

Use v3 as the role-complete integration entry point for new packaging. Keep the v2 reproduction and scoped correction with the historical review. The complete physical theorem and its limitations are unchanged: scenario-specific fixed policies; output 0–20 MW; 99 independent relative load deviations of ±0.001, meaning actual multipliers 0.999–1.001; the declared two rating edits and Q76-capability edit; nine islanding removals excluded.

This review approves the corrected integration logic. It makes no claim that a particular ZIP has been extracted and run unless that separate packaging result is supplied. The author has scheduled an actual-extraction full178 replay as that final package gate.
