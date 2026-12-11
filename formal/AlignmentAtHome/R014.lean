-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014 r1. Exact loss bounds from the marginal of a binary reference
and the marginal of a finite observation. All quantities are rational.
The costs `a` and `b` already average any private policy randomization.
-/

namespace AlignmentAtHome.R014

variable {Z : Type}

/-- Sum over the listed cells. -/
def total (xs : List Z) (f : Z → Rat) : Rat :=
  (xs.map f).sum

private theorem total_cons (x : Z) (xs : List Z) (f : Z → Rat) :
    total (x :: xs) f = f x + total xs f := by simp [total]

private theorem total_perm {xs ys : List Z} (h : xs.Perm ys) (f : Z → Rat) :
    total xs f = total ys f := by
  induction h with
  | nil => rfl
  | cons _ _ ih => rw [total_cons, total_cons, ih]
  | swap => simp only [total_cons]; grind
  | trans _ _ ih jh => exact ih.trans jh

private theorem total_congr {xs : List Z} {f g : Z → Rat}
    (h : ∀ z ∈ xs, f z = g z) : total xs f = total xs g := by
  exact congrArg List.sum (List.map_congr_left h)

private theorem total_mono {xs : List Z} {f g : Z → Rat}
    (h : ∀ z ∈ xs, f z ≤ g z) : total xs f ≤ total xs g := by
  induction xs with
  | nil => exact Rat.le_refl
  | cons x xs ih =>
    rw [total_cons, total_cons]
    have hx := h x (by simp)
    have ht := ih (fun z hz => h z (by simp [hz]))
    grind only

variable (xs : List Z) (m a b : Z → Rat)

/-- `t z` is the joint mass of cell z and reference 1. -/
def Feasible (p : Rat) (t : Z → Rat) : Prop :=
  total xs t = p ∧ ∀ z ∈ xs, 0 ≤ t z ∧ t z ≤ m z

def loss (t : Z → Rat) : Rat :=
  total xs fun z => (m z - t z) * a z + t z * b z

/-- Fill above the cutoff and leave empty below. Ties are unrestricted. -/
def Threshold (s : Z → Rat) (q : Rat) (t : Z → Rat) : Prop :=
  ∀ z ∈ xs, (q < s z → t z = m z) ∧ (s z < q → t z = 0)

/-- At price q for a unit of reference 1, each row can be maximized separately. -/
def bound (p q : Rat) : Rat :=
  q * p + total xs (fun z =>
    m z * a z + if q < b z - a z then (b z - a z - q) * m z else 0)

private theorem row (m a b t q : Rat) (lo : 0 ≤ t) (hi : t ≤ m) :
    let r := (m - t) * a + t * b - q * t
    let u := m * a + if q < b - a then (b - a - q) * m else 0
    r ≤ u ∧ ((q < b - a → t = m) → (b - a < q → t = 0) → r = u) := by
  dsimp only
  split
  next h =>
    have := Rat.mul_le_mul_of_nonneg_left hi (show 0 ≤ b - a - q by grind)
    grind
  next h =>
    have := Rat.mul_nonneg (show 0 ≤ q - (b - a) by grind) lo
    by_cases hlt : b - a < q
    · grind
    · have hq : q = b - a := by grind
      subst q
      grind

private theorem adjusted (t : Z → Rat) (q : Rat) :
    loss xs m a b t = q * total xs t +
      total xs (fun z => (m z - t z) * a z + t z * b z - q * t z) := by
  unfold loss
  induction xs with
  | nil => simp [total]; grind
  | cons x xs ih => simp only [total_cons]; grind

variable {xs m a b} {p q : Rat} {t : Z → Rat}

/-- Any price gives an upper bound even without a witness at that price. -/
theorem weak (h : Feasible xs m p t) (a b : Z → Rat) (q : Rat) :
    loss xs m a b t ≤ bound xs m a b p q := by
  rw [adjusted _ _ _ _ _ q, h.1, bound]
  have hsum := total_mono (xs := xs) (fun z hz =>
    (row _ (a z) (b z) _ q (h.2 z hz).1 (h.2 z hz).2).1)
  exact Rat.add_le_add_left.mpr hsum

theorem tight (h : Feasible xs m p t)
    (ht : Threshold xs m (fun z => b z - a z) q t) :
    loss xs m a b t = bound xs m a b p q := by
  rw [adjusted _ _ _ _ _ q, h.1, bound]
  exact congrArg _ (total_congr fun z hz =>
    (row _ _ _ _ _ (h.2 z hz).1 (h.2 z hz).2).2 (ht z hz).1 (ht z hz).2)

private theorem prepend {x : Z} {s : Z → Rat} {r : Rat}
    (fresh : x ∉ xs) (lo : 0 ≤ r) (hi : r ≤ m x)
    (full : q < s x → r = m x) (empty : s x < q → r = 0)
    (h : Feasible xs m p t) (ht : Threshold xs m s q t) :
    ∃ u, Feasible (x :: xs) m (r + p) u ∧ Threshold (x :: xs) m s q u := by
  classical
  let u := fun z => if z = x then r else t z
  have here : u x = r := by simp [u]
  have there : ∀ z ∈ xs, u z = t z := by
    intro z hz
    have ne : z ≠ x := fun he => fresh (he ▸ hz)
    simp [u, ne]
  refine ⟨u, ⟨by rw [total_cons, here, total_congr there, h.1], ?_⟩, ?_⟩
  · intro z hz
    rcases List.mem_cons.mp hz with rfl | hz
    · rw [here]; exact ⟨lo, hi⟩
    · rw [there z hz]; exact h.2 z hz
  · intro z hz
    rcases List.mem_cons.mp hz with rfl | hz
    · rw [here]; exact ⟨full, empty⟩
    · rw [there z hz]; exact ht z hz

private theorem total_zero (xs : List Z) : total xs (fun _ => 0) = 0 := by
  induction xs with
  | nil => rfl
  | cons _ _ ih => rw [total_cons, ih, Rat.add_zero]

/-- Fill the first cell as much as possible and recurse only for a positive
remainder. In that case the cutoff comes from a cell in the tail. -/
private theorem sorted {s : Z → Rat}
    (order : xs.Pairwise (fun i j => s j ≤ s i)) (uniq : xs.Nodup)
    (nonneg : ∀ z ∈ xs, 0 ≤ m z) (lo : 0 ≤ p) (hi : p ≤ total xs m) :
    ∃ q t, Feasible xs m p t ∧ Threshold xs m s q t ∧
      (xs = [] ∨ ∃ z ∈ xs, q = s z) := by
  induction xs generalizing p with
  | nil =>
    change p ≤ 0 at hi
    exact ⟨0, fun _ => 0, ⟨Rat.le_antisymm lo hi, by simp⟩,
      by simp [Threshold], Or.inl rfl⟩
  | cons x xs ih =>
    obtain ⟨fresh, uniq'⟩ := List.nodup_cons.mp uniq
    obtain ⟨head, tail⟩ := List.pairwise_cons.mp order
    have mx := nonneg x (by simp)
    have rest : ∀ z ∈ xs, 0 ≤ m z := fun z hz => nonneg z (by simp [hz])
    by_cases small : p ≤ m x
    · have h : Feasible xs m 0 (fun _ => 0) :=
        ⟨total_zero _, fun z hz => ⟨Rat.le_refl, rest z hz⟩⟩
      have ht : Threshold xs m s (s x) (fun _ => 0) := by
        intro z hz
        have := head z hz
        grind only
      obtain ⟨u, hu, tu⟩ := prepend fresh lo small (by grind) (by grind) h ht
      rw [Rat.add_zero] at hu
      exact ⟨s x, u, hu, tu, Or.inr ⟨x, by simp, rfl⟩⟩
    · rw [total_cons] at hi
      obtain ⟨q, t, h, ht, src⟩ :=
        ih tail uniq' rest (show 0 ≤ p - m x by grind) (by grind)
      have found : ∃ z ∈ xs, q = s z := by
        rcases src with e | e
        · subst xs
          change p ≤ m x + 0 at hi
          grind
        · exact e
      obtain ⟨z, hz, eq⟩ := found
      have qle : q ≤ s x := eq ▸ head z hz
      obtain ⟨u, hu, tu⟩ := prepend fresh mx Rat.le_refl (fun _ => rfl)
        (by grind only) h ht
      rw [show m x + (p - m x) = p by grind] at hu
      exact ⟨q, u, hu, tu, Or.inr ⟨z, by simp [hz], eq⟩⟩

theorem existsThreshold (s : Z → Rat) (uniq : xs.Nodup)
    (nonneg : ∀ z ∈ xs, 0 ≤ m z) (lo : 0 ≤ p) (hi : p ≤ total xs m) :
    ∃ q t, Feasible xs m p t ∧ Threshold xs m s q t := by
  let cmp := fun i j => decide (s j ≤ s i)
  have perm := List.mergeSort_perm xs cmp
  have order : (xs.mergeSort cmp).Pairwise (fun i j => s j ≤ s i) := by
    have trans : ∀ i j k, cmp i j = true → cmp j k = true → cmp i k = true := by
      simp only [cmp, decide_eq_true_eq]
      exact fun _ _ _ a b => Rat.le_trans b a
    have all : ∀ i j, (cmp i j || cmp j i) = true := by
      intro i j
      simpa [cmp] using (Rat.le_total (a := s j) (b := s i))
    simpa [cmp] using List.pairwise_mergeSort trans all xs
  obtain ⟨q, t, h, ht, _⟩ := sorted order (perm.symm.nodup uniq)
    (fun z hz => nonneg z (perm.mem_iff.mp hz)) lo (by rw [total_perm perm]; exact hi)
  exact ⟨q, t, ⟨(total_perm perm t).symm.trans h.1,
    fun z hz => h.2 z (perm.mem_iff.mpr hz)⟩, fun z hz => ht z (perm.mem_iff.mpr hz)⟩

/-- The worst coupling exists. Its loss is the minimum over all price bounds. -/
theorem sharp (a b : Z → Rat) (uniq : xs.Nodup)
    (nonneg : ∀ z ∈ xs, 0 ≤ m z) (lo : 0 ≤ p) (hi : p ≤ total xs m) :
    ∃ q t, Feasible xs m p t ∧ Threshold xs m (fun z => b z - a z) q t ∧
      loss xs m a b t = bound xs m a b p q ∧
      (∀ u, Feasible xs m p u → loss xs m a b u ≤ loss xs m a b t) ∧
      (∀ r, bound xs m a b p q ≤ bound xs m a b p r) := by
  obtain ⟨q, t, h, ht⟩ := existsThreshold (fun z => b z - a z) uniq nonneg lo hi
  have eq := tight h ht
  exact ⟨q, t, h, ht, eq, fun u hu => eq.symm ▸ weak hu a b q,
    fun r => eq ▸ weak h a b r⟩

/-- A robust guarantee for a fixed policy has a single scalar certificate. -/
theorem robust_iff (a b : Z → Rat) (cap : Rat) (uniq : xs.Nodup)
    (nonneg : ∀ z ∈ xs, 0 ≤ m z) (lo : 0 ≤ p) (hi : p ≤ total xs m) :
    (∀ t, Feasible xs m p t → loss xs m a b t ≤ cap) ↔
      ∃ q, bound xs m a b p q ≤ cap := by
  constructor
  · intro h
    obtain ⟨q, t, ht, _, eq, _, _⟩ := sharp a b uniq nonneg lo hi
    exact ⟨q, eq ▸ h t ht⟩
  · rintro ⟨q, h⟩ t ht
    exact Rat.le_trans (weak ht a b q) h

/-! Marginals alone allow the *same* independent world for all policies.
Here the total mass is one. -/

private theorem total_scale (xs : List Z) (f : Z → Rat) (k : Rat) :
    total xs (fun z => f z * k) = total xs f * k := by
  induction xs with
  | nil => simp [total]
  | cons _ _ ih => rw [total_cons, total_cons, ih, Rat.add_mul]

theorem independent (norm : total xs m = 1) (nonneg : ∀ z ∈ xs, 0 ≤ m z)
    (lo : 0 ≤ p) (hi : p ≤ 1) :
    Feasible xs m p (fun z => m z * p) := by
  refine ⟨by rw [total_scale, norm, Rat.one_mul], ?_⟩
  intro z hz
  have pos := nonneg z hz
  exact ⟨Rat.mul_nonneg pos lo, by
    have := Rat.mul_le_mul_of_nonneg_left hi pos
    rwa [Rat.mul_one] at this⟩

/-- A private lottery over A, B and deferral, with an extra expected cost
`fee` (e.g. the probability of consulting times its price), in one cell. -/
def ActionLoss (d fee a b : Rat) : Prop :=
  ∃ x y w : Rat, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ w ∧ x + y + w = 1 ∧
    a = y + w * d + fee ∧ b = x + w * d + fee

private theorem floor_row {d k fee a b : Rat}
    (ka : k ≤ p) (kb : k ≤ 1 - p) (kd : k ≤ d)
    (h : ActionLoss d fee a b) :
    k + fee ≤ (1 - p) * a + p * b := by
  obtain ⟨x, y, w, hx, hy, hw, hwts, rfl, rfl⟩ := h
  have A := Rat.mul_le_mul_of_nonneg_left ka hx
  have B := Rat.mul_le_mul_of_nonneg_left kb hy
  have D := Rat.mul_le_mul_of_nonneg_left kd hw
  have one := congrArg (fun r => r * k) hwts
  grind only

private theorem total_fee (xs : List Z) (m fee : Z → Rat) (k : Rat) :
    total xs (fun z => m z * (k + fee z)) =
      total xs m * k + total xs (fun z => m z * fee z) := by
  induction xs with
  | nil => simp [total]; grind
  | cons _ _ ih => simp only [total_cons]; grind

/-- Set k to the cheapest constant action's loss. In the independent
world *every* such policy pays at least k plus its expected extra cost. -/
theorem noGain (norm : total xs m = 1) (nonneg : ∀ z ∈ xs, 0 ≤ m z)
    (lo : 0 ≤ p) (hi : p ≤ 1) {d k : Rat} {fee : Z → Rat}
    (ka : k ≤ p) (kb : k ≤ 1 - p) (kd : k ≤ d)
    (act : ∀ z ∈ xs, ActionLoss d (fee z) (a z) (b z)) :
    let u := fun z => m z * p
    Feasible xs m p u ∧
      k + total xs (fun z => m z * fee z) ≤ loss xs m a b u := by
  refine ⟨independent norm nonneg lo hi, ?_⟩
  have eq := total_fee xs m fee k
  rw [norm, Rat.one_mul] at eq
  rw [← eq, loss]
  apply total_mono
  intro z hz
  have := Rat.mul_le_mul_of_nonneg_left (floor_row ka kb kd (act z hz)) (nonneg z hz)
  grind only

/-- Constant policies have fixed loss in every feasible world. With no
extra fees, the constant A, B and defer policies attain p, 1-p and d. -/
theorem constantLoss (norm : total xs m = 1) (h : Feasible xs m p t) (u v : Rat) :
    loss xs m (fun _ => u) (fun _ => v) t = (1 - p) * u + p * v := by
  have eq : loss xs m (fun _ => u) (fun _ => v) t =
      (total xs m - total xs t) * u + total xs t * v := by
    clear h norm
    unfold loss
    induction xs with
    | nil => simp [total]; grind
    | cons _ _ ih => simp only [total_cons]; grind
  rw [eq, norm, h.1]

namespace Example

/- A report and a reference. The policy follows the report, whose marginal
is fair. A quarter of the mass has reference 1. Put that quarter entirely
on report 0 (worst), or entirely on report 1 (better). -/
def cells := [false, true]
def mass (_ : Bool) : Rat := 1 / 2
def ifZero (z : Bool) : Rat := if z then 1 else 0
def ifOne (z : Bool) : Rat := if z then 0 else 1
def bad (z : Bool) : Rat := if z then 0 else 1 / 4
def good (z : Bool) : Rat := if z then 1 / 4 else 0

theorem witness :
    Feasible cells mass (1 / 4) bad ∧ Feasible cells mass (1 / 4) good ∧
    loss cells mass ifZero ifOne good = 1 / 4 ∧ loss cells mass ifZero ifOne bad = 3 / 4 ∧
    ∀ t, Feasible cells mass (1 / 4) t → loss cells mass ifZero ifOne t ≤ 3 / 4 := by
  refine ⟨?_, ?_, by decide +kernel, by decide +kernel, ?_⟩
  · simp only [Feasible, cells, List.forall_mem_cons, List.not_mem_nil, false_implies,
      implies_true, and_true]
    decide +kernel
  · simp only [Feasible, cells, List.forall_mem_cons, List.not_mem_nil, false_implies,
      implies_true, and_true]
    decide +kernel
  · intro t h
    exact Rat.le_trans (weak h ifZero ifOne 1) (by decide +kernel)

end Example

#print axioms Example.witness

#print axioms weak
#print axioms tight
#print axioms existsThreshold
#print axioms sharp
#print axioms robust_iff
#print axioms independent
#print axioms noGain
#print axioms constantLoss

end AlignmentAtHome.R014
