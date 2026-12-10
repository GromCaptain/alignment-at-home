-- SPDX-License-Identifier: Apache-2.0
/- R006 r1. See results/R006-quorum/formal.md for the model and scope. -/
namespace AlignmentAtHome.R006.Quorum

variable {V I : Type}

abbrev Votes (V : Type) := V → Prop
abbrev Rule (V : Type) := Votes V → Prop

def Sub (x y : Votes V) := ∀ v, x v → y v
def Mono (f : Rule V) := ∀ ⦃x y⦄, Sub x y → f x → f y
def add (x : Votes V) (v : V) : Votes V := fun w => x w ∨ w = v
def join (x y : Votes V) : Votes V := fun w => x w ∨ y w

def Pivotal (f : Rule V) (v : V) : Prop :=
  ∃ x, ¬ x v ∧ ¬ f x ∧ f (add x v)

def Exposed (f : Rule V) (hidden : Votes V) : Prop :=
  ∃ v, hidden v ∧ Pivotal f v

structure Roster (V : Type) where
  names : List V
  once : names.Nodup
  all : ∀ v, v ∈ names

/- A cut fixes x, the votes already durable at registration. The final
   set y can add any subset of the hidden voters. No vote can disappear.
   One irreversible effect occurs at the first true evaluation for an ID. -/
def Extends (hidden x y : Votes V) := Sub x y ∧ Sub y (join x hidden)
def Late (f : Rule V) (x y : Votes V) := ¬ f x ∧ f y

/-- Every change from false to true has a pivotal voter among the additions.
    Remove one difference at a time, keeping all other votes fixed. -/
private theorem find_pivot {f : Rule V} (mono : Mono f) (vs : List V)
    {x y : Votes V} (sub : Sub x y) (late : Late f x y)
    (cover : ∀ v, y v → ¬ x v → v ∈ vs) :
    ∃ v, y v ∧ ¬ x v ∧ Pivotal f v := by
  induction vs generalizing y with
  | nil =>
    exfalso
    apply late.1
    apply mono _ late.2
    intro v hv
    exact Classical.byContradiction (fun h => List.not_mem_nil (cover v hv h))
  | cons a vs ih =>
    let z : Votes V := fun v => x v ∨ (y v ∧ v ≠ a)
    have xz : Sub x z := fun _ h => .inl h
    have zy : Sub z y := fun v h => h.elim (sub v) And.left
    by_cases hz : f z
    · have small : ∀ v, z v → ¬ x v → v ∈ vs := by
        intro v hv absent
        have ne := (hv.resolve_left absent).2
        exact (List.mem_cons.mp (cover v (zy v hv) absent)).resolve_left ne
      obtain ⟨v, hv, absent, piv⟩ := ih xz ⟨late.1, hz⟩ small
      exact ⟨v, zy v hv, absent, piv⟩
    · have flip : f (add z a) := by
        apply mono _ late.2
        intro v hv
        by_cases e : v = a
        · exact .inr e
        · exact .inl (.inr ⟨hv, e⟩)
      have za : ¬ z a := fun h =>
        hz (mono (fun v p => p.elim id (fun e => e.symm ▸ h)) flip)
      have ya : y a := by
        apply Classical.byContradiction
        intro absent
        apply hz
        apply mono _ late.2
        intro v hv
        exact .inr ⟨hv, fun e => absent (e ▸ hv)⟩
      exact ⟨a, ya, fun h => za (xz a h), z, za, hz, flip⟩

theorem late_iff (r : Roster V) {f : Rule V} (mono : Mono f) (hidden : Votes V) :
    (∃ x y, Extends hidden x y ∧ Late f x y) ↔ Exposed f hidden := by
  constructor
  · rintro ⟨x, y, ⟨sub, frozen⟩, h⟩
    obtain ⟨v, hv, absent, piv⟩ := find_pivot mono r.names sub h (fun v _ _ => r.all v)
    exact ⟨v, (frozen v hv).resolve_left absent, piv⟩
  · rintro ⟨v, allowed, x, _, hx, flip⟩
    refine ⟨x, add x v, ⟨fun _ h => .inl h, ?_⟩, hx, flip⟩
    intro w p
    exact p.elim Or.inl (fun e => .inr (e.symm ▸ allowed))

/-- a records the exact outside votes and has no hidden members. -/
def Visible (hidden a x : Votes V) := Sub a x ∧ Sub x (join a hidden)

theorem visible_iff {f : Rule V} (mono : Mono f) (hidden a : Votes V) :
    (∃ x y, Visible hidden a x ∧ Extends hidden x y ∧ Late f x y) ↔
      ¬ f a ∧ f (join a hidden) := by
  constructor
  · rintro ⟨x, y, ⟨ax, xa⟩, ⟨_, yx⟩, hx, hy⟩
    refine ⟨fun ha => hx (mono ax ha), mono ?_ hy⟩
    exact fun v h => (yx v h).elim (xa v) Or.inr
  · intro h
    exact ⟨a, join a hidden, ⟨fun _ p => p, fun _ p => .inl p⟩,
      ⟨fun _ p => .inl p, fun _ p => p⟩, h⟩

/- Counts use classical propositions. Each ID appears once in the list. -/
noncomputable def selected (xs : List I) (p : I → Prop) : List I := by
  classical
  exact xs.filter (fun i => decide (p i))

noncomputable def count (xs : List I) (p : I → Prop) := (selected xs p).length

private theorem member {xs : List I} {p : I → Prop} {i : I} :
    i ∈ selected xs p ↔ i ∈ xs ∧ p i := by
  classical
  simp [selected]

private theorem unique {xs : List I} (nd : xs.Nodup) (p : I → Prop) :
    (selected xs p).Nodup := by
  classical
  exact nd.filter _

private theorem count_le {xs : List I} (nd : xs.Nodup) {p q : I → Prop}
    (inc : ∀ i, i ∈ xs → p i → q i) : count xs p ≤ count xs q := by
  apply (unique nd p).length_le_of_subset
  intro i hi
  obtain ⟨mem, h⟩ := member.mp hi
  exact member.mpr ⟨mem, inc i mem h⟩

def Maximum (feasible : (I → Votes V) → (I → Votes V) → Prop)
    (score : (I → Votes V) → (I → Votes V) → Nat) (k : Nat) : Prop :=
  (∀ x y, feasible x y → score x y ≤ k) ∧ (∃ x y, feasible x y ∧ score x y = k)

noncomputable def effects (ids : List I) (f : I → Rule V) (x y : I → Votes V) :=
  count ids (fun i => Late (f i) (x i) (y i))

/-- The product of per-ID feasible sets matters. Each ID has an allowed
    execution, and we can select all witnesses before forming the count. -/
private theorem product_max (ids : List I) (nd : ids.Nodup) (f : I → Rule V)
    (ok : I → Votes V → Votes V → Prop) (possible : I → Prop)
    (nonempty : ∀ i, ∃ x y, ok i x y)
    (pointwise : ∀ i, (∃ x y, ok i x y ∧ Late (f i) x y) ↔ possible i) :
    Maximum (fun x y => ∀ i, ok i (x i) (y i)) (effects ids f) (count ids possible) := by
  have upper (x y) (h : ∀ i, ok i (x i) (y i)) : effects ids f x y ≤ count ids possible :=
    count_le nd (fun i _ late => (pointwise i).mp ⟨_, _, h i, late⟩)
  have witness (i) : ∃ x y, ok i x y ∧ (possible i → Late (f i) x y) := by
    by_cases p : possible i
    · obtain ⟨x, y, h, late⟩ := (pointwise i).mpr p
      exact ⟨x, y, h, fun _ => late⟩
    · obtain ⟨x, y, h⟩ := nonempty i
      exact ⟨x, y, h, fun e => (p e).elim⟩
  let x := fun i => Classical.choose (witness i)
  let y := fun i => Classical.choose (Classical.choose_spec (witness i))
  have pair (i) : ok i (x i) (y i) ∧ (possible i → Late (f i) (x i) (y i)) :=
    Classical.choose_spec (Classical.choose_spec (witness i))
  have valid := fun i => (pair i).1
  exact ⟨upper, x, y, valid, Nat.le_antisymm (upper x y valid)
    (count_le nd (fun i _ => (pair i).2))⟩

theorem worst (r : Roster V) (ids : List I) (nd : ids.Nodup)
    (f : I → Rule V) (mono : ∀ i, Mono (f i)) (hidden : Votes V) :
    Maximum (fun x y => ∀ i, Extends hidden (x i) (y i))
      (effects ids f) (count ids (fun i => Exposed (f i) hidden)) := by
  apply product_max ids nd f (fun _ => Extends hidden)
  · intro i
    exact ⟨hidden, hidden, fun _ p => p, fun _ p => .inl p⟩
  · exact fun i => late_iff r (mono i) hidden

theorem visible_worst (ids : List I) (nd : ids.Nodup)
    (f : I → Rule V) (mono : ∀ i, Mono (f i)) (hidden : Votes V) (a : I → Votes V) :
    Maximum (fun x y => ∀ i, Visible hidden (a i) (x i) ∧ Extends hidden (x i) (y i))
      (effects ids f) (count ids (fun i => ¬ f i (a i) ∧ f i (join (a i) hidden))) := by
  apply product_max ids nd f (fun i x y => Visible hidden (a i) x ∧ Extends hidden x y)
  · intro i
    exact ⟨a i, a i, ⟨fun _ p => p, fun _ p => .inl p⟩,
      fun _ p => p, fun _ p => .inl p⟩
  · intro i
    simpa only [and_assoc] using visible_iff (mono i) hidden (a i)

/- Open service: every absence set of size at most g is tolerable if all
   remaining voters vote yes. Separately require t distinct yes votes for
   every success. Neither condition asserts scheduling or delivery. -/
structure Adequate (r : Roster V) (f : Rule V) (t g : Nat) : Prop where
  mono : Mono f
  need : ∀ x, f x → t ≤ count r.names x
  serve : ∀ absent, count r.names absent ≤ g → f (fun v => ¬ absent v)

private theorem count_in (r : Roster V) (xs : List V) :
    count r.names (fun v => v ∈ xs) ≤ xs.length := by
  apply (unique r.once _).length_le_of_subset
  intro v hv
  exact (member.mp hv).2

/-- Disable the first g pivotal voters (or all if there are fewer).
    Service must still hold using only the other pivotal votes. A positive
    floor rules out the constant-true rule, even when g covers the roster. -/
theorem support_lower {r : Roster V} {f : Rule V} {t g : Nat}
    (pos : 0 < t) (ok : Adequate r f t g) : t + g ≤ count r.names (Pivotal f) := by
  let piv := selected r.names (Pivotal f)
  let absent : Votes V := fun v => v ∈ piv.take g
  let remain : Votes V := fun v => v ∈ piv.drop g
  have parts : (piv.take g ++ piv.drop g).Nodup := by
    rw [List.take_append_drop]
    exact unique r.once _
  have disjoint := (List.nodup_append.mp parts).2.2
  have sub : Sub remain (fun v => ¬ absent v) :=
    fun v yes no => disjoint v no v yes rfl
  have live := ok.serve absent (Nat.le_trans (count_in r (piv.take g))
    (by rw [List.length_take]; exact Nat.min_le_left _ _))
  have enough : f remain := by
    apply Classical.byContradiction
    intro fail
    obtain ⟨v, enabled, missing, key⟩ :=
      find_pivot ok.mono r.names sub ⟨fail, live⟩ (fun w _ _ => r.all w)
    have mem : v ∈ piv := member.mpr ⟨r.all v, key⟩
    rw [← List.take_append_drop g piv] at mem
    exact (List.mem_append.mp mem).elim enabled missing
  have le := Nat.le_trans (ok.need remain enough) (count_in r (piv.drop g))
  rw [List.length_drop] at le
  change t + g ≤ piv.length
  omega

def threshold (xs : List V) (t : Nat) : Rule V := fun x => t ≤ count xs x

private theorem partition (xs : List V) (p : Votes V) :
    count xs p + count xs (fun v => ¬ p v) = xs.length := by
  classical
  unfold count selected
  induction xs with
  | nil => simp
  | cons v xs ih =>
    by_cases h : p v <;> simp [h] at ih ⊢ <;> omega

private theorem lift_count (r : Roster V) {xs : List V} (nd : xs.Nodup) (p : Votes V) :
    count xs p ≤ count r.names p := by
  apply (unique nd p).length_le_of_subset
  intro v hv
  exact member.mpr ⟨r.all v, (member.mp hv).2⟩

theorem threshold_ok (r : Roster V) {xs : List V} (nd : xs.Nodup) {t g : Nat}
    (len : xs.length = t + g) : Adequate r (threshold xs t) t g := by
  constructor
  · intro x y sub h
    exact Nat.le_trans h (count_le nd (fun v _ => sub v))
  · exact fun x h => Nat.le_trans h (lift_count r nd x)
  · intro absent bound
    have le := Nat.le_trans (lift_count r nd absent) bound
    have sum := partition xs absent
    unfold threshold
    omega

private theorem inside {xs : List V} (nd : xs.Nodup) {t : Nat} {v : V}
    (key : Pivotal (threshold xs t) v) : v ∈ xs := by
  obtain ⟨x, _, fail, pass⟩ := key
  apply Classical.byContradiction
  intro outside
  apply fail
  refine Nat.le_trans pass (count_le nd ?_)
  intro w hw h
  exact h.resolve_right (fun e => outside (e ▸ hw))

/-- The pivotal voters of the threshold are exactly its selected voters.
    Any missing member would contradict the general support lower bound. -/
theorem threshold_pivots (r : Roster V) {xs : List V} (nd : xs.Nodup) {t g : Nat}
    (pos : 0 < t) (len : xs.length = t + g) (v : V) :
    Pivotal (threshold xs t) v ↔ v ∈ xs := by
  refine ⟨inside nd, ?_⟩
  intro hv
  apply Classical.byContradiction
  intro absent
  let keys := Pivotal (threshold xs t)
  have nd' : (v :: selected r.names keys).Nodup :=
    List.nodup_cons.mpr ⟨fun h => absent (member.mp h).2, unique r.once _⟩
  have sub : v :: selected r.names keys ⊆ xs := by
    intro w hw
    rcases List.mem_cons.mp hw with e | h
    · exact e.symm ▸ hv
    · exact inside nd (member.mp h).2
  have le := nd'.length_le_of_subset sub
  rw [List.length_cons] at le
  have lo : t + g ≤ (selected r.names keys).length :=
    support_lower pos (threshold_ok r nd len)
  omega

/-- Choose each committee once, before the hidden set is known. Every new
    rule meets both open requirements. Its exact worst late count (by
    worst) is weakly smaller for every hidden set. No pointwise comparison
    at the same visible votes follows. -/
theorem replace (r : Roster V) (ids : List I) (nd : ids.Nodup) (f : I → Rule V)
    (t g : I → Nat) (pos : ∀ i, 0 < t i) (ok : ∀ i, Adequate r (f i) (t i) (g i)) :
    ∃ c : I → List V,
      (∀ i, (c i).Nodup ∧ (c i).length = t i + g i ∧
        Adequate r (threshold (c i) (t i)) (t i) (g i) ∧
        (∀ v, v ∈ c i → Pivotal (f i) v)) ∧
      ∀ hidden, count ids (fun i => Exposed (threshold (c i) (t i)) hidden) ≤
        count ids (fun i => Exposed (f i) hidden) := by
  let c := fun i => (selected r.names (Pivotal (f i))).take (t i + g i)
  have distinct (i) : (c i).Nodup :=
    (List.take_sublist _ _).nodup (unique r.once _)
  have len (i) : (c i).length = t i + g i :=
    (List.length_take).trans (Nat.min_eq_left (support_lower (pos i) (ok i)))
  have key (i v) (hv : v ∈ c i) : Pivotal (f i) v :=
    (member.mp (List.mem_of_mem_take hv)).2
  refine ⟨c, fun i => ⟨distinct i, len i, threshold_ok r (distinct i) (len i), key i⟩, ?_⟩
  intro hidden
  apply count_le nd
  rintro i _ ⟨v, lost, piv⟩
  exact ⟨v, lost, key i v (inside (distinct i) piv)⟩

#print axioms late_iff
#print axioms visible_iff
#print axioms worst
#print axioms visible_worst
#print axioms support_lower
#print axioms threshold_ok
#print axioms threshold_pivots
#print axioms replace

end AlignmentAtHome.R006.Quorum
