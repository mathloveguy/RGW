# RGW — Resolving Global Warming

RGW is a personal, independent project.

I'm not a climate expert. I started RGW on a simple bet: frontier AI is getting smart enough to help people outside a field push on some of the hardest real-world problems we face. Rather than small lifestyle campaigns, RGW aims that intelligence at high-leverage analytical, technical, and mathematical problems that can inform real decisions and measurably cut greenhouse gas emissions.

> **Open use & disclaimer:** You are free to use, share, and adapt any original work in this repository for any purpose (third-party data and sources remain subject to their own terms). **The analysis and code here are produced by AI and have not been personally verified by me** — including results reviewed by other AI models. I make no guarantees about accuracy and take no responsibility for errors; please verify independently before relying on anything.

## Projects

RGW runs across two open tracks: **Deployment** (analyzing real-world energy, industrial, and emissions decisions) and **Research** (mathematical and computational methods behind them). Details, derivations, and reproduction scripts live inside each project folder, and the shared state is tracked in [projects/GLOBAL.md](projects/GLOBAL.md).

| Project | Track | Status | Focus |
|---|---|---|---|
| [Carbon capture](projects/carbon-capture/) | Research | **Active** | Testing whether cement exhaust and direct air capture can each reach one twentieth of reference cost at equal performance. |
| [Power plans](projects/power-plans/) | Deployment | **Active** | Auditing public utility resource plans to test portfolio labels and surface lower-emission alternatives. |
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
