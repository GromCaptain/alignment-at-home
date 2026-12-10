-- SPDX-License-Identifier: Apache-2.0
import AlignmentAtHome.R006

/- R006 r1, loss of a recipient. See results/R006-failover/formal.md. -/
namespace AlignmentAtHome.R006.Recovery

/- Focus on one ID. Edge labels count *physical* new appends for this ID.
   The environment supplies a nonempty class of fair, no-stop trajectories.
   Infinite stuttering may represent termination without further effects. -/
structure Path (step : S → Nat → S → Prop) (s : S) where
  state : Nat → S
  count : Nat → Nat
  start : state 0 = s
  next : ∀ i, step (state i) (count i) (state (i + 1))

variable {S T : Type} {step : S → Nat → S → Prop} {s : S}

private theorem prefix_run (p : Path step s) (i : Nat) :
    ∃ n, Run step s n (p.state i) := by
  induction i with
  | zero => rw [p.start]; exact ⟨0, .nil s⟩
  | succ i ih =>
    obtain ⟨_, a⟩ := ih
    exact ⟨_, a.join (.cons (p.next i) (.nil _))⟩

/-- In the first history the ID still needs service. In the second it
    already appended, so even one more append violates uniqueness. Only
    the first continuation needs fairness. Safety covers all prefixes. -/
theorem lost_reply {other : T → Nat → T → Prop} {t : T} {rel : S → T → Prop}
    (sim : Sim step other rel) (same : rel s t)
    (fair : Path step s → Prop) (exists_fair : ∃ p, fair p)
    (service : ∀ p, fair p → ∃ i, 0 < p.count i) :
    ¬ Bounded other t 0 := by
  obtain ⟨p, f⟩ := exists_fair
  obtain ⟨i, pos⟩ := service p f
  obtain ⟨n, a⟩ := prefix_run p i
  intro safe
  have := offline_bound sim same safe (a.join (.cons (p.next i) (.nil _)))
  omega

/- Batch problem. Each coordinate is a distinct ID. In history x, a set bit
   means it already appended. In a recovery plan c, a set bit means withhold.
   Thus gap x c counts duplicates and gap c x counts omissions. -/
inductive Bits : Nat → Type where
  | nil : Bits 0
  | cons {m} : Bool → Bits m → Bits (m + 1)

variable {m : Nat}

def gap : {m : Nat} → Bits m → Bits m → Nat
  | _, .nil, .nil => 0
  | _, .cons a x, .cons b y => (a && !b).toNat + gap x y

theorem triangle (x c y : Bits m) : gap x y ≤ gap x c + gap c y := by
  induction x with
  | nil => cases c; cases y; decide
  | cons a x ih =>
    cases c with | cons b c =>
      cases y with | cons e y =>
        have := ih c y
        cases a <;> cases b <;> cases e <;> simp [gap] <;> omega

/-- There are two independent kinds of disagreement. On a coordinate
    where only x is done, charge either a duplicate in x or an omission in
    y. The reverse disagreement spends the other two allowances. -/
private theorem split_pair (x y : Bits m) (a b c d : Nat)
    (xy : gap x y ≤ a + b) (yx : gap y x ≤ c + d) :
    ∃ z, gap x z ≤ a ∧ gap z y ≤ b ∧ gap y z ≤ c ∧ gap z x ≤ d := by
  induction x generalizing a b c d with
  | nil =>
    cases y
    exact ⟨.nil, by simp [gap]⟩
  | cons i x ih =>
    cases y with | cons j y =>
      cases i <;> cases j <;> simp [gap] at xy yx
      · obtain ⟨z, h⟩ := ih y a b c d xy yx
        exact ⟨.cons false z, by simpa [gap] using h⟩
      · by_cases h : c = 0
        · obtain ⟨z, p⟩ := ih y a b c (d - 1) xy (by omega)
          exact ⟨.cons true z, by simp [gap]; omega⟩
        · obtain ⟨z, p⟩ := ih y a b (c - 1) d xy (by omega)
          exact ⟨.cons false z, by simp [gap]; omega⟩
      · by_cases h : a = 0
        · obtain ⟨z, p⟩ := ih y a (b - 1) c d (by omega) yx
          exact ⟨.cons true z, by simp [gap]; omega⟩
        · obtain ⟨z, p⟩ := ih y (a - 1) b c d (by omega) yx
          exact ⟨.cons false z, by simp [gap]; omega⟩
      · obtain ⟨z, h⟩ := ih y a b c d xy yx
        exact ⟨.cons true z, by simpa [gap] using h⟩

theorem pair_iff (x y : Bits m) (d o : Nat) :
    (∃ z, gap x z ≤ d ∧ gap z x ≤ o ∧ gap y z ≤ d ∧ gap z y ≤ o) ↔
    gap x y ≤ d + o ∧ gap y x ≤ d + o := by
  constructor
  · rintro ⟨z, h⟩
    have := triangle x z y
    have := triangle y z x
    omega
  · rintro ⟨xy, yx⟩
    obtain ⟨z, h⟩ := split_pair x y d o d o xy yx
    exact ⟨z, by omega⟩

/- A list of equiprobable tickets represents rational randomization.
   Score by totals to keep the arithmetic exact. The same list must work
   in every hidden history. Repeated plans are allowed. -/
def total (f : Bits m → Nat) : List (Bits m) → Nat
  | [] => 0
  | z :: zs => f z + total f zs

def dup (x : Bits m) := total (gap x)
def omitCount (x : Bits m) := total (fun z => gap z x)

theorem ticket_bound (x y : Bits m) (zs : List (Bits m)) :
    zs.length * gap x y ≤ dup x zs + omitCount y zs := by
  unfold dup omitCount
  induction zs with
  | nil => simp
  | cons z zs ih =>
    have := triangle x z y
    rw [List.length_cons, Nat.succ_mul, total, total]
    omega

private theorem tickets (x y : Bits m) (n a b c d : Nat)
    (xy : n * gap x y ≤ a + b) (yx : n * gap y x ≤ c + d) :
    ∃ zs, zs.length = n ∧ dup x zs ≤ a ∧ omitCount y zs ≤ b ∧
      dup y zs ≤ c ∧ omitCount x zs ≤ d := by
  induction n generalizing a b c d with
  | zero => exact ⟨[], by simp [dup, omitCount, total]⟩
  | succ n ih =>
    rw [Nat.succ_mul] at xy yx
    obtain ⟨z, h⟩ := split_pair x y (min a (gap x y)) (gap x y - a)
      (min c (gap y x)) (gap y x - c) (by omega) (by omega)
    obtain ⟨zs, len, p, q, r, s⟩ := ih (a - gap x z) (b - gap z y)
      (c - gap y z) (d - gap z x) (by omega) (by omega)
    refine ⟨z :: zs, by simp [len], ?_⟩
    unfold dup omitCount at *
    simp only [total]
    omega

theorem random_pair_iff (x y : Bits m) (n d o : Nat) :
    (∃ zs, zs.length = n ∧ dup x zs ≤ d ∧ omitCount x zs ≤ o ∧
      dup y zs ≤ d ∧ omitCount y zs ≤ o) ↔
    n * gap x y ≤ d + o ∧ n * gap y x ≤ d + o := by
  constructor
  · rintro ⟨zs, rfl, h⟩
    have := ticket_bound x y zs
    have := ticket_bound y x zs
    omega
  · rintro ⟨xy, yx⟩
    obtain ⟨zs, len, h⟩ := tickets x y n d o d o xy yx
    exact ⟨zs, len, by omega⟩

def constant (b : Bool) : (m : Nat) → Bits m
  | 0 => .nil
  | m + 1 => .cons b (constant b m)

private theorem extremes (m : Nat) :
    gap (constant true m) (constant false m) = m ∧
    gap (constant false m) (constant true m) = 0 := by
  induction m with
  | zero => decide
  | succ m ih => simp [constant, gap, ih, Nat.add_comm]

private theorem dominates (x z : Bits m) :
    gap x z ≤ gap (constant true m) z ∧ gap z x ≤ gap z (constant false m) := by
  induction x with
  | nil => cases z; decide
  | cons a x ih =>
    cases z with | cons b z =>
      have := ih z
      cases a <;> cases b <;> simp [constant, gap] <;> omega

private theorem worst (x : Bits m) (zs : List (Bits m)) :
    dup x zs ≤ dup (constant true m) zs ∧
    omitCount x zs ≤ omitCount (constant false m) zs := by
  unfold dup omitCount
  induction zs with
  | nil => simp [total]
  | cons z zs ih =>
    have := dominates x z
    simp only [total]
    omega

theorem full_iff (m d o : Nat) :
    (∃ z : Bits m, ∀ x, gap x z ≤ d ∧ gap z x ≤ o) ↔ m ≤ d + o := by
  obtain ⟨hi, lo⟩ := extremes m
  constructor
  · rintro ⟨z, h⟩
    have := triangle (constant true m) z (constant false m)
    have := h (constant true m)
    have := h (constant false m)
    omega
  · intro h
    obtain ⟨z, p⟩ := (pair_iff (constant true m) (constant false m) d o).2 (by omega)
    exact ⟨z, fun x => by have := dominates x z; omega⟩

theorem random_full_iff (m n d o : Nat) :
    (∃ zs : List (Bits m), zs.length = n ∧ ∀ x, dup x zs ≤ d ∧ omitCount x zs ≤ o) ↔
    n * m ≤ d + o := by
  obtain ⟨hi, lo⟩ := extremes m
  constructor
  · rintro ⟨zs, rfl, h⟩
    have b := ticket_bound (constant true m) (constant false m) zs
    rw [hi] at b
    have := h (constant true m)
    have := h (constant false m)
    omega
  · intro h
    obtain ⟨zs, len, p⟩ := (random_pair_iff (constant true m) (constant false m) n d o).2
      (by simp [hi, lo, h])
    exact ⟨zs, len, fun x => by have := worst x zs; omega⟩

/- Information that must survive if summaries also support union updates.
   The condition applies even if updating the summary is allowed access to
   the entire new batch. A merge of two summaries implies this condition. -/
def union : {m : Nat} → Bits m → Bits m → Bits m
  | _, .nil, .nil => .nil
  | _, .cons a x, .cons b y => .cons (a || b) (union x y)

def diff : {m : Nat} → Bits m → Bits m → Bits m
  | _, .nil, .nil => .nil
  | _, .cons a x, .cons b y => .cons (a && !b) (diff x y)

def size : {m : Nat} → Bits m → Nat
  | _, .nil => 0
  | _, .cons a x => a.toNat + size x

def Stable (h : Bits m → S) : Prop :=
  ∀ x y, h x = h y → ∀ z, h (union x z) = h (union y z)

private theorem complement_size (x : Bits m) :
    size x + gap (constant true m) x = m := by
  induction x with
  | nil => rfl
  | cons a x ih => cases a <;> simp [size, constant, gap] <;> omega

private theorem antisymm (x y : Bits m) (a : gap x y = 0) (b : gap y x = 0) : x = y := by
  induction x with
  | nil => cases y; rfl
  | cons i x ih =>
    cases y with | cons j y =>
      cases i <;> cases j <;> simp [gap] at a b ⊢ <;> first | omega | exact ih _ a b

private theorem complete (t x y : Bits m) (a : gap x t = 0) (b : gap y t = 0) :
    union x (diff t x) = t ∧ size (union y (diff t x)) + gap x y = size t := by
  induction t with
  | nil => cases x; cases y; exact ⟨rfl, rfl⟩
  | cons i t ih =>
    cases x with | cons j x =>
      cases y with | cons k y =>
        rw [gap] at a b
        obtain ⟨e, f⟩ := ih x y (by omega) (by omega)
        cases i <;> cases j <;> cases k <;>
          simp [union, diff, e, size, gap] at a b ⊢ <;> omega

private theorem least_witness (P : Bits m → Prop) (n : Nat)
    (ex : ∃ t, P t ∧ size t ≤ n) : ∃ t, P t ∧ ∀ x, P x → size t ≤ size x := by
  induction n with
  | zero =>
    obtain ⟨t, h, le⟩ := ex
    exact ⟨t, h, by intros; omega⟩
  | succ n ih =>
    by_cases small : ∃ t, P t ∧ size t ≤ n
    · exact ih small
    obtain ⟨t, h, le⟩ := ex
    refine ⟨t, h, ?_⟩
    intro x p
    have : ¬ size x ≤ n := fun e => small ⟨x, p, e⟩
    omega

theorem distinguishes {h : Bits m → S} (stable : Stable h) (t : Bits m)
    (least : ∀ u, h u = h t → size t ≤ size u)
    (x y : Bits m) (a : gap x t = 0) (b : gap y t = 0) (eq : h x = h y) : x = y := by
  have one (v w : Bits m) (p : gap v t = 0) (q : gap w t = 0)
      (same : h v = h w) : gap v w = 0 := by
    obtain ⟨e, f⟩ := complete t v w p q
    have he := stable v w same (diff t v)
    rw [e] at he
    have := least _ he.symm
    omega
  exact antisymm x y (one x y a b eq) (one y x b a eq.symm)

/-- Enumerate all choices of bits inside t, setting outside bits to false.
    Injection alone suffices, so no cardinality library is required. -/
private theorem subsets (t : Bits m) :
    ∃ k, k = size t ∧ ∃ f : Bits k → Bits m,
      (∀ x, gap (f x) t = 0) ∧ (∀ x y, f x = f y → x = y) := by
  induction t with
  | nil => exact ⟨0, rfl, id, by intro x; cases x; rfl, fun _ _ h => h⟩
  | cons i t ih =>
    obtain ⟨k, e, f, sub, inj⟩ := ih
    cases i with
    | false =>
      refine ⟨k, by simp [size, e], fun x => .cons false (f x), ?_, ?_⟩
      · intro x; simp [gap, sub]
      · intro x y he; exact inj x y (by simpa using he)
    | true =>
      let g : Bits (k + 1) → Bits (_ + 1) := fun | .cons b x => .cons b (f x)
      refine ⟨k + 1, by simp [size, e, Nat.add_comm], g, ?_, ?_⟩
      · intro x; cases x; simp [g, gap, sub]
      · intro x y he
        cases x; cases y
        simp [g] at he ⊢
        exact ⟨he.1, inj _ _ he.2⟩

private theorem absorbs (x y : Bits m) (sub : gap x y = 0) : union x y = y := by
  induction x with
  | nil => cases y; rfl
  | cons i x ih =>
    cases y with | cons j y =>
      rw [gap] at sub
      have e := ih y (by omega)
      cases i <;> cases j <;> simp [union, e] at sub ⊢

theorem interval {h : Bits m → S} (stable : Stable h) (t w : Bits m)
    (eq : h t = h (constant true m)) (sub : gap t w = 0) :
    h w = h (constant true m) := by
  have top : union (constant true m) w = constant true m := by
    clear sub eq t stable h
    induction w with
    | nil => rfl
    | cons i w ih => simp [constant, union, ih]
  simpa only [absorbs t w sub, top] using stable t _ eq w

private theorem injective_map {xs : List S} (nd : xs.Nodup) (f : S → T)
    (inj : ∀ x y, f x = f y → x = y) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨absent, tail⟩ := List.nodup_cons.mp nd
    apply List.nodup_cons.mpr
    refine ⟨fun h => ?_, ih tail⟩
    obtain ⟨y, mem, eq⟩ := List.mem_map.mp h
    exact absent (inj y x eq ▸ mem)

private theorem enumerate (n : Nat) :
    ∃ xs : List (Bits n), xs.length = 2 ^ n ∧ xs.Nodup ∧ ∀ x, x ∈ xs := by
  induction n with
  | zero => exact ⟨[.nil], rfl, by simp, by intro x; cases x; simp⟩
  | succ n ih =>
    obtain ⟨xs, len, nd, all⟩ := ih
    refine ⟨xs.map (.cons false) ++ xs.map (.cons true), ?_, ?_, ?_⟩
    · simp [len, Nat.pow_succ, Nat.mul_two]
    · apply List.nodup_append.mpr
      refine ⟨injective_map nd _ (by simp), injective_map nd _ (by simp), ?_⟩
      intro a ha b hb
      obtain ⟨_, _, rfl⟩ := List.mem_map.mp ha
      obtain ⟨_, _, rfl⟩ := List.mem_map.mp hb
      simp
    · intro x
      cases x with | cons i x => cases i <;> simp [all]

private theorem width_le {k w : Nat} (f : Bits k → Bits w)
    (inj : ∀ x y, f x = f y → x = y) : k ≤ w := by
  obtain ⟨xs, a, nd, _⟩ := enumerate k
  obtain ⟨ys, b, _, all⟩ := enumerate w
  have le := (injective_map nd f inj).length_le_of_subset (l₂ := ys) (fun {_} _ => all _)
  rw [List.length_map, a, b] at le
  exact Nat.le_of_not_gt (fun h => Nat.not_lt_of_ge le (Nat.pow_lt_pow_right (by decide) h))

/-- A set of at most w coordinates forces the full summary even if
    arbitrary additional bits are set. Pick it before learning which
    other stores survive. -/
theorem support_set {w : Nat} (h : Bits m → Bits w) (stable : Stable h) :
    ∃ t, size t ≤ w ∧ ∀ u, gap t u = 0 → h u = h (constant true m) := by
  obtain ⟨t, eq, least⟩ := least_witness (fun x => h x = h (constant true m))
    (size (constant true m)) ⟨_, rfl, Nat.le_refl _⟩
  obtain ⟨k, e, f, sub, inj⟩ := subsets t
  refine ⟨t, e ▸ width_le (fun x => h (f x)) ?_, fun u => interval stable t u eq⟩
  intro x y same
  exact inj x y (distinguishes stable t (fun u he => least u (he.trans eq))
    _ _ (sub x) (sub y) same)

/-- For each store choose a set within its width. In any survivor group
    that admits common decisions for indistinguishable histories, every
    superset of those stores' union misses at most d + o coordinates.
    In particular take that union itself. -/
theorem placement {I : Type} (width : I → Nat) (h : ∀ i, Bits m → Bits (width i))
    (stable : ∀ i, Stable (h i)) :
    ∃ t : I → Bits m, (∀ i, size (t i) ≤ width i) ∧
      ∀ (group : I → Prop) (d o : Nat),
        (∀ x y, (∀ i, group i → h i x = h i y) → gap x y ≤ d + o) →
        ∀ u, (∀ i, group i → gap (t i) u = 0) → m ≤ size u + d + o := by
  have ex := fun i => support_set (h i) (stable i)
  refine ⟨fun i => Classical.choose (ex i), fun i => (Classical.choose_spec (ex i)).1, ?_⟩
  intro group d o good u covers
  have near := good (constant true m) u
    (fun i gi => ((Classical.choose_spec (ex i)).2 u (covers i gi)).symm)
  have := complement_size u
  omega

def Works (h : Bits m → S) (plan : S → Bits m) (d o : Nat) : Prop :=
  ∀ x, gap x (plan (h x)) ≤ d ∧ gap (plan (h x)) x ≤ o

theorem common_plan {h : Bits m → S} {plan : S → Bits m} {d o : Nat}
    (ok : Works h plan d o) (x y : Bits m) (eq : h x = h y) : gap x y ≤ d + o := by
  have p := (ok x).1
  rw [eq] at p
  exact Nat.le_trans (triangle x (plan (h y)) y) (Nat.add_le_add p (ok y).2)

/-- Keep a prefix, padding with constant bits if the width exceeds m.
    This construction even merges by bitwise OR. -/
theorem bitmap (m w d o : Nat) (cap : m ≤ w + d + o) :
    ∃ (h : Bits m → Bits w) (plan : Bits w → Bits m),
      (∀ x y, h (union x y) = union (h x) (h y)) ∧ Works h plan d o := by
  induction w generalizing m with
  | zero =>
    obtain ⟨z, good⟩ := (full_iff m d o).2 (by omega)
    exact ⟨fun _ => .nil, fun _ => z, fun _ _ => rfl, good⟩
  | succ w ih =>
    cases m with
    | zero =>
      obtain ⟨h, p, merge, ok⟩ := ih 0 (by omega)
      refine ⟨fun x => .cons false (h x), fun _ => .nil, ?_, ?_⟩
      · intro x y; simp [union, merge]
      · intro x; cases x; simp [gap]
    | succ m =>
      obtain ⟨h, p, merge, ok⟩ := ih m (by omega)
      let encode : Bits (m + 1) → Bits (w + 1) := fun | .cons i x => .cons i (h x)
      let decode : Bits (w + 1) → Bits (m + 1) := fun | .cons i x => .cons i (p x)
      refine ⟨encode, decode, ?_, ?_⟩
      · intro x y; cases x; cases y; simp [encode, union, merge]
      · intro x
        cases x with | cons i x => cases i <;> simpa [encode, decode, gap] using ok x

private theorem gap_self (x : Bits m) : gap x x = 0 := by
  induction x with
  | nil => rfl
  | cons i x ih => cases i <;> simp [gap, ih]

theorem width_iff (m w d o : Nat) :
    (∃ (h : Bits m → Bits w) (plan : Bits w → Bits m),
      Stable h ∧ Works h plan d o) ↔ m ≤ w + d + o := by
  constructor
  · rintro ⟨h, plan, stable, ok⟩
    obtain ⟨t, small, same⟩ := support_set h stable
    have near := common_plan ok _ _ (same t (gap_self t)).symm
    have := complement_size t
    omega
  · intro cap
    obtain ⟨h, plan, merge, ok⟩ := bitmap m w d o cap
    exact ⟨h, plan, fun x y e z => by rw [merge, merge, e], ok⟩

#print axioms lost_reply
#print axioms pair_iff
#print axioms random_pair_iff
#print axioms full_iff
#print axioms random_full_iff
#print axioms distinguishes
#print axioms interval
#print axioms support_set
#print axioms placement
#print axioms common_plan
#print axioms bitmap
#print axioms width_iff

end AlignmentAtHome.R006.Recovery
