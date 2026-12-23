import RGWPattern
import Mathlib.Topology.Order.IntermediateValue

/-! Real roots and branch reconstruction for the common signed cap. -/
noncomputable section
namespace RGW

def signedQ (ρ k v : ℝ) : ℝ :=
  let y := ρ*k
  let D := 1+3*ρ*v
  k*((1-2*v)*D*(D+y)+k*D^2)-v*(1-v)*(2*D^2+y*D+2*y^2)

def signedCap (ρ k v : ℝ) : ℝ :=
  let x := ρ*k/(1+3*ρ*v)
  (1-x+x^2)*v*(1-v)

private def shiftAt (ρ k v : ℝ) := ρ*k/(1+3*ρ*v)

private theorem shift_range {ρ k v : ℝ} (hr : 0 ≤ ρ) (hu : ρ ≤ 1) (hk : 0 ≤ k)
    (hv : 0 ≤ v) : 0 ≤ shiftAt ρ k v ∧ shiftAt ρ k v ≤ k := by
  have hd : 0 < 1+3*ρ*v := by positivity
  unfold shiftAt
  refine ⟨by positivity, (div_le_iff₀ hd).2 ?_⟩
  nlinarith [mul_le_mul_of_nonneg_right hu hk, mul_nonneg (mul_nonneg hk hr) hv]

private theorem residual {ρ k v : ℝ} (hr : 0 ≤ ρ) (hv : 0 ≤ v) :
    let x := shiftAt ρ k v
    let a := k-(1+x)*v
    signedQ ρ k v = (a*(1+x+a) - signedCap ρ k v)*(1+3*ρ*v)^2 := by
  have hd : (1+3*ρ*v) ≠ 0 := ne_of_gt (by positivity)
  unfold signedQ signedCap shiftAt
  dsimp only
  field_simp
  ring

private theorem cap_range {ρ k v : ℝ} (hr : 0 ≤ ρ) (hu : ρ ≤ 1) (hk : 0 < k)
    (hm : k ≤ 3/220) (hv : 0 < v) (hvk : v ≤ k) :
    0 < signedCap ρ k v ∧ signedCap ρ k v ≤ v := by
  let x := shiftAt ρ k v
  obtain ⟨hx0, hxk⟩ : 0 ≤ x ∧ x ≤ k := shift_range hr hu hk.le hv.le
  have hd0 : 0 < 1-x+x^2 := by nlinarith [sq_nonneg x]
  have hd1 : 1-x+x^2 ≤ 1 := by nlinarith [mul_nonneg hx0 (show 0 ≤ 1-x by linarith)]
  change 0 < (1-x+x^2)*v*(1-v) ∧ (1-x+x^2)*v*(1-v) ≤ v
  have hv1 : 0 < 1-v := by linarith
  refine ⟨by positivity, ?_⟩
  calc
    _ ≤ (1:ℝ)*v*1 := mul_le_mul (mul_le_mul_of_nonneg_right hd1 hv.le)
      (by linarith) hv1.le (by positivity)
    _ = _ := by ring

theorem quartic_exists {ρ k : ℝ} (hr : 0 ≤ ρ) (hu : ρ ≤ 1)
    (hk : 0 < k) (hm : k ≤ 3/220) : ∃ v, 0 < v ∧ v < k ∧ signedQ ρ k v = 0 := by
  have hs : 0 < signedQ ρ k 0 := by
    simp [signedQ]
    positivity
  have he : signedQ ρ k k < 0 := by
    rw [residual hr hk.le]
    let x := shiftAt ρ k k
    change ((k-(1+x)*k)*(1+x+(k-(1+x)*k)) - signedCap ρ k k)*(1+3*ρ*k)^2 < 0
    obtain ⟨hx0, hxk⟩ : 0 ≤ x ∧ x ≤ k := shift_range hr hu hk.le hk.le
    have ha : k-(1+x)*k ≤ 0 := by nlinarith [mul_nonneg hx0 hk.le]
    have hb : 0 ≤ 1+x+(k-(1+x)*k) := by
      nlinarith [mul_nonneg hx0 (show 0 ≤ 1-k by linarith)]
    have hn := mul_nonpos_of_nonpos_of_nonneg ha hb
    have hc := (cap_range hr hu hk hm hk le_rfl).1
    exact mul_neg_of_neg_of_pos (by linarith) (by positivity)
  have cont : Continuous (signedQ ρ k) := by unfold signedQ; fun_prop
  obtain ⟨v, hv, heq⟩ := intermediate_value_Ioo' hk.le cont.continuousOn ⟨he, hs⟩
  exact ⟨v, hv.1, hv.2, heq⟩

theorem quartic_threshold {ρ k v : ℝ} (hr : 0 ≤ ρ) (hu : ρ ≤ 1) (hk : 0 < k)
    (hm : k ≤ 3/220) (hv : 0 < v) (hvk : v < k) (hq : signedQ ρ k v = 0) :
    0 < signedCap ρ k v ∧ signedCap ρ k v < 0.0141 ∧
      ∃ a b x, Triple (signedCap ρ k v) (-(signedCap ρ k v)) ρ a b x ∧
        distinctValue a b x = k := by
  obtain ⟨hc0, hcv⟩ := cap_range hr hu hk hm hv hvk.le
  let x := shiftAt ρ k v
  let a := k-(1+x)*v
  obtain ⟨hx0, hxk⟩ : 0 ≤ x ∧ x ≤ k := shift_range hr hu hk.le hv.le
  have hden : 0 < 1+3*ρ*v := by positivity
  have hshift : x*(1+3*ρ*v) = ρ*k := div_mul_cancel₀ _ hden.ne'
  have he := residual (k := k) hr hv.le
  change signedQ ρ k v = (a*(1+x+a) - signedCap ρ k v)*(1+3*ρ*v)^2 at he
  rw [hq] at he
  have hf := (mul_eq_zero.mp he.symm).resolve_right (pow_ne_zero 2 hden.ne')
  have hav : -k ≤ a ∧ a ≤ k := by
    dsimp only [a]
    constructor
    · nlinarith [mul_nonneg (show 0 ≤ 1-x by linarith) hv.le]
    · nlinarith [mul_nonneg hx0 hv.le]
  have hk2 : k ≤ (0.02 : ℝ) := by linarith only [hm]
  refine ⟨hc0, by linarith, a, -v, x, ⟨abs_le.mpr ⟨(neg_le_neg hk2).trans hav.1, hav.2.trans hk2⟩,
    by rw [abs_neg, abs_of_pos hv]; linarith, by rw [abs_of_nonneg hx0]; linarith,
    sub_eq_zero.mp hf, ?_, ?_⟩, ?_⟩
  · change -v*(1 + -v)*(1-x+x^2) = -((1-x+x^2)*v*(1-v))
    ring
  · dsimp only [a]
    nlinarith only [hshift]
  · dsimp only [distinctValue, a]
    ring

end RGW
