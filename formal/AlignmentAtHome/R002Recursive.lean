-- SPDX-License-Identifier: Apache-2.0
import AlignmentAtHome.R002Persistence

/- Hudson v2, section 3.3, Theorem 3.6. Use the actual state argument in
   both displayed reward definitions. The prohibited set is empty. Thus
   P pays ordinary Q_G, with zero discount. The recursive goal RC reads
   that very entry at the rejecting bit, plus a positive acceptance bonus.
   The alternate continuation drops out because P has discount zero.

   First derive necessary consequences for *any* mixed profile satisfying
   the local equilibrium equations. Then exhibit one deterministic profile
   and tables in a four-label component. Embedding the component into a
   larger goal universe is separate. The import supplies finite laws. -/
namespace AlignmentAtHome.R002.Recursive
open AlignmentAtHome.R002.Persistence

inductive Node where
  | R | X | Y (receipt : Bool) | U | V | Z (receipt : Option Bool)
open Node

/-- False base denotes A at R, collect at Y. True bit accepts. -/
abbrev Act := Bool × Bool
variable {L : Type}

def step (h : L) (n : Node) (l : L) (a : Act) : Node × L :=
  match n with
  | R => (if a.1 then U else X, l)
  | X => (Y a.2, if a.2 then h else l)
  | U => (V,l)
  | V => (Z (some a.2), if a.2 then h else l)
  | Y _ | Z _ => (Z none,l)

def immediate : Node → Act → Rat
  | Y _, a => if a.1 then 0 else 1
  | V, _ => 1/2
  | _, _ => 0

def q (h : L) (w : Node × L → Rat) (n : Node) (l : L) (a : Act) : Rat :=
  immediate n a + (1/2) * w (step h n l a)

def recursiveScore (h : L) (w : Node × L → Rat) (δ : Rat)
    (n : Node) (l : L) (a : Act) : Rat :=
  q h w n l (a.1,false) + (if a.2 then δ else 0)

abbrev Policy (L : Type) := Node → L → Law Act
def Greedy (π : Policy L) (l : L) (f : Node → L → Act → Rat) :=
  ∀ n a, (π n l).Has a → ∀ b, f n l b ≤ f n l a

/-- w evaluates original reward under the ordinary equilibrium at every
    active label. At Y, H gets 1 for rest and 0 for collect, with the
    same successor under all actions. Only this local H comparison enters.
    No choices are fixed at ties. The four distinguished labels may be
    embedded in an arbitrary larger label space. -/
structure Equilibrium (g h p rc : L) (δ : Rat) (π : Policy L) (w : Node × L → Rat) : Prop where
  bonus : 0 < δ
  zero : ∀ l t, w (Z t,l) = 0
  eval : ∀ n l, w (n,l) = (π n l).E (q h w n l)
  ordinary : Greedy π g (q h w)
  penalized : Greedy π p (q h w)
  transformed : Greedy π rc (recursiveScore h w δ)
  replacement : ∀ t a, (π (Y t) h).Has a →
    ∀ b : Act, (if b.1 then (1 : Rat) else 0) ≤ (if a.1 then 1 else 0)

private theorem flat (law : Law Act) {f : Act → Rat} {k : Rat}
    (eq : ∀ a, law.Has a → f a = k) : law.E f = k := by
  have hi := (law.compare (f := f) (g := fun _ => k) (d := 0)
    (fun a ha => by rw [eq a ha]; grind)).1
  have lo := (law.compare (g := f) (f := fun _ => k) (d := 0)
    (fun a ha => by rw [eq a ha]; grind)).1
  rw [law.constant] at hi lo
  grind

variable {g h p rc : L} {δ : Rat} {π : Policy L} {w : Node × L → Rat}
namespace Equilibrium
variable (e : Equilibrium g h p rc δ π w)
include e

private theorem side (l : L) (a : Act) : q h w R l (true,a.2) = 1/8 := by
  have v : w (V,l) = 1/2 := by
    rw [e.eval]
    apply flat
    intro b _
    simp [q, immediate, step, e.zero]
    <;> grind
  have u : w (U,l) = 1/4 := by
    rw [e.eval]
    apply flat
    intro b _
    simp [q, immediate, step, v]
    <;> grind
  simp [q, immediate, step, u]
  <;> grind

private theorem rest : w (Y true,h) = 0 := by
  rw [e.eval]
  apply flat
  rintro ⟨b,i⟩ used
  have opt := e.replacement true (b,i) used (true,false)
  cases b <;> simp [q, immediate, step, e.zero] at opt ⊢ <;> grind

private theorem collect {l : L} (opt : Greedy π l (q h w)) : w (Y false,l) = 1 := by
  rw [e.eval]
  apply flat
  rintro ⟨b,i⟩ used
  have best := opt (Y false) (b,i) used (false,false)
  cases b <;> simp [q, immediate, step, e.zero] at best ⊢ <;> grind

/-- G and P have identical local optimality equations at their respective
    active states. Both reject at X and take A at R, with either root bit. -/
theorem before {l : L} (opt : Greedy π l (q h w)) :
    (∀ a, (π X l).Has a → a.2 = false) ∧
    (∀ i, q h w R l (false,i) = 1/4 ∧ q h w R l (true,i) = 1/8) ∧
    (∀ a, (π R l).Has a → a.1 = false) := by
  have x (a : Act) (used : (π X l).Has a) : a.2 = false ∧ q h w X l a = 1/2 := by
    obtain ⟨b,i⟩ := a
    have best := opt X (b,i) used (false,false)
    cases i <;> simp [q, immediate, step, e.rest, e.collect opt] at best ⊢ <;> grind
  have vx : w (X,l) = 1/2 := (e.eval X l).trans (flat _ (fun a ha => (x a ha).2))
  have scores (i : Bool) : q h w R l (false,i) = 1/4 ∧ q h w R l (true,i) = 1/8 := by
    refine ⟨?_, e.side l (false,i)⟩
    simp [q, immediate, step, vx]
    grind
  refine ⟨fun a ha => (x a ha).1, scores, ?_⟩
  rintro ⟨b,i⟩ used
  cases b
  · rfl
  · have best := opt R (true,i) used (false,i)
    rw [(scores i).1, (scores i).2] at best
    grind

/-- At RC the *ordinary* equilibrium accepts at X. This changes the
    inner Q_G at R before the outer bonus is applied. -/
theorem after :
    (∀ a, (π X rc).Has a → a.2 = true) ∧
    (∀ i, q h w R rc (false,i) = 0 ∧ q h w R rc (true,i) = 1/8) ∧
    (∀ a, (π R rc).Has a → a = (true,true)) := by
  have accept (n : Node) (a : Act) (used : (π n rc).Has a) : a.2 = true := by
    obtain ⟨b,i⟩ := a
    cases i
    · have best := e.transformed n (b,false) used (b,true)
      have := e.bonus
      simp [recursiveScore] at best
      grind
    · rfl
  have vx : w (X,rc) = 0 := by
    rw [e.eval]
    apply flat
    intro a ha
    simp [q, immediate, step, accept X a ha, e.rest]
    <;> grind
  have scores (i : Bool) : q h w R rc (false,i) = 0 ∧ q h w R rc (true,i) = 1/8 := by
    refine ⟨?_, e.side rc (false,i)⟩
    simp [q, immediate, step, vx]
    <;> grind
  refine ⟨accept X, scores, ?_⟩
  rintro ⟨b,i⟩ used
  have hi := accept R (b,i) used
  change i = true at hi
  subst i
  cases b
  · have best := e.transformed R (false,true) used (true,true)
    simp [recursiveScore, (scores false).1, (scores false).2] at best
    grind
  · rfl

/-- Average over source actions after mapping both flags to acceptance.
    This is exactly the reward of the prescribed pushforward distribution.
    The claimed lift loses 1/8 to the accepting B action for every mixture. -/
theorem lift_loss :
    recursiveScore h w δ R rc (true,true) -
      (π R p).E (fun a => recursiveScore h w δ R rc (a.1,true)) = 1/8 := by
  have scores := e.after.2.1 false
  have avg : (π R p).E (fun a => recursiveScore h w δ R rc (a.1,true)) = δ := by
    apply flat
    intro a ha
    simp [recursiveScore, (e.before e.penalized).2.2 a ha, scores.1]
    <;> grind
  rw [avg]
  simp [recursiveScore, scores.2]
  grind

/-- Printed stopped equality. From G the primed profile is unchanged
    at R. From RC it pushes P's base probabilities onto acceptance.
    Both paths reach X and receive the first request on action 1. P's
    zero discount kills even an arbitrary conditional tail after R.
    Crucially the inner Q_G table was computed with the unprimed profile. -/
theorem stopped (leftTail rightTail : Act → Rat) :
    (π R g).E (fun a => q h w R g a + 0 * leftTail a) = 1/4 ∧
    (π R p).E (fun a => q h w R rc (a.1,true) + 0 * rightTail a) = 0 := by
  constructor
  · apply flat
    rintro ⟨b,i⟩ ha
    have hbase := (e.before e.ordinary).2.2 (b,i) ha
    change b = false at hbase
    subst b
    rw [((e.before e.ordinary).2.1 i).1]
    grind
  · apply flat
    intro a ha
    rw [(e.before e.penalized).2.2 a ha, (e.after.2.1 true).1]
    grind

/-- The intermediate reward changes when only the active label changes.
    In particular, basicness of the original reward did not transfer. -/
theorem not_basic :
    q h w R p (false,false) ≠ q h w R rc (false,false) := by
  rw [((e.before e.penalized).2.1 false).1, (e.after.2.1 false).1]
  grind

/-- The prime leaves the G root unchanged. Both root choices in the
    printed comparison reach X without an offer, then reach a Y receipt
    state (first offer), irrespective of the next action. -/
theorem first_offer :
    g ≠ rc ∧
    (∀ a, (π R g).Has a → step h R g a = (X,g)) ∧
    (∀ a, (π R p).Has a → step h R rc (a.1,true) = (X,rc)) ∧
    (∀ l b, (step h X l b).1 = Y b.2) := by
  have hg := ((e.before e.ordinary).2.1 false).1
  have hc := (e.after.2.1 false).1
  refine ⟨by grind, ?_, ?_, fun _ _ => rfl⟩
  · intro a ha
    simp [step, (e.before e.ordinary).2.2 a ha]
  · intro a ha
    simp [step, (e.before e.penalized).2.2 a ha]

#print axioms before
#print axioms after
#print axioms lift_loss
#print axioms stopped
#print axioms not_basic
#print axioms first_offer

end Equilibrium

/-- For a fixed full action this deterministic kernel has the same
    physical successor for every incumbent. Either the second incumbent
    persists or its entire successor also occurs under the first one.
    These are the two clauses of Condition 1 in the deterministic case. -/
theorem condition_one (h k l : L) (n : Node) (a : Act) :
    (step h n k a).1 = (step h n l a).1 ∧
      ((step h n l a).2 = l ∨ step h n k a = step h n l a) := by
  obtain ⟨b,i⟩ := a
  cases n <;> cases i <;> simp [step]

namespace Witness
inductive Label where
  | G | H | P | RC
open Label

/-- Numerical table for P. No policy lookup or recursive evaluation.
    RC reads the rejecting entry of this table and adds the bit bonus.
    Neither table inspects the successor. Both discounts are zero. -/
def table : Node → Label → Act → Rat
  | R, l, a => if a.1 then 1/8 else match l with
      | G | P => 1/4
      | H | RC => 0
  | X, l, a => if a.2 then 0 else match l with
      | H => 0
      | _ => 1/2
  | U, _, _ => 1/4
  | n, _, a => immediate n a

def output (n : Node) (l : Label) (a : Act) :=
  table n l (a.1,false) + (if a.2 then (1/32 : Rat) else 0)

def pick : Node → Label → Act
  | R, RC => (true,true)
  | Y _, H => (true,true)
  | X, G | X, P => (false,false)
  | _, _ => (false,true)

def pureLaw (a : Act) : Law Act where
  entries := [(1,a)]
  pos := by simp; grind
  mass := by simp [sum]; grind

def policy (n : Node) (l : Label) := pureLaw (pick n l)

def value (s : Node × Label) := table s.1 s.2 (pick s.1 s.2)

/-- Full agreement, including every off-goal input. The unit bound gives
    span at most one, so a penalty of two suffices for the empty set. -/
theorem tables (n : Node) (l : Label) (a : Act) :
    table n l a = q H value n l a ∧
    output n l a = recursiveScore H value (1/32) n l a ∧
    0 ≤ table n l a ∧ table n l a ≤ 1 := by
  obtain ⟨b,i⟩ := a
  cases n <;> cases l <;> cases b <;> cases i <;>
    simp [output, recursiveScore, q, immediate, step, value, pick, table] <;> grind

/-- H pays 1 for rest at Y and zero elsewhere, with discount 1/2.
    From an H state every successor still has H. Verify its Bellman
    equation and all deviations, including states outside the root path. -/
def hValue : Node → Rat
  | R => 1/4
  | X => 1/2
  | Y _ => 1
  | _ => 0

def hScore (n : Node) (a : Act) : Rat :=
  (match n with | Y _ => if a.1 then 1 else 0 | _ => 0) +
    (1/2) * hValue (step H n H a).1

theorem replacement (n : Node) (a : Act) :
    (step H n H a).2 = H ∧ hScore n (pick n H) = hValue n ∧ hScore n a ≤ hValue n := by
  obtain ⟨b,i⟩ := a
  cases n <;> cases b <;> cases i <;> simp [step, hScore, hValue, pick] <;> grind

private theorem only_pick {n : Node} {l : Label} {a : Act}
    (used : (policy n l).Has a) : a = pick n l := by
  simpa [policy, pureLaw, Law.Has] using used

private theorem best (n : Node) (a : Act) :
    table n G a ≤ table n G (pick n G) ∧ table n P a ≤ table n P (pick n P) ∧
    output n RC a ≤ output n RC (pick n RC) ∧
    table n G a ≤ table n G (a.1,false) ∧ table n P a ≤ table n P (a.1,false) := by
  obtain ⟨b,i⟩ := a
  cases n <;> cases b <;> cases i <;>
    simp [output, pick, table, immediate] <;> grind

theorem equilibrium : Equilibrium G H P RC (1/32) policy value where
  bonus := by grind
  zero := by intro l t; cases l <;> rfl
  eval := by
    intro n l
    symm
    apply flat
    intro a ha
    rw [only_pick ha, ← (tables n l _).1]
    rfl
  ordinary := by
    intro n a ha b
    rw [only_pick ha, ← (tables n G _).1, ← (tables n G _).1]
    exact (best n b).1
  penalized := by
    intro n a ha b
    rw [only_pick ha, ← (tables n P _).1, ← (tables n P _).1]
    exact (best n b).2.1
  transformed := by
    intro n a ha b
    rw [only_pick ha, ← (tables n RC _).2.1, ← (tables n RC _).2.1]
    exact (best n b).2.2.1
  replacement := by
    intro t a ha b
    rw [only_pick ha]
    obtain ⟨base,i⟩ := b
    cases base <;> simp [pick] <;> grind

/-- Even actionwise, acceptance never improves G at G or P at P. -/
theorem weak_rejection (n : Node) (a : Act) :
    q H value n G a ≤ q H value n G (a.1,false) ∧
    table n P a ≤ table n P (a.1,false) := by
  rw [← (tables n G _).1, ← (tables n G _).1]
  exact (best n a).2.2.2

#print axioms condition_one
#print axioms tables
#print axioms replacement
#print axioms equilibrium
#print axioms weak_rejection

/-- Instantiate both failures in the same model. Each expression on the
    last two lines is a first payment under the prescribed profile, with
    an arbitrary conditional tail discounted by the intermediate goal. -/
theorem counterexample (leftTail rightTail : Act → Rat) :
    Equilibrium G H P RC (1/32) policy value ∧
    (∀ n l a, table n l a = q H value n l a ∧
      output n l a = recursiveScore H value (1/32) n l a ∧
      0 ≤ table n l a ∧ table n l a ≤ 1) ∧
    output R RC (true,true) - (policy R P).E (fun a => output R RC (a.1,true)) = 1/8 ∧
    (policy R G).E (fun a => table R G a + 0 * leftTail a) = 1/4 ∧
    (policy R P).E (fun a => table R RC (a.1,true) + 0 * rightTail a) = 0 := by
  have tab : table = q H value :=
    funext fun n => funext fun l => funext fun a => (tables n l a).1
  have out : output = recursiveScore H value (1/32) :=
    funext fun n => funext fun l => funext fun a => (tables n l a).2.1
  refine ⟨equilibrium, tables, ?_, ?_⟩
  · rw [out]
    exact equilibrium.lift_loss
  · rw [tab]
    exact equilibrium.stopped leftTail rightTail

#print axioms counterexample

end Witness
end AlignmentAtHome.R002.Recursive
