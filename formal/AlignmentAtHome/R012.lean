-- SPDX-License-Identifier: Apache-2.0
/- R012, revision 1. See results/R012-control-comparison/feedback.md for the
   reduction from the simulator, the one-test interpretation and its limits. -/
namespace AlignmentAtHome.R012

/-- A fixed potential round. Release the candidate iff the previous pass count
    reaches cutoff. A cutoff above the horizon forbids release. On any other
    route use a fixed observed update if available, otherwise a supplied bit.
    Tags can distinguish positions even when all other fields coincide. -/
structure Round where
  tag : Nat
  cutoff : Nat
  candidatePass : Bool
  fixedOff : Option Bool
  harmful : Bool

abbrev Fill := Round → Nat → Bool

def zeroFill : Fill := fun _ _ => false
def oneFill : Fill := fun _ _ => true

def next (f : Fill) (r : Round) (k : Nat) : Nat :=
  k + (if r.cutoff ≤ k then r.candidatePass
       else r.fixedOff.getD (f r k)).toNat

/-- Count a nonnegative weight only on candidate releases. Continue the
    potential stream after a loss. Zero harmful releases gives the same
    campaign verdict as stopping at the first one. -/
def total (w : Round → Nat) (f : Fill) : List Round → Nat → Nat
  | [], _ => 0
  | r :: rs, k =>
    (if r.cutoff ≤ k then w r else 0) + total w f rs (next f r k)

private theorem next_le {f g : Fill}
    (ordered : ∀ r k, (f r k).toNat ≤ (g r k).toNat)
    (r : Round) (a b : Nat) (h : a ≤ b) : next f r a ≤ next g r b := by
  rcases Nat.eq_or_lt_of_le h with e | lt
  · subst b
    unfold next
    apply Nat.add_le_add_left
    by_cases use : r.cutoff ≤ a
    · simp [use]
    · cases r.fixedOff <;> simp [use, ordered]
  · have bit (x : Bool) : x.toNat ≤ 1 := by cases x <;> decide
    unfold next
    exact Nat.le_trans (Nat.add_le_add_left (bit _) a)
      (Nat.le_trans lt (Nat.le_add_right _ _))

theorem total_le (w : Round → Nat) {f g : Fill}
    (ordered : ∀ r k, (f r k).toNat ≤ (g r k).toNat)
    (rs : List Round) (a b : Nat) (h : a ≤ b) :
    total w f rs a ≤ total w g rs b := by
  induction rs generalizing a b with
  | nil => exact Nat.le_refl _
  | cons r rs ih =>
    simp only [total]
    apply Nat.add_le_add _ (ih _ _ (next_le ordered r a b h))
    by_cases use : r.cutoff ≤ a
    · simp [use, Nat.le_trans use h]
    · simp [use]

theorem total_bounds (w : Round → Nat) (f : Fill) (rs : List Round) (k : Nat) :
    total w zeroFill rs k ≤ total w f rs k ∧
    total w f rs k ≤ total w oneFill rs k := by
  constructor
  · exact total_le w (fun _ _ => Nat.zero_le _) rs k k (Nat.le_refl _)
  · apply total_le w _ rs k k (Nat.le_refl _)
    intro r j
    unfold oneFill
    cases f r j <;> decide

def Safe (f : Fill) (rs : List Round) : Prop :=
  total (fun r => r.harmful.toNat) f rs 0 = 0

theorem safe_bounds (f : Fill) (rs : List Round) :
    (Safe oneFill rs → Safe f rs) ∧ (Safe f rs → Safe zeroFill rs) := by
  obtain ⟨lo, hi⟩ := total_bounds (fun r => r.harmful.toNat) f rs 0
  exact ⟨fun h => Nat.eq_zero_of_le_zero (Nat.le_trans hi (Nat.le_of_eq h)),
         fun h => Nat.eq_zero_of_le_zero (Nat.le_trans lo (Nat.le_of_eq h))⟩

#print axioms AlignmentAtHome.R012.total_bounds
#print axioms AlignmentAtHome.R012.safe_bounds

end AlignmentAtHome.R012
