import RGWPattern

/-! Cyclic phase symmetry of the normalized flow and its sequence magnitude. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

private def nextPhase : Ix → Ix := ![1, 2, 0]
private def turn (y : Phasors) : Phasors := fun i => source 2 * y (nextPhase i)

private theorem third_phase {α : Type} (a b c : α) : ![a,b,c] (2 : Ix) = c := rfl

private theorem source_turn (i : Ix) : source i = source 2 * source (nextPhase i) := by
  have hs := Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)
  have e : source 2 = -(1/2) + ((Real.sqrt 3 : ℂ) / 2) * Complex.I := rfl
  rw [e]
  fin_cases i <;> apply Complex.ext <;>
    norm_num [source, nextPhase, third_phase, Complex.normSq_apply, Complex.div_re, Complex.div_im,
      Complex.mul_re, Complex.mul_im] <;> nlinarith

private theorem cycle_sum (v : Ix → ℂ) : ∑ i, v (nextPhase i) = ∑ i, v i := by
  simp only [Fin.sum_univ_three]
  change v 1 + v 2 + v 0 = v 0 + v 1 + v 2
  abel

private theorem turn_voltage (ρ : ℝ) (y : Phasors) (i : Ix) :
    voltage source ρ (turn y) i = source 2 * voltage source ρ y (nextPhase i) := by
  simp only [voltage, turn, ← Finset.mul_sum, cycle_sum]
  conv_lhs => rw [source_turn i]
  ring

private theorem turn_flow {ρ : ℝ} {q : Powers} {y : Phasors} (fy : Flow source ρ q y) :
    Flow source ρ (fun i => q (nextPhase i)) (turn y) := by
  have hn : Complex.normSq (source 2) = 1 := by rw [← Complex.sq_norm, unit_source 2]; norm_num
  intro i
  rw [← fy (nextPhase i)]
  unfold injection
  rw [turn_voltage, map_mul]
  change source 2 * y _ * (conj (source 2) * _) = _
  calc
    _ = (source 2 * conj (source 2)) * (y (nextPhase i) * conj (voltage source ρ y (nextPhase i))) := by ring
    _ = _ := by rw [Complex.mul_conj, hn]; simp

private theorem turn_small {y : Phasors} (hy : Small y) : Small (turn y) := by
  intro i
  simpa only [turn, norm_mul, unit_source 2, one_mul] using hy (nextPhase i)

private theorem turn_seq (y : Phasors) : seqSum source (turn y) = source 2 ^ 2 * seqSum source y := by
  calc
    _ = ∑ i, source 2 ^ 2 * (source (nextPhase i) * y (nextPhase i)) := by
      apply Finset.sum_congr rfl
      intro i _
      change source i * (source 2 * y _) = _
      rw [source_turn i]
      ring
    _ = _ := by rw [← Finset.mul_sum, seqSum, cycle_sum (fun i => source i * y i)]

private theorem turn_norm (y : Phasors) : ‖seqSum source (turn y)‖ = ‖seqSum source y‖ := by
  rw [turn_seq, norm_mul, norm_pow, unit_source 2, one_pow, one_mul]

theorem uniform_zero {t ρ : ℝ} {y : Phasors} (hr : |ρ| ≤ 1) (hy : Small y)
    (fy : Flow source ρ (pattern t t) y) : seqSum source y = 0 := by
  have he : (fun i => pattern t t (nextPhase i)) = pattern t t := by
    funext i
    fin_cases i <;> rfl
  have hf := turn_flow fy
  rw [he] at hf
  have hu := unique_small unit_source hr (turn_small hy) hy hf fy
  have hs := turn_seq y
  rw [hu] at hs
  have hn : source 2 ^ 2 ≠ 1 := by
    intro h
    have e : source 2 = -(1/2) + ((Real.sqrt 3 : ℂ) / 2) * Complex.I := rfl
    rw [e] at h
    have hi := congrArg Complex.re h
    norm_num [pow_two, Complex.mul_re, Complex.mul_im, Complex.div_re, Complex.div_im,
      Complex.normSq_apply] at hi
    nlinarith [Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)]
  apply (mul_eq_zero.mp (show (source 2 ^ 2 - 1) * seqSum source y = 0 by
    rw [sub_mul, one_mul, ← hs, sub_self])).resolve_left (sub_ne_zero.mpr hn)

private theorem corner_cases {l h : ℝ} {q : Powers}
    (he : Extreme (fun _ => l) (fun _ => h) q) :
    q = pattern l l ∨ q = pattern h h ∨
    (q = pattern h l ∨ q = pattern l h) ∨
    ((fun i => q (nextPhase i)) = pattern h l ∨ (fun i => q (nextPhase i)) = pattern l h) ∨
    ((fun i => q (nextPhase (nextPhase i))) = pattern h l ∨
      (fun i => q (nextPhase (nextPhase i))) = pattern l h) := by
  rcases he 0 with e₀ | e₀ <;> rcases he 1 with e₁ | e₁ <;> rcases he 2 with e₂ | e₂
  · left
    funext i
    fin_cases i <;> assumption
  · right; right; right; right; left
    funext i
    fin_cases i <;> assumption
  · right; right; right; left; left
    funext i
    fin_cases i <;> assumption
  · right; right; left; right
    funext i
    fin_cases i <;> assumption
  · right; right; left; left
    funext i
    fin_cases i <;> assumption
  · right; right; right; left; right
    funext i
    fin_cases i <;> assumption
  · right; right; right; right; right
    funext i
    fin_cases i <;> assumption
  · right; left
    funext i
    fin_cases i <;> assumption

theorem rotate_corners {l h ρ : ℝ} {q : Powers} {y : Phasors} (hr : |ρ| ≤ 1)
    (he : Extreme (fun _ => l) (fun _ => h) q) (hy : Small y) (fy : Flow source ρ q y) :
    seqSum source y = 0 ∨ ∃ z : Phasors, Small z ∧
      (Flow source ρ (pattern h l) z ∨ Flow source ρ (pattern l h) z) ∧
      ‖seqSum source y‖ = ‖seqSum source z‖ := by
  rcases corner_cases he with e | e | e | e | e
  · exact Or.inl (uniform_zero hr hy (e ▸ fy))
  · exact Or.inl (uniform_zero hr hy (e ▸ fy))
  · refine Or.inr ⟨y, hy, ?_, rfl⟩
    rcases e with e | e
    · left; rw [← e]; exact fy
    · right; rw [← e]; exact fy
  · refine Or.inr ⟨turn y, turn_small hy, ?_, (turn_norm y).symm⟩
    rcases e with e | e
    · left; rw [← e]; exact turn_flow fy
    · right; rw [← e]; exact turn_flow fy
  · refine Or.inr ⟨turn (turn y), turn_small (turn_small hy), ?_, ?_⟩
    · rcases e with e | e
      · left; rw [← e]; exact turn_flow (turn_flow fy)
      · right; rw [← e]; exact turn_flow (turn_flow fy)
    · rw [turn_norm, turn_norm]

end RGW
