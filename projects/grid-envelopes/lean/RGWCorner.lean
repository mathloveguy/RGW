import RGWSecant

/-! Reducing independent real intervals to their corners. -/
noncomputable section
namespace RGW

def Inside (l r p : Powers) : Prop := ∀ i, l i ≤ p i ∧ p i ≤ r i

def BoxDomain (l r : Powers) : Prop := ∀ i, -0.0141 ≤ l i ∧ r i ≤ 0.0141

def Extreme (l r q : Powers) : Prop := ∀ i, q i = l i ∨ q i = r i

variable {l r p : Powers} {u x : Phasors} {ρ : ℝ}

theorem box_domain (hb : BoxDomain l r) (hp : Inside l r p) : InDomain p := by
  intro i
  exact abs_le.mpr ⟨(hb i).1.trans (hp i).1, (hp i).2.trans (hb i).2⟩

private def replace (p q : Powers) (j : Ix) : Powers :=
  fun i => if i = j then q i else p i

private theorem replace_in (hp : Inside l r p) (j : Ix) :
    Inside l r (replace p l j) ∧ Inside l r (replace p r j) := by
  constructor <;> intro i <;> unfold replace <;> split
  · exact ⟨le_rfl, (hp i).1.trans (hp i).2⟩
  · exact hp i
  · exact ⟨(hp i).1.trans (hp i).2, le_rfl⟩
  · exact hp i

private theorem bracket (hp : Inside l r p) (j : Ix) :
    ∃ t : ℝ, 0 ≤ t ∧ t ≤ 1 ∧ mix t (replace p l j) (replace p r j) = p := by
  have h := hp j
  rcases lt_or_eq_of_le (h.1.trans h.2) with hlt|he
  · have pos := sub_pos.mpr hlt
    refine ⟨(p j-l j)/(r j-l j), div_nonneg (sub_nonneg.mpr h.1) pos.le,
      (div_le_one pos).mpr (sub_le_sub_right h.2 _), ?_⟩
    funext i
    by_cases ij : i = j
    · subst i
      simp only [mix, replace, if_true]
      field_simp
      ring
    · simp only [mix, replace, if_neg ij]
      ring
  · refine ⟨0, le_rfl, zero_le_one, ?_⟩
    have eq : l j = p j := le_antisymm h.1 (h.2.trans he.ge)
    funext i
    by_cases ij : i = j
    · subst i
      simp [mix, replace, eq]
    · simp [mix, replace, ij]


private theorem push (hu : UnitSource u) (hr : |ρ| ≤ 1) (hb : BoxDomain l r)
    (hp : Inside l r p) (hx : Small x) (fx : Flow u ρ p x) (j : Ix) :
    ∃ q y, Inside l r q ∧ Small y ∧ Flow u ρ q y ∧ (∀ i, i ≠ j → p i = q i) ∧
      (q j = l j ∨ q j = r j) ∧ ‖seqSum u x‖^2 ≤ ‖seqSum u y‖^2 := by
  obtain ⟨hl, hh⟩ := replace_in hp j
  obtain ⟨a, ha, fa⟩ := flow_exists hu hr (box_domain hb hl)
  obtain ⟨b, hb', fb⟩ := flow_exists hu hr (box_domain hb hh)
  obtain ⟨t, ht, ht', he⟩ := bracket hp j
  have fm : Flow u ρ (mix t (replace p l j) (replace p r j)) x := by rw [he]; exact fx
  have fixed : ∀ i, i ≠ j → replace p l j i = replace p r j i := by
    intro i hi
    simp [replace, hi]
  have h := secant hu hr ht ht' ha hb' hx fa fb fm j fixed
  have err := mul_nonneg (mul_nonneg (by norm_num : (0:ℝ) ≤ 0.25)
    (mul_nonneg ht (sub_nonneg.mpr ht'))) (sq_nonneg (mass (a-b)))
  rcases le_total (‖seqSum u a‖^2) (‖seqSum u b‖^2) with hab|hba
  · refine ⟨_, _, hh, hb', fb, ?_, Or.inr (by simp [replace]), ?_⟩
    · intro i hi
      simp [replace, hi]
    · linarith only [h, err, mul_le_mul_of_nonneg_left hab (sub_nonneg.mpr ht')]
  · refine ⟨_, _, hl, ha, fa, ?_, Or.inl (by simp [replace]), ?_⟩
    · intro i hi
      simp [replace, hi]
    · linarith only [h, err, mul_le_mul_of_nonneg_left hba ht]

/-- An admissible point is dominated by some corner, also for degenerate intervals. -/
theorem box_corner (hu : UnitSource u) (hr : |ρ| ≤ 1) (hb : BoxDomain l r)
    (hp : Inside l r p) (hx : Small x) (fx : Flow u ρ p x) :
    ∃ q y, Extreme l r q ∧ Small y ∧ Flow u ρ q y ∧ ‖seqSum u x‖^2 ≤ ‖seqSum u y‖^2 := by
  have reduce (s : Finset Ix) :
      ∃ q y, Inside l r q ∧ Small y ∧ Flow u ρ q y ∧
        (∀ i ∈ s, q i = l i ∨ q i = r i) ∧ ‖seqSum u x‖^2 ≤ ‖seqSum u y‖^2 := by
    induction s using Finset.induction_on with
    | empty => exact ⟨_, _, hp, hx, fx, by simp, le_rfl⟩
    | @insert j s _ ih =>
      obtain ⟨q, y, hq, hy, fy, hs, cmp⟩ := ih
      obtain ⟨z, w, hz, hw, fw, same, hj, hd⟩ := push hu hr hb hq hy fy j
      refine ⟨_, _, hz, hw, fw, ?_, cmp.trans hd⟩
      intro i hi
      by_cases he : i = j
      · rwa [he]
      · rw [← same i he]
        exact hs i ((Finset.mem_insert.mp hi).resolve_left he)
  obtain ⟨q, y, _, hy, fy, hc, sign⟩ := reduce Finset.univ
  exact ⟨q, y, fun i => hc i (Finset.mem_univ _), hy, fy, sign⟩

end RGW
