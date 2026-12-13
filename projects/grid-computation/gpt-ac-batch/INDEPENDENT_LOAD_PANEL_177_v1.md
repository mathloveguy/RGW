# Independent-load panel expansion

The one prespecified proposal and outward replay per case accepted 177 of 177 attempted scenarios. The initial BASE/50/184 gate passed. No optimizer, additional candidate, domain shrink or control tuning was used.

Every attempted case uses output 0–20 MW at unchanged PQ bus78 and all 99 original bus demand pairs independently multiplied by 1+delta_i, with each exact delta_i in [-1/1000,1/1000]. Local P and Q share an axis. All 100 coordinates vary simultaneously. The zero-Q added source is separate from the original demand.

The global hypothetical source repair is only bus 76 generator Qmax 23→33 MVAr, row 20 RATE_A 151→205.8 MVA and row 21 RATE_A 158→163.4 MVA. Each outage additionally changes exactly its source branch status. Each existing per-case PG/VG policy is numerically unchanged. Source impedances and all remaining engineering limits remain exact.

This run contains BASE and 176 connected line outages. Outage 7 is a separate existing 100-coordinate proof under its separately declared VG92 adjustment and is not counted here. The same 9 islanding removals are excluded. Integrating that separate case requires its own exact source/control/domain binding.

For each accepted case, the source-exact outward contraction proof supplies a local static AC root for every point of the full 100-coordinate domain, and outward bounds enforce all original finite physical limits under the declared hypothetical repair. There is no global uniqueness, switching/dynamic, transition/ramping, real-grid operational N−1, optimal-investment or emissions claim.

## Execution and binding

The original frozen numerical proposer is invoked with explicit source/control/output metadata adaptation; its numerical body is unchanged. It sets process affinity to CPU 7. The exact checker parses immutable captured source/control/domain/NPZ bytes. The predecessor physical bounds and root signed-generator-gradient successor are combined only by accepting a complete generator bound from either method. Voltage and branch bounds must all pass.

The post-run exact audit checked 861990 source-table tokens and 9558 unchanged generator control records. Every proof is bound to its consumed inputs and the frozen numerical proposal failures are retained.

## Preserved failures

None in the attempted catalog.
