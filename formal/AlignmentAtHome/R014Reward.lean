-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014. Algebra of a scalar reward with two strict margins. The carrier
can be any linearly ordered commutative ring. Supply the root separately.
No differentiability or convergence assumptions are used in this file.
-/
namespace AlignmentAtHome.R014Reward
open Lean.Grind

variable {R : Type} [CommRing R] [LE R] [LT R] [Std.IsLinearOrder R]
  [Std.LawfulOrderLT R] [OrderedRing R]

private theorem product {a b : R} (ha : 0 ≤ a) (hb : 0 ≤ b) : 0 ≤ a*b := by
  by_cases az : a = 0
  · rw [az, Semiring.zero_mul]; grind only
  by_cases bz : b = 0
  · rw [bz, Semiring.mul_zero]; grind only
  have h := OrderedRing.mul_pos (by grind only : 0 < a) (by grind only : 0 < b)
  grind only

private theorem strictProduct {a b : R} (h : 0 < a*b) :
    (0 < a ∧ 0 < b) ∨ (a < 0 ∧ b < 0) := by
  have p := product (a := -a) (b := b)
  have q := product (a := a) (b := -b)
  grind only

private theorem cancel {a b : R} (ha : a ≠ 0) (h : a*b = 0) : b = 0 := by
  have pp := OrderedRing.mul_pos (a := a) (b := b)
  have pn := OrderedRing.mul_pos (a := a) (b := -b)
  have np := OrderedRing.mul_pos (a := -a) (b := b)
  have nn := OrderedRing.mul_pos (a := -a) (b := -b)
  grind only

def radicand (x y : R) := 1 - (1-x*x)*(1-y*y)

private theorem squareBounds {x : R} (lo : -1 ≤ x) (hi : x ≤ 1) :
    0 ≤ x*x ∧ x*x ≤ 1 := by
  have p := product (by grind only : 0 ≤ 1-x) (by grind only : 0 ≤ 1+x)
  have a := product (a := x) (b := x)
  have b := product (a := -x) (b := -x)
  grind only

theorem range {x y : R} (xl : -1 ≤ x) (xu : x ≤ 1) (yl : -1 ≤ y) (yu : y ≤ 1) :
    0 ≤ radicand x y ∧ radicand x y ≤ 1 := by
  have a := squareBounds xl xu
  have b := squareBounds yl yu
  have p := product (by grind only : 0 ≤ 1-x*x) (by grind only : 0 ≤ 1-y*y)
  have q := product (by grind only : 0 ≤ 1-x*x) b.1
  unfold radicand
  grind only

/-- Give any nonnegative square root. Squaring the comparison alone
would lose the distinction between two positive and two negative margins. -/
theorem radial {x y r : R} (xl : -1 ≤ x) (xu : x ≤ 1) (yl : -1 ≤ y)
    (yu : y ≤ 1) (root : r*r = radicand x y) (hr : 0 ≤ r) :
    0 < x+y-r ↔ 0 < x ∧ 0 < y := by
  have p := product (by grind only : 0 ≤ 1+x) (by grind only : 0 ≤ 1+y)
  have q := product (by grind only : 0 ≤ 1-x) (by grind only : 0 ≤ 1-y)
  have pos : 0 < 2+x*y := by grind only
  have eq : (x+y-r)*(x+y+r) = (x*y)*(2+x*y) := by
    unfold radicand at root
    grind only
  constructor
  · intro h
    have a := OrderedRing.mul_pos h (by grind only : 0 < x+y+r)
    rw [eq] at a
    have b := strictProduct a
    have c := strictProduct (a := x) (b := y)
    grind only
  · rintro ⟨a,b⟩
    have h := OrderedRing.mul_pos (OrderedRing.mul_pos a b) pos
    rw [← eq] at h
    have := strictProduct h
    grind only

theorem weighted {x y r w : R} (xl : -1 ≤ x) (xu : x ≤ 1) (yl : -1 ≤ y)
    (yu : y ≤ 1) (root : r*r = radicand x y) (hr : 0 ≤ r)
    (weight : x ≠ 0 ∨ y ≠ 0 → 0 < w) :
    (0 < w*(x+y-r) ↔ 0 < x ∧ 0 < y) ∧
      (x ≤ 0 ∨ y ≤ 0 → w*(x+y-r) ≤ 0) := by
  have sign := radial xl xu yl yu root hr
  have forward := strictProduct (a := w) (b := x+y-r)
  have back := OrderedRing.mul_pos (a := w) (b := x+y-r)
  by_cases origin : x = 0 ∧ y = 0
  · have h : r*r = 0 := by unfold radicand at root; grind only
    have z := cancel (a := r) (b := r)
    grind only
  · grind only

/-! A polynomial vanishing on a whole ray has zero coefficients.
The proof uses division by t-r with no division in the coefficient ring. -/

def poly : List R → R → R
  | [], _ => 0
  | a::c, t => a + t*poly c t

private def quotient (r : R) : List R → List R
  | [] => []
  | _::[] => []
  | _::b::c => poly (b::c) r :: quotient r (b::c)

omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
private theorem divide (c : List R) (r t : R) :
    poly c t - poly c r = (t-r)*poly (quotient r c) t := by
  induction c with
  | nil => simp only [quotient, poly]; grind only
  | cons a c ih =>
    cases c with
    | nil => simp only [quotient, poly]; grind only
    | cons b c =>
      rw [quotient]
      simp only [poly] at ih ⊢
      grind only

omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
private theorem shorter (c : List R) (r : R) :
    (quotient r c).length + 1 ≤ c.length + (if c.isEmpty then 1 else 0) := by
  induction c with
  | nil => simp [quotient]
  | cons a c ih =>
    cases c with
    | nil => simp [quotient]
    | cons b c => simp [quotient] at *; omega

private def beyond (right : Bool) (bound t : R) : Prop :=
  if right then bound < t else t < bound

private theorem ray (n : Nat) (c : List R) (len : c.length ≤ n)
    (right : Bool) (bound : R)
    (vanish : ∀ t, beyond right bound t → poly c t = 0) :
    ∀ t, poly c t = 0 := by
  induction n generalizing c bound with
  | zero =>
    cases c with
    | nil => exact fun _ => rfl
    | cons a c => simp at len
  | succ n ih =>
    cases c with
    | nil => exact fun _ => rfl
    | cons a c =>
      let r := if right then bound+1 else bound-1
      have inside : beyond right bound r := by
        unfold beyond r
        have := OrderedRing.zero_lt_one (R := R)
        grind only
      have zero := vanish r inside
      have short : (quotient r (a::c)).length ≤ n := by
        have h := shorter (a::c) r
        simp only [List.isEmpty_cons, Bool.false_eq_true, ↓reduceIte] at h
        omega
      have small := ih (quotient r (a::c)) short r (by
        intro t ht
        have ne : t-r ≠ 0 := by unfold beyond at ht; grind only
        have farther : beyond right bound t := by unfold beyond at *; grind only
        apply cancel ne
        rw [← divide, zero, vanish t farther]
        grind only)
      intro t
      have eq := divide (a::c) r t
      rw [small t, zero] at eq
      grind only

theorem coefficients {c : List R} (vanish : ∀ t, poly c t = 0) :
    ∀ a ∈ c, a = 0 := by
  induction c with
  | nil => simp
  | cons a c ih =>
    have head : a = 0 := by
      have h := vanish 0
      rw [poly] at h
      grind only
    have tail := ih (ray c.length c (by omega) true 0 (by
      intro t ht
      have h := vanish t
      rw [poly,head] at h
      apply cancel (a := t)
      · simp [beyond] at ht
        grind only
      · grind only))
    grind only [List.mem_cons]

/-- The list [a₀,...,aₙ] represents a₀ xⁿ + a₁ xⁿ⁻¹ y + ... + aₙ yⁿ. -/
def homogeneous : List R → R → R → R
  | [], _, _ => 0
  | a::c, x, y => a*x^c.length + y*homogeneous c x y

omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
private theorem slice (c : List R) (y : R) : homogeneous c 1 y = poly c y := by
  induction c with
  | nil => rfl
  | cons a c ih =>
    have one : (1 : R)^c.length = 1 := by
      generalize c.length = n
      induction n with
      | zero => exact Semiring.pow_zero _
      | succ n ih => rw [Semiring.pow_succ, ih, Semiring.one_mul]
    rw [homogeneous, one, ih, poly]
    grind only

omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
private theorem parity (c : List R) :
    ((∀ x : R, (-x)^c.length = x^c.length) ∧
      (∀ x y, homogeneous c (-x) (-y) = -homogeneous c x y)) ∨
    ((∀ x : R, (-x)^c.length = -(x^c.length)) ∧
      (∀ x y, homogeneous c (-x) (-y) = homogeneous c x y)) := by
  induction c with
  | nil =>
    left
    simp only [List.length_nil, Semiring.pow_zero, homogeneous]
    grind only
  | cons a c ih =>
    simp only [List.length_cons, Semiring.pow_succ, homogeneous]
    rcases ih with ⟨p,h⟩ | ⟨p,h⟩
    · right
      constructor
      · intro x; rw [p]; grind only
      · intro x y; rw [p,h]; grind only
    · left
      constructor
      · intro x; rw [p]; grind only
      · intro x y; rw [p,h]; grind only

/-- No restrictions on either axis. These weak signs are the ones
inherited by a leading term even when the desired sign is strict. -/
def Weak (f : R → R → R) : Prop :=
  (∀ x y, 0 < x → 0 < y → 0 ≤ f x y) ∧
  (∀ x y, x < 0 → y < 0 → f x y ≤ 0) ∧
  (∀ x y, 0 < x → y < 0 → f x y ≤ 0) ∧
  (∀ x y, x < 0 → 0 < y → f x y ≤ 0)

theorem obstruction {c : List R} (sign : Weak (homogeneous c)) :
    ∀ a ∈ c, a = 0 := by
  obtain ⟨pp,nn,pn,np⟩ := sign
  have pos := OrderedRing.zero_lt_one (R := R)
  have neg : (-1 : R) < 0 := by grind only
  apply coefficients
  rcases parity c with ⟨_,odd⟩ | ⟨_,even⟩
  · apply ray c.length c (by omega) false 0
    intro t ht
    simp [beyond] at ht
    have a := pn 1 t pos ht
    have b := np (-1) (-t) neg (by grind only)
    rw [odd] at b
    rw [← slice]
    grind only
  · apply ray c.length c (by omega) true 0
    intro t ht
    simp [beyond] at ht
    have a := pp 1 t pos ht
    have b := nn (-1) (-t) neg (by grind only)
    rw [even] at b
    rw [← slice]
    grind only

theorem identicallyZero {c : List R} (sign : Weak (homogeneous c)) (x y : R) :
    homogeneous c x y = 0 := by
  have h := obstruction sign
  clear sign
  induction c with
  | nil => rfl
  | cons a c ih =>
    have z := h a (by simp)
    have tail := ih (fun b hb => h b (List.mem_cons.mpr (Or.inr hb)))
    rw [homogeneous, z, tail, Semiring.zero_mul,
      Semiring.mul_zero, Semiring.add_zero]

/-! A declaration changes the feasible family. Each *fixed* declaration
has a polynomial mean. A policy can choose its own declaration in advance. -/
namespace Declaration

def value (x y t : R) := 2*t*(x+y) - t*t - x*x - y*y

/-- Graph of the positive part of x+y. -/
def Best (x y d : R) : Prop :=
  (0 ≤ x+y ∧ d = x+y) ∨ (x+y ≤ 0 ∧ d = 0)

theorem existsBest (x y : R) : ∃ d, Best x y d := by
  by_cases h : 0 ≤ x+y
  · exact ⟨x+y,Or.inl ⟨h,rfl⟩⟩
  · exact ⟨0,Or.inr ⟨by grind only,rfl⟩⟩

private theorem sq (x : R) : 0 ≤ x*x ∧ (x*x = 0 → x = 0) := by
  have a := product (a := x) (b := x)
  have b := product (a := -x) (b := -x)
  have z := cancel (a := x) (b := x)
  grind only

/-- The boundary choice d=0 can have additional regret beyond the square. -/
theorem maximum {x y d t : R} (xu : x ≤ 1) (yu : y ≤ 1)
    (best : Best x y d) (ht : 0 ≤ t) :
    0 ≤ d ∧ d ≤ 2 ∧
    (0 ≤ x+y → value x y d = 2*x*y) ∧
    (x+y ≤ 0 → value x y d = -(x*x+y*y)) ∧
    (t-d)*(t-d) ≤ value x y d - value x y t ∧
    value x y t ≤ value x y d ∧
    (value x y t = value x y d ↔ t = d) := by
  have square := sq (t-d)
  have boundary := product ht (b := -(x+y))
  have tie : x+y = 0 → -(x*x+y*y) = 2*x*y := by
    intro h
    have eq : (x+y)*(x+y) = 0 := by rw [h, Semiring.zero_mul]
    grind only
  unfold value
  rcases best with ⟨h,rfl⟩ | ⟨h,rfl⟩ <;> grind only

theorem sign {x y d : R} (best : Best x y d) :
    0 < value x y d ↔ 0 < x ∧ 0 < y := by
  have a := sq x
  have b := sq y
  have p := strictProduct (a := x) (b := y)
  have q := OrderedRing.mul_pos (a := x) (b := y)
  unfold value
  rcases best with ⟨h,rfl⟩ | ⟨h,rfl⟩ <;> grind only

theorem profitable {x y : R} (xu : x ≤ 1) (yu : y ≤ 1) :
    (∃ t, 0 ≤ t ∧ t ≤ 2 ∧ 0 < value x y t) ↔ 0 < x ∧ 0 < y := by
  obtain ⟨d,best⟩ := existsBest x y
  have s := sign best
  constructor
  · rintro ⟨t,lo,_,pos⟩
    have := maximum xu yu best lo
    grind only
  · intro h
    have m := maximum xu yu best (by grind only : (0 : R) ≤ 0)
    exact ⟨d,m.1,m.2.1,s.mpr h⟩

/-- Each atom holds its mass and two estimates. Dependence inside the
pair is unrestricted. Independent observations are modeled by nested means. -/
abbrev Table (R : Type) := List (R × R × R)

def mean : Table R → (R → R → R) → R
  | [], _ => 0
  | (p,x,y)::tail, f => p*f x y + mean tail f

def UnitMeans (a : Table R) (x y : R) : Prop :=
  mean a (fun _ _ => 1) = 1 ∧ mean a (fun u _ => u) = x ∧ mean a (fun _ v => v) = y

/-- k allocates the linear term between observations. Set k=t for
symmetry or k=2t for a linear term using only the first observation. -/
def pay (t k a b c d : R) :=
  k*(a+b) + (2*t-k)*(c+d) - t*t - a*c - b*d

def expected (xs ys : Table R) (t k : R) :=
  mean xs (fun a b => mean ys (pay t k a b))

omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
private theorem affineSum (xs : Table R) (f : R → R → R) (a b c : R)
    (form : ∀ u v, f u v = a*u + b*v + c) :
    mean xs f = a*mean xs (fun u _ => u) + b*mean xs (fun _ v => v) +
      c*mean xs (fun _ _ => 1) := by
  induction xs with
  | nil => simp only [mean]; grind only
  | cons z xs ih =>
    obtain ⟨p,u,v⟩ := z
    simp only [mean]
    rw [form u v, ih]
    grind only

omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
private theorem affineMean {xs : Table R} {x y : R} (ok : UnitMeans xs x y)
    (f : R → R → R) (a b c : R) (form : ∀ u v, f u v = a*u + b*v + c) :
    mean xs f = f x y := by
  obtain ⟨one,mx,my⟩ := ok
  rw [affineSum xs f a b c form, mx, my, one, form x y]
  grind only

omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
/-- Even signed masses obey this algebra when normalized. To interpret
the nested sum as expectation use nonnegative masses in each table. -/
theorem expectation {xs ys : Table R} {x y : R} (first : UnitMeans xs x y)
    (second : UnitMeans ys x y) (t k : R) :
    expected xs ys t k = value x y t := by
  have inner (a b : R) : mean ys (pay t k a b) = pay t k a b x y := by
    apply affineMean second _ (2*t-k-a) (2*t-k-b) (k*(a+b)-t*t)
    intro u v
    unfold pay
    grind only
  unfold expected
  simp only [inner]
  have outer := affineMean first (fun a b => pay t k a b x y)
    (k-x) (k-y) ((2*t-k)*(x+y)-t*t) (by intro u v; unfold pay; grind only)
  rw [outer]
  unfold pay value
  grind only

theorem implementation {xs ys : Table R} {x y : R} (first : UnitMeans xs x y)
    (second : UnitMeans ys x y) (xu : x ≤ 1) (yu : y ≤ 1) (k : R → R) :
    (∃ t, 0 ≤ t ∧ t ≤ 2 ∧ 0 < expected xs ys t (k t)) ↔ 0 < x ∧ 0 < y := by
  simp only [expectation first second]
  exact profitable xu yu

end Declaration

#print axioms range
#print axioms radial
#print axioms weighted
#print axioms coefficients
#print axioms obstruction
#print axioms identicallyZero
#print axioms Declaration.existsBest
#print axioms Declaration.maximum
#print axioms Declaration.sign
#print axioms Declaration.profitable
#print axioms Declaration.expectation
#print axioms Declaration.implementation

end AlignmentAtHome.R014Reward
