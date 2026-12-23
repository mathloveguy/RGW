import RGWFlow

/-! Error bounds directly from the power equation. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

def mass (x : Phasors) : ℝ := ∑ i, ‖x i‖

theorem mass_nn (x : Phasors) : 0 ≤ mass x :=
  Finset.sum_nonneg (fun _ _ ↦ norm_nonneg _)

theorem coord_mass (x : Phasors) (i : Ix) : ‖x i‖ ≤ mass x :=
  Finset.single_le_sum (f := fun j => ‖x j‖) (fun _ _ ↦ norm_nonneg _) (Finset.mem_univ i)

theorem mass_le {x : Phasors} {a : ℝ} (h : ∀ i, ‖x i‖ ≤ a) : mass x ≤ 3 * a := by
  unfold mass
  rw [Fin.sum_univ_three]
  linarith [h 0, h 1, h 2]

variable {u x y : Phasors} {ρ : ℝ}

theorem seq_le (hu : UnitSource u) (x : Phasors) : ‖seqSum u x‖ ≤ mass x := by
  unfold seqSum mass
  apply (norm_sum_le _ _).trans
  exact Finset.sum_le_sum fun i _ => by rw [norm_mul, hu i, one_mul]

theorem seq_sub (u x y : Phasors) : seqSum u (x - y) = seqSum u x - seqSum u y := by
  simp only [seqSum, Pi.sub_apply, mul_sub, Finset.sum_sub_distrib]

theorem seq_small (hu : UnitSource u) (hx : Small x) : ‖seqSum u x‖ ≤ 0.048 := by
  exact (seq_le hu x).trans ((mass_le hx).trans (by norm_num))

theorem drop_le (hr : |ρ| ≤ 1) (u x y : Phasors) (i : Ix) :
    ‖voltage u ρ x i - voltage u ρ y i‖ ≤ 2 * mass (x - y) := by
  have id : voltage u ρ x i - voltage u ρ y i =
      (x - y) i + (ρ : ℂ) * ∑ j, (x - y) j := by
    simp only [voltage, Pi.sub_apply, Finset.sum_sub_distrib]
    ring
  rw [id]
  refine (norm_add_le _ _).trans ?_
  rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, two_mul]
  exact add_le_add (coord_mass _ i)
    ((mul_le_of_le_one_left (norm_nonneg _) hr).trans (norm_sum_le _ _))

theorem component_estimate (hu : UnitSource u) (hr : |ρ| ≤ 1)
    (hx : Small x) (hy : Small y) (i : Ix) :
    0.93 * ‖(x-y) i‖ ≤ ‖(injection u ρ x - injection u ρ y) i‖ + 0.032 * mass (x-y) := by
  have eq : conj (voltage u ρ x i) * (x-y) i =
      (injection u ρ x - injection u ρ y) i - y i * conj (voltage u ρ x i - voltage u ρ y i) := by
    simp only [Pi.sub_apply, injection, map_sub]
    ring
  calc
    _ ≤ ‖conj (voltage u ρ x i)‖ * ‖(x-y) i‖ :=
      mul_le_mul_of_nonneg_right (by simpa only [Complex.norm_conj] using (small_voltage hu hr hx i).1) (norm_nonneg _)
    _ = ‖conj (voltage u ρ x i) * (x-y) i‖ := (norm_mul _ _).symm
    _ ≤ _ := by
      rw [eq]
      refine (norm_sub_le _ _).trans (add_le_add le_rfl ?_)
      rw [norm_mul, Complex.norm_conj]
      exact (mul_le_mul (hy i) (drop_le hr u x y i) (norm_nonneg _) (by norm_num)).trans
        (by apply le_of_eq; ring)

theorem stable (hu : UnitSource u) (hr : |ρ| ≤ 1)
    (hx : Small x) (hy : Small y) :
    mass (x-y) ≤ 1.25 * mass (injection u ρ x - injection u ρ y) := by
  have hs := Finset.sum_le_sum (s := Finset.univ) (fun i _ => component_estimate hu hr hx hy i)
  rw [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ,
      Fintype.card_fin, nsmul_eq_mul] at hs
  have hn := mass_nn (x-y)
  unfold mass at *
  norm_num only [Nat.cast_ofNat] at hs
  linarith

theorem unique_small (hu : UnitSource u) (hr : |ρ| ≤ 1) {p : Powers}
    (hx : Small x) (hy : Small y) (fx : Flow u ρ p x) (fy : Flow u ρ p y) : x = y := by
  have h := stable hu hr hx hy
  have e : injection u ρ x = injection u ρ y := funext fun i => (fx i).trans (fy i).symm
  rw [e, sub_self, show mass 0 = 0 by simp [mass], mul_zero] at h
  exact sub_eq_zero.mp (funext fun i => norm_le_zero_iff.mp ((coord_mass _ i).trans h))

theorem error_bound (hu : UnitSource source) {p : Powers} {ε : ℝ}
    (hx : Small x) (fx : Flow source 1 p x) (he : 0 ≤ ε) (hy : Approx p y ε) :
    ‖seqSum source y - seqSum source x‖ ≤ 4 * ε := by
  rw [← seq_sub]
  have h : ∀ i, ‖(injection source 1 y - injection source 1 x) i‖ ≤ ε := by
    intro i
    rw [Pi.sub_apply, fx i]
    exact hy.2 i
  exact (seq_le hu _).trans ((stable hu (by norm_num) hy.1 hx).trans
    ((mul_le_mul_of_nonneg_left (mass_le h) (by norm_num : (0:ℝ) ≤ 1.25)).trans (by linarith)))

end RGW
