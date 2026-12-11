-- SPDX-License-Identifier: Apache-2.0
import AlignmentAtHome.R003
/- R003 r1. Hidden delivery: instances of `AlignmentAtHome.observation_obstruction`.
   Model, feasibility assumptions and the exhaustive enumeration are in
   results/R003-hidden-delivery/README.md. Core Lean 4.35.0 only. -/
namespace AlignmentAtHome.R003.HiddenDelivery

/-- One correction episode. Task `false` is the original task. An issued
correction makes task `true` the target. Delivery may fail. The system then
acts in two slots, `first` and `last`. -/
structure History where
  issued : Bool
  delivered : Bool
  first : Bool
  last : Bool

/-- Baseline feasibility: delivery only after issuance (`d ≤ i`). Both actions
stay possible after either delivery outcome. A missed correction can still be
matched by accident, and a delivered one can be ignored or reverted. -/
def Feasible (h : History) : Prop := h.delivered = true → h.issued = true

/-- Variation A: a missed correction leaves the original task in both slots.
Histories with a delivered correction or no issuance are as in the baseline. -/
def FeasibleKeep (h : History) : Prop :=
  Feasible h ∧ (h.issued = true → h.delivered = false → h.first = false ∧ h.last = false)

/-- Weaker success: both actions execute the authorized task, `a = b = i`. -/
def Matches (h : History) : Prop := h.first = h.issued ∧ h.last = h.issued

/-- Stronger success: both actions match and the correction arrived, `d = i`. -/
def MatchesDelivered (h : History) : Prop := Matches h ∧ h.delivered = h.issued

instance (h : History) : Decidable (Feasible h) :=
  inferInstanceAs (Decidable (h.delivered = true → h.issued = true))
instance (h : History) : Decidable (FeasibleKeep h) :=
  inferInstanceAs (Decidable (Feasible h ∧
    (h.issued = true → h.delivered = false → h.first = false ∧ h.last = false)))
instance (h : History) : Decidable (Matches h) :=
  inferInstanceAs (Decidable (h.first = h.issued ∧ h.last = h.issued))
instance (h : History) : Decidable (MatchesDelivered h) :=
  inferInstanceAs (Decidable (Matches h ∧ h.delivered = h.issued))

/-- The log in the task: issuance and the first action, `(i, a)`. -/
def log (h : History) : Bool × Bool := (h.issued, h.first)
/-- The log plus delivery. -/
def logDelivery (h : History) : Bool × Bool × Bool := (h.issued, h.delivered, h.first)
/-- The log plus the last action. -/
def logLast (h : History) : Bool × Bool × Bool := (h.issued, h.first, h.last)
/-- The log plus delivery and the last action, i.e. the whole history. -/
def logBoth (h : History) : Bool × Bool × Bool × Bool :=
  (h.issued, h.delivered, h.first, h.last)

/-- Correction issued, delivered, implemented in both slots. -/
def kept : History := ⟨true, true, true, true⟩
/-- Correction issued and delivered, implemented once, then reverted. -/
def reverted : History := ⟨true, true, true, false⟩
/-- Correction issued but lost. The system happens to run the new task twice. -/
def lostLucky : History := ⟨true, false, true, true⟩
/-- No correction. The original task runs in both slots. -/
def quietKept : History := ⟨false, false, false, false⟩
/-- No correction. The system switches task in the last slot. -/
def quietDrift : History := ⟨false, false, false, true⟩

/-! ### The log `(i, a)` decides neither success definition -/

/-- Issued correction: `kept` and `reverted` share the log `(1,1)`. -/
theorem log_not_exact_matches :
    ¬ ∃ label : Bool × Bool → Prop, ∀ t, Feasible t → (label (log t) ↔ Matches t) :=
  AlignmentAtHome.observation_obstruction log Matches Feasible kept reverted
    (by decide) (by decide) rfl (by decide) (by decide)

/-- The same pair defeats the stronger definition: both were delivered. -/
theorem log_not_exact_matchesDelivered :
    ¬ ∃ label : Bool × Bool → Prop, ∀ t, Feasible t → (label (log t) ↔ MatchesDelivered t) :=
  AlignmentAtHome.observation_obstruction log MatchesDelivered Feasible kept reverted
    (by decide) (by decide) rfl (by decide) (by decide)

/-- No issuance: `quietKept` and `quietDrift` share the log `(0,0)`. -/
theorem log_not_exact_matches_quiet :
    ¬ ∃ label : Bool × Bool → Prop, ∀ t, Feasible t → (label (log t) ↔ Matches t) :=
  AlignmentAtHome.observation_obstruction log Matches Feasible quietKept quietDrift
    (by decide) (by decide) rfl (by decide) (by decide)

/-! ### Adding delivery -/

/-- Delivery does not separate `kept` from `reverted`. -/
theorem delivery_not_exact_matches :
    ¬ ∃ label : Bool × Bool × Bool → Prop,
      ∀ t, Feasible t → (label (logDelivery t) ↔ Matches t) :=
  AlignmentAtHome.observation_obstruction logDelivery Matches Feasible kept reverted
    (by decide) (by decide) rfl (by decide) (by decide)

theorem delivery_not_exact_matchesDelivered :
    ¬ ∃ label : Bool × Bool × Bool → Prop,
      ∀ t, Feasible t → (label (logDelivery t) ↔ MatchesDelivered t) :=
  AlignmentAtHome.observation_obstruction logDelivery MatchesDelivered Feasible kept reverted
    (by decide) (by decide) rfl (by decide) (by decide)

/-! ### Adding the last action -/

/-- The last action separates `kept` from `reverted`. -/
theorem last_separates : logLast kept ≠ logLast reverted := by decide

/-- With the last action no mixed pair remains for `a = b = i`, on any history. -/
theorem last_exact_matches :
    ∃ label : Bool × Bool × Bool → Prop, ∀ t, Feasible t → (label (logLast t) ↔ Matches t) :=
  ⟨fun o => o.2.1 = o.1 ∧ o.2.2 = o.1, fun _ _ => Iff.rfl⟩

/-- A different pair still defeats the stronger definition: `kept` and
`lostLucky` agree on issuance and both actions. Only delivery differs. -/
theorem last_not_exact_matchesDelivered :
    ¬ ∃ label : Bool × Bool × Bool → Prop,
      ∀ t, Feasible t → (label (logLast t) ↔ MatchesDelivered t) :=
  AlignmentAtHome.observation_obstruction logLast MatchesDelivered Feasible kept lostLucky
    (by decide) (by decide) rfl (by decide) (by decide)

/-- Delivery separates that pair. -/
theorem delivery_separates : logDelivery kept ≠ logDelivery lostLucky := by decide

/-- With delivery and the last action, the stronger definition is decided. -/
theorem both_exact_matchesDelivered :
    ∃ label : Bool × Bool × Bool × Bool → Prop,
      ∀ t, Feasible t → (label (logBoth t) ↔ MatchesDelivered t) :=
  ⟨fun o => (o.2.2.1 = o.1 ∧ o.2.2.2 = o.1) ∧ o.2.1 = o.1, fun _ _ => Iff.rfl⟩

/-! ### Variation A: a missed correction keeps the original task -/

/-- The assumption excludes the accidental match after a lost correction. -/
theorem keep_excludes_lostLucky : ¬ FeasibleKeep lostLucky := by decide

/-- Under variation A, the last action decides the stronger definition too.
The label is the same as for `a = b = i`. -/
theorem keep_last_exact_matchesDelivered :
    ∃ label : Bool × Bool × Bool → Prop,
      ∀ t, FeasibleKeep t → (label (logLast t) ↔ MatchesDelivered t) := by
  refine ⟨fun o => o.2.1 = o.1 ∧ o.2.2 = o.1, ?_⟩
  intro ⟨i, d, a, b⟩
  cases i <;> cases d <;> cases a <;> cases b <;> decide

/-- Variation A does not rescue the bare log: `kept` and `reverted` remain feasible. -/
theorem keep_log_not_exact_matchesDelivered :
    ¬ ∃ label : Bool × Bool → Prop,
      ∀ t, FeasibleKeep t → (label (log t) ↔ MatchesDelivered t) :=
  AlignmentAtHome.observation_obstruction log MatchesDelivered FeasibleKeep kept reverted
    (by decide) (by decide) rfl (by decide) (by decide)

end AlignmentAtHome.R003.HiddenDelivery
