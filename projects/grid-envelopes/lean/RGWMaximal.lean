import RGWRealize

/-! A box with a tight imbalance cannot be enlarged past a tight corner. -/
noncomputable section
namespace RGW

variable {ρ k : ℝ} {p q : Powers} {x y : Phasors}

theorem mass_pos_of_change (fx : Flow source ρ p x) (fy : Flow source ρ q y)
    (j : Ix) (h : p j < q j) : 0 < mass (x-y) := by
  by_contra! hzero
  have eq : x-y = 0 := funext fun i =>
    norm_le_zero_iff.mp ((coord_mass (x-y) i).trans hzero)
  rw [sub_eq_zero.mp eq] at fx
  have he := (fx j).symm.trans (fy j)
  exact h.ne (Complex.ofReal_injective he)

def Fits (ρ k : ℝ) (p : Powers) : Prop :=
  ∃ z, Small z ∧ Flow source ρ p z ∧ ‖seqSum source z‖ ≤ k

theorem strict_midpoint (hr : |ρ| ≤ 1) (fp : Fits ρ k p) (fq : Fits ρ k q)
    (j : Ix) (h : p j < q j) (fixed : ∀ i, i ≠ j → p i = q i)
    (hx : Small x) (fx : Flow source ρ (mix (1/2) p q) x) :
    ‖seqSum source x‖ < k := by
  obtain ⟨a, ha, fa, ka⟩ := fp
  obtain ⟨b, hb, fb, kb⟩ := fq
  have hk := (norm_nonneg _).trans ka
  have mid := secant unit_source hr (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num)
    ha hb hx fa fb fx j fixed
  have pos := sq_pos_of_pos (mass_pos_of_change fa fb j h)
  have ua := (sq_le_sq₀ (norm_nonneg _) hk).mpr ka
  have ub := (sq_le_sq₀ (norm_nonneg _) hk).mpr kb
  apply (sq_lt_sq₀ (norm_nonneg _) hk).mp
  linarith only [mid, pos, ua, ub]

private def move (p : Powers) (j : Ix) (δ : ℝ) : Powers :=
  fun i => if i = j then p j + δ else p i

private theorem interior (hr : |ρ| ≤ 1) {l h : ℝ}
    (all : ∀ q, Inside (fun _ => l) (fun _ => h) q → InDomain q → Fits ρ k q)
    (hp : Inside (fun _ => l) (fun _ => h) p) (hd : InDomain p)
    (hx : Small x) (fx : Flow source ρ p x) (j : Ix)
    (a : l < p j) (b : p j < h) (slack : |p j| < 0.0141) :
    ‖seqSum source x‖ < k := by
  let ε := min (min (p j - l) (h - p j)) (0.0141 - |p j|)
  have eps : 0 < ε := lt_min (lt_min (sub_pos.mpr a) (sub_pos.mpr b)) (sub_pos.mpr slack)
  have e1 : ε ≤ p j - l := (min_le_left _ _).trans (min_le_left _ _)
  have e2 : ε ≤ h - p j := (min_le_left _ _).trans (min_le_right _ _)
  have e3 : ε ≤ 0.0141 - |p j| := min_le_right _ _
  have good (δ : ℝ) (ed : |δ| ≤ ε) : Fits ρ k (move p j δ) := by
    apply all
    · intro i
      by_cases he : i = j
      · rw [move, if_pos he]
        constructor <;> linarith only [e1, e2, (abs_le.mp ed).1, (abs_le.mp ed).2]
      · rw [move, if_neg he]
        exact hp i
    · intro i
      by_cases he : i = j
      · rw [move, if_pos he]
        linarith only [e3, ed, abs_add_le (p j) δ]
      · rw [move, if_neg he]
        exact hd i
  have mid : mix (1/2) (move p j (-ε)) (move p j ε) = p := by
    funext i
    by_cases he : i = j
    · subst i
      simp [mix, move]
      ring
    · simp [mix, move, he]
      ring
  refine strict_midpoint hr (good (-ε) (by rw [abs_neg, abs_of_pos eps]))
    (good ε (abs_of_pos eps).le) j ?_ ?_ hx ?_
  · simp [move]
    linarith
  · intro i hi
    simp [move, hi]
  · rwa [mid]


namespace Circuit

variable (c : Circuit) {l h B : ℝ}

/-- Convert a normalized power back into watts on one phase. -/
def watts (t : ℝ) : ℝ := c.s^2/c.r * t

theorem scale_watts (t : ℝ) : c.scaleW (c.watts t) = t := by
  have hs := c.spos
  have hr := c.rpos
  unfold watts scaleW
  field_simp

/-- The voltage limit in normalized sequence units. -/
def quota (B : ℝ) : ℝ := 3*B/c.s

theorem quota_bounds (hb : 0 < B) (hb' : B ≤ 1) :
    0 < c.quota B ∧ c.quota B ≤ 3/220 := by
  have hs := c.spos
  unfold quota
  constructor
  · positivity
  · rw [div_le_iff₀ hs]
    linarith [c.smin]

theorem limit_iff (v : ℝ) : c.s * v / 3 ≤ B ↔ v ≤ c.quota B := by
  rw [quota, le_div_iff₀ c.spos]
  constructor <;> intro le <;> linarith only [le]

theorem safe_fits (hp : InDomain (c.normalized p)) :
    c.Safe p B ↔ Fits c.ρ (c.quota B) (c.normalized p) := by
  constructor
  · intro safe
    obtain ⟨x, hx, fx⟩ := flow_exists unit_source c.ratio hp
    exact ⟨x, hx, fx, (c.limit_iff _).mp ((c.safe_iff hx fx hp).mp safe)⟩
  · rintro ⟨x, hx, fx, he⟩
    exact (c.safe_iff hx fx hp).mpr ((c.limit_iff _).mpr he)

/-- Feasibility of the whole interval [l,h] in watts. -/
def IntervalOK (l h B : ℝ) := c.SafeBox (fun _ => l) (fun _ => h) B

/-- No enlargement of either endpoint preserves interval feasibility. -/
def MaxBox (l h B : ℝ) : Prop := c.IntervalOK l h B ∧
  ∀ l' h', l' ≤ l → h ≤ h' → c.IntervalOK l' h' B → l' = l ∧ h' = h

theorem contained {l' h' : ℝ} (fit : c.IntervalOK l h B) (lo : l ≤ l') (hi : h' ≤ h) :
    c.IntervalOK l' h' B :=
  fun _ hp => fit _ fun i => ⟨lo.trans (hp i).1, (hp i).2.trans hi⟩

theorem restrict (fit : c.IntervalOK l h B) (q : Powers)
    (hq : Inside (fun _ => c.scaleW l) (fun _ => c.scaleW h) q) (hd : InDomain q) :
    Fits c.ρ (c.quota B) q := by
  let p := fun i => c.watts (q i)
  have he : c.normalized p = q := funext fun i => c.scale_watts (q i)
  have hp : Inside (fun _ => l) (fun _ => h) p := by
    intro i
    rw [← c.scaleW_strict.le_iff_le, ← c.scaleW_strict.le_iff_le (a := p i)]
    dsimp [p]
    rw [scale_watts]
    exact hq i
  have hdom : InDomain (c.normalized p) := he.symm ▸ hd
  have hf := (c.safe_fits hdom).mp (fit p hp)
  rwa [he] at hf

theorem maximal (hn : 0 ≤ c.ρ) (hl : |l| < 0.0141) (hh : |h| < 0.0141) (hlt : l < h)
    (tight : ∃ a b x, Triple h l c.ρ a b x ∧ distinctValue a b x = c.quota B) :
    c.MaxBox (c.watts l) (c.watts h) B := by
  obtain ⟨a, b, x, st, eq⟩ := tight
  have hd := pattern_domain hh.le hl.le
  have hx := st.levels_small c.ratio hd
  have hm : ‖seqSum source (levels a b x)‖ = c.quota B := by
    have hv := Comparison.value_pos st c.ratio hh.le hl.le hlt
    rw [magnitude_levels, abs_of_pos hv, eq]
  constructor
  · have lo : |c.scaleW (c.watts l)| ≤ 0.0141 := by rw [scale_watts]; exact hl.le
    have hi : |c.scaleW (c.watts h)| ≤ 0.0141 := by rw [scale_watts]; exact hh.le
    have order : c.watts l ≤ c.watts h := by
      rw [← c.scaleW_strict.le_iff_le, scale_watts, scale_watts]
      exact hlt.le
    have he : c.normalized (pattern (c.watts h) (c.watts l)) = pattern h l := by
      rw [normalized_pattern, scale_watts, scale_watts]
    apply (c.frontier_iff hn lo hi order B).mpr
    apply (c.safe_fits (he.symm ▸ hd)).mpr
    rw [he]
    exact ⟨_, hx, st.levels_flow, hm.le⟩
  · intro l' h' le ge fit
    have ls := c.scaleW_strict.monotone le
    have hs := c.scaleW_strict.monotone ge
    rw [scale_watts] at ls hs
    have inb : Inside (fun _ => c.scaleW l') (fun _ => c.scaleW h') (pattern h l) :=
      fun i => ⟨ls.trans (pattern_inside hlt.le i).1, (pattern_inside hlt.le i).2.trans hs⟩
    have hit := interior c.ratio (c.restrict fit) inb hd hx st.levels_flow
    constructor
    · rcases le.eq_or_lt with he|lt
      · exact he
      have s := c.scaleW_strict lt
      rw [scale_watts] at s
      exact False.elim (hm.not_lt (hit 1 s (hlt.trans_le hs) hl))
    · rcases ge.eq_or_lt with he|lt
      · exact he.symm
      have s := c.scaleW_strict lt
      rw [scale_watts] at s
      exact False.elim (hm.not_lt (hit 0 (ls.trans_lt hlt) s hh))

end Circuit
end RGW
