import RGWCompare
import RGWRotate
import RGWRepresentation

/-! The R10 single-corner test for every common interval. -/
noncomputable section
namespace RGW

theorem measured_levels (a b x : ℝ) : seqSum source (levels a b x) = (distinctValue a b x : ℂ) := by
  have hz := source_zero
  have hsq := source_square_zero
  have h0 : source 0 = 1 := rfl
  unfold seqSum at *
  rw [Fin.sum_univ_three, h0] at hz hsq
  rw [Fin.sum_univ_three, h0]
  change 1 * (a:ℂ) + source 1 * ((b:ℂ) * (source 1 + x)) +
    source 2 * ((b:ℂ) * (source 2 + x)) = _
  unfold distinctValue
  push_cast
  linear_combination (b:ℂ)*hsq + (b:ℂ)*x*hz

theorem magnitude_levels (a b x : ℝ) :
    ‖seqSum source (levels a b x)‖ = |distinctValue a b x| := by
  rw [measured_levels, Complex.norm_real, Real.norm_eq_abs]

variable {l h ρ : ℝ} {p : Powers} {x y : Phasors}

theorem frontier_gap (hr : |ρ| ≤ 1) (hpos : 0 < ρ) (hl : |l| ≤ 0.0141)
    (hh : |h| ≤ 0.0141) (hlt : l < h)
    (hx : Small x) (fx : Flow source ρ (pattern h l) x)
    (hy : Small y) (fy : Flow source ρ (pattern l h) y) :
    ρ*(h-l)^2/3 < ‖seqSum source x‖ - ‖seqSum source y‖ := by
  obtain ⟨a, b, s, st, rfl⟩ := extract_triple hr hx fx
  obtain ⟨a', b', s', st', rfl⟩ := extract_triple hr hy fy
  rw [magnitude_levels, magnitude_levels]
  exact Comparison.compare_gap hr hpos st st' hh hl hlt

theorem two_corners (hr : |ρ| ≤ 1) (hn : 0 ≤ ρ) (hl : |l| ≤ 0.0141)
    (hh : |h| ≤ 0.0141) (hle : l ≤ h)
    (hx : Small x) (fx : Flow source ρ (pattern h l) x)
    (hy : Small y) (fy : Flow source ρ (pattern l h) y) :
    ‖seqSum source y‖ ≤ ‖seqSum source x‖ := by
  rcases hle.eq_or_lt with he|hlt
  · subst h
    exact le_of_eq (congrArg (fun z => ‖seqSum source z‖) (unique_small unit_source hr hy hx fy fx))
  obtain ⟨a, b, s, st, rfl⟩ := extract_triple hr hx fx
  obtain ⟨a', b', s', st', rfl⟩ := extract_triple hr hy fy
  rw [magnitude_levels, magnitude_levels]
  exact Comparison.compare_nonnegative hr hn st st' hh hl hlt

/-- The one-high, two-low dispatch dominates every point of the common interval. -/
theorem one_corner (hr : |ρ| ≤ 1) (hn : 0 ≤ ρ) (hl : |l| ≤ 0.0141)
    (hh : |h| ≤ 0.0141) (hle : l ≤ h)
    (hx : Small x) (fx : Flow source ρ (pattern h l) x)
    (hp : Inside (fun _ => l) (fun _ => h) p) (hy : Small y) (fy : Flow source ρ p y) :
    ‖seqSum source y‖ ≤ ‖seqSum source x‖ := by
  have hb : BoxDomain (fun _ => l) (fun _ => h) :=
    fun _ => ⟨(abs_le.mp hl).1, (abs_le.mp hh).2⟩
  obtain ⟨q, v, he, hv, fv, hd⟩ := box_corner unit_source hr hb hp hy fy
  apply le_trans ((sq_le_sq₀ (norm_nonneg _) (norm_nonneg _)).mp hd)
  rcases rotate_corners hr he hv fv with hzero | ⟨z, hz, fz, hnorm⟩
  · rw [hzero, norm_zero]
    exact norm_nonneg _
  rw [hnorm]
  rcases fz with f | f
  · rw [unique_small unit_source hr hz hx f fx]
  exact two_corners hr hn hl hh hle hx fx hz f

theorem pattern_inside (hle : l ≤ h) :
    Inside (fun _ => l) (fun _ => h) (pattern h l) := by
  intro i
  fin_cases i <;> simp [pattern, hle]

namespace Circuit

variable (c : Circuit)

def scaleW (w : ℝ) : ℝ := c.r*w/c.s^2

theorem scaleW_strict : StrictMono c.scaleW := by
  intro a b hab
  exact div_lt_div_of_pos_right (mul_lt_mul_of_pos_left hab c.rpos) (sq_pos_of_pos c.spos)

theorem normalized_pattern (t p : ℝ) :
    c.normalized (pattern t p) = pattern (c.scaleW t) (c.scaleW p) := by
  funext i
  fin_cases i <;> rfl

/-- A single physical solve decides a common continuous interval in watts. -/
theorem frontier_iff (hn : 0 ≤ c.ρ) (hl : |c.scaleW l| ≤ 0.0141)
    (hh : |c.scaleW h| ≤ 0.0141) (hle : l ≤ h) (B : ℝ) :
    c.SafeBox (fun _ => l) (fun _ => h) B ↔ c.Safe (pattern h l) B := by
  refine ⟨fun all => all _ (pattern_inside hle), ?_⟩
  intro test p hp
  have hd : InDomain (c.normalized (pattern h l)) := by
    rw [normalized_pattern]
    exact pattern_domain hh hl
  obtain ⟨x, hx, fx⟩ := flow_exists unit_source c.ratio hd
  have good := (c.safe_iff hx fx hd).mp test
  have hb : BoxDomain (fun _ => c.scaleW l) (fun _ => c.scaleW h) :=
    fun _ => ⟨(abs_le.mp hl).1, (abs_le.mp hh).2⟩
  have hp' : Inside (fun _ => c.scaleW l) (fun _ => c.scaleW h) (c.normalized p) :=
    c.normalized_inside hp
  have hdom := box_domain hb hp'
  obtain ⟨y, hy, fy⟩ := flow_exists unit_source c.ratio hdom
  apply (c.safe_iff hy fy hdom).mpr
  rw [normalized_pattern] at fx
  have cmp := one_corner c.ratio hn hl hh (c.scaleW_strict.monotone hle) hx fx hp' hy fy
  exact (div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left cmp c.spos.le)
    (by norm_num : (0:ℝ) ≤ 3)).trans good

end Circuit
end RGW
