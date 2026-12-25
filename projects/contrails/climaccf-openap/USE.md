# The EU monitoring engine computes contrails with CoCiP and NOx and water vapour with its own copy of the aCCFs

25 December 2026. AI check without independent review. Nothing has been sent to anyone.

**The Commission's tool NEATS has a public calculation engine, pyNEATS ([eurocontrol-asu/PyNeats](https://github.com/eurocontrol-asu/PyNeats)), so the models and versions below are read from its source, not inferred.** Commits read: `f7502fe` (`main`, 16 September 2026, one documentation commit after the latest tag v1.0.1) and `681829f` (`dev`, 21 December 2026).

| | Method C (weather-based) | Method D (simplified, location-based) |
| --- | --- | --- |
| Contrails | CoCiP from pycontrails | OpenAirClim |
| NOx (ozone, methane, PMO) and water vapour | aCCF-V1.0A, re-implemented inside pyNEATS | OpenAirClim |
| Released (`main`) | pycontrails 0.60.2 | openairclim 0.13.0 |
| Development (`dev`) | pycontrails 0.65.0 | openairclim 0.20.0 |

Sources: `pyproject.toml`, `docs/explanation/mrv-specification.md` and `src/pyneats/steps/climate_functions/local_accf.py` at those commits.

## What this means for the audit

- **The library CLIMaCCF is not what NEATS runs by default.** pyNEATS uses the same regression formulas for ozone, methane and water vapour, evaluated along the flight (`local_accf`). CLIMaCCF, reached through pycontrails, was an optional second backend. It was dropped from the mandatory dependencies in April 2026 (`0c01f6e`) and removed on `dev` on 21 December 2026 (`79ecc26`). The contrail aCCFs are not used at all: Method C takes contrails from CoCiP.
- Of the six findings in [FINDINGS.md](FINDINGS.md), **none changes a NEATS result in its default configuration.** ACCF-04 was met by the pyNEATS developers in their optional backend, and they worked around it (`47f4b4e`). OpenAP and opentop are not used by pyNEATS, which takes aircraft performance from BADA.
- **The latest released engine understates water vapour.** `local_accf.py` applies a regression in potential vorticity units (PVU) to values in SI units, so the weather-dependent term is one million times too small. We found this independently (CLIMaCCF multiplies by 1e6 in `accf.py`; pyNEATS v1.0.1 does not). The developers had already recorded and fixed it on `dev` on 28 October 2026 (item O1 of `docs/internal/pyneats_units_audit.md`). They report, for 4,683 flights of 9 July 2025, water vapour CO2-equivalent × 2.17 and **total CO2-equivalent +2.18 % (20 years), +1.56 % (100 years)**. We did not reproduce those fleet numbers. In the shipped v1.0.1 reference output, one cruise point with 113.5 kg of fuel and 9.96 PVU gives 1.533e-14 K, exactly 113.5 × 4.05e-16 / 3, that is, no potential-vorticity term; with the term it is 4.6 times larger. The fix is not on `main` or in a tag as of this check.

## Rules and dates (read only in search results)

- [Implementing Regulation (EU) 2024/2493](https://eur-lex.europa.eu/eli/reg_impl/2024/2493/oj) amends the monitoring regulation 2018/2066 and starts per-flight non-CO2 monitoring on 1 January 2025.
- Method C is described as the rule for large emitters, Method D as an option for small emitters ([certification body summary](https://certification.normecgroup.com/news/addressing-non-co₂-impacts-in-aviation-a-path-to-sustainable-flights)).
- NEATS is the main tool; own or third-party tools need Commission approval ([Commission slides, 2024](https://eraa.org/system/files/240624_-_cceg_aviation_non-co2_state_of_play.pdf)). EUROCONTROL [slides of October 2026](https://www.eurocontrol.int/sites/default/files/2026-10/ifatca-ectl-sju-nikov_1.pdf) name CoCiP and aCCF as the default and OpenAirClim for small emitters.
- For 2025 and 2026 reporting is mandatory only for routes between two aerodromes in the EEA; reporting functions came with NEATS v3 in spring 2026, later than planned ([Spanish ministry](https://www.miteco.gob.es/es/cambio-climatico/temas/comercio-de-derechos-de-emision/operadores-aereos-mrva-impactos.html), [industry letter](https://www.ebaa.org/files/content-images/Joint-Industry-Letter-on-Non-CO%E2%82%82-NEATS_2026.pdf)).
- The searches did not confirm the end-2027 decision on pricing that motivates this audit. Treat that date as unverified here.

## What is unknown

- Which pyNEATS commit the operating NEATS service runs. The service application is not public, and its version was not found.
- Whether operators' reports for 2025 were computed with v1.0.1 or with a later engine.
- The text of the technical specification the engine implements. We read only the pyNEATS description of it.
- Whether approved third-party tools use CLIMaCCF. None was identified.

## How it was checked

Second AI check, 25 December 2026, in a fresh clone: confirmed that the default non-CO2 step is `local_accf` and the pinned library versions at `f7502fe` and `681829f`, the absence of the PVU factor in v1.0.1, and the message of `47f4b4e`. The fleet percentages and the single cruise point were not re-checked.

Read in the source: the pyNEATS files named above and the commit messages between `main` and `dev`. Skimmed, not read in full: the pyNEATS units audit. Calculated: the single cruise point. Read only in search results: every item in the section on rules and dates. Not reachable: EUR-Lex, EUROCONTROL and Commission documents themselves.
