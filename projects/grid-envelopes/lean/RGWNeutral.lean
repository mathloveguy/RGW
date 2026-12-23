import RGWCaps

/-! Monotonicity in neutral resistance for the limiting signed dispatch. -/
noncomputable section
namespace RGW.Neutral

variable {p ρ a b x σ A B X : ℝ}

private theorem positive_d (x : ℝ) : 0 < 1-x+x^2 := by
  nlinarith [sq_nonneg (x - 1/2)]

theorem signs (st : Triple p (-p) ρ a b x) (hp : 0 ≤ p) (hr : 0 ≤ ρ) :
    0 ≤ a ∧ b ≤ 0 ∧ 0 ≤ x := by
  have ha := abs_le.mp st.bound_a
  have hb := abs_le.mp st.bound_b
  have hx := abs_le.mp st.bound_x
  have h1 : 0 ≤ a := by
    by_contra! h
    linarith only [st.first, hp, mul_neg_of_neg_of_pos h (show 0 < 1+x+a by linarith)]
  have h2 : b ≤ 0 := by
    by_contra! h
    linarith only [st.other, hp, mul_pos (mul_pos h (show 0 < 1+b by linarith)) (positive_d x)]
  refine ⟨h1, h2, ?_⟩
  rw [st.shift]
  exact mul_nonneg hr (add_nonneg h1
    (mul_nonneg_of_nonpos_of_nonpos (by linarith) h2))

theorem value_lower (st : Triple p (-p) ρ a b x) (hp : 0 ≤ p) (hr : 0 ≤ ρ) :
    p ≤ -b ∧ p ≤ distinctValue a b x := by
  obtain ⟨ha, hb, hx⟩ := signs st hp hr
  have q : 1-x+x^2 ≤ 1 := by nlinarith [mul_nonneg hx (show 0 ≤ 1-x by
    linarith [(abs_le.mp st.bound_x).2])]
  have p1 := positive_d x
  have hb1 : 0 ≤ 1+b := by linarith [(abs_le.mp st.bound_b).1]
  have h := mul_le_mul_of_nonpos_left (show (1+b)*(1-x+x^2) ≤ 1 by
    nlinarith [mul_nonpos_of_nonpos_of_nonneg hb p1.le]) hb
  unfold distinctValue
  constructor <;> linarith [st.other, mul_nonpos_of_nonneg_of_nonpos hx hb]

private theorem compare (st : Triple p (-p) ρ a b x) (st' : Triple p (-p) σ A B X)
    (hp : 0 ≤ p) (hr : 0 ≤ ρ) (hs : 0 ≤ σ) (le : x ≤ X) :
    A ≤ a ∧ a - A ≤ p * (X-x) ∧ B ≤ b ∧ b-B ≤ 0.03*(X-x) := by
  obtain ⟨ha, hb, hx⟩ := signs st hp hr
  obtain ⟨hA, hB, hX⟩ := signs st' hp hs
  have aeq : (a-A)*(1+a+A+x) = A*(X-x) := by linarith only [st.first, st'.first]
  have an := mul_nonneg hA (sub_nonneg.mpr le)
  have al : A ≤ a := by
    by_contra! h
    linarith only [aeq, an, mul_neg_of_neg_of_pos (sub_neg.mpr h)
      (show 0 < 1+a+A+x by linarith)]
  have ah : a-A ≤ p*(X-x) := by
    have pa : A ≤ p := by linarith [st'.first, mul_nonneg hA (add_nonneg hX hA)]
    linarith only [aeq, mul_le_mul_of_nonneg_right pa (sub_nonneg.mpr le),
      mul_nonneg (sub_nonneg.mpr al) (show 0 ≤ a+A+x by linarith)]

  have beq : (b-B)*((1+b+B)*(1-x+x^2)) = (-B)*((1+B)*(1-x-X))*(X-x) := by
    linarith only [st.other, st'.other]
  have hb' := (abs_le.mp st.bound_b).1
  have hB' := (abs_le.mp st'.bound_b).1
  have hx' := (abs_le.mp st.bound_x).2
  have hX' := (abs_le.mp st'.bound_x).2
  have h1 : 0.96*0.95 ≤ (1+b+B)*(1-x+x^2) :=
    mul_le_mul (by linarith) (by nlinarith) (by norm_num) (by linarith)
  have h2 : 0 ≤ (-B)*((1+B)*(1-x-X)) :=
    mul_nonneg (by linarith) (mul_nonneg (by linarith) (by linarith))
  have h3 : (-B)*((1+B)*(1-x-X)) ≤ 0.02 := by
    have hh := mul_le_mul (show -B ≤ 0.02 by linarith)
      (show (1+B)*(1-x-X) ≤ 1*1 from mul_le_mul (by linarith) (by linarith)
        (by linarith) (by norm_num)) (mul_nonneg (by linarith) (by linarith)) (by norm_num)
    linarith
  have hl : B ≤ b := by
    by_contra! h
    linarith only [beq, mul_nonneg h2 (sub_nonneg.mpr le),
      mul_neg_of_neg_of_pos (sub_neg.mpr h) (show 0 < (1+b+B)*(1-x+x^2) by linarith)]
  refine ⟨al, ah, hl, ?_⟩
  linarith only [le, beq, mul_le_mul_of_nonneg_right h3 (sub_nonneg.mpr le),
    mul_le_mul_of_nonneg_left h1 (sub_nonneg.mpr hl)]

theorem neutral_mono (st : Triple p (-p) ρ a b x) (st' : Triple p (-p) σ A B X)
    (hp : 0 ≤ p) (hr : 0 ≤ ρ) (h : ρ ≤ σ) (hu : σ ≤ 1) :
    distinctValue a b x ≤ distinctValue A B X := by
  obtain ⟨ha, hb, hx⟩ := signs st hp hr
  obtain ⟨hA, hB, hX⟩ := signs st' hp (hr.trans h)
  have le : x ≤ X := by
    by_contra! hn
    obtain ⟨h₁, _, h₂, h₃⟩ := compare st' st hp (hr.trans h) hr hn.le
    have hd : 0 ≤ a+(2*x-1)*b :=
      add_nonneg ha (mul_nonneg_of_nonpos_of_nonpos (by linarith [(abs_le.mp st.bound_x).2]) hb)
    have he : (a+(2*x-1)*b) - (A+(2*X-1)*B) ≤ 0.03*(x-X) := by
      linarith only [h₁, h₃, mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr hn.le) hb,
        mul_nonpos_of_nonneg_of_nonpos hX (sub_nonpos.mpr h₂)]
    linarith only [hn, st.shift, st'.shift, mul_le_mul_of_nonneg_right h hd,
      mul_le_mul_of_nonneg_left he (hr.trans h), mul_le_mul_of_nonneg_right hu
        (sub_nonneg.mpr hn.le)]
  obtain ⟨_, h₁, h₂, _⟩ := compare st st' hp hr (hr.trans h) le
  unfold distinctValue
  linarith only [h₁, mul_le_mul_of_nonneg_right (value_lower st hp hr).1 (sub_nonneg.mpr le),
    mul_le_mul_of_nonneg_left h₂ (show 0 ≤ 1+X by linarith)]

end RGW.Neutral
