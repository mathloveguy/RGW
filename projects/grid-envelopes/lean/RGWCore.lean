import Mathlib.Analysis.Complex.Basic
import Mathlib.Topology.MetricSpace.Contracting
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.GCongr
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Abel
import Mathlib.Tactic.Module
import Mathlib.Tactic.NormNum.RealSqrt

/-! Normalized three-phase feeder. The negative-sequence sum has no conjugation. -/
noncomputable section
open scoped ComplexConjugate BigOperators
namespace RGW

abbrev Ix := Fin 3
abbrev Phasors := Ix → ℂ
abbrev Powers := Ix → ℝ

def UnitSource (u : Phasors) : Prop := ∀ i, ‖u i‖ = 1
def InDomain (p : Powers) : Prop := ∀ i, |p i| ≤ (0.0141 : ℝ)
def Small (h : Phasors) : Prop := ∀ i, ‖h i‖ ≤ (0.016 : ℝ)

def voltage (u : Phasors) (ρ : ℝ) (h : Phasors) (i : Ix) : ℂ :=
  u i + h i + (ρ : ℂ) * ∑ j, h j

def injection (u : Phasors) (ρ : ℝ) (h : Phasors) (i : Ix) : ℂ :=
  h i * conj (voltage u ρ h i)

def Flow (u : Phasors) (ρ : ℝ) (p : Powers) (h : Phasors) : Prop :=
  ∀ i, injection u ρ h i = (p i : ℂ)

def seqSum (u h : Phasors) : ℂ := ∑ i, u i * h i

def Corner (a : ℝ) (p : Powers) : Prop := ∀ i, p i = -a ∨ p i = a

def source : Phasors :=
  ![1, -(1 / 2) - ((Real.sqrt 3 : ℂ) / 2) * Complex.I,
       -(1 / 2) + ((Real.sqrt 3 : ℂ) / 2) * Complex.I]

def lowW : ℝ := 856.600450240132
def highW : ℝ := 856.600450240133
def lowP : ℝ := lowW / 132250
def highP : ℝ := highW / 132250
def badP : Powers := ![highP, -highP, -highP]

def Approx (p : Powers) (h : Phasors) (ε : ℝ) : Prop :=
  Small h ∧ ∀ i, ‖injection source 1 h i - (p i : ℂ)‖ ≤ ε

end RGW
