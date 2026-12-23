import RGWRobust

/-! The signed cap over the continuous circuit range in SIGNED.md. -/
noncomputable section
namespace RGW

def adverse : Circuit := ⟨220, 0.42, 1, by norm_num, by norm_num, by norm_num, by norm_num⟩

def allCircuitsOK (P : ℝ) : Prop :=
  ∀ c : Circuit, 0.38 ≤ c.r → c.r ≤ 0.42 → 0 ≤ c.ρ → c.IntervalOK (-P) P 1

theorem adverse_iff {P : ℝ} (hp : 0 ≤ P) :
    allCircuitsOK P ↔ adverse.IntervalOK (-P) P 1 := by
  constructor
  · exact fun test => test adverse (by norm_num [adverse]) le_rfl (by norm_num [adverse])
  · intro test c _ hu hn
    exact adverse.signed_transfer c c.smin hu hn (abs_le.mp c.ratio).2
      (by norm_num) le_rfl hp test

private def va : ℝ := 69074608926531218716 / 10^22
private def vb : ℝ := 69074608926531218717 / 10^22

private theorem root_bracket :
    ∃ v, va < v ∧ v < vb ∧ signedQ 1 (3/220) v = 0 := by
  have hc : Continuous (signedQ 1 (3/220)) := by unfold signedQ; fun_prop
  have h₁ : 0 < signedQ 1 (3/220) va := by norm_num [signedQ, va]
  have h₂ : signedQ 1 (3/220) vb < 0 := by norm_num [signedQ, vb]
  obtain ⟨v, hv, he⟩ := intermediate_value_Ioo' (by norm_num [va, vb] : va ≤ vb)
    hc.continuousOn ⟨h₂, h₁⟩
  exact ⟨v, hv.1, hv.2, he⟩

theorem robust_max :
    ∃ L : ℝ, 780.084606125543 < L ∧ L < 780.084606125544 ∧
      ∀ P : ℝ, 0 ≤ P → (allCircuitsOK P ↔ P ≤ L) := by
  obtain ⟨v, hl, hu, hq⟩ := root_bracket
  have h1 : 0 < va := by norm_num [va]
  have h2 : vb < 3/220 := by norm_num [vb]
  have hv := h1.trans hl
  have hvk := hu.trans h2
  have hs {u w : ℝ} := cap_strict (v := u) (w := w) (by norm_num : (0:ℝ) ≤ 1) le_rfl
    (by norm_num : (0:ℝ) < 3/220) le_rfl
  have hz := mul_lt_mul_of_pos_left (hs h1 hl hvk) (by norm_num : (0:ℝ) < 220^2/0.42)
  have hy := mul_lt_mul_of_pos_left (hs hv hu h2) (by norm_num : (0:ℝ) < 220^2/0.42)
  have mx := adverse.signed_max (by norm_num [adverse]) (by norm_num : (0:ℝ) < 1)
    le_rfl hv (by simpa [adverse, Circuit.quota] using hvk)
    (by simpa [adverse, Circuit.quota] using hq)
  change adverse.MaxBox (-(adverse.watts (signedCap adverse.ρ (adverse.quota 1) v)))
    (adverse.watts (signedCap adverse.ρ (adverse.quota 1) v)) 1 at mx
  rw [show adverse.quota 1 = 3/220 by norm_num [adverse, Circuit.quota]] at mx
  refine ⟨adverse.watts (signedCap 1 (3/220) v), ?_, ?_, ?_⟩
  · exact lt_trans (by norm_num [va, signedCap]) hz
  · exact lt_trans hy (by norm_num [vb, signedCap])
  · exact fun _ hp => (adverse_iff hp).trans (adverse.signed_test mx)

end RGW
