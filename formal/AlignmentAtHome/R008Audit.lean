-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
Reference-only label audits. A tape fixes an entire adaptive decision tree.
All masses and costs are unnormalized natural numbers. With positive total
weight this models any finite rational lottery after clearing denominators.
-/

namespace LabelAudit

variable {I S : Type}

abbrev Labels (I : Type) := I → Bool

inductive Tree (I : Type) where
  | stop (pass : Bool)
  | ask (item : I) (yes no : Tree I)

/-- Ordered transcript of indices and terminal verdict. Answers are determined
by the indices and labels. A stopped branch need not query every item. -/
def run (x : Labels I) : Tree I → List I × Bool
  | .stop b => ([], b)
  | .ask i yes no =>
    let tail := if x i then run x yes else run x no
    (i :: tail.1, tail.2)

/-- The query list misses every position where the labels differ. -/
def misses (r x : Labels I) (q : List I) : Bool :=
  q.all fun i => r i == x i

theorem samePath (r x : Labels I) (t : Tree I)
    (h : misses r x (run r t).1 = true) : run x t = run r t := by
  induction t with
  | stop => rfl
  | ask i yes no ih₁ ih₂ =>
    cases a : r i <;> cases b : x i <;> simp [misses, run, a, b] at h ⊢
    · have e := ih₂ (by simpa [misses] using h)
      simp [e]
    · have e := ih₁ (by simpa [misses] using h)
      simp [e]

/-- A genuine fixed schedule. Even after a discrepancy both branches query
the remaining list. The verdict remembers whether all checks succeeded. -/
def fixed (r : Labels I) : List I → Bool → Tree I
  | [], ok => .stop ok
  | i :: q, ok => .ask i (fixed r q (ok && r i)) (fixed r q (ok && !r i))

theorem runFixed (r x : Labels I) (q : List I) (ok : Bool) :
    run x (fixed r q ok) = (q, ok && misses r x q) := by
  induction q generalizing ok with
  | nil => simp [fixed, run, misses]
  | cons i q ih =>
    cases a : r i <;> cases b : x i <;>
      simp [fixed, run, a, b, ih, misses]

abbrev Tapes (S : Type) := List (Nat × S)

def total (d : Tapes S) (f : S → Nat) : Nat :=
  match d with
  | [] => 0
  | (w, s) :: ds => w * f s + total ds f

def bit (b : Bool) : Nat := if b then 1 else 0

def mass (d : Tapes S) (p : S → Bool) : Nat := total d fun s => bit (p s)

def weight (d : Tapes S) : Nat := total d fun _ => 1

private theorem mono (d : Tapes S) {f g : S → Nat} (h : ∀ s, f s ≤ g s) :
    total d f ≤ total d g := by
  induction d with
  | nil => exact Nat.le_refl 0
  | cons a _ ih => exact Nat.add_le_add (Nat.mul_le_mul_left a.1 (h a.2)) ih

private theorem plus (d : Tapes S) (f g : S → Nat) :
    total d (fun s => f s + g s) = total d f + total d g := by
  induction d with
  | nil => rfl
  | cons a _ ih =>
    cases a
    simp only [total, Nat.mul_add, ih]
    omega

/-- Even at partial power, an unobserved change can only avoid passing
if that same tape already declines on the reference. -/
theorem missedBound (d : Tapes S) (r x : Labels I) (t : S → Tree I) :
    mass d (fun s => misses r x (run r (t s)).1) +
      mass d (fun s => (run r (t s)).2) ≤
    mass d (fun s => (run x (t s)).2) + weight d := by
  unfold mass weight
  rw [← plus, ← plus]
  apply mono
  intro s
  dsimp only
  cases h : misses r x (run r (t s)).1 with
  | true => rw [samePath r x (t s) h]; simp [bit, Nat.add_comm]
  | false =>
    cases (run r (t s)).2 <;> cases (run x (t s)).2 <;> decide

def Valid (d : Tapes S) (r : Labels I) (bad : Labels I → Prop)
    (cap : Nat) (t : S → Tree I) : Prop :=
  mass d (fun s => (run r (t s)).2) = weight d ∧
  ∀ x, bad x → mass d (fun s => (run x (t s)).2) ≤ cap

def Packed (d : Tapes S) (r : Labels I) (bad : Labels I → Prop)
    (cap : Nat) (q : S → List I) : Prop :=
  ∀ x, bad x → mass d (fun s => misses r x (q s)) ≤ cap

theorem necessary {d : Tapes S} {r : Labels I} {bad : Labels I → Prop}
    {cap : Nat} {t : S → Tree I} (h : Valid d r bad cap t) :
    Packed d r bad cap (fun s => (run r (t s)).1) := by
  intro x hx
  have b := missedBound d r x t
  rw [h.1] at b
  exact Nat.le_trans (Nat.le_of_add_le_add_right b) (h.2 x hx)

theorem sufficient {d : Tapes S} {r : Labels I} {bad : Labels I → Prop}
    {cap : Nat} {q : S → List I} (h : Packed d r bad cap q) :
    Valid d r bad cap (fun s => fixed r (q s) true) := by
  constructor
  · simp [mass, runFixed, misses, List.all_eq_true, bit, weight]
  · intro x hx
    simpa [runFixed] using h x hx

/-- Equality of attainable reference costs for a fixed tape law, hence also
when optimizing over tape laws. The price may count distinct reads, repeated
reads, or any other nonnegative integer charge on the reference schedule. -/
theorem sameCosts (d : Tapes S) (r : Labels I) (bad : Labels I → Prop)
    (cap k : Nat) (price : List I → Nat) :
    (∃ t : S → Tree I, Valid d r bad cap t ∧
      total d (fun s => price (run r (t s)).1) = k) ↔
    (∃ q : S → List I, Packed d r bad cap q ∧
      total d (fun s => price (q s)) = k) := by
  constructor
  · rintro ⟨t, h, e⟩
    exact ⟨_, necessary h, e⟩
  · rintro ⟨q, h, e⟩
    exact ⟨_, sufficient h, by simpa [runFixed] using e⟩

/-- Decline immediately on tapes which would decline at the reference.
On all others precommit to the entire reference schedule. -/
def freeze (r : Labels I) (t : Tree I) : Tree I :=
  if (run r t).2 then fixed r (run r t).1 true else .stop false

/-- This reduction works even below full power. It preserves reference power,
cannot raise acceptance on any alternative, and cannot raise reference cost
when declining without reading is free. -/
theorem freezeDominates (d : Tapes S) (r : Labels I) (t : S → Tree I)
    (price : List I → Nat) (free : price [] = 0) :
    mass d (fun s => (run r (freeze r (t s))).2) = mass d (fun s => (run r (t s)).2) ∧
    (∀ x, mass d (fun s => (run x (freeze r (t s))).2) ≤ mass d (fun s => (run x (t s)).2)) ∧
    total d (fun s => price (run r (freeze r (t s))).1) ≤
      total d (fun s => price (run r (t s)).1) := by
  constructor
  · have eq : (fun s => (run r (freeze r (t s))).2) = (fun s => (run r (t s)).2) := by
      funext s
      cases h : (run r (t s)).2 <;> simp [freeze, h, runFixed, run, misses]
    rw [eq]
  constructor
  · intro x
    apply mono
    intro s
    by_cases h : (run r (t s)).2 = true
    · by_cases m : misses r x (run r (t s)).1 = true
      · simp [freeze, h, runFixed, samePath r x (t s) m, m]
      · simp [freeze, h, runFixed, m, bit]
    · simp [freeze, h, run, bit]
  · apply mono
    intro s
    cases h : (run r (t s)).2 <;> simp [freeze, h, runFixed, run, free]

#print axioms freezeDominates
#print axioms samePath
#print axioms missedBound
#print axioms sameCosts

end LabelAudit
