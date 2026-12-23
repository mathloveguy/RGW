import RGWPattern

/-! Zero-shift currents and elementary difference bounds for R10. -/
noncomputable section
namespace RGW

structure BaseCurrent (t c : ℝ) : Prop where
  bound : |c| ≤ 0.02
  eq : c * (1+c) = t

theorem base_exists {t : ℝ} (ht : |t| ≤ 0.0141) : ∃ c, BaseCurrent t c := by
  obtain ⟨lo, hi⟩ := abs_le.mp ht
  have hp := Real.sqrt_nonneg (1 + 4*t)
  have hs := Real.sq_sqrt (show 0 ≤ 1+4*t by linarith)
  refine ⟨(Real.sqrt (1+4*t) - 1) / 2, abs_le.mpr ⟨?_, ?_⟩, ?_⟩
  · nlinarith
  · nlinarith
  · nlinarith

namespace BaseCurrent

variable {t p c e : ℝ}

theorem gap (hc : BaseCurrent t c) (he : BaseCurrent p e) (hp : p < t) :
    0 < c-e ∧ t-p ≤ 1.04*(c-e) := by
  have hid : t-p = (c-e)*(1+c+e) := by rw [← hc.eq, ← he.eq]; ring
  have h1 := abs_le.mp hc.bound
  have h2 := abs_le.mp he.bound
  have hce : 0 < c-e := by
    by_contra! hh
    have hd : 0 ≤ 1+c+e := by linarith
    linarith only [hp, hid, mul_nonpos_of_nonpos_of_nonneg hh hd]
  exact ⟨hce, by rw [hid, mul_comm]; exact mul_le_mul_of_nonneg_right (by linarith) hce.le⟩

end BaseCurrent

namespace Comparison

def F (c z : ℝ) : ℝ := z / (1+z+c)
def G (c z : ℝ) : ℝ := z * (1+z) / (1+z+c)
def D (c e a b x : ℝ) : ℝ := -F c a - b - (1-x)*G e b
def D₀ (c e : ℝ) : ℝ := D c e c e 0

variable {z y c e a b x t p ρ : ℝ}

theorem denom (hc : |c| ≤ 0.02) (hz : |z| ≤ 0.02) : 0.96 ≤ 1+z+c := by
  linarith [(abs_le.mp hc).1, (abs_le.mp hz).1]

theorem abs_prod {a b c d : ℝ} (ha : |a| ≤ c) (hb : |b| ≤ d) :
    |a*b| ≤ c*d := by
  rw [abs_mul]
  exact mul_le_mul ha hb (abs_nonneg _) ((abs_nonneg _).trans ha)

theorem abs_sum {a b c d : ℝ} (ha : |a| ≤ c) (hb : |b| ≤ d) :
    |a+b| ≤ c+d :=
  (abs_add_le _ _).trans (add_le_add ha hb)

theorem abs_diff {a b c d : ℝ} (ha : |a| ≤ c) (hb : |b| ≤ d) :
    |a-b| ≤ c+d :=
  (abs_sub _ _).trans (add_le_add ha hb)

theorem F_small (hc : |c| ≤ 0.02) (hz : |z| ≤ 0.02) : |F c z| ≤ 0.021 := by
  have hd := denom hc hz
  rw [F, abs_div, abs_of_pos (show 0 < 1+z+c by linarith), div_le_iff₀ (by linarith)]
  linarith

theorem G_small (hc : |c| ≤ 0.02) (hz : |z| ≤ 0.02) : |G c z| ≤ 0.022 := by
  have hd := denom hc hz
  rw [G, abs_div, abs_of_pos (show 0 < 1+z+c by linarith), div_le_iff₀ (by linarith)]
  linarith [abs_prod hz (abs_sum (show |(1:ℝ)| ≤ 1 by norm_num) hz)]

theorem F_diff (hc : |c| ≤ 0.02) (hz : |z| ≤ 0.02) (hy : |y| ≤ 0.02) :
    |F c z - F c y| ≤ 1.2*|z-y| := by
  have h1 := denom hc hz
  have h2 := denom hc hy
  have hp : 0.96*0.96 ≤ (1+z+c)*(1+y+c) :=
    mul_le_mul h1 h2 (by norm_num) (by linarith)
  have hid : F c z - F c y = ((1+c)*(z-y))/((1+z+c)*(1+y+c)) := by
    have hz' : 0 < 1+z+c := by linarith
    have hy' : 0 < 1+y+c := by linarith
    unfold F
    field_simp
    ring
  have denpos : 0 < (1+z+c)*(1+y+c) := by linarith
  rw [hid, abs_div, abs_of_pos denpos, div_le_iff₀ denpos, abs_mul]
  have num : |1+c| ≤ 1.2*((1+z+c)*(1+y+c)) := by
    linarith [abs_sum (show |(1:ℝ)| ≤ 1 by norm_num) hc]
  linarith only [mul_le_mul_of_nonneg_right num (abs_nonneg (z-y))]

theorem G_eq (hc : |c| ≤ 0.02) (hz : |z| ≤ 0.02) : G c z = z - c * F c z := by
  have hp : 0 < 1+z+c := by linarith [denom hc hz]
  unfold F G
  field_simp
  ring

theorem G_diff (hc : |c| ≤ 0.02) (hz : |z| ≤ 0.02) (hy : |y| ≤ 0.02) :
    |G c z - G c y| ≤ 1.2*|z-y| := by
  rw [G_eq hc hz, G_eq hc hy,
    show z - c*F c z - (y - c*F c y) = (z-y) - c*(F c z - F c y) by ring]
  linarith [abs_diff (le_refl |z-y|) (abs_prod hc (F_diff hc hz hy)), abs_nonneg (z-y)]


theorem diagonal_diff (hc : |c| ≤ 0.02) (he : |e| ≤ 0.02) :
    |F c c - F e e| ≤ 1.2*|c-e| := by
  have h1 := denom hc hc
  have h2 := denom he he
  have hp : 0.96*0.96 ≤ (1+c+c)*(1+e+e) :=
    mul_le_mul h1 h2 (by norm_num) (by linarith)
  have hid : F c c - F e e = (c-e)/((1+c+c)*(1+e+e)) := by
    have hc' : 0 < 1+c+c := by linarith
    have he' : 0 < 1+e+e := by linarith
    unfold F
    field_simp
    ring
  have pos : 0 < (1+c+c)*(1+e+e) := by linarith
  rw [hid, abs_div, abs_of_pos pos, div_le_iff₀ pos]
  linarith only [mul_le_mul_of_nonneg_right hp (abs_nonneg (c-e)), abs_nonneg (c-e)]

theorem diagonal_eq (hc : |c| ≤ 0.02) : c + G c c - F c c = c + c*F c c := by
  have hp : 0 < 1+c+c := by linarith [denom hc hc]
  unfold F G
  field_simp
  ring

theorem D₀_gap (hc : |c| ≤ 0.02) (he : |e| ≤ 0.02) (hce : 0 < c-e) :
    0.95*(c-e) < D₀ c e - D₀ e c := by
  have h : |c*F c c - e*F e e| ≤ 0.045 * (c-e) := by
    rw [show c*F c c - e*F e e = (c-e)*F c c + e*(F c c - F e e) by ring]
    have h' := abs_sum (abs_prod (le_refl |c-e|) (F_small hc hc))
      (abs_prod he (diagonal_diff hc he))
    rw [abs_of_pos hce] at h'
    linarith only [h']
  simp only [D₀, D]
  linarith only [hce, diagonal_eq hc, diagonal_eq he, (abs_le.mp h).1]

theorem a_eq (st : Triple t p ρ a b x) (hc : BaseCurrent t c) :
    a-c = -x*F c a := by
  have hp : 0 < 1+a+c := by linarith [denom hc.bound st.bound_a]
  unfold F
  field_simp
  linarith only [st.first, hc.eq]

theorem b_eq (st : Triple t p ρ a b x) (he : BaseCurrent p e) :
    b-e = x*(1-x)*G e b := by
  have hp : 0 < 1+b+e := by linarith [denom he.bound st.bound_b]
  unfold G
  field_simp
  linarith only [st.other, he.eq]

theorem distinct_eq (st : Triple t p ρ a b x) (hc : BaseCurrent t c) (he : BaseCurrent p e) :
    distinctValue a b x = (c-e) + x*D c e a b x := by
  unfold distinctValue D
  linarith only [a_eq st hc, b_eq st he]

theorem one_sub (hx : |x| ≤ 0.05) : |1-x| ≤ 1.05 := by
  linarith only [abs_diff (show |(1:ℝ)| ≤ 1 by norm_num) hx]

theorem D_small (st : Triple t p ρ a b x) (hc : BaseCurrent t c) (he : BaseCurrent p e) :
    |D c e a b x| ≤ 0.065 := by
  have hf : |-F c a| ≤ 0.021 := by rw [abs_neg]; exact F_small hc.bound st.bound_a
  unfold D
  linarith only [abs_diff (abs_diff hf st.bound_b)
    (abs_prod (one_sub st.bound_x) (G_small he.bound st.bound_b))]

theorem a_error (st : Triple t p ρ a b x) (hc : BaseCurrent t c) :
    |a-c| ≤ 0.021 * |x| := by
  rw [a_eq st hc, abs_mul, abs_neg, mul_comm]
  exact mul_le_mul_of_nonneg_right (F_small hc.bound st.bound_a) (abs_nonneg _)

theorem b_error (st : Triple t p ρ a b x) (he : BaseCurrent p e) :
    |b-e| ≤ 0.024 * |x| := by
  rw [b_eq st he]
  linarith only [abs_prod (abs_prod (le_refl |x|) (one_sub st.bound_x))
    (G_small he.bound st.bound_b), abs_nonneg x]

theorem D_error (st : Triple t p ρ a b x) (hc : BaseCurrent t c) (he : BaseCurrent p e) :
    |D c e a b x - D₀ c e| ≤ 0.1 * |x| := by
  have f := F_diff hc.bound st.bound_a hc.bound
  have g := G_diff he.bound st.bound_b he.bound
  have ff : |F c c - F c a| ≤ 1.2 * (0.021 * |x|) := by
    rw [abs_sub_comm]
    linarith only [f, a_error st hc]
  have gg : |G e b - G e e| ≤ 1.2 * (0.024 * |x|) := by
    linarith only [g, b_error st he]
  have h := abs_sum (abs_diff (abs_diff ff (b_error st he)) gg)
    (abs_prod (le_refl |x|) (G_small he.bound st.bound_b))
  rw [show D c e a b x - D₀ c e = ((F c c - F c a) - (b-e) -
    (G e b - G e e)) + x * G e b by unfold D₀ D; ring]
  linarith only [h]

end Comparison
end RGW
