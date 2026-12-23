import RGWPattern

/-! Exact normalized two-import threshold, including a fixed neutral. -/
noncomputable section
namespace RGW

def importX (ρ k : ℝ) : ℝ :=
  k / (1 + 2*ρ*k + Real.sqrt ((1 + 2*ρ*k)^2 + 4*ρ*k))

def importCap (ρ k : ℝ) : ℝ :=
  let X := importX ρ k
  X/2 - (1 + 2*ρ)*X^2 + 3*X/(2*(1 - 4*ρ*X)) - 3*X^2/(1 - 4*ρ*X)^2

private theorem import_root {ρ k : ℝ} (hr : 0 ≤ ρ) (hk : 0 < k) :
    0 < importX ρ k ∧ importX ρ k ≤ k ∧
    k * (1 - 4*ρ*importX ρ k) = 2*importX ρ k*(1 + 2*ρ*importX ρ k) := by
  let d := 1 + 2*ρ*k
  let s := Real.sqrt (d^2 + 4*ρ*k)
  have hd : 1 ≤ d := by dsimp [d]; nlinarith [mul_nonneg hr hk.le]
  have hs : 0 ≤ s := Real.sqrt_nonneg _
  have hden : 0 < d + s := by linarith
  have hs2 : s^2 = d^2 + 4*ρ*k := Real.sq_sqrt (by positivity)
  let X := importX ρ k
  have hx : X * (d+s) = k := by
    change k / (d+s) * (d+s) = k
    exact div_mul_cancel₀ _ hden.ne'
  have hds : s - d = 4*ρ*X := by
    apply mul_right_cancel₀ hden.ne' (b := d+s)
    linear_combination hs2 - 4*ρ*hx
  refine ⟨div_pos hk hden, (div_le_iff₀ hden).mpr ?_, ?_⟩
  · exact le_mul_of_one_le_right hk.le (by linarith)
  · change k * (1-4*ρ*X) = 2*X*(1+2*ρ*X)
    dsimp [d] at hds hx
    linear_combination X*hds - hx

private theorem cap_identity {ρ k : ℝ} (hd : 1-4*ρ*importX ρ k ≠ 0) :
    importCap ρ k = (2*importX ρ k/(1-4*ρ*importX ρ k)) *
      (1-2*importX ρ k/(1-4*ρ*importX ρ k)) *
      (1-2*ρ*importX ρ k+(2*ρ*importX ρ k)^2) := by
  unfold importCap
  field_simp [hd]
  ring

theorem import_threshold {ρ k : ℝ} (hr : 0 ≤ ρ) (hu : ρ ≤ 1) (hk : 0 < k)
    (hm : k ≤ 3/220) :
    0 < importCap ρ k ∧ importCap ρ k < 0.0141 ∧
    ∃ a b x, Triple 0 (-(importCap ρ k)) ρ a b x ∧ distinctValue a b x = k := by
  let X := importX ρ k
  obtain ⟨hxp, hxk, he⟩ := import_root hr hk
  change 0 < X at hxp
  change X ≤ k at hxk
  let x := 2*ρ*X
  have hx : 0 ≤ x := by dsimp [x]; positivity
  have hxmax : x ≤ 2*k := by
    dsimp [x]
    nlinarith [mul_le_mul_of_nonneg_right hu hxp.le]
  have hd : 0 < 1 - 4*ρ*X := by dsimp [x] at hxmax; linarith
  let B := 2*X/(1-4*ρ*X)
  have hB : 0 < B := div_pos (by positivity) hd
  have hBk : B * (1+x) = k := by
    change 2*X / (1-4*ρ*X) * (1+2*ρ*X) = k
    field_simp [hd.ne']
    linarith [he]
  have hBmax : B ≤ k := by nlinarith [mul_nonneg hB.le hx]
  have hfac : 0 < 1 - x + x^2 := by nlinarith [sq_nonneg x]
  have hfac1 : 1 - x + x^2 ≤ 1 := by nlinarith [mul_nonneg hx (show 0 ≤ 1-x by linarith)]
  have hc : importCap ρ k = B*(1-B)*(1-x+x^2) := cap_identity hd.ne'
  have hsmall : 0 < 1-B := by linarith
  refine ⟨hc ▸ by positivity, ?_, 0, -B, x, ?_, ?_⟩
  · calc
      importCap ρ k = _ := hc
      _ ≤ B*1*1 := by gcongr; linarith
      _ < 0.0141 := by linarith
  · constructor
    · norm_num
    · rw [abs_neg, abs_of_pos hB]; linarith
    · rw [abs_of_nonneg hx]; linarith
    · ring
    · rw [hc]; ring
    · change 2*ρ*X = ρ*(0+(2*(2*ρ*X)-1)*(-(2*X/(1-4*ρ*X))))
      field_simp [hd.ne']
      ring
  · unfold distinctValue
    linarith [hBk]

end RGW
