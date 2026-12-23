import RGWFrontier

/-! Reconstructing actual complex currents from a scalar threshold. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

namespace Triple

variable {t p ρ a b x : ℝ}

theorem level_shift (st : Triple t p ρ a b x) :
    (ρ : ℂ) * ∑ i, levels a b x i = (x : ℂ) := by
  have hw := congrArg Complex.ofReal st.shift
  push_cast at hw
  have zero := source_zero
  rw [Fin.sum_univ_three, show source 0 = 1 by rfl] at zero
  rw [Fin.sum_univ_three]
  change (ρ:ℂ) * ((a:ℂ) + b * (source 1 + x) + b * (source 2 + x)) = (x:ℂ)
  linear_combination (ρ:ℂ)*b*zero - hw

private theorem balanced_prod (i : Ix) (hi : i ≠ 0) (x : ℝ) :
    (source i + (x:ℂ)) * conj (source i + (x:ℂ)) = ((1-x+x^2:ℝ):ℂ) := by
  have hs := Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)
  rw [Complex.mul_conj]
  congr 1
  fin_cases i
  · contradiction
  all_goals
    norm_num [source, Complex.normSq_apply, Complex.div_re, Complex.div_im, Complex.mul_re,
      Complex.mul_im]
    nlinarith

private theorem other_level (i : Ix) (hi : i ≠ 0) (a b x : ℝ) :
    levels a b x i = b * (source i + x) :=
  by fin_cases i <;> first | contradiction | rfl

theorem levels_flow (st : Triple t p ρ a b x) :
    Flow source ρ (pattern t p) (levels a b x) := by
  intro i
  unfold injection voltage
  rw [st.level_shift]
  by_cases hi : i = 0
  · subst i
    change (a:ℂ) * conj (1 + (a:ℂ) + x) = (t:ℂ)
    rw [← st.first]
    simp only [map_add, map_one, Complex.conj_ofReal]
    push_cast
    ring
  · have hpi : pattern t p i = p := by fin_cases i <;> first | contradiction | rfl
    rw [hpi, other_level i hi, show source i + (b:ℂ)*(source i+x) + x =
      (1+b)*(source i+x) by ring, map_mul, map_add, map_one, Complex.conj_ofReal]
    rw [← st.other]
    push_cast
    have hprod := balanced_prod i hi x
    push_cast at hprod
    linear_combination (b:ℂ)*(1+b)*hprod


theorem levels_small (st : Triple t p ρ a b x) (hr : |ρ| ≤ 1)
    (hp : InDomain (pattern t p)) : Small (levels a b x) := by
  have hx : ‖(x:ℂ)‖ ≤ 0.05 := by simpa [Real.norm_eq_abs] using st.bound_x
  have bound (i : Ix) : ‖levels a b x i‖ ≤ 0.021 := by
    by_cases hi : i = 0
    · subst i
      change ‖(a:ℂ)‖ ≤ 0.021
      rw [Complex.norm_real, Real.norm_eq_abs]
      linarith [st.bound_a]
    · rw [other_level i hi, norm_mul, Complex.norm_real, Real.norm_eq_abs]
      have h : ‖source i + (x:ℂ)‖ ≤ 1.05 := by
        linarith [norm_add_le (source i) (x:ℂ), unit_source i]
      exact (mul_le_mul st.bound_b h (norm_nonneg _) (by norm_num)).trans (by norm_num)
  apply enter_small unit_source hr hp st.levels_flow
  intro i
  rw [voltage, st.level_shift]
  have h₁ := norm_sub_norm_le (source i) (source i + levels a b x i + x)
  rw [show source i - (source i + levels a b x i + x) = -(levels a b x i + x) by abel,
    norm_neg, unit_source i] at h₁
  linarith only [h₁, bound i, hx, norm_add_le (levels a b x i) (x:ℂ)]

end Triple
end RGW
