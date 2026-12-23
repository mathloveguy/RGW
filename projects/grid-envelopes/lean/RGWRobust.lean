import RGWScaling

/-! A single worst circuit for continuous signed parameter boxes. -/
noncomputable section
namespace RGW.Circuit

variable (c d : Circuit) {P B : ℝ}

private theorem scaled_pattern (P : ℝ) :
    c.normalized (pattern P (-P)) = pattern (c.scaleW P) (-(c.scaleW P)) := by
  rw [normalized_pattern]
  simp [scaleW, neg_div]

theorem signed_criterion (hn : 0 ≤ c.ρ) (hp : 0 ≤ P) (hd : |c.scaleW P| ≤ 0.0141) (B : ℝ) :
    c.IntervalOK (-P) P B ↔ Fits c.ρ (c.quota B) (pattern (c.scaleW P) (-(c.scaleW P))) := by
  have hl : |c.scaleW (-P)| ≤ 0.0141 := by simpa [scaleW, neg_div] using hd
  have dom : InDomain (c.normalized (pattern P (-P))) := by
    rw [normalized_pattern]
    exact pattern_domain hd hl
  rw [IntervalOK, frontier_iff c hn hl hd (by linarith) B, c.safe_fits dom, scaled_pattern]

theorem signed_domain (hn : 0 ≤ c.ρ) (hb : 0 < B) (hu : B ≤ 1)
    (hp : 0 ≤ P) (ok : c.IntervalOK (-P) P B) :
    0 ≤ c.scaleW P ∧ c.scaleW P ≤ 0.0141 := by
  have hk := c.quota_bounds hb hu
  obtain ⟨v, hv, hvk, hq, he⟩ := c.signed_exact hn hb hu
  have le := c.scaleW_strict.monotone ((he P).mp ok)
  rw [scale_watts] at le
  have bd := (quartic_threshold hn (abs_le.mp c.ratio).2 hk.1 hk.2 hv hvk hq).2.1
  exact ⟨div_nonneg (mul_nonneg c.rpos.le hp) (sq_nonneg _), le.trans bd.le⟩

private theorem parameters (hs : c.s ≤ d.s) (hr : d.r ≤ c.r) (P : ℝ) :
    ∃ q : ℝ, 0 ≤ q ∧ q ≤ 1 ∧ q ≤ (c.s/d.s)^2 ∧ d.scaleW P = q*c.scaleW P := by
  have cs := c.spos
  have ds := d.spos
  have cr := c.rpos
  have dr := d.rpos
  have hl : d.r / c.r ≤ 1 := (div_le_one cr).mpr hr
  have hu : c.s/d.s ≤ 1 := (div_le_one ds).mpr hs
  have hv := mul_le_of_le_one_left (sq_nonneg (c.s/d.s)) hl
  refine ⟨d.r/c.r * (c.s/d.s)^2, by positivity, ?_, hv, ?_⟩
  · exact hv.trans (by nlinarith [show 0 ≤ c.s/d.s by positivity])
  · unfold scaleW
    field_simp
    ring

/-- Any feasible signed cap remains feasible at a no-smaller source voltage,
    no-larger phase resistance and no-larger neutral-to-phase resistance ratio. -/
theorem signed_transfer (hs : c.s ≤ d.s) (hr : d.r ≤ c.r) (hn : 0 ≤ d.ρ)
    (hc : d.ρ ≤ c.ρ) (hb : 0 < B) (hu : B ≤ 1) (hp : 0 ≤ P)
    (ok : c.IntervalOK (-P) P B) : d.IntervalOK (-P) P B := by
  have nn := hn.trans hc
  obtain ⟨cp, ce⟩ := c.signed_domain nn hb hu hp ok
  obtain ⟨q, h0, h1, he, hd⟩ := c.parameters d hs hr P
  have ca : |c.scaleW P| ≤ 0.0141 := by rwa [abs_of_nonneg cp]
  have da : |d.scaleW P| ≤ 0.0141 := by
    rw [hd, abs_of_nonneg (mul_nonneg h0 cp)]
    exact (mul_le_of_le_one_left cp h1).trans ce
  obtain ⟨x, hx, fx, bound⟩ := (c.signed_criterion nn hp ca B).mp ok
  have dom := pattern_domain da (show |-(d.scaleW P)| ≤ 0.0141 by rwa [abs_neg])
  obtain ⟨y, hy, fy⟩ := flow_exists unit_source c.ratio dom
  obtain ⟨z, hz, fz⟩ := flow_exists unit_source d.ratio dom
  apply (d.signed_criterion hn hp da B).mpr
  refine ⟨_, hz, fz, ?_⟩
  have mono := Scaling.signed_neutral hz hy hn hc (abs_le.mp c.ratio).2 fz fy
    (show 0 ≤ d.scaleW P by rw [hd]; exact mul_nonneg h0 cp)
  rw [hd] at fy
  have scaled := Scaling.signed_scale hx hy c.ratio nn fx fy cp h0 h1
  have pos := div_nonneg c.spos.le d.spos.le
  have cmp := Scaling.compensation pos h0 h1 he
  have h' := mul_le_mul_of_nonneg_right cmp (norm_nonneg (seqSum source x))
  have eq : c.s/d.s * c.quota B = d.quota B := by
    have cs := c.spos
    have ds := d.spos
    unfold quota
    field_simp
    ring
  exact mono.trans (scaled.trans (h'.trans
    ((mul_le_mul_of_nonneg_left bound pos).trans eq.le)))

end RGW.Circuit
