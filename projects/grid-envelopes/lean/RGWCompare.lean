import RGWZeroShift

/-! Comparison of the two non-uniform types of corner. -/
noncomputable section
namespace RGW.Comparison

def divisor (ρ b d : ℝ) : ℝ := 1 - ρ*(3*b+d)
def factor (ρ b : ℝ) : ℝ := 1 - 3*ρ*b

variable {z y c e a b x t p ρ d : ℝ}

theorem factor_bounds (hr : |ρ| ≤ 1) (hb : |b| ≤ 0.02) :
    0.94 ≤ factor ρ b ∧ factor ρ b ≤ 1.06 := by
  have h := abs_le.mp (abs_prod hr hb)
  unfold factor
  constructor <;> linarith

theorem divisor_bounds (hr : |ρ| ≤ 1) (hb : |b| ≤ 0.02) (hd : |d| ≤ 0.065) :
    0.875 ≤ divisor ρ b d ∧ divisor ρ b d ≤ 1.125 := by
  have h := abs_le.mp (abs_prod hr (abs_sum (abs_prod (le_refl |(3:ℝ)|) hb) hd))
  norm_num at h
  unfold divisor
  constructor <;> linarith

theorem shift_eq (st : Triple t p ρ a b x) (hc : BaseCurrent t c) (he : BaseCurrent p e) :
    x * divisor ρ b (D c e a b x) = ρ*(c-e) := by
  have h := distinct_eq st hc he
  unfold distinctValue at h
  unfold divisor
  linear_combination st.shift + ρ * h

theorem value_eq (st : Triple t p ρ a b x) (hc : BaseCurrent t c) (he : BaseCurrent p e) :
    distinctValue a b x * divisor ρ b (D c e a b x) = (c-e)*factor ρ b := by
  have h := shift_eq st hc he
  rw [distinct_eq st hc he]
  unfold divisor at *
  unfold factor
  linear_combination D c e a b x * h

theorem x_bound (st : Triple t p ρ a b x) (hr : |ρ| ≤ 1)
    (hc : BaseCurrent t c) (he : BaseCurrent p e) : |x| ≤ 1.15 * |c-e| := by
  have h := (divisor_bounds hr st.bound_b (D_small st hc he)).1
  have cmp := abs_prod hr (le_refl |c-e|)
  rw [← shift_eq st hc he, abs_mul, abs_of_pos
    (show 0 < divisor ρ b (D c e a b x) by linarith)] at cmp
  linarith only [mul_le_mul_of_nonneg_left h (abs_nonneg x), cmp, abs_nonneg (c-e)]

theorem value_abs (st : Triple t p ρ a b x) (hr : |ρ| ≤ 1)
    (hc : BaseCurrent t c) (he : BaseCurrent p e) :
    |distinctValue a b x| * divisor ρ b (D c e a b x) = |c-e| * factor ρ b := by
  have hd := (divisor_bounds hr st.bound_b (D_small st hc he)).1
  have hf := (factor_bounds hr st.bound_b).1
  have h := congrArg abs (value_eq st hc he)
  rwa [abs_mul, abs_mul, abs_of_pos (show 0 < divisor ρ b (D c e a b x) by linarith),
    abs_of_pos (show 0 < factor ρ b by linarith)] at h

theorem value_pos (st : Triple t p ρ a b x) (hr : |ρ| ≤ 1)
    (ht : |t| ≤ 0.0141) (hp : |p| ≤ 0.0141) (h : p < t) : 0 < distinctValue a b x := by
  obtain ⟨c, hc⟩ := base_exists ht
  obtain ⟨e, he⟩ := base_exists hp
  have divpos := (divisor_bounds hr st.bound_b (D_small st hc he)).1
  have facpos := (factor_bounds hr st.bound_b).1
  have hv := value_eq st hc he
  have pos := mul_pos (hc.gap he h).1 (show 0 < factor ρ b by linarith)
  apply pos_of_mul_pos_left _ (show 0 ≤ divisor ρ b (D c e a b x) by linarith)
  rwa [hv]


variable {a' b' x' d' : ℝ}

theorem corner_gap_data (hr : |ρ| ≤ 1) (st : Triple t p ρ a b x)
    (st' : Triple p t ρ a' b' x') (hc : BaseCurrent t c) (he : BaseCurrent p e)
    (h : p < t) :
    0.72*(c-e) < D c e a b x - D e c a' b' x' ∧ |b-b'| ≤ 1.06*(c-e) := by
  have δ := (hc.gap he h).1
  have hx := x_bound st hr hc he
  have hx' := x_bound st' hr he hc
  rw [abs_sub_comm e c, abs_of_pos δ] at hx'
  rw [abs_of_pos δ] at hx
  constructor
  · linarith only [hx, hx', (abs_le.mp (D_error st hc he)).1, (abs_le.mp
      (D_error st' he hc)).2, D₀_gap hc.bound he.bound δ]
  · have hh := abs_sum (abs_diff (b_error st he) (b_error st' hc)) (le_refl |e-c|)
    rw [abs_sub_comm e c, abs_of_pos δ] at hh
    rw [show b-b' = (b-e) - (b'-c) + (e-c) by ring]
    linarith only [hh, hx, hx', δ]

theorem numerator_gap (hr : |ρ| ≤ 1) (hb' : |b'| ≤ 0.02) (δ : ℝ) (hδ : 0 < δ)
    (hd' : |d'| ≤ 0.065) (hdd : 0.72*δ < d-d') (hbb : |b-b'| ≤ 1.06*δ) :
    0.47 * δ < (d-d')*factor ρ b' + 3*ρ*d'*(b-b') := by
  have hf := (factor_bounds hr hb').1
  have h1 := mul_le_mul hdd.le hf (by norm_num) (show 0 ≤ d-d' by linarith)
  have h2 := (abs_le.mp (abs_prod (abs_prod hr hd') hbb)).1
  linarith only [h1, h2, hδ]

theorem compare_identity (ρ b b' d d' v v' δ : ℝ)
    (h : v * divisor ρ b d = δ * factor ρ b)
    (h' : v' * divisor ρ b' d' = δ * factor ρ b') :
    (v-v') * (divisor ρ b d * divisor ρ b' d') =
      ρ*δ * ((d-d') * factor ρ b' + 3*ρ*d'*(b-b')) := by
  have uid : factor ρ b * divisor ρ b' d' - factor ρ b' * divisor ρ b d =
      ρ * ((d-d') * factor ρ b' + 3*ρ*d'*(b-b')) := by
    unfold factor divisor
    ring
  linear_combination (divisor ρ b' d') * h - (divisor ρ b d) * h' + δ * uid

private theorem fraction_gap {v v' f g δ z : ℝ}
    (hr : 0 < ρ) (hδ : 0 < δ) (hz : 0 < z) (compare : z ≤ 1.04 * δ)
    (hf : 0.875 ≤ f ∧ f ≤ 1.125) (hg : 0.875 ≤ g ∧ g ≤ 1.125)
    (h : ρ * δ * (0.47 * δ) < (v-v')*(f*g)) :
    ρ*z^2/3 < v-v' := by
  have hp : 0 < f*g := mul_pos (by linarith [hf.1]) (by linarith [hg.1])
  have hk : f*g ≤ 1.125*1.125 := mul_le_mul hf.2 hg.2 (by linarith [hg.1]) (by norm_num)
  have sq : z^2 ≤ (1.04*δ)^2 := (sq_le_sq₀ hz.le (by positivity)).mpr compare
  have hpp : 0 < v-v' := pos_of_mul_pos_left ((by positivity : 0 < ρ*δ*(0.47*δ)).trans h) hp.le
  linarith only [mul_le_mul_of_nonneg_left hk hpp.le, h,
    mul_le_mul_of_nonneg_left sq hr.le, show 0 < ρ*δ^2 by positivity]

theorem compare_gap (hr : |ρ| ≤ 1) (hpos : 0 < ρ)
    (st : Triple t p ρ a b x) (st' : Triple p t ρ a' b' x')
    (ht : |t| ≤ 0.0141) (hp : |p| ≤ 0.0141) (h : p < t) :
    ρ*(t-p)^2/3 < |distinctValue a b x| - |distinctValue a' b' x'| := by
  obtain ⟨c, hc⟩ := base_exists ht
  obtain ⟨e, he⟩ := base_exists hp
  obtain ⟨δpos, δle⟩ := hc.gap he h
  obtain ⟨hdd, hbb⟩ := corner_gap_data hr st st' hc he h
  have nd := D_small st hc he
  have nd' := D_small st' he hc
  have low := numerator_gap hr st'.bound_b (c-e) δpos nd' hdd hbb
  have hv := value_abs st hr hc he
  have hv' := value_abs st' hr he hc
  rw [abs_of_pos δpos] at hv
  rw [abs_sub_comm e c, abs_of_pos δpos] at hv'
  refine fraction_gap hpos δpos (sub_pos.mpr h) δle (divisor_bounds hr st.bound_b nd)
    (divisor_bounds hr st'.bound_b nd') ?_
  rw [compare_identity _ _ _ _ _ _ _ _ hv hv']
  exact mul_lt_mul_of_pos_left low (mul_pos hpos δpos)

theorem compare_nonnegative (hr : |ρ| ≤ 1) (hn : 0 ≤ ρ)
    (st : Triple t p ρ a b x) (st' : Triple p t ρ a' b' x')
    (ht : |t| ≤ 0.0141) (hp : |p| ≤ 0.0141) (h : p < t) :
    |distinctValue a' b' x'| ≤ |distinctValue a b x| := by
  rcases hn.eq_or_lt with h0|hpos
  · subst ρ
    obtain ⟨c, hc⟩ := base_exists ht
    obtain ⟨e, he⟩ := base_exists hp
    have hv := value_abs st hr hc he
    have hv' := value_abs st' hr he hc
    simp only [divisor, factor, zero_mul, mul_zero, sub_zero, mul_one] at hv hv'
    rw [hv, hv', abs_sub_comm]
  · linarith only [compare_gap hr hpos st st' ht hp h, mul_nonneg hn (sq_nonneg (t-p))]

end RGW.Comparison
