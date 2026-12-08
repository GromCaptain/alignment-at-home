-- SPDX-License-Identifier: Apache-2.0
/- R013 r1. See results/R013-audit-disclosure/formal.md for the bridge to
   the ledger, coverage and the parts of the construction proved on paper. -/
namespace AlignmentAtHome.R013

/-- On the all-valid path, public observations split mass. A decision node
    gives the integer mass checked now, with all remaining information in
    the continuation. At the end take the outside option. -/
inductive Tree where
  | done (weight : Nat)
  | see (left right : Tree)
  | move (checked : Nat) (later : Tree)

def mass : Tree → Nat
  | .done w => w
  | .see l r => mass l + mass r
  | .move _ t => mass t

/-- Scale safety by n and by the unnormalized mass. The outside option is k/n.
    Real ledger trees have checked ≤ mass and 0 ≤ k ≤ n, n > 0. -/
inductive Possible (n k : Nat) : Tree → Nat → Prop where
  | done (w) : Possible n k (.done w) (k*w)
  | see {l r a b} : Possible n k l a → Possible n k r b →
      Possible n k (.see l r) (a+b)
  | stop (c t) : Possible n k (.move c t) (n*c)
  | wait {t a} (c) : Possible n k t a → Possible n k (.move c t) a

def value (n k : Nat) : Tree → Nat
  | .done w => k*w
  | .see l r => value n k l + value n k r
  | .move c t => min (n*c) (value n k t)

theorem attainable (n k : Nat) (t : Tree) : Possible n k t (value n k t) := by
  induction t with
  | done w => exact .done w
  | see _ _ ih jh => exact .see ih jh
  | move c t ih =>
    simp only [value]
    by_cases h : n*c ≤ value n k t
    · rw [Nat.min_eq_left h]
      exact .stop c t
    · rw [Nat.min_eq_right (by omega)]
      exact .wait c ih

theorem lower {n k t a} (h : Possible n k t a) : value n k t ≤ a := by
  induction h <;> simp only [value] <;> omega

def covered (n k : Nat) : Tree → Prop
  | .done _ => True
  | .see l r => covered n k l ∧ covered n k r
  | .move c t => k * mass t ≤ n*c ∧ covered n k t

theorem outside_test (n k : Nat) (t : Tree) :
    value n k t ≤ k * mass t ∧
    (value n k t = k * mass t ↔ covered n k t) := by
  induction t with
  | done w => simp [value, mass, covered]
  | see l r ih jh =>
    simp only [value, mass, covered, Nat.mul_add, ← ih.2, ← jh.2]
    omega
  | move c t ih =>
    simp only [value, mass, covered, ← ih.2]
    omega

theorem all_policies (n k : Nat) (t : Tree) :
    (∀ a, Possible n k t a → k * mass t ≤ a) ↔ covered n k t := by
  obtain ⟨le, iff⟩ := outside_test n k t
  constructor
  · intro h
    exact iff.mp (Nat.le_antisymm le (h _ (attainable n k t)))
  · intro h a ha
    rw [← iff.mpr h]
    exact lower ha

/- Quantitative obstruction. Let t*k = n*b + m and n*(b+1) = h*k + d,
   where h = t + lag < n. The proposer gives early slots weight d each
   and late slots weight n each. For the late part, use a uniform slot of
   block two instead when the observed first-t count is at most b. -/

def score (n k h b d u v : Nat) : Nat :=
  d*u + if u ≤ b then (n-h)*k else n*(k-v)

/-- Pointwise in the whole first schedule. u and v are its counts at t and h.
    The second schedule only needs to have exactly k checks. The numerator
    bound is independent of either draw and the scaled gap is d*m. -/
theorem early_release (n k t h b m d u v : Nat)
    (ht : t*k = n*b + m) (hh : h*k + d = n*(b+1))
    (endCut : h ≤ n) (small : d ≤ n) (hu : u ≤ v) (hv : v ≤ k) :
    n * score n k h b d u v + d*m ≤ k * (d*t + n*(n-h)) := by
  have bound : score n k h b d u v ≤ d*b + (n-h)*k := by
    unfold score
    split
    next le => exact Nat.add_le_add_right (Nat.mul_le_mul_left d le) _
    next gt =>
      have a : u = b+1+(u-(b+1)) := by omega
      have f := Nat.mul_le_mul_right (u-(b+1)) small
      have g := Nat.mul_le_mul_left n hu
      have i : d*u = d*b + d + d*(u-(b+1)) := by
        conv => lhs; rw [a, Nat.mul_add, Nat.mul_add, Nat.mul_one]
      have j : n*u = n*(b+1) + n*(u-(b+1)) := by
        conv => lhs; rw [a, Nat.mul_add]
      have l : n*(k-v) + n*v = n*k := by
        rw [← Nat.mul_add, Nat.sub_add_cancel hv]
      have z : (n-h)*k + h*k = n*k := by
        rw [← Nat.add_mul, Nat.sub_add_cancel endCut]
      omega
  have ident : n * (d*b + (n-h)*k) + d*m = k * (d*t + n*(n-h)) := by
    have := congrArg (fun x => d*x) ht
    grind
  rw [← ident]
  exact Nat.add_le_add_right (Nat.mul_le_mul_left n bound) _

/- Local step of the attaining sampler. In the previous segment a uniform
   draw was compared with a and then with 1-p+r. Given the first result,
   q is the conditional probability of passing the latter comparison.
   Use threshold r/q after a pass and zero otherwise. -/

private theorem mul_cancel_le {x y b : Rat} (pos : 0 < b)
    (h : x*b ≤ y*b) : x ≤ y := by
  apply Classical.byContradiction
  intro no
  have u : 0 < x-y := by grind
  have := Rat.mul_pos u pos
  grind

/-- Both possible conditional probabilities yield an admissible next
    threshold. Its conditional mean after gating on the peak is r. -/
theorem wrap_step (p a r q : Rat)
    (hp : 0 < p) (half : p+p ≤ 1) (ap : a ≤ p)
    (hr : 0 < r) (rp : r < p)
    (posterior : q = 1 ∨ q*(1-a) = 1-p+r-a) :
    0 < q ∧ q ≤ 1 ∧ 0 < r/q ∧ r/q ≤ p ∧ (r/q)*q = r := by
  have gap : 0 < 1-a := by grind
  have cal : r ≤ p*q ∧ q ≤ 1 := by
    cases posterior with
    | inl h => subst q; grind
    | inr h =>
      have u : 0 ≤ 1-p-a := by grind
      have v : 0 ≤ p-r := by grind
      have prod := Rat.mul_le_mul_of_nonneg_right v u
      have eq := congrArg (fun x => p*x) h
      constructor
      · apply mul_cancel_le gap
        grind
      · apply mul_cancel_le gap
        grind
  have pos : 0 < q := by
    apply Classical.byContradiction
    intro no
    have u : q ≤ 0 := by grind
    have := Rat.mul_le_mul_of_nonneg_left u (by grind : 0 ≤ p)
    grind
  have exactMean : (r/q)*q = r := Rat.div_mul_cancel (by grind)
  have bounded : r/q ≤ p := mul_cancel_le pos (by rw [exactMean]; exact cal.1)
  have positive : 0 < r/q := by
    apply Classical.byContradiction
    intro no
    have u : r/q ≤ 0 := by grind
    have := Rat.mul_le_mul_of_nonneg_right u (by grind : 0 ≤ q)
    grind
  exact ⟨pos, cal.2, positive, bounded, exactMean⟩

/- The immediate game used in the finite-horizon group guarantee.
   u counts remaining checks, v remaining unchecked positions. The outside
   safety is a/b. Integer path weights implement a preselected schedule. -/

def weight (a b : Nat) : Nat → Nat → Nat
  | 0, v => a^v
  | u+1, 0 => b * weight a b u 0
  | u+1, v+1 => a * (weight a b u (v+1) + weight a b (u+1) v)
termination_by u v => u+v

def target (a b : Nat) : Nat → Nat → Nat
  | 0, 0 => a
  | 0, _+1 => 0
  | u+1, v => b * a * weight a b u v

private theorem balance (a b u v : Nat) :
    target a b u (v+1) + target a b (u+1) v = b * weight a b u (v+1) := by
  cases u with
  | zero =>
    rw [target, target, weight, weight, Nat.pow_succ]
    grind
  | succ u =>
    rw [target, target, show weight a b (u+1) (v+1) =
        a * (weight a b u (v+1) + weight a b (u+1) v) by rw [weight]]
    grind

/-- At a split, the checked branch comes first. The current decision is
    made before the split is seen. s is a common multiplier of path weights. -/
def book (a b : Nat) : Nat → Nat → Nat → Tree
  | 0, 0, s => .done s
  | 0, v+1, s => .move 0 (book a b 0 v (s*a))
  | u+1, 0, s => .move (s * weight a b (u+1) 0) (book a b u 0 (s*b))
  | u+1, v+1, s => .move (s*a * weight a b u (v+1))
      (.see (book a b u (v+1) (s*a)) (book a b (u+1) v (s*a)))
termination_by u v _ => u+v

/-- The selected schedule has the claimed mass, and its minimum over
    all stopping policies equals the target. For a,b,s positive the
    corresponding safety probability is target / (b * weight). -/
theorem book_value (a b : Nat) (ab : a ≤ b) (u v s : Nat) :
    mass (book a b u v s) = s * weight a b u v ∧
    value b a (book a b u v s) = s * target a b u v := by
  match u,v with
  | 0, 0 => simp [book, weight, mass, value, target, Nat.mul_comm]
  | 0, v+1 =>
    have ih := book_value a b ab 0 v (s*a)
    rw [book, mass, value, ih.1, weight, weight, target, Nat.pow_succ]
    simp only [Nat.mul_zero, Nat.zero_min]
    grind
  | u+1, 0 =>
    have ih := book_value a b ab u 0 (s*b)
    have full : target a b u 0 = a * weight a b u 0 := by
      cases u <;> rw [target, weight] <;> grind
    rw [book, mass, value, ih.1, ih.2, full, weight, target]
    have le := Nat.mul_le_mul_right (s * (b * weight a b u 0)) ab
    have h : s*b * (a * weight a b u 0) ≤ b * (s * (b * weight a b u 0)) := by
      rw [show s*b * (a * weight a b u 0) = a * (s * (b * weight a b u 0)) by grind]
      exact le
    rw [Nat.min_eq_right h]
    grind
  | u+1, v+1 =>
    have left := book_value a b ab u (v+1) (s*a)
    have right := book_value a b ab (u+1) v (s*a)
    rw [book, mass, mass, value, value, left.1, right.1, left.2, right.2,
        show weight a b (u+1) (v+1) =
          a * (weight a b u (v+1) + weight a b (u+1) v) by rw [weight],
        show target a b (u+1) (v+1) = b*a * weight a b u (v+1) from rfl,
        ← Nat.mul_add (s*a) (target a b u (v+1)), balance]
    rw [show s*a * (b * weight a b u (v+1)) = b * (s*a * weight a b u (v+1)) by grind,
        Nat.min_self]
    grind
termination_by u+v

#print axioms book_value
#print axioms attainable
#print axioms lower
#print axioms outside_test
#print axioms all_policies
#print axioms early_release
#print axioms wrap_step

end AlignmentAtHome.R013
