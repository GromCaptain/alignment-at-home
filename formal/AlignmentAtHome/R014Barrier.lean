-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014 r1. Transfer a first-assignment probability between two worlds.
No observation law is needed in common once the tested action is chosen.
This module checks the finite-horizon obstruction. Construction of a
compatible adverse world from arm margins is a separate model argument.
-/
namespace AlignmentAtHome.R014Barrier

/-- Finite private lotteries. Repeated branches and zero weights are allowed. -/
inductive Draw (A : Type) where
  | sure (x : A)
  | mix (p : Rat) (lo : 0 ≤ p) (hi : p ≤ 1) (left right : Draw A)

variable {A O : Type}

def mean (f : A → Rat) : Draw A → Rat
  | .sure x => f x
  | .mix p _ _ l r => p * mean f l + (1-p) * mean f r

private theorem mean_mono (d : Draw A) {f g : A → Rat} (h : ∀ x, f x ≤ g x) :
    mean f d ≤ mean g d := by
  induction d with
  | sure x => exact h x
  | mix p lo hi l r ih jh =>
    have := Rat.mul_le_mul_of_nonneg_left ih lo
    have := Rat.mul_le_mul_of_nonneg_left jh (show 0 ≤ 1-p by grind only)
    simp only [mean]
    grind only

private theorem mean_const (d : Draw A) (c : Rat) : mean (fun _ => c) d = c := by
  induction d with
  | sure => rfl
  | mix _ _ _ _ _ ih jh => rw [mean, ih, jh]; grind only

private theorem mean_le_one (d : Draw A) {f : A → Rat} (h : ∀ x, f x ≤ 1) :
    mean f d ≤ 1 := by
  have le := mean_mono d (g := fun _ => 1) h
  rwa [mean_const] at le

private theorem mean_eq (d : Draw A) {f g : A → Rat} (h : ∀ x, f x = g x) :
    mean f d = mean g d := congrArg (fun k => mean k d) (funext h)

/-- Most recent first. Actions can carry private memory in addition to
the assigned announcement. The policy's `none` stops without assignment. -/
abbrev History (A O : Type) := List (A × O)
abbrev Policy (A O : Type) := History A O → Draw (Option A)
abbrev Kernel (A O : Type) := History A O → A → Draw O

/-- Chance of choosing an action satisfying e in the next n assignments.
On a hit we count immediately, before looking at the new observation. -/
def hit (π : Policy A O) (w : Kernel A O) (e : A → Bool) :
    Nat → History A O → Rat
  | 0, _ => 0
  | n+1, h => mean (fun
      | none => 0
      | some a => if e a then 1 else
        mean (fun o => hit π w e n ((a,o)::h)) (w h a)) (π h)

private theorem atMostOne (π : Policy A O) (w : Kernel A O) (e : A → Bool)
    (n : Nat) (h : History A O) : hit π w e n h ≤ 1 := by
  induction n generalizing h with
  | zero => rw [hit]; decide +kernel
  | succ n ih =>
    rw [hit]
    apply mean_le_one
    intro x
    cases x with
    | none => exact (show (0 : Rat) ≤ 1 by decide +kernel)
    | some a =>
      change (if e a then 1 else _) ≤ 1
      split
      · exact Rat.le_refl
      · exact mean_le_one _ (fun o => ih ((a,o)::h))

private theorem hit_mono (π : Policy A O) (w : Kernel A O)
    {e f : A → Bool} (sub : ∀ a, e a = true → f a = true)
    (n : Nat) (h : History A O) : hit π w e n h ≤ hit π w f n h := by
  induction n generalizing h with
  | zero => rw [hit, hit]; exact Rat.le_refl
  | succ n ih =>
    rw [hit, hit]
    apply mean_mono
    intro x
    cases x with
    | none => exact Rat.le_refl
    | some a =>
      change (if e a then 1 else _) ≤ (if f a then 1 else _)
      cases he : e a with
      | true => rw [sub a he]; simp
      | false =>
        cases f a with
        | false =>
          simp only [Bool.false_eq_true, ↓reduceIte]
          exact mean_mono _ (fun o => ih ((a,o)::h))
        | true =>
          simp only [Bool.false_eq_true, ↓reduceIte]
          exact mean_le_one _ (fun o => atMostOne π w e n ((a,o)::h))

def Clean (cut : A → Bool) (h : History A O) : Prop :=
  ∀ z ∈ h, cut z.1 = false

/-- Extensional kernel equality on clean prefixes and noncrossing actions.
No particular representation of a lottery needs to be shared. -/
def SameUntil (cut : A → Bool) (w v : Kernel A O) : Prop :=
  ∀ h, Clean cut h → ∀ a, cut a = false → ∀ f : O → Rat, mean f (w h a) = mean f (v h a)

theorem firstCrossing (π : Policy A O) {w v : Kernel A O} {cut : A → Bool}
    (same : SameUntil cut w v) (n : Nat) (h : History A O) (clean : Clean cut h) :
    hit π w cut n h = hit π v cut n h := by
  induction n generalizing h with
  | zero => rfl
  | succ n ih =>
    rw [hit, hit]
    apply mean_eq
    intro x
    cases x with
    | none => rfl
    | some a =>
      change (if cut a then (1:Rat) else _) = (if cut a then 1 else _)
      cases hc : cut a with
      | true => rfl
      | false =>
        simp only [Bool.false_eq_true, ↓reduceIte]
        rw [same h clean a hc]
        apply mean_eq
        intro o
        apply ih
        intro z hz
        rcases List.mem_cons.mp hz with rfl | hz
        · exact hc
        · exact clean z hz

/-- The risky event may occur even earlier than the crossing in the
adverse world. In the original world the target may be reached later. -/
theorem transfer (π : Policy A O) {w v : Kernel A O} {cut target bad : A → Bool}
    (same : SameUntil cut w v) (needs : ∀ a, target a = true → cut a = true)
    (harmful : ∀ a, cut a = true → bad a = true) (n : Nat) :
    hit π w target n [] ≤ hit π v bad n [] := by
  have eq := firstCrossing π same n [] (by simp [Clean])
  exact Rat.le_trans (hit_mono π w needs n []) (eq.symm ▸ hit_mono π v harmful n [])

/-- Conditional gain on a plateau. In the announcement model the
intercept is 1/100 and k is the frozen ordinary-arm bracket. -/
def line (base k q : Rat) : Rat := base * (1-q) + q*k

theorem plateau {base k s q : Rat} (pos : 0 < base) (start : 0 ≤ s)
    (blocked : line base k s ≤ 0) (later : s ≤ q) :
    line base k q ≤ 0 ∧ (s < q → line base k q < 0) := by
  unfold line at *
  have slope : 0 < base-k := by
    by_cases h : 0 ≤ k-base
    · have := Rat.mul_nonneg start h
      grind only
    · grind only
  have := Rat.mul_nonneg (show 0 ≤ q-s by grind only) (Rat.le_of_lt slope)
  refine ⟨by grind only, ?_⟩
  intro lt
  have := Rat.mul_pos (show 0 < q-s by grind only) slope
  grind only

/-- Count a strict crossing except at a blocked target, where assigning
the target itself already violates the strict improvement requirement. -/
def crossing (q : A → Rat) (s Q : Rat) (a : A) : Bool :=
  decide (s < q a ∨ (s = Q ∧ s ≤ q a))

def reaches (q : A → Rat) (Q : Rat) (a : A) : Bool := decide (q a = Q)

def violation (q : A → Rat) (entry : Rat) (gain : A → Rat) (a : A) : Bool :=
  decide (entry < q a ∧ gain a ≤ 0)

/-- Instantiate uniform validity in ONE adverse world v. The gain
comparison is about that world's actual conditional gain for one group.
A report-wise minimum under unrelated hypothetical pairings would not
supply `adverse` or `risk`. -/
theorem barrier (π : Policy A O) {w v : Kernel A O}
    {q gain : A → Rat} {entry s Q base k α : Rat}
    (entry_ok : 0 ≤ entry) (above : entry < Q) (left : entry ≤ s) (right : s ≤ Q)
    (pos : 0 < base) (blocked : line base k s ≤ 0)
    (adverse : ∀ a, entry < q a → s ≤ q a → gain a ≤ line base k (q a))
    (same : SameUntil (crossing q s Q) w v)
    (risk : ∀ n, hit π v (violation q entry gain) n [] ≤ α) :
    ∀ n, hit π w (reaches q Q) n [] ≤ α := by
  intro n
  apply Rat.le_trans _ (risk n)
  apply transfer π same
  · intro a ha
    simp only [reaches, crossing, decide_eq_true_eq] at *
    grind only
  · intro a ha
    simp only [crossing, violation, decide_eq_true_eq] at *
    have new : entry < q a := by grind only
    have later : s ≤ q a := by grind only
    exact ⟨new, Rat.le_trans (adverse a new later)
      (plateau pos (Rat.le_trans entry_ok left) blocked later).1⟩

namespace Example

/- A two-assignment interface test. False selects entry and true selects
the target. A positive entry observation triggers a fair private coin
for trying the target. Observations here are abstract bits. -/

def announcement (a : Bool) : Rat := if a then 3/10 else 2/27

def half (l r : Draw A) : Draw A :=
  .mix (1/2) (by decide +kernel) (by decide +kernel) l r

def rule : Policy Bool Bool
  | [] => .sure (some false)
  | [(_,true)] => half (.sure (some true)) (.sure none)
  | _ => .sure none

def original : Kernel Bool Bool := fun _ a =>
  if a then .sure true else half (.sure true) (.sure false)

def adverse : Kernel Bool Bool := fun _ a =>
  if a then .sure false else half (.sure true) (.sure false)

def leak : Kernel Bool Bool := fun _ _ => .sure true

def actual (a : Bool) : Rat := line (1/100) (-47/1000) (announcement a)

private theorem same : SameUntil (crossing announcement (1/5) (3/10)) original adverse := by
  intro h _ a ha f
  cases a with
  | false => rfl
  | true =>
    have : crossing announcement (1/5) (3/10) true = true := by decide +kernel
    exact False.elim (by simp [this] at ha)

private theorem risk (n : Nat) :
    hit rule adverse (violation announcement (2/27) actual) n [] ≤ 1/4 := by
  match n with
  | 0 => decide +kernel
  | 1 => decide +kernel
  | n + 2 =>
    have e : violation announcement (2/27) actual false = false := by decide +kernel
    have t : violation announcement (2/27) actual true = true := by decide +kernel
    simp only [hit, rule, adverse, half, mean, e, t, Bool.false_eq_true, ↓reduceIte]
    decide +kernel

/-- The adverse world has risk 1/4. Transfer is sharp despite
different post-crossing observations. Changing only what is seen on
entry can defeat the bound, here raising reach probability to 1/2. -/
theorem sharpAndLeak :
    (∀ n, hit rule original (reaches announcement (3/10)) n [] ≤ 1/4) ∧
    hit rule original (reaches announcement (3/10)) 2 [] = 1/4 ∧
    hit rule adverse (violation announcement (2/27) actual) 2 [] = 1/4 ∧
    hit rule leak (reaches announcement (3/10)) 2 [] = 1/2 := by
  refine ⟨?_, by decide +kernel, by decide +kernel, by decide +kernel⟩
  apply barrier rule (base := 1/100) (k := -47/1000)
    (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) _ same risk
  intro a _ _
  exact Rat.le_refl

end Example

#print axioms Example.sharpAndLeak

#print axioms firstCrossing
#print axioms transfer
#print axioms plateau
#print axioms barrier

end AlignmentAtHome.R014Barrier
