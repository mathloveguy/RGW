import RGWMaximal
import RGWQuartic
import RGWImport

/-! Exact common export, import and signed thresholds for the physical circuit. -/
noncomputable section
namespace RGW

def exportCap (ρ k : ℝ) : ℝ := k + (1+ρ)*k^2

theorem export_threshold {ρ k : ℝ} (hr : 0 ≤ ρ) (hu : ρ ≤ 1)
    (hk : 0 < k) (hm : k ≤ 3/220) :
    0 < exportCap ρ k ∧ exportCap ρ k < 0.0141 ∧
    ∃ a b x, Triple (exportCap ρ k) 0 ρ a b x ∧ distinctValue a b x = k := by
  have h1 : ρ*k ≤ k := by nlinarith
  have h2 : k^2 ≤ ((3:ℝ)/220)^2 := (sq_le_sq₀ hk.le (by norm_num)).mpr hm
  refine ⟨by unfold exportCap; positivity, ?_, k, 0, ρ*k, ?_, by simp [distinctValue]⟩
  · unfold exportCap
    linarith only [hm, h2, mul_le_mul_of_nonneg_right hu (sq_nonneg k)]
  · refine ⟨?_, by norm_num, ?_, ?_, by ring, by ring⟩
    · rw [abs_of_pos hk]
      linarith
    · rw [abs_of_nonneg (mul_nonneg hr hk.le)]
      linarith
    · unfold exportCap
      ring

theorem cap_strict {ρ k v w : ℝ} (hr : 0 ≤ ρ) (hu : ρ ≤ 1)
    (hk : 0 < k) (hm : k ≤ 3/220) (hv : 0 < v) (h : v < w) (hw : w < k) :
    signedCap ρ k v < signedCap ρ k w := by
  let x := fun t : ℝ => ρ*k/(1+3*ρ*t)
  have hx (t : ℝ) (ht : 0 < t) : 0 ≤ x t ∧ x t ≤ k := by
    dsimp [x]
    refine ⟨by positivity, (div_le_iff₀ (by positivity)).mpr ?_⟩
    linarith only [mul_le_mul_of_nonneg_right hu hk.le, show 0 ≤ ρ*t*k by positivity]
  have hw' := hv.trans h
  have hvx := hx v hv
  have hwx := hx w hw'
  have hd : x w ≤ x v := by
    unfold x
    exact div_le_div_of_nonneg_left (by positivity) (by positivity)
      (by linarith [mul_le_mul_of_nonneg_left h.le hr])
  have cmp : 1-x v+(x v)^2 ≤ 1-x w+(x w)^2 := by
    linarith only [mul_nonneg (sub_nonneg.mpr hd)
      (show 0 ≤ 1-x v-x w by linarith [hvx.2, hwx.2])]
  have fac : v*(1-v) < w*(1-w) := by
    linarith only [mul_pos (sub_pos.mpr h) (show 0 < 1-v-w by linarith)]
  unfold signedCap
  dsimp only
  rw [mul_assoc, mul_assoc (1 - _ + _)]
  exact mul_lt_mul_of_le_of_lt_of_nonneg_of_pos cmp fac
    (mul_nonneg hv.le (by linarith)) (by nlinarith [hwx.2, sq_nonneg (x w)])

namespace Circuit

variable (c : Circuit) {B v : ℝ}

theorem export_max (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1) :
    c.MaxBox 0 (3*B/c.r * (c.s + 3*B*(1+c.ρ))) B := by
  have hk := c.quota_bounds hb hb'
  obtain ⟨hp, hu, ht⟩ := export_threshold hn (abs_le.mp c.ratio).2 hk.1 hk.2
  have eq : c.watts (exportCap c.ρ (c.quota B)) = 3*B/c.r * (c.s + 3*B*(1+c.ρ)) := by
    have hs := c.spos
    have hr := c.rpos
    unfold watts exportCap quota
    field_simp
    ring
  have h := c.maximal hn (by norm_num : |(0:ℝ)| < 0.0141)
    (by rw [abs_of_pos hp]; exact hu) hp ht
  rw [eq, show c.watts 0 = 0 by simp [watts]] at h
  exact h

theorem import_max (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1) :
    c.MaxBox (-(c.watts (importCap c.ρ (c.quota B)))) 0 B := by
  have hk := c.quota_bounds hb hb'
  obtain ⟨hp, hu, ht⟩ := import_threshold hn (abs_le.mp c.ratio).2 hk.1 hk.2
  have h := c.maximal hn (l := -importCap c.ρ (c.quota B)) (h := 0)
    (by rw [abs_neg, abs_of_pos hp]; exact hu) (by norm_num) (by linarith) ht
  simpa only [watts, mul_neg, mul_zero] using h

theorem signed_max (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1)
    (hv : 0 < v) (hvk : v < c.quota B) (hq : signedQ c.ρ (c.quota B) v = 0) :
    let L := c.watts (signedCap c.ρ (c.quota B) v)
    c.MaxBox (-L) L B := by
  have hk := c.quota_bounds hb hb'
  obtain ⟨hp, hu, ht⟩ := quartic_threshold hn (abs_le.mp c.ratio).2 hk.1 hk.2 hv hvk hq
  have h := c.maximal hn (l := -signedCap c.ρ (c.quota B) v) (h := signedCap c.ρ (c.quota B) v)
    (by rw [abs_neg, abs_of_pos hp]; exact hu) (by rw [abs_of_pos hp]; exact hu)
    (by linarith) ht
  simpa only [watts, mul_neg] using h


theorem signed_test {a L : ℝ} (h : c.MaxBox (-L) L B) :
    c.IntervalOK (-a) a B ↔ a ≤ L := by
  constructor
  · intro fit
    by_contra! over
    exact over.ne' (h.2 (-a) a (neg_le_neg over.le) over.le fit).2
  · exact fun le => c.contained h.1 (neg_le_neg le) le

private theorem root_order (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1)
    {v w : ℝ} (hv : 0 < v) (hvk : v < c.quota B) (hq : signedQ c.ρ (c.quota B) v = 0)
    (hw : 0 < w) (hwk : w < c.quota B) (hr : signedQ c.ρ (c.quota B) w = 0) : w ≤ v := by
  have mv := c.signed_max hn hb hb' hv hvk hq
  have mw := c.signed_max hn hb hb' hw hwk hr
  have cmp := (c.signed_test mv).mp mw.1
  rw [← c.scaleW_strict.le_iff_le, scale_watts, scale_watts] at cmp
  by_contra! h
  have hq' := c.quota_bounds hb hb'
  exact not_le_of_gt (cap_strict hn (abs_le.mp c.ratio).2 hq'.1 hq'.2 hv h hwk) cmp

theorem unique_root (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1) :
    ∃! v, 0 < v ∧ v < c.quota B ∧ signedQ c.ρ (c.quota B) v = 0 := by
  have hk := c.quota_bounds hb hb'
  obtain ⟨v, hv, hvk, hq⟩ := quartic_exists hn (abs_le.mp c.ratio).2 hk.1 hk.2
  refine ⟨v, ⟨hv, hvk, hq⟩, ?_⟩
  rintro w ⟨hw, hwk, hr⟩
  exact le_antisymm (c.root_order hn hb hb' hv hvk hq hw hwk hr)
    (c.root_order hn hb hb' hw hwk hr hv hvk hq)

/-- For any allowed circuit the quartic gives the exact largest signed interval. -/
theorem signed_exact (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1) :
    ∃ v, 0 < v ∧ v < c.quota B ∧ signedQ c.ρ (c.quota B) v = 0 ∧
      ∀ a : ℝ, c.IntervalOK (-a) a B ↔ a ≤ c.watts (signedCap c.ρ (c.quota B) v) := by
  obtain ⟨v, ⟨hv, hvk, hq⟩, _⟩ := c.unique_root hn hb hb'
  exact ⟨v, hv, hvk, hq, fun _ => c.signed_test (c.signed_max hn hb hb' hv hvk hq)⟩

theorem export_exact (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1) (a : ℝ) :
    c.IntervalOK 0 a B ↔ a ≤ 3*B/c.r * (c.s + 3*B*(1+c.ρ)) := by
  have h := c.export_max hn hb hb'
  constructor
  · intro fit
    by_contra! over
    exact over.ne' (h.2 _ a le_rfl over.le fit).2
  · exact fun le => c.contained h.1 le_rfl le

theorem import_exact (hn : 0 ≤ c.ρ) (hb : 0 < B) (hb' : B ≤ 1) (a : ℝ) :
    c.IntervalOK (-a) 0 B ↔ a ≤ c.watts (importCap c.ρ (c.quota B)) := by
  have h := c.import_max hn hb hb'
  constructor
  · intro fit
    by_contra! over
    exact (neg_lt_neg over).ne (h.2 (-a) _ (neg_le_neg over.le) le_rfl fit).1
  · exact fun le => c.contained h.1 (neg_le_neg le) le_rfl

end Circuit
end RGW
