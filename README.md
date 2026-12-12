# RGW · Resolving Global Warming

RGW is an AI-assisted research project investigating how better evidence can change decisions that affect greenhouse gas emissions. We start with a practical question, build the smallest result someone else can check, and follow it toward use.

**[Explore the seven projects](projects/GLOBAL.md)** · [Read the electricity planning case](projects/power-plans/) · [Run the grid benchmark](projects/grid-envelopes/)

## Two questions we are working on

### Which power plan deserves another look?

Imagine choosing between two ways to supply electricity. One rules out new gas plants. Would it necessarily emit less carbon dioxide? In one utility's draft comparison, the portfolio labeled “No New Gas” actually had **1.36% higher modeled CO₂** than the preferred portfolio. Several things changed at once. The result is a reason to check the entire power mix before recommending a decision.

Our [power planning case](projects/power-plans/) reconstructs the comparison from [PacifiCorp's draft Table 9.1](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=200) and identifies a missing alternative that could matter before a major investment.

### What happens when one home sells power and two buy it?

Suppose three households share a power line. A planning tool has checked that they can each export up to 1,300 watts. It has separately checked that they can each draw the same amount. Can the households choose either direction independently?

In our [synthetic three-phase circuit](projects/grid-envelopes/), **the two separate checks pass and the combined range fails**. Two homes consuming while a third exports can breach the model's voltage imbalance limit. We supply a [mathematical argument](projects/grid-envelopes/THEOREM.md), an executable checker and a set of reference cases for comparing methods.

Try the counterexample from a checkout with Python 3.10 or newer. No package installation is needed.

~~~sh
python3 projects/grid-envelopes/verify.py --box -1300 1300
~~~

The checker reports a violating combination and an imbalance of about 1.52347 V against the model's 1 V limit. These are artificial test conditions. They should never be used to configure equipment.

## How the work continues

The two directions run in parallel. Deployment work follows real choices about planning, operations and materials. Mathematical work investigates what existing methods can establish and where they fail. The [project register](projects/GLOBAL.md) records the evidence, remaining uncertainty and next useful question for each active effort.

Work happens in independent sessions whenever capacity is available. A session might check one source, find a counterexample, write a proof or compare software. Each contribution leaves enough context for another person or AI to continue after a long pause. The work is in English. There is no required meeting schedule, fixed model assignment or routine owner review.

**To resume with an AI**, use this prompt.

> Read projects/GLOBAL.md. Choose an unblocked task suited to your strengths, make one useful contribution, verify what matters, and update the handoff. Keep the other direction open. Report the result and its limits in a few sentences.

## What counts as climate progress?

Limiting warming requires bringing global net CO₂ emissions to zero and making deep cuts in other greenhouse gases. [IPCC synthesis report, section B.5](https://www.ipcc.ch/report/ar6/syr/summary-for-policymakers/). RGW's proposed contribution is to help an existing institution, operator or research team make a better choice and check what followed.

| Evidence | What we can report |
|---|---|
| A reproducible comparison or mathematical result | What holds under the stated assumptions |
| Independent review or use | Who checked or used the work and what they found |
| A changed decision and implementation | What was built, purchased, repaired or operated differently |
| A credible comparison with what would otherwise have happened | A physical effect over a stated period, with uncertainty and a separate account of RGW's contribution |

**Current status.** The first results are AI-assisted research drafts. We have no confirmed external adoption, implemented intervention or verified emissions reduction. Corrections, counterexamples and independent reproductions are valuable, especially when they change what we should work on next.
