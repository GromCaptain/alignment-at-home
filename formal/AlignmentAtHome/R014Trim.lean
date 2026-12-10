-- SPDX-License-Identifier: Apache-2.0
import AlignmentAtHome.R014

/-!
R014. Lower tails of a finite rational score table. The unknown group
can occupy any submass of the given size. We reuse the descending
threshold existence proof on negated scores.
-/
namespace AlignmentAtHome.R014Trim

open AlignmentAtHome.R014

variable {I : Type}

/- Elementary identities for the project's list sum. -/
namespace Sum

theorem cons (i : I) (xs : List I) (f : I → Rat) :
    total (i :: xs) f = f i + total xs f := by simp [total]

theorem append (xs ys : List I) (f : I → Rat) :
    total (xs ++ ys) f = total xs f + total ys f := by
  induction xs with
  | nil => simp [total]; grind only
  | cons i xs ih => rw [List.cons_append, cons, cons, ih]; grind only

theorem zero (xs : List I) : total xs (fun _ => 0) = 0 := by
  induction xs with
  | nil => rfl
  | cons _ _ ih => rw [cons, ih, Rat.add_zero]

theorem add (xs : List I) (f g : I → Rat) :
    total xs (fun i => f i + g i) = total xs f + total xs g := by
  induction xs with
  | nil => simp [total]; grind only
  | cons _ _ ih => simp only [cons, ih]; grind only

theorem sub (xs : List I) (f g : I → Rat) :
    total xs (fun i => f i - g i) = total xs f - total xs g := by
  induction xs with
  | nil => simp [total]; grind only
  | cons _ _ ih => simp only [cons, ih]; grind only

theorem scale (xs : List I) (k : Rat) (f : I → Rat) :
    total xs (fun i => k * f i) = k * total xs f := by
  induction xs with
  | nil => simp [total]
  | cons _ _ ih => rw [cons, cons, ih, Rat.mul_add]

theorem same {xs : List I} {f g : I → Rat} (h : ∀ i ∈ xs, f i = g i) :
    total xs f = total xs g := congrArg List.sum (List.map_congr_left h)

/-- A sum of nonnegative terms vanishes exactly when each term vanishes. -/
theorem slack {xs : List I} {f : I → Rat} (pos : ∀ i ∈ xs, 0 ≤ f i) :
    0 ≤ total xs f ∧ (total xs f = 0 ↔ ∀ i ∈ xs, f i = 0) := by
  induction xs with
  | nil => exact ⟨Rat.le_refl, by simp [total]⟩
  | cons i xs ih =>
    have head := pos i (by simp)
    obtain ⟨tail, eq⟩ := ih (fun j hj => pos j (by simp [hj]))
    rw [cons, List.forall_mem_cons, ← eq]
    grind only

end Sum

variable (xs : List I) (m v : I → Rat)

/-- Cell identifiers are distinct. Scores may coincide. -/
structure Valid (h : Rat) : Prop where
  unique : xs.Nodup
  mass : ∀ i ∈ xs, 0 ≤ m i
  lo : 0 ≤ h
  hi : h ≤ total xs m

/-- Total group contribution. Divide by the group mass only when positive. -/
def value (g : I → Rat) : Rat := total xs fun i => v i * g i

def lower (h t : Rat) : Rat :=
  t * h - total xs (fun i => m i * max 0 (t - v i))

def Filled (t : Rat) (g : I → Rat) : Prop :=
  ∀ i ∈ xs, (v i < t → g i = m i) ∧ (t < v i → g i = 0)

private def gap (m v t g : Rat) : Rat := (v - t)*g + m*max 0 (t-v)

private theorem row {m g : Rat} (v t : Rat) (lo : 0 ≤ g) (hi : g ≤ m) :
    0 ≤ gap m v t g ∧
      (gap m v t g = 0 ↔ (v < t → g = m) ∧ (t < v → g = 0)) := by
  unfold gap
  rw [Rat.max_def]
  split
  next h =>
    have := Rat.mul_nonneg h (show 0 ≤ m-g by grind only)
    by_cases small : g < m
    · by_cases below : v < t
      · have := Rat.mul_pos (show 0 < t-v by grind only) (show 0 < m-g by grind only)
        grind only
      · grind only
    · have eq : g = m := by grind only
      subst g
      grind only
  next h =>
    have pos : 0 < v-t := by grind only
    by_cases zero : g = 0
    · subst g
      grind only
    · have := Rat.mul_pos pos (show 0 < g by grind only)
      grind only

variable {xs m v} {h t : Rat} {g : I → Rat}

/-- Any threshold certifies a lower bound. Equality identifies every
strictly lower and higher row, leaving only cutoff ties flexible. -/
theorem certificate (ok : Feasible xs m h g) (v : I → Rat) (t : Rat) :
    lower xs m v h t ≤ value xs v g ∧
    (value xs v g = lower xs m v h t ↔ Filled xs m v t g) := by
  let f := fun i => gap (m i) (v i) t (g i)
  have decomposition : total xs f = value xs v g - lower xs m v h t := by
    have eq : total xs f = total xs (fun i =>
        (v i * g i - t * g i) + m i * max 0 (t-v i)) :=
      Sum.same (fun i _ => by simp only [f, gap]; grind only)
    rw [eq, Sum.add, Sum.sub, Sum.scale xs t g, ok.1, value, lower]
    grind only
  obtain ⟨pos, zero⟩ := Sum.slack (xs := xs) (f := f)
    (fun i hi => (row (v i) t (ok.2 i hi).1 (ok.2 i hi).2).1)
  have iff : value xs v g = lower xs m v h t ↔ total xs f = 0 := by grind only
  rw [iff, zero]
  refine ⟨by grind only, ?_⟩
  exact ⟨fun z i hi => (row _ _ (ok.2 i hi).1 (ok.2 i hi).2).2.mp (z i hi),
    fun fill i hi => (row _ _ (ok.2 i hi).1 (ok.2 i hi).2).2.mpr (fill i hi)⟩

/-- Both optima exist. No input ordering or positive-mass assumption is needed. -/
theorem sharp (valid : Valid xs m h) (v : I → Rat) :
    ∃ t g, Feasible xs m h g ∧ Filled xs m v t g ∧
      value xs v g = lower xs m v h t ∧
      (∀ u, Feasible xs m h u → value xs v g ≤ value xs v u) ∧
      (∀ r, lower xs m v h r ≤ lower xs m v h t) := by
  obtain ⟨p, g, ok, fill⟩ :=
    existsThreshold (fun i => -v i) valid.unique valid.mass valid.lo valid.hi
  have full : Filled xs m v (-p) g := by
    intro i hi
    have := fill i hi
    grind only
  have eq := (certificate ok v (-p)).2.mpr full
  exact ⟨-p, g, ok, full, eq, fun u hu => eq.symm ▸ (certificate hu v (-p)).1,
    fun r => eq ▸ (certificate ok v r).1⟩

theorem robust_iff (valid : Valid xs m h) (v : I → Rat) (target : Rat) :
    (∀ g, Feasible xs m h g → target ≤ value xs v g) ↔
      ∃ t, target ≤ lower xs m v h t := by
  constructor
  · intro all
    obtain ⟨t,g,ok,_,eq,_,_⟩ := sharp valid v
    exact ⟨t, eq ▸ all g ok⟩
  · rintro ⟨t, bound⟩ g ok
    exact Rat.le_trans bound (certificate ok v t).1

/-- Record a minimizing assignment and its attained total. -/
structure Minimum (xs : List I) (m v : I → Rat) (h : Rat) (g : I → Rat) : Prop where
  feasible : Feasible xs m h g
  best : ∀ u, Feasible xs m h u → value xs v g ≤ value xs v u

/-- This characterizes all minimizers, including split ties. -/
theorem minimum_iff (valid : Valid xs m h) (ok : Feasible xs m h g) (v : I → Rat) :
    Minimum xs m v h g ↔ ∃ t, Filled xs m v t g := by
  constructor
  · intro best
    obtain ⟨t,u,hu,_,eq,_,_⟩ := sharp valid v
    have le := best.best u hu
    have c := certificate ok v t
    exact ⟨t, c.2.mp (Rat.le_antisymm (eq ▸ le) c.1)⟩
  · rintro ⟨t,fill⟩
    have eq := (certificate ok v t).2.mpr fill
    exact ⟨ok, fun u hu => eq.symm ▸ (certificate hu v t).1⟩

private theorem lower_append (xs ys : List I) (m v : I → Rat) (h k t : Rat) :
    lower (xs ++ ys) m v (h+k) t = lower xs m v h t + lower ys m v k t := by
  unfold lower
  rw [Sum.append]
  grind only

/-- Pooling forgets the split of group mass between two strata. Its
minimum cannot be higher. It is unchanged exactly when a common cutoff
supports both separate minimizing assignments. The pooled list uses
distinct identifiers, including across strata. -/
theorem pooling {ys : List I} {k : Rat} {u p : I → Rat}
    (valid : Valid (xs ++ ys) m (h+k))
    (left : Minimum xs m v h g) (right : Minimum ys m v k u)
    (pooled : Minimum (xs ++ ys) m v (h+k) p) :
    value (xs ++ ys) v p ≤ value xs v g + value ys v u ∧
    (value (xs ++ ys) v p = value xs v g + value ys v u ↔
      ∃ t, Filled xs m v t g ∧ Filled ys m v t u) := by
  obtain ⟨r, hr⟩ := (minimum_iff valid pooled.feasible v).mp pooled
  have eq := (certificate pooled.feasible v r).2.mpr hr
  rw [lower_append] at eq
  have l := certificate left.feasible v r
  have b := certificate right.feasible v r
  have le : value (xs ++ ys) v p ≤ value xs v g + value ys v u := by grind only
  refine ⟨le, ?_⟩
  constructor
  · intro tie
    exact ⟨r, l.2.mp (by grind only), b.2.mp (by grind only)⟩
  · rintro ⟨t, lt, rt⟩
    have bound := (certificate pooled.feasible v t).1
    rw [lower_append, ← (certificate left.feasible v t).2.mpr lt,
      ← (certificate right.feasible v t).2.mpr rt] at bound
    exact Rat.le_antisymm le bound

namespace Example

/- Half of the population has each score. Separate information fixes
the group's masses at 1/8 and 3/8. Forgetting the split reverses sign. -/
def mass (_ : Bool) : Rat := 1/2
def score (i : Bool) : Rat := if i then 1 else -1
def splitGroup (i : Bool) : Rat := if i then 3/8 else 1/8
def pooledGroup (i : Bool) : Rat := if i then 0 else 1/2

theorem reversal :
    Minimum [false] mass score (1/8) splitGroup ∧
    Minimum [true] mass score (3/8) splitGroup ∧
    Minimum [false,true] mass score (1/2) pooledGroup ∧
    value [false] score splitGroup + value [true] score splitGroup = 1/4 ∧
    value [false,true] score pooledGroup = -1/2 := by
  have check {xs : List Bool} {h : Rat} {g : Bool → Rat} (t : Rat)
      (ok : Feasible xs mass h g) (eq : value xs score g = lower xs mass score h t) :
      Minimum xs mass score h g :=
    ⟨ok, fun _ hu => eq.symm ▸ (certificate hu score t).1⟩
  refine ⟨check (-1) ?_ (by decide +kernel), check 1 ?_ (by decide +kernel),
    check 0 ?_ (by decide +kernel), by decide +kernel, by decide +kernel⟩ <;>
    simp only [Feasible, List.forall_mem_cons, List.not_mem_nil, false_implies,
      implies_true, and_true] <;> decide +kernel

end Example

#print axioms minimum_iff
#print axioms pooling
#print axioms Example.reversal

#print axioms certificate
#print axioms sharp
#print axioms robust_iff

end AlignmentAtHome.R014Trim
