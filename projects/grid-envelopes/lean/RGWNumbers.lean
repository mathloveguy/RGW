import RGWBenchmark
import RGWCaps

/-! Numerical conclusions derived from the exact formulas, with no input solver oracle. -/
noncomputable section
namespace RGW

theorem export_1770 (a : ℝ) : reference.IntervalOK 0 a 1 ↔ a ≤ 1770 := by
  rw [reference.export_exact (by norm_num [reference]) (by norm_num) (by norm_num)]
  norm_num [reference]

private def asymmetricQ (b : ℝ) : ℝ :=
  let d := 1 - 3*b
  (d^2 - (3/230)*d + (3/230)^2)*b*(1+b) + 1300/132250*d^2

private theorem asymmetric_root :
    ∃ b, -0.010055420080603579 < b ∧ b < -0.010055420080603578 ∧ asymmetricQ b = 0 := by
  have hc : Continuous asymmetricQ := by unfold asymmetricQ; fun_prop
  obtain ⟨b, hb, he⟩ := intermediate_value_Ioo
    (by norm_num : (-0.010055420080603579:ℝ) ≤ -0.010055420080603578) hc.continuousOn
    (show 0 ∈ Set.Ioo _ _ from ⟨by norm_num [asymmetricQ], by norm_num [asymmetricQ]⟩)
  exact ⟨b, hb.1, hb.2, he⟩

private theorem root_box :
    ∃ a b x, Triple (a*(1+x+a)) (-1300/132250) 1 a b x ∧ distinctValue a b x = 3/230 ∧
      0.002860741204077620 ≤ a ∧ a ≤ 0.002860741204077622 ∧
      0.012661527332304468 ≤ x ∧ x ≤ 0.012661527332304469 := by
  obtain ⟨b, hl, hu, he⟩ := asymmetric_root
  let x := (3/230)/(1-3*b)
  let a := (3/230)+(1+x)*b
  have hd : 0 < 1-3*b := by linarith
  have xl : 0.012661527332304468 ≤ x := by
    unfold x
    rw [le_div_iff₀ hd]
    linarith
  have xu : x ≤ 0.012661527332304469 := by
    unfold x
    rw [div_le_iff₀ hd]
    linarith
  have al : 0.002860741204077620 ≤ a := by
    unfold a
    have u := mul_le_mul (add_le_add_left xu 1) (neg_le_neg hl.le)
      (show 0 ≤ -b by linarith) (by norm_num)
    linarith
  have au : a ≤ 0.002860741204077622 := by
    unfold a
    have v := mul_le_mul (add_le_add_left xl 1) (neg_le_neg hu.le)
      (by norm_num) (show 0 ≤ 1+x by linarith)
    linarith
  refine ⟨a, b, x, ?_, by unfold distinctValue a; ring, al, au, xl, xu⟩
  refine ⟨abs_le.mpr ⟨by linarith, by linarith⟩, abs_le.mpr ⟨by linarith, by linarith⟩,
    abs_le.mpr ⟨by linarith, by linarith⟩, rfl, ?_, ?_⟩
  · have eq : (b*(1+b)*(1-x+x^2) + 1300/132250) * (1-3*b)^2 = asymmetricQ b := by
      unfold x asymmetricQ
      dsimp only
      field_simp
      ring
    rw [he] at eq
    linarith only [(mul_eq_zero.mp eq).resolve_right (pow_ne_zero 2 hd.ne')]
  · unfold a
    have hx : x*(1-3*b) = 3/230 := div_mul_cancel₀ _ hd.ne'
    linarith only [hx]

theorem asymmetric_bracket :
    ∃ L : ℝ, 384.205611037688 < L ∧ L < 384.205611037689 ∧ reference.MaxBox (-1300) L 1 := by
  obtain ⟨a, b, x, st, hv, al, au, xl, xu⟩ := root_box
  let t := a*(1+x+a)
  have tl : 384.205611037688 < 132250*t := by
    have ht := mul_le_mul al (add_le_add (add_le_add_left xl 1) al) (by norm_num)
      (show 0 ≤ a by linarith)
    unfold t
    linarith only [ht]
  have tu : 132250*t < 384.205611037689 := by
    have ht := mul_le_mul au (add_le_add (add_le_add_left xu 1) au)
      (show 0 ≤ 1+x+a by linarith) (by norm_num)
    unfold t
    linarith only [ht]
  refine ⟨132250*t, tl, tu, ?_⟩
  have h : reference.MaxBox (reference.watts (-1300/132250)) (reference.watts t) 1 :=
    reference.maximal (by norm_num [reference]) (by norm_num [abs_lt])
      (by rw [abs_lt]; constructor <;> linarith) (by linarith) ⟨a,b,x,st,by simpa [Circuit.quota,reference] using hv⟩
  rwa [show reference.watts (-1300/132250) = -1300 by norm_num [Circuit.watts, reference],
    show reference.watts t = 132250*t by norm_num [Circuit.watts, reference]] at h

end RGW
