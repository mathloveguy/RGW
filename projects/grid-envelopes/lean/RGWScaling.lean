import RGWNeutral

/-! Comparing circuits by scaling a current and bounding the resulting defect. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

namespace Scaling

variable {x y : Phasors} {p ρ q : ℝ}

private def stretch (q : ℝ) (z : Phasors) : Phasors := fun i => (q : ℂ)*z i

private theorem scaled_small (hx : Small x) (h0 : 0 ≤ q) (h1 : q ≤ 1) :
    Small (stretch q x) := by
  intro i
  rw [stretch, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg h0]
  exact (mul_le_of_le_one_left (norm_nonneg _) h1).trans (hx i)

private theorem scaled_seq (q : ℝ) (x : Phasors) :
    seqSum source (stretch q x) = (q : ℂ)*seqSum source x := by
  unfold seqSum
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  unfold stretch
  ring

private theorem scaled_voltage (ρ q : ℝ) (x : Phasors) (i : Ix) :
    voltage source ρ (stretch q x) i = source i + (q:ℂ)*(voltage source ρ x i - source i) := by
  simp only [voltage, stretch, ← Finset.mul_sum]
  ring

private theorem small_drop (hx : Small x) (hr : |ρ| ≤ 1) (i : Ix) :
    ‖voltage source ρ x i - source i‖ ≤ 0.064 := by
  have hi : ‖(ρ:ℂ)*∑ j, x j‖ ≤ 0.048 := by
    rw [norm_mul, Complex.norm_real, Real.norm_eq_abs]
    refine (mul_le_of_le_one_left (norm_nonneg _) hr).trans ?_
    exact (norm_sum_le _ _).trans ((mass_le hx).trans (by norm_num))
  rw [voltage, add_assoc, add_sub_cancel_left]
  linarith [norm_add_le (x i) ((ρ:ℂ)*∑ j, x j), hx i]

private theorem signed_mass (hx : Small x) (hr : |ρ| ≤ 1)
    (fx : Flow source ρ (pattern p (-p)) x) (hp : 0 ≤ p) : mass x ≤ 3.75*p := by
  have hv : mass (injection source ρ x) ≤ 3*p := by
    apply mass_le
    intro i
    rw [fx i, Complex.norm_real, Real.norm_eq_abs]
    fin_cases i <;> simp [pattern, abs_of_nonneg hp]
  have hs := stable unit_source hr hx (show Small 0 by intro i; norm_num)
  have hz : injection source ρ 0 = 0 := by ext i; simp [injection]
  rw [hz, sub_zero, sub_zero] at hs
  linarith

private theorem scaled_defect (hx : Small x) (hr : |ρ| ≤ 1)
    (h0 : 0 ≤ q) (h1 : q ≤ 1) :
    mass (injection source ρ (stretch q x) - stretch q (injection source ρ x)) ≤
      q*(1-q)*0.064*mass x := by
  unfold mass
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i _
  have he : (injection source ρ (stretch q x) - stretch q (injection source ρ x)) i =
      -((q:ℂ)*(1-q)) * conj (voltage source ρ x i - source i) * x i := by
    simp only [Pi.sub_apply, stretch, injection]
    rw [scaled_voltage]
    simp only [map_add, map_mul, map_sub, Complex.conj_ofReal]
    ring
  rw [he, norm_mul, norm_mul, norm_neg, norm_mul, Complex.norm_conj,
    ← Complex.ofReal_one, ← Complex.ofReal_sub, Complex.norm_real, Complex.norm_real,
    Real.norm_eq_abs, Real.norm_eq_abs, abs_of_nonneg h0, abs_of_nonneg (sub_nonneg.mpr h1)]
  exact mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left (small_drop hx hr i) (mul_nonneg h0 (sub_nonneg.mpr h1)))
    (norm_nonneg _)


theorem signed_value (hx : Small x) (hr : |ρ| ≤ 1) (hn : 0 ≤ ρ)
    (fx : Flow source ρ (pattern p (-p)) x) (hp : 0 ≤ p) :
    p ≤ ‖seqSum source x‖ := by
  obtain ⟨a, b, u, st, rfl⟩ := extract_triple hr hx fx
  rw [magnitude_levels]
  exact (Neutral.value_lower st hp hn).2.trans (le_abs_self _)

theorem signed_neutral {σ : ℝ} (hx : Small x) (hy : Small y)
    (hn : 0 ≤ ρ) (h : ρ ≤ σ) (hs : σ ≤ 1)
    (fx : Flow source ρ (pattern p (-p)) x) (fy : Flow source σ (pattern p (-p)) y)
    (hp : 0 ≤ p) : ‖seqSum source x‖ ≤ ‖seqSum source y‖ := by
  have hr : |ρ| ≤ 1 := by rw [abs_of_nonneg hn]; exact h.trans hs
  have hs' : |σ| ≤ 1 := by rw [abs_of_nonneg (hn.trans h)]; exact hs
  obtain ⟨a, b, u, st, rfl⟩ := extract_triple hr hx fx
  obtain ⟨a', b', u', st', rfl⟩ := extract_triple hs' hy fy
  rw [magnitude_levels, magnitude_levels,
    abs_of_nonneg (hp.trans (Neutral.value_lower st hp hn).2)]
  exact (Neutral.neutral_mono st st' hp hn h hs).trans (le_abs_self _)

private theorem signed_stretch (fx : Flow source ρ (pattern p (-p)) x)
    (fy : Flow source ρ (pattern (q*p) (-(q*p))) y) :
    injection source ρ y = stretch q (injection source ρ x) := by
  funext i
  rw [fy i, stretch, fx i]
  fin_cases i <;> simp [pattern]


/-- Shrinking the power box by q changes the sequence magnitude by a factor
    of at most q * (1 + 0.3 * (1-q)). -/
theorem signed_scale (hx : Small x) (hy : Small y) (hr : |ρ| ≤ 1) (hn : 0 ≤ ρ)
    (fx : Flow source ρ (pattern p (-p)) x)
    (fy : Flow source ρ (pattern (q*p) (-(q*p))) y)
    (hp : 0 ≤ p) (h0 : 0 ≤ q) (h1 : q ≤ 1) :
    ‖seqSum source y‖ ≤ q*(1+0.3*(1-q))*‖seqSum source x‖ := by
  have hδ := mul_nonneg h0 (sub_nonneg.mpr h1)
  have mx : mass x ≤ 3.75*‖seqSum source x‖ := by
    linarith only [signed_mass hx hr fx hp, signed_value hx hr hn fx hp]
  have hd := scaled_defect hx hr h0 h1
  rw [← signed_stretch fx fy] at hd
  have hs := stable unit_source hr (scaled_small hx h0 h1) hy
  have he := seq_le unit_source (stretch q x - y)
  rw [seq_sub, norm_sub_rev] at he
  have ht := (norm_sub_norm_le _ _).trans he
  rw [scaled_seq, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg h0] at ht
  linarith only [hs, hd, ht, mul_le_mul_of_nonneg_left mx hδ]

theorem compensation {u : ℝ} (hu : 0 ≤ u) (h0 : 0 ≤ q) (h1 : q ≤ 1) (h : q ≤ u^2) :
    q*(1+0.3*(1-q)) ≤ u := by
  have a : q * (1+0.3*(1-q))^2 ≤ 1 := by
    have pos : 0 ≤ (1-q) * (0.4+0.51*(1-q)+0.09*(1-q)^2) := by
      have h' := sub_nonneg.mpr h1
      positivity
    linarith only [pos]
  have hh := mul_le_mul_of_nonneg_left a h0
  exact le_of_sq_le_sq (by linarith only [hh, h]) hu

end Scaling
end RGW
