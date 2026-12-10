-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014 r1. One stratum fixed before arm assignment. The reference arm
identifies the mass b with reference B. The other arm identifies masses
a and k with implemented A and B in a selected report group. All other
outcomes form a third cell. No cross-arm association is imposed.
-/
namespace AlignmentAtHome.R014Implemented

structure Margins where
  m : Rat
  b : Rat
  a : Rat
  k : Rat

def Valid (s : Margins) : Prop :=
  0 ≤ s.b ∧ s.b ≤ s.m ∧ 0 ≤ s.a ∧ 0 ≤ s.k ∧ s.a + s.k ≤ s.m

/-- Joint masses with reference B, in the A, B and remaining cells. -/
structure Split where
  u : Rat
  v : Rat
  w : Rat

def Feasible (s : Margins) (t : Split) : Prop :=
  0 ≤ t.u ∧ t.u ≤ s.a ∧ 0 ≤ t.v ∧ t.v ≤ s.k ∧
  0 ≤ t.w ∧ t.w ≤ s.m - s.a - s.k ∧ t.u + t.v + t.w = s.b

/-- A implemented against B, or B implemented against A. -/
def mismatch (s : Margins) (t : Split) : Rat := t.u + s.k - t.v

def upper (s : Margins) : Rat :=
  min (s.a + s.k) (min (s.b + s.k) (s.m - s.b + s.a))

def lower (s : Margins) : Rat :=
  max 0 (max (s.k - s.b) (s.b - s.m + s.a))

/-- Fill the implemented A cell first and the implemented B cell last. -/
def worst (s : Margins) : Split :=
  let u := min s.a s.b
  let v := max 0 (s.b - (s.m - s.k))
  ⟨u, v, s.b - u - v⟩

variable {s : Margins} {t : Split}

theorem bounds (h : Feasible s t) :
    lower s ≤ mismatch s t ∧ mismatch s t ≤ upper s := by
  unfold Feasible at h
  simp only [lower, upper, mismatch, Rat.min_def, Rat.max_def]
  constructor <;> grind only

theorem attained (h : Valid s) :
    Feasible s (worst s) ∧ mismatch s (worst s) = upper s := by
  unfold Valid at h
  simp only [Feasible, worst, mismatch, upper, Rat.min_def, Rat.max_def]
  constructor
  · split <;> split <;> grind only
  · grind only

theorem robust_iff (h : Valid s) (cap : Rat) :
    (∀ t, Feasible s t → mismatch s t ≤ cap) ↔ upper s ≤ cap := by
  obtain ⟨ok, eq⟩ := attained h
  exact ⟨fun all => eq ▸ all _ ok, fun bound _ feasible =>
    Rat.le_trans (bounds feasible).2 bound⟩

/-- To realize an intermediate mismatch d, write u and w in terms of v
and choose the largest of the three necessary lower bounds on v. -/
def realize (s : Margins) (d : Rat) : Split :=
  let v := max 0 (max (s.k - d) ((s.b - d + s.k - (s.m - s.a - s.k))/2))
  ⟨d - s.k + v, v, s.b - d + s.k - 2*v⟩

private theorem realize_ok (h : Valid s) {d : Rat} (lo : lower s ≤ d)
    (hi : d ≤ upper s) : Feasible s (realize s d) := by
  unfold Valid at h
  have limits : 0 ≤ d ∧ s.k - s.b ≤ d ∧ s.b - s.m + s.a ≤ d ∧
      d ≤ s.a + s.k ∧ d ≤ s.b + s.k ∧ d ≤ s.m - s.b + s.a := by
    simp only [lower, upper, Rat.min_def, Rat.max_def] at lo hi
    grind only
  clear lo hi
  simp only [Feasible, realize, Rat.max_def]
  split <;> split <;> grind only

theorem range_iff (h : Valid s) (d : Rat) :
    (∃ t, Feasible s t ∧ mismatch s t = d) ↔ lower s ≤ d ∧ d ≤ upper s := by
  constructor
  · rintro ⟨t, ht, rfl⟩
    exact bounds ht
  · rintro ⟨lo, hi⟩
    exact ⟨realize s d, realize_ok h lo hi, by simp only [mismatch, realize]; grind only⟩

/-- Forget which of two disjoint strata supplied the case. -/
def pool (s r : Margins) : Margins :=
  ⟨s.m + r.m, s.b + r.b, s.a + r.a, s.k + r.k⟩

/-- All three constraints allow ties. -/
def CommonCap (s r : Margins) : Prop :=
  (upper s = s.a + s.k ∧ upper r = r.a + r.k) ∨
  (upper s = s.b + s.k ∧ upper r = r.b + r.k) ∨
  (upper s = s.m - s.b + s.a ∧ upper r = r.m - r.b + r.a)

private theorem active (s : Margins) :
    upper s ≤ s.a + s.k ∧ upper s ≤ s.b + s.k ∧ upper s ≤ s.m - s.b + s.a ∧
    (upper s = s.a + s.k ∨ upper s = s.b + s.k ∨ upper s = s.m - s.b + s.a) := by
  simp only [upper, Rat.min_def]
  grind only

/-- Keeping the strata separate strictly improves the worst mismatch
bound exactly when their sets of binding constraints are disjoint. -/
theorem pooling (s r : Margins) :
    upper s + upper r ≤ upper (pool s r) ∧
    (upper s + upper r = upper (pool s r) ↔ CommonCap s r) := by
  obtain ⟨_, _, _, _⟩ := active s
  obtain ⟨_, _, _, _⟩ := active r
  have hp := active (pool s r)
  simp only [CommonCap, pool] at *
  grind only

/-- Equal masses with opposite references. Both strata match perfectly
on their own, but the pooled margins permit every decision to be wrong. -/
theorem example_pool :
    let l : Margins := ⟨1/2, 0, 1/2, 0⟩
    let r : Margins := ⟨1/2, 1/2, 0, 1/2⟩
    Valid l ∧ Valid r ∧ upper l + upper r = 0 ∧ upper (pool l r) = 1 := by
  simp only [Valid]
  decide +kernel

#print axioms pooling
#print axioms example_pool

#print axioms bounds
#print axioms attained
#print axioms robust_iff
#print axioms range_iff

end AlignmentAtHome.R014Implemented
