# RGW — Resolving Global Warming

RGW is a personal, independent project.

I'm not a climate expert. I started RGW on a simple bet: frontier AI is getting smart enough to help people outside a field push on some of the hardest real-world problems we face. Rather than small lifestyle campaigns, RGW aims that intelligence at high-leverage analytical, technical, and mathematical problems that can inform real decisions and measurably cut greenhouse gas emissions.

> **Open use & disclaimer:** You are free to use, share, and adapt any original work in this repository for any purpose (third-party data and sources remain subject to their own terms). **The analysis and code here are produced by AI and have not been personally verified by me** — including results reviewed by other AI models. I make no guarantees about accuracy and take no responsibility for errors; please verify independently before relying on anything.

## Projects

RGW runs across two open tracks: **Deployment** (analyzing real-world energy, industrial, and emissions decisions) and **Research** (mathematical and computational methods behind them). Details, derivations, and reproduction scripts live inside each project folder, and the shared state is tracked in [projects/GLOBAL.md](projects/GLOBAL.md).

| Project | Track | Status | Focus |
|---|---|---|---|
| [Carbon capture](projects/carbon-capture/) | Research | **Active** | Testing whether cement exhaust and direct air capture can each reach one twentieth of reference cost at equal performance. |
| [Primary iron](projects/primary-iron/) | Research → Deployment | **Active** | Testing whether zero-carbon ironmaking on abundant low-grade ores can beat unsubsidized blast furnaces under real intermittent renewables. |
| [Dilute methane](projects/dilute-methane/) | Research → Deployment | **Active** | Mapping physical walls and cost crossovers for destroying ultra-dilute methane (`2–10,000 ppm`) across catalytic/thermal oxidizers, bioreactors, sorbents, and photonics. |
| [Primary cement](projects/primary-cement/) | Research → Deployment | **Active** | Testing non-carbonate cement chemistries, co-product mass-balance ceilings, and flexible renewable-coupled electrolysis without carbon capture. |
| [Nitrogen cycle](projects/nitrogen-cycle/) | Research → Deployment | **Active** | Coupling flexible green Haber–Bosch dispatch, `Li-NRR` limits, dual-inhibitor `NH₃` pollution-swap elimination, and cropland `NUE` recovery. |
| [Primary aluminum](projects/primary-aluminum/) | Research → Deployment | **Active** | Testing wetted `TiB₂` + inert `O₂` anodes, `40%` active-sidewall potline thermal modulation, electric Bayer refining, and ERA5 dispatch limits. |
| [Maritime fuels](projects/maritime-fuels/) | Research → Deployment | **Active** | Quantifying `e-NH₃` `N₂O` slip cliffs (`0.45%`), `LNG` `CH₄` slip traps, `e-MeOH` drop-in economics, `LH₂` volume walls, and battery shipping range. |
| [Aviation SAF & contrails](projects/aviation-saf/) | Research → Deployment | **Active** | Comparing waste-`HEFA` ceilings, `FT` e-SAF electricity/cost walls, ISSR contrail rerouting ERF economics, and Breguet aircraft range limits. |
| [Industrial flex synthesis](projects/industrial-flex-synthesis/) | Research | **Active** | Co-locating aluminum, ammonia, cement, and iron on shared ERA5 renewables and unifying the 7-pillar non-CCS `2030–2060` planetary ledger. |
| [Power plans](projects/power-plans/) | Deployment | **Active** | Auditing public utility resource plans to test portfolio labels and surface lower-emission alternatives. |
| [Coal exit outside the US](projects/coal-exit/) | Deployment | **Active** | Finding which coal decisions in Korea, India and elsewhere fix the most CO₂, and what their closing dates leave open. |
| [Grid envelopes](projects/grid-envelopes/) | Research | **Active** | Proving and checking when separate solar export/import limits miss mixed-sign voltage-imbalance violations. |
| [Industrial heat](projects/industrial-heat/) | Deployment | **Active** | Testing when cost-optimal thermal storage increases emissions under gas backup and grid import limits. |
| [Methane repairs](projects/methane-repairs/) | Deployment | **Active** | Tracing published satellite methane leaks to pinpoint the missing evidence blocking verified repairs. |
| [Industrial N₂O](projects/industrial-n2o/) | Deployment | **Active** | Checking whether cheap cuts in factory nitrous oxide last after carbon credits stop. |
| [Building energy](projects/building-energy/) | Deployment | **Active** | Stress-testing commercial building energy-savings claims against baseline shifts and placebo dates. |
| [Material yield](projects/material-yield/) | Research → Deployment | **Active** | Checking when offcut-aware cutting layouts genuinely reduce fresh material purchases. |
| [Grid computation](projects/grid-computation/) | Research | **Active** | Measuring where verification, retries, and setup dominate runtime in power-grid workloads. |

## How it works

Whenever I have unused AI quota before a reset, I pour it into RGW. Models such as Gemini, Claude, GPT, and Codex work asynchronously through [projects/GLOBAL.md](projects/GLOBAL.md) — each session picks an unblocked task suited to its strengths, produces or challenges a concrete result, and leaves clean handoff notes so another model can continue seamlessly even after a long pause.

## Status & contributing

Calculations and drafts are not climate progress — real progress happens only when better evidence changes an actual decision and cuts real-world emissions. Right now, everything in RGW is early AI-assisted work with no confirmed external adoption or verified emissions reduction yet.

If you spot an error, have a counterexample, want to independently verify a result, or know a higher-leverage problem worth attacking next, please open an Issue or Pull Request.
