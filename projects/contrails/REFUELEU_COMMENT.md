# Unsent draft: feedback on initiative 19073 (targeted revision of ReFuelEU Aviation), closes 25 January 2027. Not submitted; the owner decides.

---

I write as an individual. One request on fuel data, which concerns alignment with the EU ETS named in the call for evidence.

**Please add hydrogen content to the fuel properties reported under Article 10(d) of Regulation (EU) 2023/2405.**

Why:

- Implementing Regulation (EU) 2024/2493 (Annex IIIa, Section 1) defines the "flight fuel properties" for non-CO2 monitoring as the hydrogen-to-carbon (H/C) ratio, aromatic content and net calorific value of the fuel on board.
- Article 10(d) makes suppliers report aromatics, naphthalenes and sulphur per batch, and point (e) energy content. It does not ask for hydrogen content or H/C ratio. Section 5(4) of Annex IIIa gives no default for H/C either.
- EASA's background note of January 2026 says hydrogen content is not currently measured or reported in commercial aviation fuel specifications.
- The public engine of the Commission's NEATS tool (eurocontrol-asu/PyNeats, commit f7502fe) uses hydrogen content, or H/C, in its soot estimate, with a default of 13.79%. It stores aromatics but does not use them.

Suggested wording for point (d): add "and the hydrogen content by percentage mass, stating whether it was measured or estimated and by which method".

To keep the burden low, an estimate by an accepted method (for example ASTM D3343) could be allowed, with measurement (for example ASTM D7171) optional. EASA's SAMPLE IV report gives D3343 a bias of 0.16% by mass, so the method should always be recorded.

Two supporting points:

1. Let aircraft operators and NEATS use the Article 10(d) values for the Union airports where they uplift. Article 10 gives database access to the Agency and competent authorities, and Article 9(2)-(3) is about reporting the use of sustainable fuel. Airport or period averages are enough; batches mix in airport tanks, so per-flight tracing should not be required.

2. Include hydrogen content in the assessment of fuel content optimisation required by Article 17(6), and in the averages EASA publishes under Article 13(1)(h).

Limits. Reporting this would not by itself reduce any emissions. It need not lower a flight's reported CO2-equivalent: in a small test with artificial weather, more hydrogen lowered modelled soot, but the net contrail effect moved in either direction. I do not know how much hydrogen content varies between EU airports; today it is largely not reported, and this field would show it.

This analysis was prepared with AI assistance and has not been independently reviewed.
