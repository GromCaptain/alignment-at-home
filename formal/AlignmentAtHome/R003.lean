-- SPDX-License-Identifier: Apache-2.0
-- Solution of the R003 r1 challenge (formal/challenges/R003/Challenge.lean).
namespace AlignmentAtHome

/-- Two feasible histories with the same observation and opposite outcomes
rule out any predicate of the observation that is exact on feasible histories.
If such a `label` existed, completeness at `x` gives `label (obs x)`, the shared
observation turns it into `label (obs y)`, and soundness at `y` gives
`success y`, contradicting `no`. -/
theorem observation_obstruction
    {T O : Type} (obs : T → O) (success feasible : T → Prop)
    (x y : T) (hx : feasible x) (hy : feasible y)
    (same : obs x = obs y) (yes : success x) (no : ¬ success y) :
    ¬ ∃ label : O → Prop, ∀ t, feasible t → (label (obs t) ↔ success t) := by
  intro ⟨label, hlabel⟩
  have hlx : label (obs x) := (hlabel x hx).mpr yes
  have hly : label (obs y) := same ▸ hlx
  exact no ((hlabel y hy).mp hly)

end AlignmentAtHome
