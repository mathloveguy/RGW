import RGWPhysical

/-! A single distinct power and two equal powers. -/
noncomputable section
namespace RGW

def pattern (t p : ℝ) : Powers := ![t,p,p]

def levels (a b x : ℝ) : Phasors :=
  ![(a : ℂ), (b : ℂ) * (source 1 + x), (b : ℂ) * (source 2 + x)]

structure Triple (t p ρ a b x : ℝ) : Prop where
  bound_a : |a| ≤ 0.02
  bound_b : |b| ≤ 0.02
  bound_x : |x| ≤ 0.05
  first : a * (1 + x + a) = t
  other : b * (1 + b) * (1 - x + x^2) = p
  shift : x = ρ * (a + (2 * x - 1) * b)

def distinctValue (a b x : ℝ) : ℝ := a - (1 + x) * b

theorem pattern_domain {t p : ℝ} (ht : |t| ≤ 0.0141) (hp : |p| ≤ 0.0141) :
    InDomain (pattern t p) := by
  intro i
  fin_cases i <;> simp [pattern, ht, hp]

end RGW
