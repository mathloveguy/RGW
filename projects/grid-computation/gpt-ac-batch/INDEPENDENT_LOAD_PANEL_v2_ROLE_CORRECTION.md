# Scoped correction to the v2 panel integration review

The parent independently found a metadata role-completeness weakness after the review frozen at SHA256 `6cb53fa41828f3022e6e356bd1f82ffba288042b60b73cd1eec6d53683de7004`. That review and all predecessor files remain unchanged. This note qualifies its general snapshot/inventory assurance.

In integrated v2, the special outage7 input check tests whether a declared path/hash pair occurs anywhere in the hard-pinned `fixed7.INPUTS` map. It does not require the candidate role to map to the candidate's particular path/hash. The reuse check compares `(role,path)` pairs, which permits the same path under two different roles.

An altered declaration can therefore replace `inputs.candidate` with a copy of `inputs.domain`. Its own SHA is supplied as the expected declaration hash. V2 preflight accepts. The resulting outer snapshot includes the domain twice by role but omits the true candidate. This was independently checked using normalized absolute paths, avoiding a relative/absolute membership ambiguity.

The real fixed7 inner verifier still reads and checks its original hard-pinned candidate. A fresh inner proof passes, and the old outer comparison loop also passes because both declared roles now refer to the already captured domain. The mathematical fingerprint remains the original value. The reproduction is recorded in `V2_ROLE_GAP.json` and `fixed7_actual_inner_proof.json`; only private declaration files were written.

This is a real outer metadata/snapshot/inventory defect. A portable builder that trusts only declared roles can omit a required runtime file. **It is not a demonstrated false physical certificate:** the original frozen manifest maps all four roles correctly, the original independent 178-case replay captured the real candidate, and the special inner verifier independently pins the candidate even under the malformed declaration. All original source, equation, physical-bound and numerical replay findings remain supported.

The previous focused tests covered incorrect hashes and actual accepted-inner data changes, but missed cross-role aliasing among valid hard-pinned inputs. The corrective successor must require an explicit role-to-path-and-hash mapping for the special case and reject aliases. A separate successor review records the implementation and focused tests; no mathematical kernel or physical domain changes are needed.
