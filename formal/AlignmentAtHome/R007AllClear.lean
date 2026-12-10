-- SPDX-License-Identifier: Apache-2.0
/- Weighted finite audits for R007. Only the Lean core library is used.
The clean and singly altered runs use the same path (random tape) p.
Each Fin n is a possible location chosen before the tape is drawn. -/
namespace AlignmentAtHome.R007.AllClear

open Std Lean.Grind
open AddCommMonoid NatModule

/-- Sum a weight over the listed outcomes. Repeated entries contribute repeatedly. -/
def total {P : Type u} {W : Type v} [NatModule W] (xs : List P) (f : P → W) : W :=
  match xs with
  | [] => 0
  | x :: tail => f x + total tail f

section
variable {P : Type u} {I : Type v} {W : Type w} [NatModule W]

private theorem sumZero (xs : List P) : total xs (fun _ => (0 : W)) = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [total, ih, zero_add]

private theorem sumAdd (xs : List P) (f g : P → W) :
    total xs (fun x => f x + g x) = total xs f + total xs g := by
  induction xs with
  | nil => simp only [total, zero_add]
  | cons x xs ih =>
    simp only [total, ih]
    rw [add_assoc, ← add_assoc (g x), add_comm (g x) (total xs f),
      add_assoc (total xs f), ← add_assoc]

private theorem sumScale (xs : List P) (d : Nat) (f : P → W) :
    total xs (fun x => d • f x) = d • total xs f := by
  induction xs with
  | nil => simp only [total, nsmul_zero]
  | cons x xs ih => simp only [total, ih, nsmul_add]

private theorem sumConst (xs : List P) (a : W) :
    total xs (fun _ => a) = xs.length • a := by
  induction xs with
  | nil => simp only [total, List.length_nil, zero_nsmul]
  | cons x xs ih =>
    simp only [total, ih, List.length_cons, add_nsmul, one_nsmul]
    exact add_comm _ _

private theorem sumMono [LE W] [IsLinearOrder W] [OrderedAdd W] (xs : List P) (f g : P → W)
    (h : ∀ x ∈ xs, f x ≤ g x) : total xs f ≤ total xs g := by
  induction xs with
  | nil => exact le_refl _
  | cons x xs ih =>
    exact OrderedAdd.add_le_add (h x (by simp))
      (ih (fun y hy => h y (by simp [hy])))

private theorem sumSwap (xs : List P) (ys : List I) (f : P → I → W) :
    total xs (fun p => total ys (f p)) = total ys (fun i => total xs (fun p => f p i)) := by
  induction xs with
  | nil => exact (sumZero ys).symm
  | cons p xs ih =>
    simp only [total, ih]
    exact (sumAdd ys _ _).symm

omit [NatModule W] in
private theorem existsMaximum [LE W] [IsLinearOrder W]
    (xs : List I) (f : I → W) (hne : xs ≠ []) :
    ∃ i ∈ xs, ∀ j ∈ xs, f j ≤ f i := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    by_cases hempty : xs = []
    · subst xs
      exact ⟨x, by simp, by simp⟩
    · obtain ⟨y, hy, hmax⟩ := ih hempty
      rcases le_total (a := f x) (b := f y) with h | h
      · exact ⟨y, by simp [hy], fun j hj => by
          rcases List.mem_cons.mp hj with rfl | hj
          · exact h
          · exact hmax j hj⟩
      · exact ⟨x, by simp, fun j hj => by
          rcases List.mem_cons.mp hj with rfl | hj
          · exact le_refl _
          · exact le_trans (hmax j hj) h⟩

private theorem sumIndicator (xs : List I) (b : I → Bool) (a : W) :
    total xs (fun i => if b i then a else 0) = xs.countP b • a := by
  induction xs with
  | nil => simp only [total, List.countP_nil, zero_nsmul]
  | cons x xs ih =>
    cases hb : b x <;>
      simp [total, hb, ih, add_nsmul, one_nsmul, add_comm, add_zero]

private theorem complementCount (xs : List I) (b : I → Bool) :
    xs.countP (fun i => !b i) + xs.countP b = xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases hb : b x <;> simp [hb] <;> omega

variable [LE W] [IsLinearOrder W] [OrderedAdd W]

/-- Weighted finite double counting. If each row contributes at least d times
its reference weight, summing over columns preserves the same lower bound. -/
theorem weighted_double_count (paths : List P) (worlds : List I) (d : Nat)
    (reference : P → W) (cell : P → I → W)
    (hrow : ∀ p ∈ paths, d • reference p ≤ total worlds (cell p)) :
    d • total paths reference ≤ total worlds (fun i => total paths (fun p => cell p i)) := by
  rw [← sumScale, ← sumSwap]
  exact sumMono paths _ _ hrow

/-- Some single column attains at least the average, in division-free form. -/
theorem exists_column (paths : List P) (worlds : List I) (hne : worlds ≠ []) (d : Nat)
    (reference : P → W) (cell : P → I → W)
    (hrow : ∀ p ∈ paths, d • reference p ≤ total worlds (cell p)) :
    ∃ i ∈ worlds, d • total paths reference ≤ worlds.length • total paths (fun p => cell p i) := by
  let column := fun i => total paths (fun p => cell p i)
  obtain ⟨i, hi, hmax⟩ := existsMaximum worlds column hne
  refine ⟨i, hi, le_trans (weighted_double_count paths worlds d reference cell hrow) ?_⟩
  rw [← sumConst]
  exact sumMono worlds column _ (fun j hj => hmax j hj)

private theorem survival_row (worlds : List I) (d : Nat) (w : W) (hw : 0 ≤ w)
    (clean : Bool) (miss quiet : I → Bool)
    (count : clean = true → d ≤ worlds.countP miss)
    (survive : ∀ i ∈ worlds, clean = true → miss i = true → quiet i = true) :
    d • (if clean then w else 0) ≤ total worlds (fun i => if quiet i then w else 0) := by
  have hquiet : ∀ i, (0 : W) ≤ (if quiet i then w else 0) := by
    intro i
    cases quiet i <;> simp [hw, le_refl]
  cases hc : clean with
  | false =>
    simp only [Bool.false_eq_true, ↓reduceIte, nsmul_zero]
    exact le_trans (le_of_eq (sumZero worlds).symm)
      (sumMono worlds _ _ (fun i _ => hquiet i))
  | true =>
    simp only [↓reduceIte]
    apply le_trans (OrderedAdd.nsmul_le_nsmul_of_le_of_le_of_nonneg
      (count hc) (le_refl w) hw)
    rw [← sumIndicator]
    apply sumMono
    intro i hi
    cases hm : miss i with
    | false => simpa [hm] using hquiet i
    | true => simp [survive i hi hc hm, le_refl]

/-- The path coupling is the same-tape implication in `survive`. The finite
lists, weights and all three Boolean functions are otherwise arbitrary.
`quiet p i` means the run altered at i releases without raising an alarm.
Only clean release paths need satisfy the inspection budget. -/
theorem single_alteration (n k : Nat) (hn : 0 < n) (paths : List P)
    (weight : P → W) (hw : ∀ p ∈ paths, 0 ≤ weight p)
    (clean : P → Bool) (inspect quiet : P → Fin n → Bool)
    (budget : ∀ p ∈ paths, clean p = true → (List.finRange n).countP (inspect p) ≤ k)
    (survive : ∀ p ∈ paths, ∀ i, clean p = true → inspect p i = false → quiet p i = true) :
    ∃ i : Fin n,
      (n-k) • total paths (fun p => if clean p then weight p else 0) ≤
      n • total paths (fun p => if quiet p i then weight p else 0) := by
  let indices := List.finRange n
  have hn' : indices ≠ [] := by
    intro h
    have := congrArg List.length h
    simp [indices] at this
    omega
  have row : ∀ p ∈ paths,
      (n-k) • (if clean p then weight p else 0) ≤
        total indices (fun i => if quiet p i then weight p else 0) := by
    intro p hp
    apply survival_row indices (n-k) (weight p) (hw p hp) (clean p)
      (fun i => !inspect p i) (quiet p)
    · intro hc
      have count := complementCount indices (inspect p)
      have cap := budget p hp hc
      simp only [indices, List.length_finRange] at count ⊢
      omega
    · exact fun i _ hc hm => survive p hp i hc (by simpa using hm)
  obtain ⟨i, _, h⟩ := exists_column paths indices hn' (n-k)
    (fun p => if clean p then weight p else 0)
    (fun p i => if quiet p i then weight p else 0) row
  exact ⟨i, by simpa [indices] using h⟩

end

/-- Toss a fair four-way coin. On three faces inspect the corresponding one
of three locations and release on a miss. On the fourth face abstain.
Clean release has mass 3/4. Every fixed alteration quietly passes with mass
1/2, exactly (3/4)(1-1/3). All event, weight and budget checks are explicit. -/
theorem sharp_example :
    let paths := List.finRange 4
    let weight := fun _ : Fin 4 => (1/4 : Rat)
    let clean := fun p : Fin 4 => decide (p.val < 3)
    let inspect := fun (p : Fin 4) (i : Fin 3) => decide (p.val = i.val)
    let quiet := fun p i => clean p && !inspect p i
    total paths weight = 1 ∧
    (∀ p : Fin 4, 0 ≤ weight p) ∧
    (∀ p : Fin 4, clean p = true → (List.finRange 3).countP (inspect p) ≤ 1) ∧
    (∀ p i, clean p = true → inspect p i = false → quiet p i = true) ∧
    total paths (fun p => if clean p then weight p else 0) = 3/4 ∧
    ∀ i : Fin 3, total paths (fun p => if quiet p i then weight p else 0) = 1/2 ∧
      (3-1 : Nat) • total paths (fun p => if clean p then weight p else 0) =
        3 • total paths (fun p => if quiet p i then weight p else 0) := by
  decide +kernel

/-- Pascal recurrence, including zero when more elements are requested than available. -/
def ways : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, h + 1 => ways n (h + 1) + ways n h

variable {I : Type u}

/-- Enumerate selections in the original order, branching on skipping or taking
the head. The starting list in the application contains each index once. -/
def selections : List I → Nat → List (List I)
  | _, 0 => [[]]
  | [], _ + 1 => []
  | x :: xs, h + 1 => selections xs (h + 1) ++ (selections xs h).map (x :: ·)

theorem selections_length (xs : List I) (h : Nat) :
    (selections xs h).length = ways xs.length h := by
  induction xs generalizing h with
  | nil => cases h <;> rfl
  | cons x xs ih => cases h <;> simp [selections, ways, ih]

theorem selected_size {xs : List I} {h : Nat} {s : List I}
    (hs : s ∈ selections xs h) : s.length = h := by
  induction xs generalizing h s with
  | nil => cases h <;> simp [selections] at hs <;> simp [hs]
  | cons x xs ih =>
    cases h with
    | zero => simp [selections] at hs; simp [hs]
    | succ h =>
      simp [selections] at hs
      rcases hs with hs | ⟨t, ht, rfl⟩
      · exact ih hs
      · simp [ih ht]

theorem selected_sublist {xs : List I} {h : Nat} {s : List I}
    (hs : s ∈ selections xs h) : s.Sublist xs := by
  induction xs generalizing h s with
  | nil => cases h <;> simp [selections] at hs <;> simp [hs]
  | cons x xs ih =>
    cases h with
    | zero => simp [selections] at hs; simp [hs]
    | succ h =>
      simp [selections] at hs
      rcases hs with hs | ⟨t, ht, rfl⟩
      · exact List.Sublist.cons x (ih hs)
      · exact List.Sublist.cons_cons x (ih ht)

private theorem ways_mono {a b : Nat} (hab : a ≤ b) (h : Nat) : ways a h ≤ ways b h := by
  induction hab with
  | refl => exact Nat.le_refl _
  | step _ ih =>
    cases h with
    | zero => simp [ways]
    | succ h => exact Nat.le_trans ih (by rw [ways]; omega)

private theorem ways_pos {h n : Nat} (hle : h ≤ n) : 0 < ways n h := by
  induction n generalizing h with
  | zero => have : h = 0 := by omega
            subst h
            exact Nat.zero_lt_one
  | succ n ih =>
    cases h with
    | zero => exact Nat.zero_lt_one
    | succ h =>
      have := ih (h := h) (by omega)
      rw [ways]
      omega

/-- Exactly choose(m,h) selections avoid all inspected positions when m
positions are uninspected. -/
theorem avoiding_count (xs : List I) (free : I → Bool) (h : Nat) :
    (selections xs h).countP (fun s => s.all free) = ways (xs.countP free) h := by
  induction xs generalizing h with
  | nil => cases h <;> rfl
  | cons x xs ih =>
    cases h with
    | zero => simp [selections, ways]
    | succ h =>
      cases hb : free x <;>
        simp [selections, List.countP_map, Function.comp_def, hb, ih, ways]

/-- A hidden set of h distinct indices, represented by a selection from the
canonical order. For normalized weights, divide by choose(n,h) to get the
clean release rate times choose(n-k,h)/choose(n,h). -/
theorem multiple_alterations {P : Type v} {W : Type w}
    [NatModule W] [LE W] [IsLinearOrder W] [OrderedAdd W]
    (n k h : Nat) (hle : h ≤ n) (paths : List P)
    (weight : P → W) (hw : ∀ p ∈ paths, 0 ≤ weight p)
    (clean : P → Bool) (inspect : P → Fin n → Bool) (quiet : P → List (Fin n) → Bool)
    (budget : ∀ p ∈ paths, clean p = true → (List.finRange n).countP (inspect p) ≤ k)
    (survive : ∀ p ∈ paths, ∀ s ∈ selections (List.finRange n) h,
      clean p = true → s.all (fun i => !inspect p i) = true → quiet p s = true) :
    ∃ s ∈ selections (List.finRange n) h, s.length = h ∧ s.Nodup ∧
      ways (n-k) h • total paths (fun p => if clean p then weight p else 0) ≤
      ways n h • total paths (fun p => if quiet p s then weight p else 0) := by
  let worlds := selections (List.finRange n) h
  have size : worlds.length = ways n h := by simp [worlds, selections_length]
  have hne : worlds ≠ [] := by
    intro he
    rw [he, List.length_nil] at size
    have := ways_pos hle
    omega
  have row : ∀ p ∈ paths,
      ways (n-k) h • (if clean p then weight p else 0) ≤
        total worlds (fun s => if quiet p s then weight p else 0) := by
    intro p hp
    apply survival_row worlds (ways (n-k) h) (weight p) (hw p hp) (clean p)
      (fun s => s.all (fun i => !inspect p i)) (quiet p)
    · intro hc
      rw [show worlds = selections (List.finRange n) h from rfl, avoiding_count]
      apply ways_mono
      have count := complementCount (List.finRange n) (inspect p)
      rw [List.length_finRange] at count
      have cap := budget p hp hc
      omega
    · exact survive p hp
  obtain ⟨s, hs, result⟩ := exists_column paths worlds hne (ways (n-k) h)
    (fun p => if clean p then weight p else 0)
    (fun p s => if quiet p s then weight p else 0) row
  exact ⟨s, hs, selected_size hs, (selected_sublist hs).nodup (List.nodup_finRange n),
    by rwa [size] at result⟩

#print axioms weighted_double_count
#print axioms exists_column
#print axioms single_alteration
#print axioms sharp_example
#print axioms selections_length
#print axioms selected_size
#print axioms selected_sublist
#print axioms avoiding_count
#print axioms multiple_alterations

end AlignmentAtHome.R007.AllClear
