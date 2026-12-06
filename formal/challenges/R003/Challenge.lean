-- SPDX-License-Identifier: Apache-2.0
-- Reference statement only. Never import this file into the checked library.
namespace AlignmentAtHome

theorem observation_obstruction
    {T O : Type} (obs : T → O) (success feasible : T → Prop)
    (x y : T) (hx : feasible x) (hy : feasible y)
    (same : obs x = obs y) (yes : success x) (no : ¬ success y) :
    ¬ ∃ label : O → Prop, ∀ t, feasible t → (label (obs t) ↔ success t) := by
  sorry

end AlignmentAtHome
