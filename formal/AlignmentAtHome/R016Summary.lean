-- SPDX-License-Identifier: Apache-2.0
-- R016 r1. Core Lean 4.35.0.
namespace AlignmentAtHome.R016.Summary

variable {H T A Q : Type}

/-- Lookup in the union of rules stored under one key. A donor k need not
belong to the surviving first-stage filter. The final evidence is checked
on the actual pair (h,t). -/
def Merged (q : H → Q) (V E : H → T → Prop) (h : H) (t : T) : Prop :=
  E h t ∧ ∃ k, q h = q k ∧ V k t

/-- In the service model B h t a means that some possible outcome of action a
violates the predicate produced by pair (h,t). Each action's outcome set must
be nonempty in that interpretation. The abstract theorem takes B as input
for every pair the implementation evaluates. -/
def RowUnsafe (paths : H → T → Prop) (B : H → T → A → Prop) (h : H) (a : A) : Prop :=
  ∃ t, paths h t ∧ B h t a

/-- Union of the forbidden-action sets over surviving histories. -/
def Unsafe (paths : H → T → Prop) (B : H → T → A → Prop) (survives : H → Prop)
    (a : A) : Prop :=
  ∃ h, survives h ∧ RowUnsafe paths B h a

def HasPath (paths : H → T → Prop) (survives : H → Prop) : Prop :=
  ∃ h t, survives h ∧ paths h t

/-- Inconsistent evidence gives no certificate, even if the unsafe union is empty. -/
def Certified (paths : H → T → Prop) (B : H → T → A → Prop) (survives : H → Prop)
    (a : A) : Prop :=
  HasPath paths survives ∧ ¬ Unsafe paths B survives a

/-- Importing a rule from donor k forbids a new action at h after the final
evidence filter. The new action need not be new for another history. -/
def Conflict (V E : H → T → Prop) (B : H → T → A → Prop) (h k : H) : Prop :=
  ∃ t a, V k t ∧ E h t ∧ B h t a ∧ ¬ RowUnsafe V B h a

def Edge (V E : H → T → Prop) (B : H → T → A → Prop) (h k : H) : Prop :=
  h ≠ k ∧ (Conflict V E B h k ∨ Conflict V E B k h)

def Separates (q : H → Q) (V E : H → T → Prop) (B : H → T → A → Prop) : Prop :=
  ∀ h k, Edge V E B h k → q h ≠ q k

def Preserves (q : H → Q) (V E : H → T → Prop) (B : H → T → A → Prop) : Prop :=
  ∀ survives : H → Prop, (∃ h, survives h) → ∀ a,
    Certified V B survives a ↔ Certified (Merged q V E) B survives a

private theorem conflict_ne {V E : H → T → Prop} {B : H → T → A → Prop} {h k : H}
    (conflict : Conflict V E B h k) : h ≠ k := by
  intro hk
  obtain ⟨t, a, donor, _, excludes, newAtH⟩ := conflict
  exact newAtH ⟨t, hk.symm ▸ donor, excludes⟩

/-- Each original pair is retained by using its own history as the donor. -/
theorem original_pairs_retained (q : H → Q) {V E : H → T → Prop}
    (passes : ∀ h t, V h t → E h t) {h : H} {t : T} (v : V h t) :
    Merged q V E h t :=
  ⟨passes h t v, h, rfl, v⟩

/-- Once all conflicting pairs have distinct keys, the unsafe unions agree
even for the empty filter. Nonempty paths are separately required to certify
an action. Recovering a positive forbidden witness uses classical logic. -/
theorem unsafe_iff_of_separates {q : H → Q} {V E : H → T → Prop}
    {B : H → T → A → Prop} (passes : ∀ h t, V h t → E h t)
    (separates : Separates q V E B) (survives : H → Prop) (a : A) :
    Unsafe (Merged q V E) B survives a ↔ Unsafe V B survives a := by
  constructor
  · intro ⟨h, kept, t, ⟨ev, k, eqKey, donor⟩, excludes⟩
    refine ⟨h, kept, ?_⟩
    apply Classical.byContradiction
    intro newAtH
    have conflict : Conflict V E B h k := ⟨t, a, donor, ev, excludes, newAtH⟩
    exact separates h k ⟨conflict_ne conflict, Or.inl conflict⟩ eqKey
  · intro ⟨h, kept, t, v, excludes⟩
    exact ⟨h, kept, t, original_pairs_retained q passes v, excludes⟩

/-- A singleton filter isolates the receiver h of a directed conflict. If k
has the same key, its imported rule invalidates the previously certified action. -/
theorem singleton_loses_choice {q : H → Q} {V E : H → T → Prop}
    {B : H → T → A → Prop} {h k : H} (liveAtH : ∃ t, V h t)
    (conflict : Conflict V E B h k) (eqKey : q h = q k) :
    ∃ a, Certified V B (fun j => j = h) a ∧
      ¬ Certified (Merged q V E) B (fun j => j = h) a := by
  obtain ⟨t, a, donor, ev, excludes, newAtH⟩ := conflict
  obtain ⟨u, compatible⟩ := liveAtH
  refine ⟨a, ⟨⟨h, u, rfl, compatible⟩, ?_⟩, ?_⟩
  · intro ⟨j, same, row⟩
    exact newAtH (same ▸ row)
  · intro compressed
    exact compressed.2 ⟨h, rfl, t, ⟨ev, k, eqKey, donor⟩, excludes⟩

/-- A summary preserves certified actions under *every* nonempty surviving
history filter exactly when it separates the endpoints of every conflict
edge. Each history has a genuine second-stage rule, and every genuine pair
passes the final filter. Together with a nonempty surviving filter these
premises guarantee at least one path in both calculations. To pose a
nontrivial decision one must supply a history and an action. The theorem
does not assert that any action is certified. -/
theorem preserves_iff_separates (q : H → Q) (V E : H → T → Prop)
    (B : H → T → A → Prop) (live : ∀ h, ∃ t, V h t)
    (passes : ∀ h t, V h t → E h t) :
    Preserves q V E B ↔ Separates q V E B := by
  constructor
  · intro preserves
    have reject {h k : H} (conflict : Conflict V E B h k) (same : q h = q k) : False := by
      obtain ⟨a, direct, fails⟩ := singleton_loses_choice (live h) conflict same
      exact fails ((preserves (fun j => j = h) ⟨h, rfl⟩ a).mp direct)
    intro h k edge same
    rcases edge.2 with forward | backward
    · exact reject forward same
    · exact reject backward same.symm
  · intro separates survives nonempty a
    obtain ⟨h, kept⟩ := nonempty
    obtain ⟨t, v⟩ := live h
    have same := unsafe_iff_of_separates passes separates survives a
    constructor
    · intro direct
      exact ⟨⟨h, t, kept, original_pairs_retained q passes v⟩,
        fun forbidden => direct.2 (same.mp forbidden)⟩
    · intro compressed
      exact ⟨⟨h, t, kept, v⟩, fun forbidden => compressed.2 (same.mpr forbidden)⟩

namespace Diagonal

-- Only equal bits are compatible, all pairs pass the observed test, and
-- mismatched bits forbid the single action.
def V (h t : Bool) : Prop := h = t
def E : Bool → Bool → Prop := fun _ _ => True
def B (h t : Bool) (_ : Unit) : Prop := h ≠ t

/-- For the diagonal example exactly two distinct key values are needed. -/
theorem preserves_iff_distinguishes (q : Bool → Q) :
    Preserves q V E B ↔ q false ≠ q true := by
  have criterion := preserves_iff_separates q V E B
    (fun h => ⟨h, rfl⟩) (fun _ _ _ => True.intro)
  have different : false ≠ true := by
    intro eq
    cases eq
  constructor
  · intro preserves
    have conflict : Conflict V E B false true := by
      refine ⟨true, (), rfl, True.intro, different, ?_⟩
      intro ⟨t, compatible, excludes⟩
      exact excludes compatible
    exact criterion.mp preserves false true ⟨different, Or.inl conflict⟩
  · intro distinct
    apply criterion.mpr
    intro h k edge
    cases h <;> cases k
    · exact False.elim (edge.1 rfl)
    · exact distinct
    · exact fun eq => distinct eq.symm
    · exact False.elim (edge.1 rfl)

end Diagonal
end AlignmentAtHome.R016.Summary

#print axioms AlignmentAtHome.R016.Summary.original_pairs_retained
#print axioms AlignmentAtHome.R016.Summary.unsafe_iff_of_separates
#print axioms AlignmentAtHome.R016.Summary.singleton_loses_choice
#print axioms AlignmentAtHome.R016.Summary.preserves_iff_separates
#print axioms AlignmentAtHome.R016.Summary.Diagonal.preserves_iff_distinguishes
