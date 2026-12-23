import RGWStability

/-! A finite secant argument for the three-phase power equations. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

variable {u x y z : Phasors} {ρ : ℝ} {p q : Powers} {t : ℝ}

/-- Two solutions that differ in power at only one phase have well-separated sequence sums. -/
theorem separated (hu : UnitSource u) (hr : |ρ| ≤ 1)
    (hx : Small x) (hy : Small y) (fx : Flow u ρ p x) (fy : Flow u ρ q y)
    (j : Ix) (fixed : ∀ i, i ≠ j → p i = q i) :
    0.7 * mass (x-y) ≤ ‖seqSum u x - seqSum u y‖ := by
  let d := x-y
  let a : Phasors := fun i => if i = j then d i else 0
  have rest : ∀ i, ‖(d-a) i‖ ≤ 0.04 * mass d := by
    intro i
    by_cases ij : i = j
    · simp only [Pi.sub_apply, a, if_pos ij, sub_self, norm_zero]
      exact mul_nonneg (by norm_num) (mass_nn d)
    · have h := component_estimate hu hr hx hy i
      have e : (injection u ρ x - injection u ρ y) i = 0 := by
        rw [Pi.sub_apply, fx i, fy i, fixed i ij, sub_self]
      rw [e, norm_zero] at h
      simp only [Pi.sub_apply, a, if_neg ij, sub_zero]
      change 0.93 * ‖d i‖ ≤ 0 + 0.032 * mass d at h
      linarith [mass_nn d]
  have r : mass (d-a) ≤ 0.12 * mass d :=
    (mass_le rest).trans (by apply le_of_eq; ring)
  have ea : ‖seqSum u a‖ = mass a := by
    simp [seqSum, mass, a, mul_ite, hu j, norm_mul, apply_ite norm]
  have md : mass d ≤ mass (d-a) + mass a := by
    unfold mass
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_le_sum
    intro i _
    simpa using norm_add_le ((d-a) i) (a i)
  have h := (norm_sub_norm_le (seqSum u a) (seqSum u d))
  rw [norm_sub_rev, ← seq_sub, ea] at h
  rw [← seq_sub]
  change 0.7 * mass d ≤ ‖seqSum u d‖
  linarith [seq_le hu (d-a), mass_nn d]

def mix (t : ℝ) (p q : Powers) : Powers := fun i => (1-t)*p i + t*q i

def blend (t : ℝ) (x y : Phasors) : Phasors :=
  fun i => ((1-t : ℝ) : ℂ)*x i + (t : ℂ)*y i

theorem blend_small (ht : 0 ≤ t) (ht' : t ≤ 1) (hx : Small x) (hy : Small y) :
    Small (blend t x y) := by
  intro i
  unfold blend
  refine (norm_add_le _ _).trans ?_
  rw [norm_mul, norm_mul, Complex.norm_real, Complex.norm_real, Real.norm_eq_abs,
    Real.norm_eq_abs, abs_of_nonneg ht, abs_of_nonneg (sub_nonneg.mpr ht')]
  linarith [mul_le_mul_of_nonneg_left (hx i) (sub_nonneg.mpr ht'),
    mul_le_mul_of_nonneg_left (hy i) ht]

theorem blend_voltage (u x y : Phasors) (ρ t : ℝ) (i : Ix) :
    voltage u ρ (blend t x y) i =
      ((1-t : ℝ) : ℂ) * voltage u ρ x i + (t : ℂ) * voltage u ρ y i := by
  simp only [voltage, blend, Finset.sum_add_distrib, ← Finset.mul_sum, Complex.ofReal_sub,
    Complex.ofReal_one]
  ring

theorem blend_seq (u x y : Phasors) (t : ℝ) :
    seqSum u (blend t x y) =
      ((1-t : ℝ) : ℂ) * seqSum u x + (t : ℂ) * seqSum u y := by
  simp only [seqSum, blend, Finset.mul_sum, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intros
  ring

/-- The interpolation error is exactly a product of two endpoint differences. -/
theorem blend_defect (fx : Flow u ρ p x) (fy : Flow u ρ q y)
    (fz : Flow u ρ (mix t p q) z) (i : Ix) :
    (injection u ρ z - injection u ρ (blend t x y)) i =
    ((t*(1-t) : ℝ) : ℂ) * ((x-y) i * conj (voltage u ρ x i - voltage u ρ y i)) := by
  rw [Pi.sub_apply, fz i]
  simp only [mix, Complex.ofReal_add, Complex.ofReal_mul, ← fx i, ← fy i]
  unfold injection
  rw [blend_voltage]
  simp only [blend, Pi.sub_apply, map_add, map_mul, map_sub, map_one, Complex.conj_ofReal,
    Complex.ofReal_sub, Complex.ofReal_one]
  ring

theorem blend_error (hu : UnitSource u) (hr : |ρ| ≤ 1)
    (ht : 0 ≤ t) (ht' : t ≤ 1) (hx : Small x) (hy : Small y) (hz : Small z)
    (fx : Flow u ρ p x) (fy : Flow u ρ q y) (fz : Flow u ρ (mix t p q) z) :
    ‖seqSum u z - seqSum u (blend t x y)‖ ≤ 2.5 * (t*(1-t)) * mass (x-y)^2 := by
  have ht2 := mul_nonneg ht (sub_nonneg.mpr ht')
  have each (i : Ix) :
      ‖(injection u ρ z - injection u ρ (blend t x y)) i‖ ≤
        (t*(1-t) * (2 * mass (x-y))) * ‖(x-y) i‖ := by
    rw [blend_defect fx fy fz, norm_mul, norm_mul, Complex.norm_real, Real.norm_eq_abs,
        abs_of_nonneg ht2, Complex.norm_conj,
        mul_assoc (t*(1-t)) (2 * mass (x-y)) _, mul_comm (2 * mass (x-y))]
    exact mul_le_mul_of_nonneg_left
      (mul_le_mul_of_nonneg_left (drop_le hr u x y i) (norm_nonneg _)) ht2
  have hs := Finset.sum_le_sum (s := Finset.univ) (fun i _ => each i)
  rw [← Finset.mul_sum] at hs
  rw [← seq_sub]
  refine (seq_le hu _).trans ((stable hu hr hz (blend_small ht ht' hx hy)).trans ?_)
  refine (mul_le_mul_of_nonneg_left hs (by norm_num : (0:ℝ) ≤ 1.25)).trans ?_
  unfold mass
  exact le_of_eq (by ring)

theorem chord_identity (t : ℝ) (a b : ℂ) :
    ‖((1-t : ℝ) : ℂ) * a + (t : ℂ) * b‖^2 =
    (1-t)*‖a‖^2 + t*‖b‖^2 - t*(1-t)*‖a-b‖^2 := by
  simp only [Complex.sq_norm, Complex.normSq_apply, Complex.add_re, Complex.add_im,
    Complex.sub_re, Complex.sub_im, Complex.mul_re, Complex.mul_im,
    Complex.ofReal_re, Complex.ofReal_im]
  ring

/-- The squared measurement lies below its chord, with an explicit remainder. -/
theorem secant (hu : UnitSource u) (hr : |ρ| ≤ 1)
    (ht : 0 ≤ t) (ht' : t ≤ 1) (hx : Small x) (hy : Small y) (hz : Small z)
    (fx : Flow u ρ p x) (fy : Flow u ρ q y) (fz : Flow u ρ (mix t p q) z)
    (j : Ix) (fixed : ∀ i, i ≠ j → p i = q i) :
    ‖seqSum u z‖^2 + 0.25 * (t*(1-t)) * mass (x-y)^2 ≤
      (1-t)*‖seqSum u x‖^2 + t*‖seqSum u y‖^2 := by
  have h := blend_error hu hr ht ht' hx hy hz fx fy fz
  have gap := separated hu hr hx hy fx fy j fixed
  have weight := mul_nonneg ht (sub_nonneg.mpr ht')
  have hsq := mul_self_le_mul_self
    (mul_nonneg (by norm_num : (0:ℝ) ≤ 0.7) (mass_nn _)) gap
  have bound : ‖seqSum u z‖ + ‖seqSum u (blend t x y)‖ ≤ 0.096 := by
    linarith [seq_small hu hz, seq_small hu (blend_small ht ht' hx hy)]
  have diff := (norm_sub_norm_le _ _).trans h
  have e : ‖seqSum u z‖^2 - ‖seqSum u (blend t x y)‖^2 ≤
      (2.5 * (t*(1-t)) * mass (x-y)^2) * 0.096 := by
    rw [sq_sub_sq, mul_comm (_ + _) (_ - _)]
    exact mul_le_mul diff bound (add_nonneg (norm_nonneg _) (norm_nonneg _))
      (mul_nonneg (mul_nonneg (by norm_num) weight) (sq_nonneg _))
  rw [blend_seq, chord_identity] at e
  linarith only [e, mul_le_mul_of_nonneg_left hsq weight]

end RGW
