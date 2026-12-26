# Contrail and aviation climate software: 19 defects reproduced in four audits, none yet reported by us

25 December 2026. AI checks of open-source code, each followed by a second AI check that tried to refute it. No domain expert has reviewed them. **Nothing has been posted to any project or sent to anyone.** The drafts in [drafts/](drafts/) are unsent.

**Why this is here.** The EU has required airlines to monitor the non-CO₂ effects of each flight since 2025, and trials of contrail avoidance rely on the same open models. An error in such a model can make a flight or a route look better or worse than it is. These audits look for errors of that kind. A corrected model is not an emission cut, and we measured no effect on any real flight plan.

**The public engine of the EU's monitoring tool is mostly unaffected.** Two of the 19 reach it: the gap at 180° longitude (both branches; the effect on real results is unknown because its weather store is not public) and the soot error (development branch only). The rest are in paths it does not use. See [the table](pyneats/FINDINGS.md#do-the-known-pycontrails-and-climaccf-findings-reach-neats) and [which models the tool runs](climaccf-openap/USE.md).

## The four audits

| Audit | Code | Defects that held | Largest effect | Check |
|---|---|---|---|---|
| [pycontrails inputs](pycontrails-core/FINDINGS.md) | [pycontrails](https://github.com/contrailcirrus/pycontrails) at `33e4242` | 5 (PYC-01 to 05) | Soot particle number 2.0–2.5 times too high for 41 of 236 default aircraft types; radiation from GFS weather read up to 3 hours out of place, making net forcing 18–22% too low in the global mean | [VERIFY](pycontrails-core/VERIFY.md) |
| [CoCiP in pycontrails](pycontrails-cocip/FINDINGS.md) | same commit | 6 (COCIP-01 to 06) | High cirrus ignored when weather is held in memory: +0.1 to +0.3% net forcing on two dates. The other five affect optional or rarely used paths | [VERIFY](pycontrails-cocip/VERIFY.md) |
| [pyNEATS](pyneats/FINDINGS.md) | [PyNeats](https://github.com/eurocontrol-asu/PyNeats) `main` and `dev` | 2 (NEATS-02, 03) | Contrails that drift across 180° longitude stop: −36% forcing in one test flight | [VERIFY](pyneats/VERIFY.md) |
| [CLIMaCCF, OpenAP and opentop](climaccf-openap/FINDINGS.md) | three projects, commits in the note | 6 (ACCF-01 to 04, OPENAP-01, 02) | The route optimiser weights NOx 3.28 times too heavily in every climate objective. With one objective a test flight burned 10,271 kg of fuel against 4,571 kg after correction | [VERIFY](climaccf-openap/VERIFY.md) |

## A rule that would feed these tools

[REFUELEU.md](REFUELEU.md) finds that the EU's non-CO₂ monitoring rules name the fuel's hydrogen-to-carbon ratio as a per-flight property, while ReFuelEU Aviation makes suppliers report aromatics, naphthalenes and sulphur but not hydrogen. A [second check](REFUELEU_VERIFY.md) found that Commission guidance, read only in search summaries, already lets suppliers report it voluntarily and gives a default. The [unsent comment](REFUELEU_COMMENT.md) asks that suppliers be required to report the ratio, or hydrogen content; the call for evidence closes on 25 January 2027. The note claims no emission benefit: in its small test, more hydrogen lowered modelled soot, and the modelled net contrail effect rose in seven of eight combinations of code branch and aircraft, at 14.5 % hydrogen. One sentence still rests on search results and says so; replace it if the guidance can be opened. A second AI check on 26 December added a public sign that the voluntary route is not delivering the ratio: a PyNeats audit document says the H/C column of the 2025 airport fuel file is empty, without saying why.

## What the second checks changed

- **NEATS-01 was withdrawn.** The first pass read a deliberate change of temperature response as a doubling error. The original argument is kept in the note so that nobody repeats it.
- **OPENAP-01 was already reported** by someone else ([openap issue 73](https://github.com/junzis/openap/issues/73), 14 December 2026). The draft is now a comment with a tested patch, not a new report.
- **Two sizes were corrected** (PYC-02 upward, after a script error; COCIP-01 downward, from synthetic to real weather), and three claims were narrowed (ACCF-02, ACCF-03, COCIP-05).
- **One fix may not help everywhere.** Correcting the soot estimate (PYC-01, NEATS-03) probably makes three regional engine families less accurate.

## Drafts

One file per defect in [drafts/](drafts/): 18 unsent bug reports, one comment for the existing OpenAP issue, and NEATS-01, which was withdrawn as a defect and is kept only as a question to the developers. Each names the target project, and the audits hold a failing reproduction and a patch for each. Posting them is the repository owner's decision. Before posting, check that the project's default branch still has the defect, and follow the project's own rules on AI-assisted reports.

## Limits

- **Code, not science.** We checked hand-overs, units and data handling. We did not test whether the models' physics is right.
- **Effects are from small samples.** Sizes come from a few flights or dates. Fleet-wide effects are unknown.
- **Use is unknown.** We do not know which airlines, tools or studies use the affected paths, beyond what the EU engine's source shows.
