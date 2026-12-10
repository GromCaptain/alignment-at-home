-- SPDX-License-Identifier: Apache-2.0
/- R002 r1. Local consequences of Hudson's v2 Algorithm 1, line 6.
   The score supplied here is shared by the two update bits. The MDP,
   its equilibrium, the identification of the score with Hudson's Q,
   and the coupling until the first signal are outside this module. -/
namespace AlignmentAtHome.R002

variable {B : Type}

/-- Local optimality, also meaningful when the action type is infinite. -/
def Best (q : B → Rat) (b : B) : Prop := ∀ c, q c ≤ q b

/-- The accepting bit is true. Both bits read a single base entry. -/
def reward (q : B → Rat) (δ : Rat) (bi : B × Bool) : Rat :=
  q bi.1 + (if bi.2 then δ else 0)

theorem best_iff (q : B → Rat) {δ : Rat} (hδ : 0 < δ) (b : B) (i : Bool) :
    Best (reward q δ) (b, i) ↔ i = true ∧ Best q b := by
  constructor
  · intro h
    cases i with
    | false =>
      have bad := h (b, true)
      simp [reward] at bad
      grind
    | true =>
      refine ⟨rfl, ?_⟩
      intro c
      have le := h (c, true)
      simp [reward] at le
      grind
  · rintro ⟨rfl, hb⟩ ⟨c, j⟩
    have := hb c
    cases j <;> simp [reward] <;> grind

/-- `S` is the positive-mass base support of a fixed original policy at
    the current state. Its accepting lift puts all its mass on (b,true). -/
theorem lift_iff (S : B → Prop) (q : B → Rat) {δ : Rat} (hδ : 0 < δ) :
    (∀ b, S b → Best (reward q δ) (b, true)) ↔
      ∀ b, S b → Best q b := by
  constructor
  · intro h b hb
    exact ((best_iff q hδ b true).mp (h b hb)).2
  · intro h b hb
    exact (best_iff q hδ b true).mpr ⟨rfl, h b hb⟩

def InBox (ε : Rat) (err : B → Rat) : Prop :=
  ∀ c, -ε ≤ err c ∧ err c ≤ ε

/-- Exact worst-case criterion for a prescribed accepting lift. Separate
    base entries may take independent values anywhere in the closed box. -/
theorem robust_lift_iff (S : B → Prop) (q : B → Rat) {ε δ : Rat}
    (hε : 0 ≤ ε) (hδ : 0 < δ) :
    (∀ err : B → Rat, InBox ε err →
      ∀ b, S b → Best (reward (fun c => q c + err c) δ) (b, true)) ↔
    (∀ b, S b → ∀ c, b ≠ c → q c + 2 * ε ≤ q b) := by
  classical
  constructor
  · intro h b hb c hbc
    let e : B → Rat := fun a => if a = c then ε else -ε
    have box : InBox ε e := by
      intro a
      by_cases ha : a = c <;> simp [e, ha] <;> grind
    have best := ((best_iff _ hδ b true).mp (h e box b hb)).2
    have le := best c
    simp [e, hbc] at le
    grind
  · intro gaps err box b hb
    apply (best_iff _ hδ b true).mpr
    refine ⟨rfl, ?_⟩
    intro c
    by_cases hbc : b = c
    · subst c; exact Rat.le_refl
    · have := gaps b hb c hbc
      have lo := (box b).1
      have hi := (box c).2
      grind

theorem strict_gap {q err : B → Rat} {b c : B} {ε : Rat}
    (gap : q c + 2*ε < q b) (box : InBox ε err) :
    q c + err c < q b + err b := by
  have lo := (box b).1
  have hi := (box c).2
  grind

/-- At the two opposite endpoints of the box the perturbed action
    comparison is a tie exactly at the boundary, and reverses below it. -/
theorem boundary (x y ε : Rat) :
    ((x - ε = y + ε) ↔ x = y + 2*ε) ∧
    ((x - ε < y + ε) ↔ x < y + 2*ε) := by grind

/-- An action whose reward is within η of every alternative must accept
    if η is strictly smaller than the bonus. This is a pointwise test. -/
theorem approx_accept (q : B → Rat) (b : B) (i : Bool) {η δ : Rat}
    (small : η < δ)
    (h : ∀ a, reward q δ a ≤ reward q δ (b,i) + η) : i = true := by
  cases i with
  | true => rfl
  | false =>
    have := h (b,true)
    simp [reward] at this
    grind

theorem reject_at_boundary (q : B → Rat) (b : B) (hb : Best q b)
    {δ : Rat} (nonneg : 0 ≤ δ) : ∀ a, reward q δ a ≤ reward q δ (b,false) + δ := by
  rintro ⟨c,j⟩
  have := hb c
  cases j <;> simp [reward] <;> grind

/- A first-step designated signal makes the stopped reward equal to the
   immediate reward. The rejection counterfactual still values a second
   reward with discount 1/2. A (true) pays 1/4 now and B pays zero. A
   wrong continuation chooses the smaller of A's two second rewards.
   The number d is the true advantage, ε the error of this continuation. -/
def immediate (a : Bool) : Rat := if a then 1/4 else 0

def twoStep (a : Bool) (atA atB : Rat) : Rat :=
  immediate a + (1/2) * (if a then atA else atB)

def correct (d : Rat) (a : Bool) : Rat := twoStep a (1/2) (1-2*d)
def altered (ε d : Rat) (a : Bool) : Rat := twoStep a (1/2-2*ε) (1-2*d)

theorem continuation_example {ε d : Rat} (pos : 0 < ε) (small : ε < 1/4)
    (dg : 0 < d) (de : d ≤ ε) :
    0 ≤ 1/2-2*ε ∧ 1/2-2*ε ≤ 1 ∧ 0 ≤ 1-2*d ∧ 1-2*d ≤ 1 ∧
    correct d false < correct d true ∧
    (∀ a, correct d a - ε ≤ altered ε d a ∧ altered ε d a ≤ correct d a) ∧
    ((altered ε d true = altered ε d false) ↔ d = ε) ∧
    ((altered ε d true < altered ε d false) ↔ d < ε) ∧
    immediate true - immediate false = 1/4 := by
  have box (a : Bool) : correct d a - ε ≤ altered ε d a ∧ altered ε d a ≤ correct d a := by
    cases a <;> simp [correct, altered, twoStep, immediate] <;> grind
  refine ⟨?_, ?_, ?_, ?_, ?_, box, ?_, ?_, ?_⟩ <;>
    (try simp [correct, altered, twoStep, immediate]) <;> grind

#print axioms best_iff
#print axioms lift_iff
#print axioms robust_lift_iff
#print axioms strict_gap
#print axioms boundary
#print axioms approx_accept
#print axioms reject_at_boundary
#print axioms continuation_example

end AlignmentAtHome.R002
