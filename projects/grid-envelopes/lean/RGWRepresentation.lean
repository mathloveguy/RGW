import RGWPattern

/-! Symmetry and real coordinates for a singleton-power corner. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

private def flipIndex : Ix → Ix := ![0, 2, 1]

private theorem source_flip (i : Ix) : conj (source (flipIndex i)) = source i := by
  have htwo : conj (2 : ℂ) = 2 := map_ofNat _ _
  fin_cases i <;> simp [flipIndex, source, htwo]
  ring

private theorem sum_flip (y : Phasors) :
    (∑ i, conj (y (flipIndex i))) = conj (∑ i, y i) := by
  simp [Fin.sum_univ_three, flipIndex, add_comm, add_left_comm, add_assoc]

private theorem conjugate_invariance {t p ρ : ℝ} {y : Phasors} (hr : |ρ| ≤ 1)
    (hy : Small y) (f : Flow source ρ (pattern t p) y) :
    ∀ i, conj (y (flipIndex i)) = y i := by
  let z : Phasors := fun i => conj (y (flipIndex i))
  have hz : Small z := fun i => by simpa [z] using hy (flipIndex i)
  have hv (i : Ix) : voltage source ρ z i = conj (voltage source ρ y (flipIndex i)) := by
    simp [voltage, z, sum_flip, source_flip]
  have hf : Flow source ρ (pattern t p) z := by
    intro i
    have he := congrArg (conj : ℂ → ℂ) (f (flipIndex i))
    have hp : pattern t p (flipIndex i) = pattern t p i := by fin_cases i <;> rfl
    simp only [injection, map_mul, Complex.conj_conj, Complex.conj_ofReal, hp] at he
    simpa only [injection, hv, Complex.conj_conj, z] using he
  exact congrFun (unique_small unit_source hr hz hy hf f)

private theorem normSq_shift (x : ℝ) :
    Complex.normSq (source 1 + (x : ℂ)) = 1-x+x^2 := by
  have hs := Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)
  norm_num [Complex.normSq_apply, source, Complex.div_re, Complex.div_im, Complex.mul_re,
    Complex.mul_im]
  nlinarith

theorem extract_triple {t p ρ : ℝ} {y : Phasors} (hr : |ρ| ≤ 1) (hy : Small y)
    (f : Flow source ρ (pattern t p) y) :
    ∃ a b x : ℝ, Triple t p ρ a b x ∧ y = levels a b x := by
  have hsym := conjugate_invariance hr hy f
  obtain ⟨a, ha⟩ := Complex.conj_eq_iff_real.mp (show conj (y 0) = y 0 from hsym 0)
  have hy2 : conj (y 1) = y 2 := hsym 2
  have hreal : conj ((ρ : ℂ) * ∑ i, y i) = (ρ : ℂ) * ∑ i, y i := by
    rw [map_mul, Complex.conj_ofReal, ← sum_flip]
    simp_rw [hsym]
  obtain ⟨x, hx⟩ := Complex.conj_eq_iff_real.mp hreal
  have hax : |a| ≤ 0.016 := by simpa [ha, Real.norm_eq_abs] using hy 0
  have hxn : |x| ≤ 0.05 := by
    have hs : ‖∑ i, y i‖ ≤ 3 * 0.016 := (norm_sum_le _ _).trans (mass_le hy)
    have he := congrArg norm hx
    simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs] at he
    linarith [mul_le_mul hr hs (norm_nonneg _) (by norm_num)]
  let d := source 1 + (x : ℂ)
  have hd : 0.95 ≤ ‖d‖ := by
    have h := norm_sub_norm_le (source 1) d
    have he : source 1 - d = -(x : ℂ) := by dsimp [d]; ring
    rw [he, unit_source 1, norm_neg, Complex.norm_real, Real.norm_eq_abs] at h
    linarith
  have hd0 : d ≠ 0 := norm_pos_iff.mp (by linarith)
  have hdc : conj d ≠ 0 := by simpa using hd0
  have he := f 1
  change y 1 * conj (source 1 + y 1 + (ρ : ℂ) * ∑ i, y i) = (p : ℂ) at he
  rw [hx, show source 1 + y 1 + (x : ℂ) = d + y 1 by dsimp [d]; ring,
    map_add, mul_add, Complex.mul_conj] at he
  let b : ℝ := (p - Complex.normSq (y 1)) / Complex.normSq d
  have hbcast : (b : ℂ) * (Complex.normSq d : ℂ) = p - (Complex.normSq (y 1) : ℂ) := by
    dsimp [b]
    push_cast
    exact div_mul_cancel₀ _ (by exact_mod_cast (mt Complex.normSq_eq_zero.mp hd0))
  have hy1 : y 1 = (b : ℂ)*d := by
    apply mul_right_cancel₀ hdc
    rw [mul_assoc, Complex.mul_conj, hbcast]
    linear_combination he
  have hble : |b| ≤ 0.02 := by
    have hyb := hy 1
    rw [hy1, norm_mul, Complex.norm_real, Real.norm_eq_abs] at hyb
    linarith [mul_le_mul_of_nonneg_left hd (abs_nonneg b)]
  have hy2' : y 2 = (b : ℂ) * (source 2 + x) := by
    rw [← hy2, hy1, map_mul, Complex.conj_ofReal, show conj d = source 2 + x by
      simp only [d, map_add, Complex.conj_ofReal]
      rw [show conj (source 1) = source 2 from source_flip 2]]
  have hfirst := f 0
  change y 0 * conj (1 + y 0 + (ρ : ℂ) * ∑ i, y i) = (t : ℂ) at hfirst
  rw [hx, ha] at hfirst
  simp only [map_add, map_one, Complex.conj_ofReal] at hfirst
  have hfR : a * (1 + a + x) = t := by exact_mod_cast hfirst
  have hother : b*(1+b)*Complex.normSq d = p := by
    have hc : (b : ℂ)*(1+b)*(Complex.normSq d : ℂ) = p := by
      rw [← Complex.mul_conj]
      rw [hy1, ← Complex.mul_conj] at he
      simp only [map_mul, Complex.conj_ofReal] at he
      linear_combination he
    exact_mod_cast hc
  have hs12 : source 1 + source 2 = -1 := by simp [source]; ring
  have hsum : (∑ i, y i) = (a : ℂ) + (2*x-1)*b := by
    rw [Fin.sum_univ_three, ha, hy1, hy2']
    dsimp only [d]
    linear_combination (b : ℂ)*hs12
  rw [hsum] at hx
  refine ⟨a, b, x, ⟨by linarith, hble, hxn, by linarith, ?_, ?_⟩, ?_⟩
  · simpa only [d, normSq_shift] using hother
  · exact_mod_cast hx.symm
  · funext i
    fin_cases i
    · exact ha
    · exact hy1
    · exact hy2'

end RGW
