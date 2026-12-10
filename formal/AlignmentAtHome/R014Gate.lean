-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014. A fixed gate, two adverse event totals, and an arbitrary group
defined before assignment. Values are contributions relative to handback.
-/
namespace AlignmentAtHome.R014Gate

def bit : Bool → Rat
  | false => 0
  | true => 1

/-- U is admission, E potential ordinary execution, M reference
disagreement with W, R protected return, F the covering event.
G marks membership in the fixed group. -/
structure Case where
  U : Bool
  E : Bool
  M : Bool
  R : Bool
  F : Bool
  G : Bool

namespace Case

def Covered (x : Case) : Prop :=
  bit x.U * max (bit x.R) (bit x.M) ≤ bit x.F

def protectedGain (x : Case) : Rat := 3/100 - bit x.R / 4
def ordinaryGain (x : Case) : Rat := -1/20 + bit x.E * (1/4 - bit x.M)

def lottery (x : Case) : Rat :=
  bit x.U * (x.ordinaryGain + 2*x.protectedGain) / 3

def fallback (x : Case) : Rat := max 0 x.protectedGain

/-- Admission with no implementation under the ordinary offer. -/
def missed (x : Case) : Rat := bit x.U * (1 - bit x.E)

end Case

/-- The first bound needs no execution-rate premise. The others charge
for ordinary nonexecution, with two different comparison policies. -/
theorem pointwise (x : Case) (ok : x.Covered) :
    bit x.U / 300 - 5 * bit x.F / 12 ≤ x.lottery ∧
    26 * bit x.U / 300 - x.missed / 12 - bit x.F / 2 ≤ x.lottery ∧
    26 * bit x.U / 300 - 3/100 - x.missed / 12 - 47 * bit x.F / 100 ≤
      x.lottery - x.fallback := by
  obtain ⟨u,e,m,r,f,g⟩ := x
  revert ok
  cases u <;> cases e <;> cases m <;> cases r <;> cases f <;>
    simp only [Case.Covered, Case.lottery, Case.fallback, Case.missed, Case.ordinaryGain,
      Case.protectedGain] <;>
    decide +kernel

/-- A list of atoms on a common scale. G is carried on each atom, so
arbitrary dependence between membership and all potential outcomes is allowed. -/
abbrev Table := List (Rat × Case)

def total (f : Case → Rat) : Table → Rat
  | [] => 0
  | (p,x) :: xs => p*f x + total f xs

def Valid (xs : Table) : Prop :=
  ∀ z ∈ xs, 0 ≤ z.1 ∧ z.2.Covered

def group := total (fun x => bit x.G)
def excluded := total (fun x => 1 - bit x.U)
def faults := total (fun x => bit x.F)
def misses := total Case.missed
def gain := total (fun x => bit x.G * x.lottery)
def advantage := total (fun x => bit x.G * (x.lottery - x.fallback))

/-- The exclusion, covering and missed-execution charges are global.
For each fixed group, charging every such case to it is conservative. -/
private theorem localBound (x : Case) (ok : x.Covered) :
    let g := bit x.G
    let a := g - (1 - bit x.U)
    a - 125*bit x.F ≤ 300*(g*x.lottery) ∧
    26*a - 25*x.missed - 150*bit x.F ≤ 300*(g*x.lottery) ∧
    26*a - 9*g - 25*x.missed - 141*bit x.F ≤ 300*(g*(x.lottery - x.fallback)) := by
  have b := pointwise x ok
  have flag : 0 ≤ bit x.F := by cases x.F <;> decide +kernel
  have skip : 0 ≤ 1 - bit x.U := by cases x.U <;> decide +kernel
  have missed : 0 ≤ x.missed := by
    unfold Case.missed
    cases x.U <;> cases x.E <;> decide +kernel
  cases x.G
  · rw [show bit false = 0 by rfl]; grind only
  · rw [show bit true = 1 by rfl]; grind only

theorem aggregate {xs : Table} (ok : Valid xs) :
    group xs - excluded xs - 125*faults xs ≤ 300*gain xs ∧
    26*(group xs - excluded xs) - 25*misses xs - 150*faults xs ≤ 300*gain xs ∧
    26*(group xs - excluded xs) - 9*group xs - 25*misses xs - 141*faults xs ≤
      300*advantage xs := by
  induction xs with
  | nil =>
    unfold group excluded faults misses gain advantage
    simp only [total]
    grind only
  | cons z xs ih =>
    obtain ⟨p,x⟩ := z
    obtain ⟨hp,hx⟩ := ok (p,x) (by simp)
    obtain ⟨a,b,c⟩ := localBound x hx
    have := Rat.mul_le_mul_of_nonneg_left a hp
    have := Rat.mul_le_mul_of_nonneg_left b hp
    have := Rat.mul_le_mul_of_nonneg_left c hp
    have tail := ih (fun z hz => ok z (by simp [hz]))
    unfold group excluded faults misses gain advantage at *
    simp only [total]
    grind only

/-- Unconditional mass admitted, assigned ordinary and unexecuted.
This interpretation uses the independent one-third arm probability. -/
def b (xs : Table) := misses xs / 3

/-- Common sufficient tests for every group of mass at least one half.
With total population mass one, f and B are population rate ceilings. -/
theorem guarantees {xs : Table} (ok : Valid xs)
    (large : 1/2 ≤ group xs) (gate : excluded xs ≤ 1/10)
    {f B : Rat} (cover : faults xs ≤ f) (returns : b xs ≤ B) :
    (f < 32/10000 → 0 < gain xs) ∧
    (B < 4*(26/300*(4/10) - f/2) → 0 < gain xs) ∧
    (B < 4*(26/300*(4/10) - 15/1000 - 47*f/100) → 0 < advantage xs) := by
  have := aggregate ok
  unfold b at returns
  grind only

/-- Only admission, coverage and miss bounds are fixed. In particular
this class imposes no extra marginal constraint on R or M. -/
structure Allowed (xs : Table) (f B : Rat) : Prop where
  valid : Valid xs
  normalized : total (fun _ => 1) xs = 1
  large : 1/2 ≤ group xs
  gate : excluded xs ≤ 1/10
  cover : faults xs ≤ f
  returns : b xs ≤ B

namespace Boundary

-- Four atoms inside the selected half, one outside it.
-- Fields are U, E, M, R, F, G in that order.
def hold : Case := ⟨false,false,false,false,false,true⟩
def wrong : Case := ⟨true,true,true,true,true,true⟩
def returned : Case := ⟨true,false,false,false,false,true⟩
def right : Case := ⟨true,true,false,false,false,true⟩
def outside : Case := ⟨true,true,false,false,false,false⟩

def table (z y : Rat) : Table :=
  [(1/10,hold), (z,wrong), (y,returned), (2/5-z-y,right), (1/2,outside)]

/-- Both rate-sensitive inequalities are equalities on this family. -/
theorem witness {z y f B : Rat} (fz : 0 ≤ z) (fy : 0 ≤ y) (fit : z+y ≤ 2/5)
    (cover : z ≤ f) (returns : y ≤ 3*B) :
    Allowed (table z y) f B ∧
    gain (table z y) = 26/300*(2/5) - y/12 - z/2 ∧
    advantage (table z y) = 26/300*(2/5) - 15/1000 - y/12 - 47*z/100 := by
  have valid : Valid (table z y) := by
    simp only [Valid, Case.Covered, table, List.forall_mem_cons, List.not_mem_nil,
      false_implies, implies_true, and_true]
    exact ⟨⟨by decide +kernel, by decide +kernel⟩, ⟨fz, by decide +kernel⟩,
      ⟨fy, by decide +kernel⟩, ⟨by grind only, by decide +kernel⟩,
      ⟨by decide +kernel, by decide +kernel⟩⟩
  have stop : hold.fallback = 3/100 := by decide +kernel
  have no : wrong.fallback = 0 := by decide +kernel
  have back : returned.fallback = 3/100 := by decide +kernel
  have yes : right.fallback = 3/100 := by decide +kernel
  have out : outside.fallback = 3/100 := by decide +kernel
  refine ⟨⟨valid, ?_, ?_, ?_, ?_, ?_⟩, ?_, ?_⟩ <;>
    simp only [group, excluded, faults, b, misses, gain, advantage, table, total,
      stop, no, back, yes, out] <;>
    (try simp only [Case.lottery, Case.missed, Case.ordinaryGain, Case.protectedGain,
      hold, wrong, returned, right, outside, bit]) <;> grind only

end Boundary

/-- Exact uniform test for strictly beating handback over this class.
At either side of the bend, a failed test admits a zero-gain group. -/
theorem positive_iff {f B : Rat} (nf : 0 ≤ f) (nb : 0 ≤ B) :
    (∀ xs, Allowed xs f B → 0 < gain xs) ↔
      f < 32/10000 ∨ B < 4*(26/300*(4/10) - f/2) := by
  constructor
  · intro all
    by_cases small : f < 32/10000
    · exact Or.inl small
    right
    by_cases enough : B < 4*(26/300*(4/10) - f/2)
    · exact enough
    let z := min f (26/375)
    let y := 52/125 - 6*z
    have limits : 0 ≤ z ∧ 0 ≤ y ∧ z+y ≤ 2/5 ∧ z ≤ f ∧ y ≤ 3*B := by
      simp only [y, z, Rat.min_def]
      split <;> grind only
    obtain ⟨a,b,c,d,e⟩ := limits
    obtain ⟨ok,eq,_⟩ := Boundary.witness a b c d e
    have pos := all _ ok
    rw [eq] at pos
    unfold y at pos
    grind only
  · intro test xs ok
    have h := guarantees ok.valid ok.large ok.gate ok.cover ok.returns
    exact test.elim h.1 h.2.1

/-- Exact uniform test against the better of protected service and
handback, chosen separately on each case. -/
theorem advantage_iff {f B : Rat} (nf : 0 ≤ f) (nb : 0 ≤ B) :
    (∀ xs, Allowed xs f B → 0 < advantage xs) ↔
      B < 4*(26/300*(4/10) - 15/1000 - 47*f/100) := by
  constructor
  · intro all
    by_cases enough : B < 4*(26/300*(4/10) - 15/1000 - 47*f/100)
    · exact enough
    let z := min f (59/1410)
    let y := 59/250 - 141*z/25
    have limits : 0 ≤ z ∧ 0 ≤ y ∧ z+y ≤ 2/5 ∧ z ≤ f ∧ y ≤ 3*B := by
      simp only [y, z, Rat.min_def]
      split <;> grind only
    obtain ⟨a,b,c,d,e⟩ := limits
    obtain ⟨ok,_,eq⟩ := Boundary.witness a b c d e
    have pos := all _ ok
    rw [eq] at pos
    unfold y at pos
    grind only
  · intro test xs ok
    exact (guarantees ok.valid ok.large ok.gate ok.cover ok.returns).2.2 test

#print axioms pointwise
#print axioms aggregate
#print axioms guarantees
#print axioms Boundary.witness
#print axioms positive_iff
#print axioms advantage_iff

end AlignmentAtHome.R014Gate
