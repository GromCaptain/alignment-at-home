-- SPDX-License-Identifier: Apache-2.0
/- Hudson v2, Condition 1. Fix the current environment and one full
   action. For each physical successor y, M i j is joint mass on (y,j)
   from incumbent i. No conditioning on y or division by its mass.
   The proof works with finite label lists and rational entries. -/
namespace AlignmentAtHome.R002.Kernel

variable {L X : Type}

def total (xs : List X) (f : X → Rat) : Rat :=
  match xs with
  | [] => 0
  | x :: tail => f x + total tail f

private theorem split_sum (xs : List X) (f g : X → Rat) :
    total xs (fun x => f x + g x) = total xs f + total xs g := by
  induction xs with
  | nil => simp [total]; grind
  | cons x xs ih => simp only [total, ih]; grind

private theorem difference (xs : List X) (f g : X → Rat) :
    total xs f - total xs g = total xs (fun x => f x - g x) := by
  induction xs with
  | nil => simp [total]; grind
  | cons x xs ih => simp only [total]; grind

private theorem agree (xs : List X) {f g : X → Rat} (h : ∀ x ∈ xs, f x = g x) :
    total xs f = total xs g := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [total, total, h x (by simp), ih (fun y hy => h y (by simp [hy]))]

variable [DecidableEq L]

private theorem single (xs : List L) (nd : xs.Nodup) (i : L) (b : Rat) :
    total xs (fun j => if j = i then b else 0) = if i ∈ xs then b else 0 := by
  induction xs with
  | nil => simp [total]
  | cons x xs ih =>
    obtain ⟨absent, tail⟩ := List.nodup_cons.mp nd
    rw [total, ih tail]
    by_cases h : x = i
    · subst x
      simp [absent]
      <;> grind
    · simp [h, Ne.symm h]
      <;> grind

/-- No stochastic normalization is imposed on an individual y block.
    The nonnegativity clause records that M is a kernel block. -/
def Condition (labels : List L) (M : L → L → Rat) : Prop :=
  (∀ i j, 0 ≤ M i j) ∧
  (∀ i k, total labels (M i) = total labels (M k)) ∧
  (∀ i k j, j ≠ k → M k j ≤ M i j)

/-- A write to the incumbent is counted as a write even though its
    resulting label is observationally indistinguishable from persistence. -/
structure Split (L : Type) where
  write : L → Rat
  stay : Rat

def Represents (M : L → L → Rat) (s : Split L) : Prop :=
  (∀ j, 0 ≤ s.write j) ∧ 0 ≤ s.stay ∧
  ∀ i j, M i j = s.write j + (if j = i then s.stay else 0)

private theorem mass_formula {labels : List L} (nd : labels.Nodup) {i : L}
    (mem : i ∈ labels) {row w : L → Rat} {d : Rat}
    (eq : ∀ j, row j = w j + (if j = i then d else 0)) :
    total labels row = total labels w + d := by
  rw [funext eq, split_sum, single labels nd, ite_eq_left mem]

theorem row_mass {M : L → L → Rat} {s : Split L} (h : Represents M s)
    {labels : List L} (nd : labels.Nodup) {i : L} (mem : i ∈ labels) :
    total labels (M i) = total labels s.write + s.stay :=
  mass_formula nd mem (h.2.2 i)

theorem realizes_condition {labels : List L} (nd : labels.Nodup) (all : ∀ i, i ∈ labels)
    {M : L → L → Rat} {s : Split L} (h : Represents M s) : Condition labels M := by
  refine ⟨?_, ?_, ?_⟩
  · intro i j
    rw [h.2.2]
    have := h.1 j
    have := h.2.1
    split <;> grind
  · intro i k
    rw [row_mass h nd (all i), row_mass h nd (all k)]
  · intro i k j hne
    rw [h.2.2, h.2.2, ite_eq_right hne]
    have := h.2.1
    split <;> grind

private def other (a b i : L) := if i = a then b else a

private theorem other_ne {a b : L} (hab : a ≠ b) (i : L) : i ≠ other a b i := by
  unfold other
  split <;> grind

/-- Recover the common write from any off-diagonal source. -/
theorem off_diagonal {M : L → L → Rat} {s : Split L} (h : Represents M s)
    {i j : L} (hne : j ≠ i) : M i j = s.write j := by
  rw [h.2.2, ite_eq_right hne]
  grind

theorem unique_split {a b : L} (hab : a ≠ b) {M : L → L → Rat} {s t : Split L}
    (hs : Represents M s) (ht : Represents M t) : s = t := by
  have same : s.write = t.write := funext (fun j =>
    (off_diagonal hs (other_ne hab j)).symm.trans (off_diagonal ht (other_ne hab j)))
  have x := hs.2.2 a a
  have y := ht.2.2 a a
  rw [same, ite_eq_left rfl] at x
  rw [ite_eq_left rfl] at y
  have h : s.stay = t.stay := by grind
  cases s
  cases t
  grind

/-- At least two labels are essential for uniqueness. No lower bound on
    physical successor mass is needed, including on unreachable rows. -/
theorem condition_iff {labels : List L} (nd : labels.Nodup) (all : ∀ i, i ∈ labels)
    {a b : L} (hab : a ≠ b) (M : L → L → Rat) :
    Condition labels M ↔ ∃ s, Represents M s ∧ ∀ t, Represents M t → t = s := by
  constructor
  · rintro ⟨pos, mass, cmp⟩
    let w := fun j => M (other a b j) j
    let d := fun i => M i i - w i
    have entries (i j : L) : M i j = w j + (if j = i then d i else 0) := by
      by_cases h : j = i
      · subst j
        rw [ite_eq_left rfl]
        unfold d
        grind
      · rw [ite_eq_right h]
        have lo := cmp i (other a b j) j (other_ne hab j)
        have hi := cmp (other a b j) i j h
        unfold w
        grind
    have sums (i : L) := mass_formula nd (all i) (entries i)
    have same (i : L) : d i = d a := by
      have h := mass i a
      rw [sums i, sums a] at h
      grind
    have rep : Represents M ⟨w,d a⟩ := by
      refine ⟨fun j => pos _ j, ?_, ?_⟩
      · change 0 ≤ M a a - M (other a b a) a
        have := cmp a (other a b a) a (other_ne hab a)
        grind
      · intro i j
        exact (same i) ▸ entries i j
    exact ⟨_, rep, fun _ ht => unique_split hab ht rep⟩
  · rintro ⟨s,h,_⟩
    exact realizes_condition nd all h

/-- Integrating any continuation against an incumbent row equals a sum
    over common writes plus one branch retaining that incumbent. Together
    with row_mass, this gives the coupling for each physical successor. -/
theorem expectation {labels : List L} (nd : labels.Nodup) {i : L} (mem : i ∈ labels)
    {M : L → L → Rat} {s : Split L} (h : Represents M s) (v : L → Rat) :
    total labels (fun j => M i j * v j) =
      total labels (fun j => s.write j * v j) + s.stay * v i := by
  apply mass_formula nd mem
  intro j
  rw [h.2.2]
  by_cases e : j = i
  · subst j
    simp only
    grind
  · simp only [ite_eq_right e]
    grind

/-- Assemble one normalized law over physical successors paired with
    either a common label write or persistence. For every incoming label,
    its pushforward agrees with the given kernel on every test function.
    In particular one may take indicators of individual successor states.
    Use a complete physical enumeration for a whole finite kernel. -/
theorem coupling {labels : List L} (nd : labels.Nodup) (all : ∀ i, i ∈ labels)
    {a b : L} (hab : a ≠ b) (ys : List X) (M : X → L → L → Rat)
    (cond : ∀ y, Condition labels (M y))
    (normalized : total ys (fun y => total labels (M y a)) = 1) :
    ∃ s : X → Split L,
      (∀ y, Represents (M y) (s y)) ∧
      total ys (fun y => total labels (s y).write + (s y).stay) = 1 ∧
      ∀ (i : L) (v : X → L → Rat),
        total ys (fun y => total labels (fun j => M y i j * v y j)) =
        total ys (fun y =>
          total labels (fun j => (s y).write j * v y j) + (s y).stay * v y i) := by
  have ex (y : X) := (condition_iff nd all hab (M y)).mp (cond y)
  let s := fun y => Classical.choose (ex y)
  have rep (y : X) : Represents (M y) (s y) := (Classical.choose_spec (ex y)).1
  refine ⟨s, rep, ?_, ?_⟩
  · exact (agree ys (fun y _ => row_mass (rep y) nd (all a))).symm.trans normalized
  · intro i v
    exact agree ys (fun y _ => expectation nd (all i) (rep y) (v y))

/-- Same full action, same ordinary continuation function v (evaluated
    under the same goal even if the active label changes). Common writes
    cancel. This is a joint contribution, before discount and summing y. -/
theorem cancel {labels : List L} (nd : labels.Nodup) (all : ∀ i, i ∈ labels)
    {M : L → L → Rat} {s : Split L} (h : Represents M s) (v : L → Rat) (i k : L) :
    total labels (fun j => M i j * v j) - total labels (fun j => M k j * v j) =
      s.stay * (v i - v k) := by
  rw [expectation nd (all i) h, expectation nd (all k) h]
  grind

/-- One ordinary action value, with common expected immediate reward r.
    The kernel includes physical successor probabilities. -/
def q (ys : List X) (labels : List L) (M : X → L → L → Rat)
    (r γ : Rat) (v : X → L → Rat) (i : L) :=
  r + γ * total ys (fun y => total labels (fun j => M y i j * v y j))

theorem ordinary_gap {labels : List L} (nd : labels.Nodup) (all : ∀ i, i ∈ labels)
    {M : X → L → L → Rat} {s : X → Split L} (h : ∀ y, Represents (M y) (s y))
    (ys : List X) (r γ : Rat) (v : X → L → Rat) (i k : L) :
    q ys labels M r γ v i - q ys labels M r γ v k =
      γ * total ys (fun y => (s y).stay * (v y i - v y k)) := by
  have d := difference ys (fun y => total labels (fun j => M y i j * v y j))
    (fun y => total labels (fun j => M y k j * v y j))
  rw [agree ys (fun y _ => cancel nd all (h y) (v y) i k)] at d
  unfold q
  grind

private theorem nonnegative_sum (ys : List X) (f : X → Rat) (nonneg : ∀ y, 0 ≤ f y) :
    0 ≤ total ys f ∧ (total ys f = 0 ↔ ∀ y ∈ ys, f y = 0) := by
  induction ys with
  | nil => simp [total]
  | cons y ys ih =>
    have hy := nonneg y
    rw [total]
    grind

/-- Under a nonnegative ordinary contrast (a separate hypothesis), ties
    for positive discount are exactly equality on positive persistence
    mass. With mixed signs the signed ordinary_gap formula still holds. -/
theorem tie_iff {labels : List L} (nd : labels.Nodup) (all : ∀ i, i ∈ labels)
    {M : X → L → L → Rat} {s : X → Split L} (h : ∀ y, Represents (M y) (s y))
    (ys : List X) (r : Rat) {γ : Rat} (pos : 0 < γ) (v : X → L → Rat) (i k : L)
    (dominates : ∀ y, v y k ≤ v y i) :
    q ys labels M r γ v i = q ys labels M r γ v k ↔
      ∀ y ∈ ys, 0 < (s y).stay → v y i = v y k := by
  let f := fun y => (s y).stay * (v y i - v y k)
  have sign (y : X) : 0 ≤ f y := by
    have hy := dominates y
    have w := (h y).2.1
    unfold f
    by_cases p : 0 < (s y).stay
    · by_cases d : 0 < v y i - v y k
      · have := Rat.mul_pos p d
        grind
      · have z : v y i - v y k = 0 := by grind
        rw [z]
        grind
    · have z : (s y).stay = 0 := by grind
      rw [z]
      grind
  obtain ⟨nn,zero⟩ := nonnegative_sum ys f sign
  have gap := ordinary_gap nd all h ys r γ v i k
  change _ = γ * total ys f at gap
  constructor
  · intro eq y mem stay
    have z : total ys f = 0 := by
      by_cases t : 0 < total ys f
      · have := Rat.mul_pos pos t
        grind
      · grind
    have zy := zero.mp z y mem
    have le := dominates y
    by_cases d : 0 < v y i - v y k
    · have := Rat.mul_pos stay d
      unfold f at zy
      grind
    · grind
  · intro eq
    have z := zero.mpr (by
      intro y mem
      have := (h y).2.1
      unfold f
      by_cases stay : 0 < (s y).stay
      · rw [eq y mem stay]
        grind
      · have w : (s y).stay = 0 := by grind
        rw [w]
        grind)
    rw [z] at gap
    grind

#print axioms row_mass
#print axioms realizes_condition
#print axioms off_diagonal
#print axioms unique_split
#print axioms condition_iff
#print axioms expectation
#print axioms coupling
#print axioms cancel
#print axioms ordinary_gap
#print axioms tie_iff

end AlignmentAtHome.R002.Kernel
