import RGWCore

/-! Fixed-point existence and recovery of the small-current bound from the voltage floor. -/
noncomputable section
open scoped ComplexConjugate BigOperators NNReal
namespace RGW

private theorem drop_bound {ρ : ℝ} (hr : |ρ| ≤ 1) {h : Phasors} {b : ℝ}
    (hb : ∀ j, ‖h j‖ ≤ b) (i : Ix) : ‖h i + (ρ : ℂ) * ∑ j, h j‖ ≤ 4 * b := by
  have hs : ‖∑ j, h j‖ ≤ 3*b := by
    refine (norm_sum_le _ _).trans ?_
    rw [Fin.sum_univ_three]
    linarith [hb 0, hb 1, hb 2]
  calc
    _ ≤ ‖h i‖ + ‖(ρ : ℂ)‖ * ‖∑ j, h j‖ := by simpa using norm_add_le (h i) ((ρ : ℂ) * ∑ j, h j)
    _ ≤ b + 1 * (3*b) := add_le_add (hb i) (mul_le_mul (by simpa [Real.norm_eq_abs] using hr) hs (norm_nonneg _) (by norm_num))
    _ = _ := by ring

private theorem voltage_range {u h : Phasors} (hu : UnitSource u) {ρ : ℝ}
    (hr : |ρ| ≤ 1) {b : ℝ} (hb : ∀ j, ‖h j‖ ≤ b) (i : Ix) :
    1 - 4*b ≤ ‖voltage u ρ h i‖ ∧ ‖voltage u ρ h i‖ ≤ 1 + 4*b := by
  have hd : ‖voltage u ρ h i - u i‖ ≤ 4*b := by
    simpa [voltage, add_sub_cancel_left, add_assoc] using drop_bound hr hb i
  have h1 := norm_sub_norm_le (u i) (voltage u ρ h i)
  rw [norm_sub_rev, hu i] at h1
  have h2 := norm_sub_norm_le (voltage u ρ h i) (u i)
  rw [hu i] at h2
  constructor <;> linarith

theorem small_voltage {u h : Phasors} (hu : UnitSource u) {ρ : ℝ} (hr : |ρ| ≤ 1)
    (hh : Small h) (i : Ix) : 0.93 ≤ ‖voltage u ρ h i‖ ∧ ‖voltage u ρ h i‖ ≤ 1.07 := by
  have hd := voltage_range hu hr hh i
  constructor <;> linarith [hd.1, hd.2]

theorem enter_small {u h : Phasors} (hu : UnitSource u) {ρ : ℝ} (hr : |ρ| ≤ 1)
    {p : Powers} (hp : InDomain p) (hf : Flow u ρ p h)
    (floor : ∀ i, (5:ℝ)/6 ≤ ‖voltage u ρ h i‖) : Small h := by
  have hprod (i : Ix) : ‖h i‖ * ‖voltage u ρ h i‖ ≤ 0.0141 := by
    have hn := congrArg norm (hf i)
    simpa [injection, Real.norm_eq_abs] using hn.trans_le (by simpa [Real.norm_eq_abs] using hp i)
  have hb (i : Ix) : ‖h i‖ ≤ 0.01692 := by
    linarith [hprod i, mul_le_mul_of_nonneg_left (floor i) (norm_nonneg (h i))]
  intro i
  have hv := (voltage_range hu hr hb i).1
  linarith [hprod i, mul_le_mul_of_nonneg_left hv (norm_nonneg (h i))]

private def update (u : Phasors) (ρ : ℝ) (p : Powers) (h : Phasors) : Phasors :=
  fun i => (p i : ℂ) / conj (voltage u ρ h i)

private theorem update_small {u h : Phasors} (hu : UnitSource u) {ρ : ℝ}
    (hr : |ρ| ≤ 1) {p : Powers} (hp : InDomain p) (hh : Small h) :
    Small (update u ρ p h) := by
  intro i
  have hv := (small_voltage hu hr hh i).1
  simp only [update, norm_div, Complex.norm_real, Complex.norm_conj, Real.norm_eq_abs]
  apply (div_le_iff₀ (by linarith)).2
  linarith [hp i]

private theorem nonzero_conj {u h : Phasors} (hu : UnitSource u) {ρ : ℝ}
    (hr : |ρ| ≤ 1) (hh : Small h) (i : Ix) : conj (voltage u ρ h i) ≠ 0 := by
  apply norm_pos_iff.mp
  rw [Complex.norm_conj]
  linarith [(small_voltage hu hr hh i).1]

private theorem voltage_lipschitz {u x y : Phasors} {ρ : ℝ} (hr : |ρ| ≤ 1) (i : Ix) :
    ‖voltage u ρ x i - voltage u ρ y i‖ ≤ 4 * ‖x-y‖ := by
  have he : voltage u ρ x i - voltage u ρ y i =
      (x-y) i + (ρ : ℂ) * ∑ j, (x-y) j := by
    simp only [voltage, Pi.sub_apply, Finset.sum_sub_distrib]
    ring
  rw [he]
  exact drop_bound hr (norm_le_pi_norm (x-y)) i

private theorem update_lipschitz {u x y : Phasors} (hu : UnitSource u) {ρ : ℝ}
    (hr : |ρ| ≤ 1) {p : Powers} (hp : InDomain p) (hx : Small x) (hy : Small y) :
    ‖update u ρ p x - update u ρ p y‖ ≤ (1/2:ℝ)*‖x-y‖ := by
  apply (pi_norm_le_iff_of_nonneg (by positivity)).2
  intro i
  let a := conj (voltage u ρ x i)
  let b := conj (voltage u ρ y i)
  have ha : a ≠ 0 := nonzero_conj hu hr hx i
  have hb : b ≠ 0 := nonzero_conj hu hr hy i
  have hden : (0.93:ℝ)*0.93 ≤ ‖a‖*‖b‖ := by
    apply mul_le_mul _ _ (by norm_num) (norm_nonneg _)
    · simpa [a] using (small_voltage hu hr hx i).1
    · simpa [b] using (small_voltage hu hr hy i).1
  have hdiff : ‖b-a‖ ≤ 4*‖x-y‖ := by
    dsimp only [a,b]
    rw [← map_sub, Complex.norm_conj, norm_sub_rev]
    exact voltage_lipschitz hr i
  have hquot : (p i : ℂ)/a - (p i : ℂ)/b = (p i : ℂ)*(b-a)/(a*b) := by
    rw [div_sub_div _ _ ha hb]
    ring
  change ‖(p i : ℂ)/a - (p i : ℂ)/b‖ ≤ _
  rw [hquot, norm_div, norm_mul, norm_mul, Complex.norm_real, Real.norm_eq_abs,
    div_le_iff₀ (mul_pos (norm_pos_iff.mpr ha) (norm_pos_iff.mpr hb))]
  have hi := mul_le_mul (hp i) hdiff (norm_nonneg _) (by norm_num)
  have hd := mul_le_mul_of_nonneg_left hden (show 0 ≤ (1/2:ℝ)*‖x-y‖ by positivity)
  linarith [norm_nonneg (x-y)]

private theorem small_iff_mem {h : Phasors} :
    Small h ↔ h ∈ Metric.closedBall (0 : Phasors) 0.016 := by
  rw [Metric.mem_closedBall, dist_zero_right]
  exact (pi_norm_le_iff_of_nonneg (by norm_num)).symm

theorem flow_exists {u : Phasors} (hu : UnitSource u) {ρ : ℝ} (hr : |ρ| ≤ 1)
    {p : Powers} (hp : InDomain p) : ∃ h : Phasors, Small h ∧ Flow u ρ p h := by
  let s := Metric.closedBall (0 : Phasors) 0.016
  let f := update u ρ p
  have hs : IsComplete s := Metric.isClosed_closedBall.isComplete
  have hm : Set.MapsTo f s s := fun _ hx =>
    small_iff_mem.mp (update_small hu hr hp (small_iff_mem.mpr hx))
  have hc : ContractingWith (1/2 : ℝ≥0) (hm.restrict f s s) := by
    refine ⟨by change (1:ℝ)/2 < 1; norm_num, LipschitzWith.of_dist_le_mul ?_⟩
    intro x y
    change dist (f x.val) (f y.val) ≤ _ * dist x.val y.val
    simp only [dist_eq_norm, NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat]
    exact update_lipschitz hu hr hp (small_iff_mem.mpr x.property) (small_iff_mem.mpr y.property)
  have hzero : (0 : Phasors) ∈ s := Metric.mem_closedBall.mpr (by norm_num)
  obtain ⟨h, hh, hfix, _⟩ := ContractingWith.exists_fixedPoint' hs hm hc hzero (edist_ne_top _ _)
  have hsmall := small_iff_mem.mpr hh
  refine ⟨h, hsmall, fun i => ?_⟩
  have hi : (p i : ℂ) / conj (voltage u ρ h i) = h i := congrFun hfix i
  exact ((div_eq_iff (nonzero_conj hu hr hsmall i)).mp hi).symm

end RGW
