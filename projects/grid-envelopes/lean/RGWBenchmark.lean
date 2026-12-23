import RGWPhysical
import RGWPoints

/-! Verifying the signed watt limit on the reference circuit. -/
noncomputable section
namespace RGW
open Circuit

def reference : Circuit := ⟨230, 0.4, 1, by norm_num, by norm_num, by norm_num, by norm_num⟩
def unsafeW : Powers := ![highW, -highW, -highW]
def signedOK (a : ℝ) : Prop := reference.SafeBox (fun _ => -a) (fun _ => a) 1

theorem normalized_eq (p : Powers) (i : Ix) :
    reference.normalized p i = p i / 132250 := by
  simp only [normalized, reference]
  ring

theorem low_ok : signedOK lowW := by
  have ord : ∀ _ : Ix, -lowW ≤ lowW := by intro; norm_num [lowW]
  have hb : BoxDomain (reference.normalized fun _ => -lowW)
      (reference.normalized fun _ => lowW) := by
    intro i
    norm_num [normalized_eq, lowW]
  apply (reference.corners_iff 1 ord hb).mpr
  intro p he
  have hc : Corner lowP (reference.normalized p) := by
    intro i
    rw [normalized_eq]
    rcases he i with hi|hi
    · left
      rw [hi, neg_div, lowP]
    · right
      rw [hi, lowP]
  have hd := box_domain hb (reference.normalized_inside (extreme_inside ord he))
  obtain ⟨x, hx, fx⟩ := flow_exists unit_source reference.ratio hd
  obtain ⟨y, ε, heps, ha, hm⟩ := low_certificate _ hc
  have d := error_bound unit_source hx fx heps ha
  rw [norm_sub_rev] at d
  have cmp := (norm_sub_norm_le _ _).trans d
  apply (reference.safe_iff hx fx hd).mpr
  change 230 * ‖seqSum source x‖ / 3 ≤ 1
  linarith only [hm, cmp]

theorem high_unsafe : ¬ reference.Safe unsafeW 1 := by
  have hid : reference.normalized unsafeW = badP := by
    funext i
    rw [normalized_eq]
    fin_cases i <;> simp [unsafeW, badP, highP, neg_div]
  have hd : InDomain (reference.normalized unsafeW) := by
    rw [hid]
    intro i
    fin_cases i <;> norm_num [badP, highP, highW, abs_le]
  obtain ⟨x, hx, fx⟩ := flow_exists unit_source reference.ratio hd
  have hh : Flow source 1 badP x := by rw [← hid]; exact fx
  obtain ⟨y, ε, heps, ha, hm⟩ := high_certificate
  have cmp := (norm_sub_norm_le _ _).trans (error_bound unit_source hx hh heps ha)
  intro safe
  have h := (reference.safe_iff hx fx hd).mp safe
  change 230 * ‖seqSum source x‖ / 3 ≤ 1 at h
  linarith only [hm, cmp, h]

/-- The lower cube passes. Every cube containing the high witness fails. -/
theorem signed_bracket :
    signedOK 856.600450240132 ∧ ∀ a : ℝ, 856.600450240133 ≤ a → ¬signedOK a := by
  refine ⟨low_ok, ?_⟩
  intro a h ok
  change highW ≤ a at h
  apply high_unsafe
  apply ok unsafeW
  intro i
  have pos : 0 ≤ highW := by norm_num [highW]
  fin_cases i <;> simp [unsafeW] <;> constructor <;> linarith

end RGW
