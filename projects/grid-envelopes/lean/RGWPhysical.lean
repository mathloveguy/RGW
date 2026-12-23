import RGWCorner

/-! From normalized powers to volts, amperes, ohms and watts. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

theorem unit_source : UnitSource source := by
  intro i
  have h : ‖source i‖^2 = (1:ℝ)^2 := by
    have hs := Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)
    fin_cases i <;> rw [Complex.sq_norm] <;> norm_num [source, Complex.normSq_apply,
      Complex.div_re, Complex.div_im, Complex.mul_re, Complex.mul_im] <;> nlinarith
  exact (sq_eq_sq₀ (norm_nonneg _) zero_le_one).mp h

theorem source_zero : ∑ i, source i = 0 := by
  simp only [Fin.sum_univ_three]
  simp [source]
  ring

theorem source_square_zero : seqSum source source = 0 := by
  have hs := Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)
  unfold seqSum
  have e : source 2 = -(1/2) + ((Real.sqrt 3 : ℂ) / 2) * Complex.I := rfl
  rw [Fin.sum_univ_three, e]
  apply Complex.ext <;> norm_num [source, Complex.normSq_apply, Complex.div_re, Complex.div_im,
    Complex.mul_re, Complex.mul_im] <;> nlinarith

theorem cancellation (ρ : ℝ) (h : Phasors) :
    seqSum source (voltage source ρ h) = seqSum source h := by
  have he := source_square_zero
  unfold seqSum at *
  simp only [voltage, mul_add, Finset.sum_add_distrib, ← Finset.sum_mul, source_zero, he,
    zero_mul, add_zero, zero_add]

structure Circuit where
  s : ℝ
  r : ℝ
  ρ : ℝ
  smin : 220 ≤ s
  smax : s ≤ 240
  rpos : 0 < r
  ratio : |ρ| ≤ 1

namespace Circuit

variable (c : Circuit)
theorem spos : 0 < c.s := lt_of_lt_of_le (by norm_num) c.smin

def normalized (p : Powers) : Powers := fun i => c.r * p i / c.s^2
def current (h : Phasors) : Phasors := fun i => (c.s : ℂ) / c.r * h i
def volts (h : Phasors) : Phasors := fun i => (c.s : ℂ) * voltage source c.ρ h i
def reduced (a : Phasors) : Phasors := fun i => (c.r : ℂ) / c.s * a i

def Physical (p : Powers) (a v : Phasors) : Prop :=
  (∀ i, a i * conj (v i) = (p i : ℂ)) ∧
  ∀ i, v i = (c.s : ℂ) * source i + (c.r : ℂ) * a i +
    (c.ρ : ℂ) * c.r * ∑ j, a j

def Band (v : Phasors) : Prop := ∀ i, 200 ≤ ‖v i‖ ∧ ‖v i‖ ≤ 260
def negV (v : Phasors) : ℝ := ‖seqSum source v‖ / 3

theorem negV_eq (h : Phasors) : negV (c.volts h) = c.s * ‖seqSum source h‖ / 3 := by
  have e : seqSum source (c.volts h) = (c.s : ℂ) * seqSum source h := by
    rw [← cancellation c.ρ h]
    unfold seqSum
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    unfold volts
    ring
  rw [negV, e, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_pos c.spos]

theorem volts_norm (h : Phasors) (i : Ix) :
    ‖c.volts h i‖ = c.s * ‖voltage source c.ρ h i‖ := by
  rw [volts, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_pos c.spos]

theorem volts_band {h : Phasors} (hx : Small h) : Band (c.volts h) := by
  intro i
  rw [volts_norm]
  have hbounds := small_voltage unit_source c.ratio hx i
  constructor
  · linarith only [mul_le_mul c.smin hbounds.1 (by norm_num) c.spos.le]
  · linarith only [mul_le_mul c.smax hbounds.2 (norm_nonneg _) (by norm_num)]


variable {p : Powers} {a v h : Phasors}

theorem current_reduced (a : Phasors) : c.current (c.reduced a) = a := by
  have hs : (c.s : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr c.spos.ne'
  have hr : (c.r : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr c.rpos.ne'
  funext i
  unfold current reduced
  field_simp
  ring

theorem volts_eq (h : Phasors) (i : Ix) :
    c.volts h i = (c.s : ℂ) * source i + (c.r : ℂ) * c.current h i +
      (c.ρ : ℂ) * c.r * ∑ j, c.current h j := by
  have hr : (c.r : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr c.rpos.ne'
  simp only [current, ← Finset.mul_sum, volts, voltage]
  field_simp
  ring

theorem flow_physical (p : Powers) (h : Phasors) :
    Flow source c.ρ (c.normalized p) h ↔ c.Physical p (c.current h) (c.volts h) := by
  have hs : (c.s : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr c.spos.ne'
  have hr : (c.r : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr c.rpos.ne'
  have scale (i : Ix) :
      injection source c.ρ h i = ((c.normalized p i : ℝ) : ℂ) ↔
        c.current h i * conj (c.volts h i) = (p i : ℂ) := by
    simp only [injection, current, volts, map_mul, Complex.conj_ofReal, normalized,
      Complex.ofReal_div, Complex.ofReal_mul, Complex.ofReal_pow]
    field_simp
    ring_nf
  exact ⟨fun f => ⟨fun i => (scale i).mp (f i), c.volts_eq h⟩,
    fun f i => (scale i).mpr (f.1 i)⟩

theorem of_physical (hp : InDomain (c.normalized p)) (f : c.Physical p a v)
    (floor : ∀ i, 200 ≤ ‖v i‖) :
    ∃ x, Small x ∧ Flow source c.ρ (c.normalized p) x ∧ a = c.current x ∧ v = c.volts x := by
  let x := c.reduced a
  have ha : a = c.current x := (c.current_reduced a).symm
  have hv : v = c.volts x := by
    funext i
    rw [f.2 i, volts_eq, ← ha]
  rw [ha, hv] at f
  rw [hv] at floor
  have fx := (c.flow_physical _ _).mpr f
  refine ⟨x, enter_small unit_source c.ratio hp fx ?_, fx, ha, hv⟩
  intro i
  have hi := floor i
  rw [volts_norm] at hi
  linarith only [hi, mul_le_mul_of_nonneg_right c.smax
    (norm_nonneg (voltage source c.ρ x i))]

theorem acceptable_exists (hp : InDomain (c.normalized p)) :
    ∃ a v, c.Physical p a v ∧ Band v ∧
      ∀ a' v', c.Physical p a' v' → (∀ i, 200 ≤ ‖v' i‖) → a' = a ∧ v' = v := by
  obtain ⟨x, hx, fx⟩ := flow_exists unit_source c.ratio hp
  refine ⟨_, _, (c.flow_physical _ _).mp fx, c.volts_band hx, ?_⟩
  intro a' v' g gv
  obtain ⟨y, hy, fy, ha, hv⟩ := c.of_physical hp g gv
  rw [unique_small unit_source c.ratio hy hx fy fx] at ha hv
  exact ⟨ha, hv⟩


def Safe (p : Powers) (B : ℝ) : Prop :=
  ∃ a v, c.Physical p a v ∧ Band v ∧ negV v ≤ B

theorem safe_iff {B : ℝ} (hx : Small h) (fx : Flow source c.ρ (c.normalized p) h)
    (hp : InDomain (c.normalized p)) : c.Safe p B ↔ c.s * ‖seqSum source h‖ / 3 ≤ B := by
  constructor
  · rintro ⟨a', v', g, gv, hbound⟩
    obtain ⟨y, hy, fy, _, hv⟩ := c.of_physical hp g (fun i => (gv i).1)
    rw [hv, unique_small unit_source c.ratio hy hx fy fx, negV_eq] at hbound
    exact hbound
  · intro hb
    exact ⟨_, _, (c.flow_physical _ _).mp fx, c.volts_band hx, by rwa [negV_eq]⟩

def SafeBox (l r : Powers) (B : ℝ) : Prop := ∀ p, Inside l r p → c.Safe p B

variable {l r q : Powers}

theorem normalized_inside (hp : Inside l r p) :
    Inside (c.normalized l) (c.normalized r) (c.normalized p) := by
  have mono : Monotone (fun t : ℝ => c.r * t / c.s ^ 2) :=
    fun _ _ hle => div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left hle c.rpos.le)
      (sq_nonneg _)
  exact fun i => ⟨mono (hp i).1, mono (hp i).2⟩

private theorem lift_extreme (he : Extreme (c.normalized l) (c.normalized r) q) :
    ∃ p, Extreme l r p ∧ c.normalized p = q := by
  let z := fun i => if q i = c.normalized l i then l i else r i
  refine ⟨z, ?_, ?_⟩
  · intro i
    unfold z
    split <;> simp
  · funext i
    have hh := he i
    by_cases et : q i = c.normalized l i
    · exact (congrArg (fun t => c.r * t / c.s^2) (show z i = l i by simp [z, et])).trans et.symm
    · exact (congrArg (fun t => c.r * t / c.s^2) (show z i = r i by simp [z, et])).trans
        (hh.resolve_left et).symm

theorem extreme_inside (hlr : ∀ i, l i ≤ r i) (he : Extreme l r q) : Inside l r q := by
  intro i
  rcases he i with hi|hi
  · rw [hi]
    exact ⟨le_rfl, hlr _⟩
  · rw [hi]
    exact ⟨hlr _, le_rfl⟩

/-- Continuous feasibility is equivalent to corner feasibility, in physical units. -/
theorem corners_iff (B : ℝ) (hlr : ∀ i, l i ≤ r i)
    (hb : BoxDomain (c.normalized l) (c.normalized r)) :
    c.SafeBox l r B ↔ ∀ q, Extreme l r q → c.Safe q B := by
  constructor
  · exact fun all q hq => all q (extreme_inside hlr hq)
  · intro tests p hp
    have hdom := box_domain hb (c.normalized_inside hp)
    obtain ⟨x, hx, fx⟩ := flow_exists unit_source c.ratio hdom
    obtain ⟨t, y, ht, hy, fy, cmp⟩ :=
      box_corner unit_source c.ratio hb (c.normalized_inside hp) hx fx
    obtain ⟨q, hq, eq⟩ := c.lift_extreme ht
    rw [← eq] at fy
    have hd := box_domain hb (c.normalized_inside (extreme_inside hlr hq))
    have ok := (c.safe_iff hy fy hd).mp (tests q hq)
    apply (c.safe_iff hx fx hdom).mpr
    exact (div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left
      ((sq_le_sq₀ (norm_nonneg _) (norm_nonneg _)).mp cmp) c.spos.le)
      (by norm_num : (0:ℝ) ≤ 3)).trans ok

end Circuit
end RGW
