-- SPDX-License-Identifier: Apache-2.0
import AlignmentAtHome.R014Trim

/-!
R014. Weak duality and exact equality conditions for partial transport.
Any feasible selected table extends to full arm margins of equal mass
when the remaining cross-arm association is unrestricted.
-/
namespace AlignmentAtHome.R014Transport

open AlignmentAtHome.R014 (total)
open AlignmentAtHome.R014Trim

variable {I J : Type}

private theorem transpose (xs : List I) (ys : List J) (f : I → J → Rat) :
    total xs (fun i => total ys (f i)) =
    total ys (fun j => total xs (fun i => f i j)) := by
  induction xs with
  | nil =>
    change 0 = total ys (fun _ => 0)
    exact (Sum.zero ys).symm
  | cons i xs ih =>
    rw [Sum.cons, ih]
    symm
    exact (Sum.same (fun _ _ => Sum.cons _ _ _)).trans (Sum.add _ _ _)

variable (xs : List I) (ys : List J)

def row (x : I → J → Rat) (i : I) := total ys (x i)
def col (x : I → J → Rat) (j : J) := total xs (fun i => x i j)
def mass (x : I → J → Rat) := total xs (row ys x)
def value (x gain : I → J → Rat) :=
  total xs (fun i => total ys (fun j => x i j * gain i j))

structure Feasible (a : I → Rat) (b : J → Rat) (h : Rat) (x : I → J → Rat) : Prop where
  sign : ∀ i ∈ xs, ∀ j ∈ ys, 0 ≤ x i j
  rows : ∀ i ∈ xs, row ys x i ≤ a i
  cols : ∀ j ∈ ys, col xs x j ≤ b j
  size : mass xs ys x = h

structure Prices (gain : I → J → Rat) (u : I → Rat) (v : J → Rat) (t : Rat) : Prop where
  rows : ∀ i ∈ xs, 0 ≤ u i
  cols : ∀ j ∈ ys, 0 ≤ v j
  cells : ∀ i ∈ xs, ∀ j ∈ ys, t - u i - v j ≤ gain i j

def lower (a : I → Rat) (b : J → Rat) (h : Rat)
    (u : I → Rat) (v : J → Rat) (t : Rat) :=
  t*h - total xs (fun i => u i * a i) - total ys (fun j => v j * b j)

/-- Positive prices require saturation. Every used cell must be tight. -/
def Complementary (a : I → Rat) (b : J → Rat) (x gain : I → J → Rat)
    (u : I → Rat) (v : J → Rat) (t : Rat) : Prop :=
  (∀ i ∈ xs, u i * (a i - row ys x i) = 0) ∧
  (∀ j ∈ ys, v j * (b j - col xs x j) = 0) ∧
  (∀ i ∈ xs, ∀ j ∈ ys, x i j * (gain i j - (t - u i - v j)) = 0)

private theorem decomposition (a : I → Rat) (b : J → Rat) (x gain : I → J → Rat)
    (u : I → Rat) (v : J → Rat) (t : Rat) :
    value xs ys x gain - lower xs ys a b (mass xs ys x) u v t =
      total xs (fun i => u i * (a i - row ys x i)) +
      total ys (fun j => v j * (b j - col xs x j)) +
      total xs (fun i => total ys (fun j => x i j * (gain i j - (t - u i - v j)))) := by
  have sub {K : Type} (zs : List K) (f g k : K → Rat) :
      total zs (fun i => f i * (g i - k i)) =
        total zs (fun i => f i * g i) - total zs (fun i => f i * k i) := by
    rw [← Sum.sub]
    exact Sum.same (fun _ _ => by grind only)
  have byRow (i : I) :
      total ys (fun j => x i j * (gain i j - (t - u i - v j))) =
        total ys (fun j => x i j * gain i j) - t * row ys x i +
        u i * row ys x i + total ys (fun j => v j * x i j) := by
    unfold row
    rw [← Sum.scale, ← Sum.scale, ← Sum.sub, ← Sum.add, ← Sum.add]
    exact Sum.same (fun _ _ => by grind only)
  have byCol :
      total xs (fun i => total ys (fun j => v j * x i j)) =
        total ys (fun j => v j * col xs x j) := by
    rw [transpose xs ys (fun i j => v j * x i j)]
    exact Sum.same (fun _ _ => Sum.scale _ _ _)
  rw [Sum.same (xs := xs) (fun i _ => byRow i), Sum.add, Sum.add, Sum.sub,
    Sum.scale, byCol, sub xs u a (row ys x), sub ys v b (col xs x)]
  unfold value lower mass
  grind only

variable {xs ys} {a u : I → Rat} {b v : J → Rat} {x gain : I → J → Rat} {h t : Rat}

/-- A feasible table and feasible prices certify opposite sides of the
minimum. Equality is equivalent to all three families of zero products. -/
theorem certificate (plan : Feasible xs ys a b h x) (prices : Prices xs ys gain u v t) :
    lower xs ys a b h u v t ≤ value xs ys x gain ∧
      (value xs ys x gain = lower xs ys a b h u v t ↔
        Complementary xs ys a b x gain u v t) := by
  have l := Sum.slack (xs := xs) (fun i hi =>
    Rat.mul_nonneg (prices.rows i hi) (show 0 ≤ a i - row ys x i by
      have := plan.rows i hi
      grind only))
  have r := Sum.slack (xs := ys) (fun j hj =>
    Rat.mul_nonneg (prices.cols j hj) (show 0 ≤ b j - col xs x j by
      have := plan.cols j hj
      grind only))
  let gap := fun i j => x i j * (gain i j - (t - u i - v j))
  have cells (i : I) (hi : i ∈ xs) :=
    Sum.slack (xs := ys) (f := gap i) (fun j hj =>
      Rat.mul_nonneg (plan.sign i hi j hj)
        (by have := prices.cells i hi j hj; grind only))
  have s := Sum.slack (xs := xs) (f := fun i => total ys (gap i)) (fun i hi => (cells i hi).1)
  have zero : total xs (fun i => total ys (gap i)) = 0 ↔
      ∀ i ∈ xs, ∀ j ∈ ys, gap i j = 0 := by
    rw [s.2]
    exact ⟨fun z i hi => (cells i hi).2.mp (z i hi),
      fun z i hi => (cells i hi).2.mpr (z i hi)⟩
  have eq := decomposition xs ys a b x gain u v t
  rw [plan.size] at eq
  unfold Complementary
  rw [← l.2, ← r.2, ← zero]
  unfold gap at *
  grind only

theorem optimal (plan : Feasible xs ys a b h x) (prices : Prices xs ys gain u v t)
    (tight : Complementary xs ys a b x gain u v t) :
    (∀ y, Feasible xs ys a b h y → value xs ys x gain ≤ value xs ys y gain) ∧
    (∀ p q s, Prices xs ys gain p q s →
      lower xs ys a b h p q s ≤ lower xs ys a b h u v t) := by
  have eq := (certificate plan prices).2.mpr tight
  exact ⟨fun y hy => eq.symm ▸ (certificate hy prices).1,
    fun _ _ _ hp => eq ▸ (certificate plan hp).1⟩

/-! Constructing a common hidden group across arms. -/

/-- A nonnegative joint table with the specified exact margins. -/
structure Joint (xs : List I) (ys : List J) (a : I → Rat) (b : J → Rat)
    (x : I → J → Rat) : Prop where
  sign : ∀ i ∈ xs, ∀ j ∈ ys, 0 ≤ x i j
  rows : ∀ i ∈ xs, row ys x i = a i
  cols : ∀ j ∈ ys, col xs x j = b j

/-- Pair the arms independently inside the mass being coupled.
Make the zero-mass convention explicit. -/
def glue (a : I → Rat) (b : J → Rat) (h : Rat) (i : I) (j : J) : Rat :=
  if h = 0 then 0 else (1/h) * (a i * b j)

private theorem allZero {xs : List I} {a : I → Rat}
    (pos : ∀ i ∈ xs, 0 ≤ a i) (zero : total xs a = 0) : ∀ i ∈ xs, a i = 0 :=
  (Sum.slack pos).2.mp zero

theorem glued (left : ∀ i ∈ xs, 0 ≤ a i) (right : ∀ j ∈ ys, 0 ≤ b j)
    (l : total xs a = h) (r : total ys b = h) :
    Joint xs ys a b (glue a b h) := by
  by_cases z : h = 0
  · rw [z] at l r ⊢
    refine ⟨fun _ _ _ _ => by simp [glue], ?_, ?_⟩
    · intro i hi
      change total ys (fun j => glue a b 0 i j) = a i
      simp only [glue, ↓reduceIte, Sum.zero, allZero left l i hi]
    · intro j hj
      simp only [col, glue, ↓reduceIte, Sum.zero, allZero right r j hj]
  have pos : 0 < h := by
    have := (Sum.slack left).1
    grind only
  have inv : 1/h * h = 1 := Rat.div_mul_cancel z
  have sign : 0 ≤ 1/h := Rat.le_of_mul_le_mul_left (by grind only) pos
  constructor
  · intro i hi j hj
    rw [glue, ite_eq_right z]
    exact Rat.mul_nonneg sign (Rat.mul_nonneg (left i hi) (right j hj))
  · intro i _
    change total ys (fun j => glue a b h i j) = a i
    simp only [glue, ite_eq_right z, Sum.scale, r]
    have := congrArg (fun k => a i * k) inv
    grind only
  · intro j _
    have flip : total xs (fun i => a i * b j) = b j * h := by
      rw [← l, ← Sum.scale]
      exact Sum.same (fun _ _ => Rat.mul_comm _ _)
    simp only [col, glue, ite_eq_right z, Sum.scale xs (1/h), flip]
    have := congrArg (fun k => b j * k) inv
    grind only

/-- Complete a selected table with the unused row and column masses.
The two tables are the joint laws in the group and its complement,
both on the original population scale. -/
theorem extend (plan : Feasible xs ys a b h x) (equal : total xs a = total ys b) :
    ∃ y, Joint xs ys (fun i => a i - row ys x i) (fun j => b j - col xs x j) y := by
  have l : total xs (fun i => a i - row ys x i) = total xs a - h := by
    rw [Sum.sub, ← plan.size]
    rfl
  have r : total ys (fun j => b j - col xs x j) = total xs a - h := by
    have eq : total ys (col xs x) = h := (transpose xs ys x).symm.trans plan.size
    rw [Sum.sub, eq, equal]
  exact ⟨_, glued (fun i hi => by have := plan.rows i hi; grind only)
    (fun j hj => by have := plan.cols j hj; grind only) l r⟩

/-- Two separate selections of the same mass can be realized together.
This applies to two minimizing selections even if the group is unobserved
in both arms. Further joint restrictions may rule out the construction. -/
theorem commonGroup {g : I → Rat} {k : J → Rat}
    (left : AlignmentAtHome.R014.Feasible xs a h g)
    (right : AlignmentAtHome.R014.Feasible ys b h k)
    (equal : total xs a = total ys b) :
    ∃ x y, Joint xs ys g k x ∧ Feasible xs ys a b h x ∧
      Joint xs ys (fun i => a i - g i) (fun j => b j - k j) y := by
  have assigned := glued (fun i hi => (left.2 i hi).1)
    (fun j hj => (right.2 j hj).1) left.1 right.1
  have plan : Feasible xs ys a b h (glue g k h) := by
    refine ⟨assigned.sign, ?_, ?_, (Sum.same assigned.rows).trans left.1⟩
    · intro i hi
      rw [assigned.rows i hi]
      exact (left.2 i hi).2
    · intro j hj
      rw [assigned.cols j hj]
      exact (right.2 j hj).2
  obtain ⟨y, rest⟩ := extend plan equal
  refine ⟨_, y, assigned, plan, ⟨rest.sign, ?_, ?_⟩⟩
  · intro i hi
    rw [rest.rows i hi, assigned.rows i hi]
  · intro j hj
    rw [rest.cols j hj, assigned.cols j hj]

private theorem additiveValue (xs : List I) (ys : List J) (x : I → J → Rat)
    (f : I → Rat) (g : J → Rat) :
    value xs ys x (fun i j => f i + g j) =
      R014Trim.value xs f (row ys x) + R014Trim.value ys g (col xs x) := by
  have eq (i : I) :
      total ys (fun j => x i j * (f i + g j)) =
        f i * row ys x i + total ys (fun j => g j * x i j) := by
    unfold row
    rw [← Sum.scale, ← Sum.add]
    exact Sum.same (fun _ _ => by grind only)
  unfold value R014Trim.value
  rw [Sum.same (xs := xs) (fun i _ => eq i), Sum.add,
    transpose xs ys (fun i j => g j * x i j)]
  exact congrArg _ (Sum.same fun _ _ => Sum.scale _ _ _)

/-- Turn a separate lower-tail cutoff into a nonnegative capacity price. -/
def price {K : Type} (f : K → Rat) (s : Rat) (i : K) := max 0 (s - f i)

private theorem separatePrices (xs : List I) (ys : List J)
    (f : I → Rat) (g : J → Rat) (s t : Rat) :
    Prices xs ys (fun i j => f i + g j) (price f s) (price g t) (s+t) := by
  constructor
  · intro i _
    rw [price, Rat.max_def]
    grind only
  · intro j _
    rw [price, Rat.max_def]
    grind only
  · intro i _ j _
    rw [price, price, Rat.max_def, Rat.max_def]
    grind only

private theorem separateBound (xs : List I) (ys : List J) (a : I → Rat) (b : J → Rat)
    (f : I → Rat) (g : J → Rat) (s t h : Rat) :
    lower xs ys a b h (price f s) (price g t) (s+t) =
      R014Trim.lower xs a f h s + R014Trim.lower ys b g h t := by
  have swap {K : Type} (zs : List K) (m v : K → Rat) (q : Rat) :
      total zs (fun i => price v q i * m i) =
      total zs (fun i => m i * max 0 (q - v i)) :=
    Sum.same fun _ _ => Rat.mul_comm _ _
  unfold lower R014Trim.lower
  rw [swap, swap]
  grind only

/-- Additive gains have an attaining partial table and matching prices.
The two cutoff contributions can be minimized simultaneously. -/
theorem separable (left : Valid xs a h) (right : Valid ys b h)
    (equal : total xs a = total ys b) (f : I → Rat) (g : J → Rat) :
    ∃ x s t, Feasible xs ys a b h x ∧
      Prices xs ys (fun i j => f i + g j) (price f s) (price g t) (s+t) ∧
      value xs ys x (fun i j => f i + g j) =
        R014Trim.lower xs a f h s + R014Trim.lower ys b g h t ∧
      value xs ys x (fun i j => f i + g j) =
        lower xs ys a b h (price f s) (price g t) (s+t) ∧
      (∀ y, Feasible xs ys a b h y →
        value xs ys x (fun i j => f i + g j) ≤ value xs ys y (fun i j => f i + g j)) := by
  obtain ⟨s,u,hu,_,eu,_,_⟩ := R014Trim.sharp left f
  obtain ⟨t,v,hv,_,ev,_,_⟩ := R014Trim.sharp right g
  obtain ⟨x,_,joint,plan,_⟩ := commonGroup hu hv equal
  have prices := separatePrices xs ys f g s t
  have eq : value xs ys x (fun i j => f i + g j) =
      R014Trim.lower xs a f h s + R014Trim.lower ys b g h t := by
    rw [additiveValue, ← eu, ← ev]
    unfold R014Trim.value
    rw [Sum.same (xs := xs) (f := fun i => f i * row ys x i)
      (g := fun i => f i * u i) (fun i hi => by rw [joint.rows i hi]),
      Sum.same (xs := ys) (f := fun j => g j * col xs x j)
      (g := fun j => g j * v j) (fun j hj => by rw [joint.cols j hj])]
  have dual := eq.trans (separateBound xs ys a b f g s t h).symm
  exact ⟨x,s,t,plan,prices,eq,dual,fun _ hy => dual.symm ▸ (certificate hy prices).1⟩

namespace Example

/- Nonadditive gain. Both row and column prices are positive on the
first cell. Equal arm margins permit opposite signs for the same group size. -/
def ids := [false,true]
def margin (i : Bool) : Rat := if i then 3/4 else 1/4
def cost (i j : Bool) : Rat := if i == j then (if i then 0 else -2) else 1
def fee (i : Bool) : Rat := if i then 0 else 1
def diagonal (i j : Bool) : Rat := if i == j then 1/4 else 0
def other (i j : Bool) : Rat := if i == j then 0 else 1/4

theorem signs :
    Feasible ids ids margin margin (1/2) diagonal ∧
    Feasible ids ids margin margin (1/2) other ∧
    value ids ids diagonal cost = -1/2 ∧ value ids ids other cost = 1/2 ∧
    ∀ x, Feasible ids ids margin margin (1/2) x → -1/2 ≤ value ids ids x cost := by
  have prices : Prices ids ids cost fee fee 0 := by
    constructor <;> simp only [ids, List.forall_mem_cons, List.not_mem_nil,
      false_implies, implies_true, and_true] <;> decide +kernel
  refine ⟨?_, ?_, by decide +kernel, by decide +kernel, ?_⟩
  · constructor <;> simp only [ids, List.forall_mem_cons, List.not_mem_nil,
      false_implies, implies_true, and_true] <;> decide +kernel
  · constructor <;> simp only [ids, List.forall_mem_cons, List.not_mem_nil,
      false_implies, implies_true, and_true] <;> decide +kernel
  · intro _ plan
    exact Rat.le_trans (show (-1/2 : Rat) ≤ lower ids ids margin margin (1/2) fee fee 0
      by decide +kernel) (certificate plan prices).1

end Example

#print axioms separable
#print axioms Example.signs

#print axioms certificate
#print axioms optimal
#print axioms glued
#print axioms extend
#print axioms commonGroup

end AlignmentAtHome.R014Transport
