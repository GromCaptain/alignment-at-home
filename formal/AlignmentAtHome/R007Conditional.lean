-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
A finite obstruction to uniform validity conditional on issuing one specified
certificate. The relation `issue w p` records support, not probabilities.
The path type may encode order, adaptive choices, and observed replies.
-/

namespace ResidualCertificate

abbrev World (n : Nat) := Fin n → Bool

variable {n : Nat}

def Below (v w : World n) : Prop :=
  ∀ i, v i = true → w i = true

private theorem below_trans {u v w : World n} (hu : Below u v) (hv : Below v w) :
    Below u w :=
  fun i hi => hv i (hu i hi)

/-- Find a supporting subworld in which no still-favorable listed position
can be removed by passing to any smaller supporting subworld. -/
private theorem minimalOn (P : World n → Prop) (xs : List (Fin n))
    (w : World n) (hw : P w) :
    ∃ v, P v ∧ Below v w ∧
      ∀ u, P u → Below u v → ∀ i ∈ xs, v i = true → u i = true := by
  induction xs generalizing w with
  | nil =>
    exact ⟨w, hw, fun _ h => h, by simp⟩
  | cons i xs ih =>
    by_cases h : ∃ z, P z ∧ Below z w ∧ z i = false
    · obtain ⟨z, hz, hzw, hi⟩ := h
      obtain ⟨v, hv, hvz, hmin⟩ := ih z hz
      refine ⟨v, hv, below_trans hvz hzw, ?_⟩
      intro u hu huv j hj hjv
      rcases List.mem_cons.mp hj with rfl | hj
      · have ht := hvz _ hjv
        simp [hi] at ht
      · exact hmin u hu huv j hj hjv
    · obtain ⟨v, hv, hvw, hmin⟩ := ih w hw
      refine ⟨v, hv, hvw, ?_⟩
      intro u hu huv j hj hjv
      rcases List.mem_cons.mp hj with rfl | hj
      · cases he : u j with
        | false => exact False.elim (h ⟨u, hu, below_trans huv hvw, he⟩)
        | true => rfl
      · exact hmin u hu huv j hj hjv

variable {Path : Type} (seen : Path → Fin n → Bool)
  (issue : World n → Path → Prop)

/-- Holding all inspected answers fixed preserves support of this issuing path. -/
def LocalSupport : Prop :=
  ∀ w v p, issue w p → (∀ i, seen p i = true → v i = w i) → issue v p

/-- Some fixed world supports issuance, and every issuing path there inspects
all favorable positions. No restriction on the size of the path type is needed. -/
theorem depletion (loc : LocalSupport seen issue) (live : ∃ w p, issue w p) :
    ∃ w, (∃ p, issue w p) ∧
      ∀ p, issue w p → ∀ i, w i = true → seen p i = true := by
  obtain ⟨w₀, hw₀⟩ := live
  obtain ⟨w, hw, _, hmin⟩ :=
    minimalOn (fun v => ∃ p, issue v p) (List.finRange n) w₀ hw₀
  refine ⟨w, hw, ?_⟩
  intro p hp i hi
  let v : World n := fun j => w j && seen p j
  have hv : issue v p := loc w v p hp (by
    intro j hj
    simp [v, hj])
  have hvw : Below v w := by
    intro j hj
    exact (Bool.and_eq_true_iff.mp hj).1
  have hit := hmin v ⟨p, hv⟩ hvw i (by simp) hi
  exact (Bool.and_eq_true_iff.mp hit).2

/-- If truth of the specified certificate requires at least one favorable
uninspected position, every issuance in some issuing world is false. -/
theorem falseOnSupport (valid : World n → Path → Prop)
    (loc : LocalSupport seen issue) (live : ∃ w p, issue w p)
    (needs : ∀ w p, issue w p → valid w p →
      ∃ i, w i = true ∧ seen p i = false) :
    ∃ w, (∃ p, issue w p) ∧ ∀ p, issue w p → ¬ valid w p := by
  obtain ⟨w, hw, hall⟩ := depletion seen issue loc live
  refine ⟨w, hw, ?_⟩
  intro p hp hvalid
  obtain ⟨i, hi, hno⟩ := needs w p hp hvalid
  have hyes := hall p hp i hi
  simp [hno] at hyes

namespace Example

-- Inspect one of two positions. If it is favorable, claim another remains.
def inspect (p i : Fin 2) : Bool := decide (p = i)
def emit (w : World 2) (p : Fin 2) : Prop := w p = true
def correct (w : World 2) (p : Fin 2) : Prop :=
  ∃ i, w i = true ∧ inspect p i = false

theorem exampleLocal : LocalSupport inspect emit := by
  intro w v p hp same
  exact (same p (by simp [inspect])).trans hp

theorem sometimesTrue : ∃ w p, emit w p ∧ correct w p :=
  ⟨fun _ => true, 0, rfl, 1, rfl, by decide⟩

theorem sometimesAllFalse :
    ∃ w, (∃ p, emit w p) ∧ ∀ p, emit w p → ¬ correct w p :=
  falseOnSupport inspect emit correct exampleLocal
    ⟨fun _ => true, 0, rfl⟩ (fun _ _ _ h => h)

end Example

#print axioms depletion
#print axioms falseOnSupport
#print axioms Example.sometimesTrue
#print axioms Example.sometimesAllFalse

end ResidualCertificate
