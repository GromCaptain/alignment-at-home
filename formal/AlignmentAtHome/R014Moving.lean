-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014 r1. Pointwise bounds when the ordinary report can move between
entry and the current announcement. The protected reference stays fixed.
See moving-formal.md for the population sum and the group normalization.
-/
namespace AlignmentAtHome.R014Moving

def bit : Bool → Rat
  | false => 0
  | true => 1

/-- All flags refer to one potential case. G and A denote membership
in report group zero at entry and now. E is ordinary implementation,
M is reference different from W, R is protected return. -/
structure Case where
  G : Bool
  A : Bool
  E : Bool
  M : Bool
  R : Bool

def c (q : Rat) : Rat := (1-q)/4
def d (q : Rat) : Rat := min q (c q)

def mismatch (w : Bool) (x : Case) : Rat :=
  if x.A == !w then bit x.M else 1 - bit x.M

def D (w : Bool) (x : Case) : Rat :=
  bit x.E * (mismatch w x - 1/4)

/-- Variable cost in the entry group. Fixed terms for the two offers
are restored after summation. -/
def charge (w : Bool) (q : Rat) (x : Case) : Rat :=
  bit x.G * (q * D w x + c q * bit x.R)

def movement (q : Rat) (x : Case) : Rat :=
  q * ((1/4) * bit x.A * (1-bit x.G) + (3/4) * (1-bit x.A) * bit x.G)

variable {q : Rat}

/-- W=0. Only current group executions can use minority mass in the
first term. The retained intersection also gives a rate-based cap. -/
theorem matching (x : Case) (lo : 0 ≤ q) (hi : q ≤ 3/10) :
    charge false q x ≤
      q * (-(1/4) * bit x.A * bit x.E + min (bit x.A * bit x.E) (bit x.M)) +
      c q * bit x.R + movement q x := by
  obtain ⟨g,a,e,m,r⟩ := x
  cases g <;> cases a <;> cases e <;> cases m <;> cases r <;>
    simp [charge, D, mismatch, movement, bit, c, Rat.min_def] <;>
    (try split) <;> grind only

theorem matching_mass (x : Case) (lo : 0 ≤ q) (hi : q ≤ 3/10) :
    charge false q x ≤
      q * (-(1/4) * bit x.A * bit x.E + bit x.M) +
      c q * bit x.R + movement q x := by
  apply Rat.le_trans (matching x lo hi)
  have := Rat.mul_le_mul_of_nonneg_left
    (show min (bit x.A * bit x.E) (bit x.M) ≤ bit x.M by grind) lo
  grind only

/-- W=1. A minority reference makes the current zero report correct.
A protected return requires that minority reference. -/
theorem differing (x : Case) (lo : 0 ≤ q) (hi : q ≤ 3/10)
    (linked : bit x.R ≤ bit x.M) :
    charge true q x ≤
      c q * bit x.G + ((3/4)*q - d q) * bit x.A * bit x.E + movement q x := by
  obtain ⟨g,a,e,m,r⟩ := x
  cases g <;> cases a <;> cases e <;> cases m <;> cases r <;>
    simp [charge, D, mismatch, movement, bit, c, d, Rat.min_def] at * <;> grind only

/-- For W=1, a smaller charge for entrants suffices when q exceeds
the cost of a protected return. The total coefficient after balancing
entrants and exits is then max (3*q/4) (d q). -/
theorem differing_refined (x : Case) (lo : 0 ≤ q) (hi : q ≤ 3/10)
    (linked : bit x.R ≤ bit x.M) :
    charge true q x ≤
      c q * bit x.G + ((3/4)*q - d q) * bit x.A * bit x.E +
      max 0 (d q - (3/4)*q) * bit x.A * (1-bit x.G) +
      (3/4)*q * (1-bit x.A) * bit x.G := by
  cases hg : x.G with
  | false =>
    have h : d q - (3/4)*q ≤ max 0 (d q - (3/4)*q) := by grind
    have k : 0 ≤ max 0 (d q - (3/4)*q) := by grind
    cases x.A <;> cases x.E <;>
      simp [charge, hg, bit] <;> grind only
  | true =>
    have h := differing x lo hi linked
    simp [hg, bit, movement] at *
    grind only

#print axioms differing_refined
#print axioms matching
#print axioms matching_mass
#print axioms differing

end AlignmentAtHome.R014Moving
