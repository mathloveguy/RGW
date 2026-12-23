import RGWCore

/-! Rational corner witnesses in coordinates a + i √3 b. -/
noncomputable section
namespace RGW
open scoped ComplexConjugate BigOperators

private abbrev Pt := ℚ × ℚ
private def PtC (x : Pt) : ℂ := ⟨x.1, Real.sqrt 3 * (x.2 : ℝ)⟩
private def PtAdd (x y : Pt) : Pt := (x.1 + y.1, x.2 + y.2)
private def PtMul (x y : Pt) : Pt := (x.1*y.1 - 3*x.2*y.2, x.1*y.2 + x.2*y.1)
private def PtConj (x : Pt) : Pt := (x.1,-x.2)
private def PtSq (x : Pt) : ℚ := x.1*x.1 + 3*x.2*x.2
private theorem Pt_add (x y : Pt) : PtC (PtAdd x y) = PtC x + PtC y := by
  apply Complex.ext <;> simp [PtC, PtAdd, mul_add]
private theorem Pt_mul (x y : Pt) : PtC (PtMul x y) = PtC x * PtC y := by
  have hs := Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)
  apply Complex.ext
  · simp [PtC, PtMul, Complex.mul_re]
    linear_combination -(x.2 : ℝ) * y.2 * hs
  · simp [PtC, PtMul, Complex.mul_im]
    ring
private theorem Pt_conj (x : Pt) : PtC (PtConj x) = conj (PtC x) := by
  apply Complex.ext <;> simp [PtC, PtConj]
private theorem Pt_sq (x : Pt) : ‖PtC x‖ ^ 2 = (PtSq x : ℝ) := by
  rw [Complex.sq_norm]
  simp [PtC, PtSq, Complex.normSq_mk]
  linear_combination (x.2 : ℝ)^2 * Real.sq_sqrt (show (0:ℝ) ≤ 3 by norm_num)
private theorem Pt_real (a : ℚ) : PtC (a,0) = ((a : ℝ) : ℂ) := by
  apply Complex.ext <;> simp [PtC]

private def PtSrc : Ix → Pt := ![(1,0),(-1/2,-1/2),(-1/2,1/2)]
private theorem Pt_src (i : Ix) : PtC (PtSrc i) = source i := by
  fin_cases i <;> apply Complex.ext <;> norm_num [PtSrc, PtC, source, Complex.mul_re, Complex.mul_im,
    Complex.div_re, Complex.div_im, Complex.normSq_apply] <;> ring

private def PtSum (v : Ix → Pt) := PtAdd (PtAdd (v 0) (v 1)) (v 2)
private theorem Pt_sum (v : Ix → Pt) : PtC (PtSum v) = ∑ i, PtC (v i) := by
  simp only [PtSum, Pt_add, Fin.sum_univ_three]
private def PtResid (q : Ix → ℚ) (v : Ix → Pt) (i : Ix) :=
  PtAdd (PtMul (v i) (PtConj (PtAdd (PtAdd (PtSrc i) (v i)) (PtSum v)))) (-q i,0)
private def PtSeq (v : Ix → Pt) := PtSum (fun i => PtMul (PtSrc i) (v i))
private theorem Pt_resid (q : Ix → ℚ) (v : Ix → Pt) (i : Ix) :
    PtC (PtResid q v i) = injection source 1 (fun j => PtC (v j)) i - ((q i : ℝ) : ℂ) := by
  simp only [PtResid, Pt_add, Pt_mul, Pt_conj, Pt_src, Pt_sum, Pt_real, Rat.cast_neg,
    Complex.ofReal_neg, injection, voltage, Complex.ofReal_one, one_mul, sub_eq_add_neg]
private theorem Pt_seq (v : Ix → Pt) :
    PtC (PtSeq v) = seqSum source (fun j => PtC (v j)) := by
  simp only [PtSeq, Pt_sum, Pt_mul, Pt_src, seqSum]

private def PtEps : ℚ := 1 / 10^24
private def PtGood (q : Ix → ℚ) (v : Ix → Pt) : Prop :=
  ∀ i, PtSq (v i) ≤ (16/1000)^2 ∧ PtSq (PtResid q v i) ≤ PtEps^2
private theorem Pt_approx (q : Ix → ℚ) (v : Ix → Pt) (hg : PtGood q v) :
    Approx (fun j => (q j : ℝ)) (fun j => PtC (v j)) (PtEps : ℝ) := by
  constructor
  · intro i
    have hh : ‖PtC (v i)‖ ^ 2 ≤ (0.016 : ℝ)^2 := by
      rw [Pt_sq]
      convert (show (PtSq (v i) : ℝ) ≤ (((16/1000)^2 : ℚ) : ℝ) by exact_mod_cast (hg i).1) using 1; norm_num
    nlinarith
  · intro i
    rw [← Pt_resid]
    have hh : ‖PtC (PtResid q v i)‖ ^ 2 ≤ (PtEps : ℝ)^2 := by
      rw [Pt_sq]
      exact_mod_cast (hg i).2
    have he : (0:ℝ) < PtEps := by norm_num [PtEps]
    nlinarith

private theorem Pt_low (q : Ix → ℚ) (v : Ix → Pt) (hg : PtGood q v)
    (hn : PtSq (PtSeq v) < (3/230 - 4*PtEps)^2) :
    ∃ (h : Phasors) (ε : ℝ), 0 ≤ ε ∧ Approx (fun j => (q j : ℝ)) h ε ∧
      ‖seqSum source h‖ + 4*ε < 3/230 := by
  refine ⟨_, _, by norm_num [PtEps], Pt_approx q v hg, ?_⟩
  rw [← Pt_seq]
  have hs : ‖PtC (PtSeq v)‖^2 < (3/230 - 4*(PtEps : ℝ))^2 := by
    rw [Pt_sq]
    have hl := (Rat.cast_lt (K := ℝ)).mpr hn
    push_cast at hl
    exact hl
  have hp : 0 < 3/230 - 4*(PtEps : ℝ) := by norm_num [PtEps]
  nlinarith

private theorem Pt_high (q : Ix → ℚ) (v : Ix → Pt) (hg : PtGood q v)
    (hn : (3/230 + 4*PtEps)^2 < PtSq (PtSeq v)) :
    ∃ (h : Phasors) (ε : ℝ), 0 ≤ ε ∧ Approx (fun j => (q j : ℝ)) h ε ∧
      3/230 + 4*ε < ‖seqSum source h‖ := by
  refine ⟨_, _, by norm_num [PtEps], Pt_approx q v hg, ?_⟩
  rw [← Pt_seq]
  have hs : (3/230 + 4*(PtEps : ℝ))^2 < ‖PtC (PtSeq v)‖^2 := by
    rw [Pt_sq]
    have hl := (Rat.cast_lt (K := ℝ)).mpr hn
    push_cast at hl
    exact hl
  nlinarith [norm_nonneg (PtC (PtSeq v))]

private def PtQL : ℚ := 856600450240132 / 132250000000000000
private def PtQH : ℚ := 856600450240133 / 132250000000000000
private theorem Pt_ql : (PtQL : ℝ) = lowP := by norm_num [PtQL, lowP, lowW]
private theorem Pt_qh : (PtQH : ℝ) = highP := by norm_num [PtQH, highP, highW]

private theorem Pt_third {α : Type} (a b c : α) : ![a,b,c] (2 : Ix) = c := rfl

private def PtV0 : Ix → Pt := ![
  (-651963570829539839958421617515 / 10^32, 0 / 10^32),
  (325981785414769919979210808757 / 10^32, 325981785414769919979210808757 / 10^32),
  (325981785414769919979210808757 / 10^32, -325981785414769919979210808757 / 10^32)]
private def PtQ0 : Ix → ℚ := ![-PtQL, -PtQL, -PtQL]
private theorem Pt_good0 : PtGood PtQ0 PtV0 := by
  intro i
  fin_cases i <;> norm_num [PtV0, PtQ0, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound0 : PtSq (PtSeq PtV0) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV0, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV1 : Ix → Pt := ![
  (-656133641927179747898417488451 / 10^32, -4223012994404848556296624110 / 10^32),
  (334401340455197146783653680390 / 10^32, 325955314466387449671060432170 / 10^32),
  (-317772572588280921781473535397 / 10^32, 317772572588280921781473535397 / 10^32)]
private def PtQ1 : Ix → ℚ := ![-PtQL, -PtQL, PtQL]
private theorem Pt_good1 : PtGood PtQ1 PtV1 := by
  intro i
  fin_cases i <;> norm_num [PtV1, PtQ1, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound1 : PtSq (PtSeq PtV1) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV1, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV2 : Ix → Pt := ![
  (-656133641927179747898417488451 / 10^32, 4223012994404848556296624110 / 10^32),
  (-317772572588280921781473535397 / 10^32, -317772572588280921781473535397 / 10^32),
  (334401340455197146783653680390 / 10^32, -325955314466387449671060432170 / 10^32)]
private def PtQ2 : Ix → ℚ := ![-PtQL, PtQL, -PtQL]
private theorem Pt_good2 : PtGood PtQ2 PtV2 := by
  intro i
  fin_cases i <;> norm_num [PtV2, PtQ2, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound2 : PtSq (PtSeq PtV2) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV2, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV3 : Ix → Pt := ![
  (-660752000269959887327119058052 / 10^32, 0 / 10^32),
  (-325926391318776865454655312556 / 10^32, -317589014139606281922988715210 / 10^32),
  (-325926391318776865454655312556 / 10^32, 317589014139606281922988715210 / 10^32)]
private def PtQ3 : Ix → ℚ := ![-PtQL, PtQL, PtQL]
private theorem Pt_good3 : PtGood PtQ3 PtV3 := by
  intro i
  fin_cases i <;> norm_num [PtV3, PtQ3, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound3 : PtSq (PtSeq PtV3) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV3, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV4 : Ix → Pt := ![
  (635545145176561843562947070793 / 10^32, 0 / 10^32),
  (321732301471982601114763808060 / 10^32, 330178327460792298227357056280 / 10^32),
  (321732301471982601114763808060 / 10^32, -330178327460792298227357056280 / 10^32)]
private def PtQ4 : Ix → ℚ := ![PtQL, -PtQL, -PtQL]
private theorem Pt_good4 : PtGood PtQ4 PtV4 := by
  intro i
  fin_cases i <;> norm_num [PtV4, PtQ4, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound4 : PtSq (PtSeq PtV4) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV4, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV5 : Ix → Pt := ![
  (639346716868797855611810729093 / 10^32, 4168688589585291765833298673 / 10^32),
  (330376000134979943663559529026 / 10^32, 330376000134979943663559529026 / 10^32),
  (-313420325550020990157155416537 / 10^32, 321757702729191573688822013883 / 10^32)]
private def PtQ5 : Ix → ℚ := ![PtQL, -PtQL, PtQL]
private theorem Pt_good5 : PtGood PtQ5 PtV5 := by
  intro i
  fin_cases i <;> norm_num [PtV5, PtQ5, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound5 : PtSq (PtSeq PtV5) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV5, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV6 : Ix → Pt := ![
  (639346716868797855611810729093 / 10^32, -4168688589585291765833298673 / 10^32),
  (-313420325550020990157155416537 / 10^32, -321757702729191573688822013883 / 10^32),
  (330376000134979943663559529026 / 10^32, -330376000134979943663559529026 / 10^32)]
private def PtQ6 : Ix → ℚ := ![PtQL, PtQL, -PtQL]
private theorem Pt_good6 : PtGood PtQ6 PtV6 := by
  intro i
  fin_cases i <;> norm_num [PtV6, PtQ6, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound6 : PtSq (PtSeq PtV6) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV6, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV7 : Ix → Pt := ![
  (643571167377850898081180054685 / 10^32, 0 / 10^32),
  (-321785583688925449040590027343 / 10^32, -321785583688925449040590027343 / 10^32),
  (-321785583688925449040590027343 / 10^32, 321785583688925449040590027343 / 10^32)]
private def PtQ7 : Ix → ℚ := ![PtQL, PtQL, PtQL]
private theorem Pt_good7 : PtGood PtQ7 PtV7 := by
  intro i
  fin_cases i <;> norm_num [PtV7, PtQ7, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound7 : PtSq (PtSeq PtV7) < (3/230 - 4*PtEps)^2 := by
  norm_num [PtV7, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

private def PtV8 : Ix → Pt := ![
  (635545145176562571766426235733 / 10^32, 0 / 10^32),
  (321732301471982974196763304566 / 10^32, 330178327460792691095073083208 / 10^32),
  (321732301471982974196763304566 / 10^32, -330178327460792691095073083208 / 10^32)]
private def PtQ8 : Ix → ℚ := ![PtQH, -PtQH, -PtQH]
private theorem Pt_good8 : PtGood PtQ8 PtV8 := by
  intro i
  fin_cases i <;> norm_num [PtV8, PtQ8, PtResid, PtSrc, PtSum, PtAdd, PtMul, PtConj, PtQL, PtQH, PtSq, PtEps, Pt_third]
private theorem Pt_bound8 : (3/230 + 4*PtEps)^2 < PtSq (PtSeq PtV8) := by
  norm_num [PtV8, PtSeq, PtSrc, PtSum, PtAdd, PtMul, PtSq, PtEps, Pt_third]

theorem low_certificate (p : Powers) (hp : Corner lowP p) :
    ∃ (h : Phasors) (ε : ℝ), 0 ≤ ε ∧ Approx p h ε ∧ ‖seqSum source h‖ + 4*ε < 3/230 := by
  rcases hp 0 with h₀ | h₀ <;> rcases hp 1 with h₁ | h₁ <;> rcases hp 2 with h₂ | h₂
  · have he : p = fun i => (PtQ0 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ0, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good0 Pt_bound0
  · have he : p = fun i => (PtQ1 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ1, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good1 Pt_bound1
  · have he : p = fun i => (PtQ2 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ2, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good2 Pt_bound2
  · have he : p = fun i => (PtQ3 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ3, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good3 Pt_bound3
  · have he : p = fun i => (PtQ4 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ4, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good4 Pt_bound4
  · have he : p = fun i => (PtQ5 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ5, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good5 Pt_bound5
  · have he : p = fun i => (PtQ6 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ6, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good6 Pt_bound6
  · have he : p = fun i => (PtQ7 i : ℝ) := by
      funext i
      fin_cases i <;> simp [PtQ7, Pt_ql] <;> assumption
    rw [he]
    exact Pt_low _ _ Pt_good7 Pt_bound7

theorem high_certificate :
    ∃ (h : Phasors) (ε : ℝ), 0 ≤ ε ∧ Approx badP h ε ∧ 3/230 + 4*ε < ‖seqSum source h‖ := by
  have he : badP = fun i => (PtQ8 i : ℝ) := by
    funext i
    fin_cases i <;> simp [badP, PtQ8, Pt_qh]
  rw [he]
  exact Pt_high _ _ Pt_good8 Pt_bound8

end RGW
