-- SPDX-License-Identifier: Apache-2.0
/- R006 r1. See results/R006-branching/formal.md for interpretation. -/
namespace AlignmentAtHome.R006.Branching

variable {X : Type}

abbrev Law (X : Type) := X → List X → Nat → Prop

structure Rules (X : Type) where
  before : X → List X → Prop
  after : Law X

/-- true means the latch is still open. Count only effects after it closes. -/
def law (r : Rules X) : Bool → Law X
  | true => fun x cs w => r.before x cs ∧ w = 0
  | false => r.after

/-- Any occurrence may take a local step. No test can inspect its neighbors.
    No step is compulsory before stopping the prefix. -/
inductive Run (f : Law X) : List X → Nat → List X → Prop where
  | idle (xs) : Run f xs 0 xs
  | step {l x t cs w n endState} :
      f x cs w → Run f (l ++ cs ++ t) n endState →
      Run f (l ++ [x] ++ t) (w + n) endState

variable {f : Law X} {r : Rules X} {root xs ys zs : List X} {n m : Nat}

theorem Run.join (a : Run f xs n ys) (b : Run f ys m zs) :
    Run f xs (n + m) zs := by
  induction a with
  | idle => simpa using b
  | step h _ ih => rw [Nat.add_assoc]; exact .step h (ih b)

theorem Run.frame (a : Run f xs n ys) (left right : List X) :
    Run f (left ++ xs ++ right) n (left ++ ys ++ right) := by
  induction a with
  | idle => exact .idle _
  | @step l x t cs w k last h _ ih =>
    have tail : Run f ((left ++ l) ++ cs ++ (t ++ right)) k (left ++ last ++ right) := by
      simpa only [List.append_assoc] using ih
    simpa only [List.append_assoc] using
      (Run.step (l := left ++ l) (t := t ++ right) h tail)

theorem Run.combine {us vs : List X} (a : Run f xs n ys) (b : Run f us m vs) :
    Run f (xs ++ us) (n + m) (ys ++ vs) := by
  have one : Run f (xs ++ us) n (ys ++ us) := by simpa using a.frame [] us
  have two : Run f (ys ++ us) m (ys ++ vs) := by simpa using b.frame ys []
  exact one.join two

/-- Starting open allows one common closure between phases. Starting closed
    permits only the second phase. Both runs may be empty. -/
def Can (r : Rules X) : Bool → List X → Nat → Prop
  | true, xs, n => ∃ mid ys, Run (law r true) xs 0 mid ∧ Run (law r false) mid n ys
  | false, xs, n => ∃ ys, Run (law r false) xs n ys

def Bounded (r : Rules X) (root : List X) (k : Nat) :=
  ∀ n, Can r true root n → n ≤ k

private theorem zero (r : Rules X) (b : Bool) (xs : List X) : Can r b xs 0 := by
  cases b
  · exact ⟨_, .idle xs⟩
  · exact ⟨_, _, .idle xs, .idle xs⟩

/-- Synchronize two arbitrary local episodes. Run both open prefixes first,
    close once, then run both closed suffixes, retaining both rewards. -/
theorem synchronize {b : Bool} (a : Can r b xs n) (c : Can r b ys m) :
    Can r b (xs ++ ys) (n + m) := by
  cases b
  · obtain ⟨_, u⟩ := a
    obtain ⟨_, v⟩ := c
    exact ⟨_, u.combine v⟩
  · obtain ⟨_, _, u, v⟩ := a
    obtain ⟨_, _, s, t⟩ := c
    exact ⟨_, _, u.combine s, v.combine t⟩

def Seen (r : Rules X) (root : List X) : Bool → List X → Prop
  | true, xs => Run (law r true) root 0 xs
  | false, xs => ∃ mid n, Run (law r true) root 0 mid ∧ Run (law r false) mid n xs

def Live (r : Rules X) (root : List X) (b : Bool) (x : X) :=
  ∃ xs, Seen r root b xs ∧ x ∈ xs

private theorem close_seen (h : Seen r root true xs) : Seen r root false xs :=
  ⟨_, _, h, .idle xs⟩

private theorem advance {b : Bool} {l t cs : List X} {x w}
    (seen : Seen r root b (l ++ [x] ++ t)) (rule : law r b x cs w) :
    Seen r root b (l ++ cs ++ t) := by
  have one : Run (law r b) (l ++ [x] ++ t) (w + 0) (l ++ cs ++ t) :=
    .step rule (.idle _)
  cases b
  · obtain ⟨mid, _, start, last⟩ := seen
    exact ⟨mid, _, start, last.join one⟩
  · obtain ⟨_, rfl⟩ := rule
    exact Run.join seen one

private theorem prepend {b : Bool} {x w} (rule : law r b x xs w) (a : Can r b xs n) :
    Can r b [x] (w + n) := by
  have one : Run (law r b) [x] w xs := by
    simpa using (Run.step (l := []) (t := []) rule (.idle _))
  cases b
  · obtain ⟨_, last⟩ := a
    exact ⟨_, one.join last⟩
  · obtain ⟨_, rfl⟩ := rule
    obtain ⟨_, _, start, last⟩ := a
    rw [Nat.zero_add]
    exact ⟨_, _, one.join start, last⟩

def value (p : X → Nat) (xs : List X) := (xs.map p).sum

/-- Only reachable single-token types need certificates. A rule has to
    pay its entire output list, including repeated children. -/
structure Pays (r : Rules X) (root : List X) (p : Bool → X → Nat) : Prop where
  rule : ∀ ⦃b x cs w⦄, Live r root b x → law r b x cs w → w + value (p b) cs ≤ p b x
  close : ∀ ⦃x⦄, Live r root true x → p false x ≤ p true x

private theorem step_bound {p : Bool → X → Nat} (pay : Pays r root p)
    {b : Bool} (a : Run (law r b) xs n ys) (seen : Seen r root b xs) :
    Seen r root b ys ∧ n + value (p b) ys ≤ value (p b) xs := by
  induction a with
  | idle => exact ⟨seen, by simp⟩
  | @step l x t cs w k last rule _ ih =>
    obtain ⟨reach, bound⟩ := ih (advance seen rule)
    have charge := pay.rule ⟨_, seen, by simp⟩ rule
    refine ⟨reach, ?_⟩
    simp [value] at bound charge ⊢
    omega

private theorem close_bound {p : Bool → X → Nat} (pay : Pays r root p)
    (live : ∀ x, x ∈ xs → Live r root true x) :
    value (p false) xs ≤ value (p true) xs := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    exact Nat.add_le_add (pay.close (live x (by simp)))
      (ih (fun y mem => live y (List.mem_cons_of_mem _ mem)))

/-- Sufficiency for any interleaving and every finite stopping point. -/
theorem upper {p : Bool → X → Nat} (pay : Pays r root p) {b : Bool}
    (seen : Seen r root b xs) (a : Can r b xs n) : n ≤ value (p b) xs := by
  cases b
  · obtain ⟨_, last⟩ := a
    have := (step_bound pay last seen).2
    omega
  · obtain ⟨_, _, start, last⟩ := a
    obtain ⟨reach, first⟩ := step_bound pay start seen
    have bridge := close_bound pay (fun x mem => ⟨_, reach, mem⟩)
    have second := (step_bound pay last (close_seen reach)).2
    omega

private theorem isolate {k : Nat} (cap : Bounded r root k) {b : Bool} {x}
    (live : Live r root b x) (a : Can r b [x] n) : n ≤ k := by
  obtain ⟨xs, seen, mem⟩ := live
  obtain ⟨l, t, e⟩ := List.append_of_mem mem
  have whole : Can r b xs n := by
    rw [e]
    simpa using synchronize (zero r b l) (synchronize a (zero r b t))
  cases b
  · obtain ⟨mid, m, start, before⟩ := seen
    obtain ⟨_, last⟩ := whole
    have := cap (m + n) ⟨mid, _, start, before.join last⟩
    omega
  · obtain ⟨mid, _, before, last⟩ := whole
    exact cap n ⟨mid, _, Run.join seen before, last⟩

private theorem has_max (P : Nat → Prop) (base : P 0) (k : Nat)
    (cap : ∀ i, P i → i ≤ k) : ∃ n, P n ∧ ∀ i, P i → i ≤ n := by
  induction k with
  | zero => exact ⟨0, base, cap⟩
  | succ k ih =>
    by_cases h : P (k + 1)
    · exact ⟨_, h, cap⟩
    apply ih
    intro i hi
    have := cap i hi
    have ne : i ≠ k + 1 := fun e => h (e ▸ hi)
    omega

/-- Independent singleton witnesses can be realized together, even when
    their open prefixes have different lengths and some never branch. -/
theorem collect {p : X → Nat} {b : Bool} (each : ∀ x, x ∈ xs → Can r b [x] (p x)) :
    Can r b xs (value p xs) := by
  induction xs with
  | nil => exact zero r b []
  | cons x xs ih =>
    exact synchronize (each x (by simp)) (ih (fun y mem => each y (List.mem_cons_of_mem _ mem)))

private theorem children_live {b : Bool} {x w} (live : Live r root b x)
    (rule : law r b x xs w) (y) (mem : y ∈ xs) : Live r root b y := by
  obtain ⟨zs, seen, h⟩ := live
  obtain ⟨l, t, e⟩ := List.append_of_mem h
  have here : Seen r root b (l ++ [x] ++ t) := by simpa [e] using seen
  exact ⟨_, advance here rule, by simp [mem]⟩

/-- Necessity with attainment. Under any finite root bound, one potential
    gives the exact maximum from every reachable state in either phase. -/
theorem exact_potential {k : Nat} (cap : Bounded r root k) :
    ∃ p, Pays r root p ∧ ∀ b xs, Seen r root b xs →
      Can r b xs (value (p b) xs) ∧ ∀ n, Can r b xs n → n ≤ value (p b) xs := by
  have ex (b x) : ∃ n, Live r root b x →
      Can r b [x] n ∧ ∀ i, Can r b [x] i → i ≤ n := by
    by_cases live : Live r root b x
    · obtain ⟨n, h⟩ := has_max (Can r b [x]) (zero r b [x]) k
        (fun _ a => isolate cap live a)
      exact ⟨n, fun _ => h⟩
    · exact ⟨0, fun h => (live h).elim⟩
  let p := fun b x => Classical.choose (ex b x)
  have at_type (b x) (live : Live r root b x) :
      Can r b [x] (p b x) ∧ ∀ i, Can r b [x] i → i ≤ p b x :=
    Classical.choose_spec (ex b x) live
  have pay : Pays r root p := by
    constructor
    · intro b x cs w live rule
      apply (at_type b x live).2
      exact prepend rule (collect (fun y mem => (at_type b y (children_live live rule y mem)).1))
    · intro x live
      obtain ⟨xs, seen, mem⟩ := live
      have closed := (at_type false x ⟨xs, close_seen seen, mem⟩).1
      obtain ⟨_, last⟩ := closed
      exact (at_type true x ⟨xs, seen, mem⟩).2 _ ⟨[x], _, .idle _, last⟩
  refine ⟨p, pay, ?_⟩
  intro b xs seen
  exact ⟨collect (fun x mem => (at_type b x ⟨xs, seen, mem⟩).1),
    fun _ a => upper pay seen a⟩

theorem bound_iff (r : Rules X) (root : List X) (k : Nat) :
    Bounded r root k ↔ ∃ p, Pays r root p ∧ value (p true) root ≤ k := by
  have start : Seen r root true root := Run.idle _
  constructor
  · intro cap
    obtain ⟨p, pay, exactness⟩ := exact_potential cap
    exact ⟨p, pay, cap _ (exactness true root start).1⟩
  · rintro ⟨p, pay, le⟩ n a
    exact Nat.le_trans (upper pay start a) le

/- The phase-tagged grammar used for certificates. First check reachability
   by following single children, ignoring siblings. This is exact because a
   sibling can always remain idle while the selected occurrence evolves. -/
inductive Marked (r : Rules X) (root : List X) : Bool → X → Prop where
  | start {x} : x ∈ root → Marked r root true x
  | close {x} : Marked r root true x → Marked r root false x
  | child {b x cs w y} : Marked r root b x → law r b x cs w → y ∈ cs → Marked r root b y

private theorem propagate {b : Bool} (a : Run (law r b) xs n ys)
    (known : ∀ x, x ∈ xs → Marked r root b x) : ∀ y, y ∈ ys → Marked r root b y := by
  induction a with
  | idle => assumption
  | @step l x t cs w k last rule _ ih =>
    apply ih
    intro y mem
    rcases List.mem_append.mp mem with left | right
    · rcases List.mem_append.mp left with keep | child
      · exact known _ (by simp [keep])
      · exact .child (known x (by simp)) rule child
    · exact known _ (by simp [right])

theorem marked_iff (r : Rules X) (root : List X) (b : Bool) (x : X) :
    Marked r root b x ↔ Live r root b x := by
  constructor
  · intro mark
    induction mark with
    | start mem => exact ⟨root, Run.idle _, mem⟩
    | close _ ih =>
      obtain ⟨_, seen, mem⟩ := ih
      exact ⟨_, close_seen seen, mem⟩
    | child _ rule mem ih => exact children_live ih rule _ mem
  · rintro ⟨ys, seen, mem⟩
    have init : ∀ y, y ∈ root → Marked r root true y := fun _ h => .start h
    cases b
    · obtain ⟨_, _, start, last⟩ := seen
      exact propagate last (fun y h => .close (propagate start init y h)) x mem
    · exact propagate seen init x mem

/-- A finite derivation forest. Independent leaves may switch phase at
    different depths. The emitted weight counts multiplicity on expansion. -/
inductive Forest (r : Rules X) : Bool → List X → Nat → Prop where
  | skip (b xs) : Forest r b xs 0
  | combine {b xs ys n m} : Forest r b xs n → Forest r b ys m → Forest r b (xs ++ ys) (n + m)
  | expand {b x cs w n} : law r b x cs w → Forest r b cs n → Forest r b [x] (w + n)
  | close {x n} : Forest r false [x] n → Forest r true [x] n

theorem realize {b : Bool} (h : Forest r b xs n) : Can r b xs n := by
  induction h with
  | skip => exact zero _ _ _
  | combine _ _ i j => exact synchronize i j
  | expand rule _ i => exact prepend rule i
  | @close x _ _ i =>
    obtain ⟨_, last⟩ := i
    exact ⟨[x], _, .idle _, last⟩

private theorem split_one {b x} (tree : Forest r b [x] n) (eq : [x] = xs ++ ys) :
    ∃ i j, Forest r b xs i ∧ Forest r b ys j ∧ n = i + j := by
  rcases List.append_eq_singleton_iff.mp eq.symm with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact ⟨0, n, .skip _ _, tree, (Nat.zero_add _).symm⟩
  · exact ⟨n, 0, tree, .skip _ _, rfl⟩

private theorem split_forest {b} (tree : Forest r b zs n) (eq : zs = xs ++ ys) :
    ∃ i j, Forest r b xs i ∧ Forest r b ys j ∧ n = i + j := by
  induction tree generalizing xs ys with
  | skip => exact ⟨0, 0, .skip _ _, .skip _ _, rfl⟩
  | expand rule children _ => exact split_one (.expand rule children) eq
  | close last _ => exact split_one (.close last) eq
  | combine left right ih jh =>
    rcases List.append_eq_append_iff.mp eq with ⟨u, rfl, e⟩ | ⟨u, e, rfl⟩
    · obtain ⟨_, _, a, b, sum⟩ := jh e
      exact ⟨_, _, left.combine a, b, by omega⟩
    · obtain ⟨_, _, a, b, sum⟩ := ih e
      exact ⟨_, _, a, b.combine right, by omega⟩

private theorem wrap {b} (a : Run (law r b) xs n ys) (tail : Forest r b ys m) :
    Forest r b xs (n + m) := by
  induction a with
  | idle => simpa using tail
  | @step l x t cs w k last rule _ ih =>
    obtain ⟨i, j, front, right, e⟩ := split_forest (ih tail) (xs := l ++ cs) (ys := t) rfl
    obtain ⟨u, v, left, children, d⟩ := split_forest front (xs := l) (ys := cs) rfl
    rw [show w + k + m = u + (w + v) + j by omega]
    exact (left.combine (.expand rule children)).combine right

private theorem switch_all (tree : Forest r false xs n) : Forest r true xs n := by
  induction xs generalizing n with
  | nil =>
    obtain ⟨ys, trace⟩ := realize tree
    have empty : ∀ {us zs m}, Run (law r false) us m zs → us = [] → m = 0 := by
      intro us zs m h
      cases h with
      | idle => exact fun _ => rfl
      | step => simp
    rw [empty trace rfl]
    exact .skip _ _
  | cons x xs ih =>
    obtain ⟨_, _, h, t, rfl⟩ := split_forest tree (xs := [x]) (ys := xs) rfl
    exact (Forest.close h).combine (ih t)

/-- Local switches in trees and one global closure yield exactly the same
    attainable finite totals, including gaps between possible totals. -/
theorem forest_iff (r : Rules X) (b : Bool) (xs : List X) (n : Nat) :
    Forest r b xs n ↔ Can r b xs n := by
  refine ⟨realize, ?_⟩
  intro a
  cases b
  · obtain ⟨_, last⟩ := a
    exact wrap last (.skip _ _)
  · obtain ⟨_, _, start, last⟩ := a
    simpa using wrap start (switch_all (wrap last (.skip _ _)))

theorem additive (r : Rules X) (b : Bool) (xs ys : List X) (n : Nat) :
    Can r b (xs ++ ys) n ↔ ∃ i j, Can r b xs i ∧ Can r b ys j ∧ n = i + j := by
  constructor
  · intro a
    obtain ⟨_, _, u, v, e⟩ := split_forest ((forest_iff _ _ _ _).2 a) (xs := xs) (ys := ys) rfl
    exact ⟨_, _, realize u, realize v, e⟩
  · rintro ⟨_, _, a, c, rfl⟩
    exact synchronize a c

theorem matching {p : Bool → X → Nat} (pay : Pays r root p)
    (tree : Forest r true root (value (p true) root)) :
    Bounded r root (value (p true) root) ∧ Can r true root (value (p true) root) :=
  ⟨(bound_iff _ _ _).2 ⟨p, pay, Nat.le_refl _⟩, realize tree⟩

/-- A path through a derivation with one unexpanded occurrence at its end.
    Charge each rule and the chosen sibling forests along the path. A
    returning path cannot change phase, so the path has a single phase. -/
inductive Spine (r : Rules X) (b : Bool) : X → X → Nat → Prop where
  | hole (x) : Spine r b x x 0
  | extend {x y z l t w i j k} :
      law r b x (l ++ [y] ++ t) w → Forest r b l i → Forest r b t j →
      Spine r b y z k → Spine r b x z (w + i + j + k)

theorem plug {b x y g} (path : Spine r b x y g) (tree : Forest r b [y] n) :
    Forest r b [x] (g + n) := by
  induction path with
  | hole => simpa using tree
  | @extend x y z l t w i j k rule left right _ ih =>
    have full := Forest.expand rule ((left.combine (ih tree)).combine right)
    rw [show w + i + j + k + n = w + (i + (k + n) + j) by omega]
    exact full

theorem unbounded {b x gain} (mark : Marked r root b x)
    (path : Spine r b x x gain) (positive : 0 < gain) :
    ∀ k, ¬ Bounded r root k := by
  have grow (k : Nat) : ∃ n, k < n ∧ Forest r b [x] n := by
    induction k with
    | zero => exact ⟨_, by simpa using positive, plug path (.skip _ _)⟩
    | succ k ih =>
      obtain ⟨_, le, tree⟩ := ih
      exact ⟨_, by omega, plug path tree⟩
  intro k cap
  obtain ⟨_, gt, tree⟩ := grow k
  exact Nat.not_lt_of_ge (isolate cap ((marked_iff _ _ _ _).1 mark) (realize tree)) gt

/- Nontrivial instances. A depth tag bounds duplication, but retaining
   the original token while issuing a spendable child removes the bound. -/
def splitDepth : Rules Nat where
  before := fun x cs => ∃ k, x = k + 1 ∧ cs = [k, k]
  after := fun x cs w => x = 0 ∧ cs = [] ∧ w = 1

theorem doubling (k : Nat) :
    Bounded splitDepth [k] (2 ^ k) ∧ Can splitDepth true [k] (2 ^ k) := by
  let p := fun (_ : Bool) (x : Nat) => 2 ^ x
  have pay : Pays splitDepth [k] p := by
    refine ⟨?_, fun _ _ => Nat.le_refl _⟩
    intro b x cs w _ rule
    cases b
    · obtain ⟨rfl, rfl, rfl⟩ := rule
      decide
    · obtain ⟨⟨j, rfl, rfl⟩, rfl⟩ := rule
      simp [value, p, Nat.pow_succ, Nat.mul_two]
  have tree (j : Nat) : Forest splitDepth true [j] (2 ^ j) := by
    induction j with
    | zero =>
      have one : law splitDepth false 0 [] 1 := ⟨rfl, rfl, rfl⟩
      exact .close (.expand one (.skip _ _))
    | succ j ih =>
      have split : law splitDepth true (j + 1) [j, j] 0 := ⟨⟨j, rfl, rfl⟩, rfl⟩
      simpa [Nat.pow_succ, Nat.mul_two] using Forest.expand split (ih.combine ih)
  have eq : value (p true) [k] = 2 ^ k := by simp [value, p]
  rw [← eq]
  exact matching pay (eq.symm ▸ tree k)

def retained : Rules Bool where
  before := fun x cs => x = true ∧ cs = [true, false]
  after := fun x cs w => x = false ∧ cs = [] ∧ w = 1

theorem retained_unbounded : ∀ k, ¬ Bounded retained [true] k := by
  have spend : law retained false false [] 1 := ⟨rfl, rfl, rfl⟩
  have child : Forest retained true [false] 1 := .close (.expand spend (.skip _ _))
  have split : law retained true true ([] ++ [true] ++ [false]) 0 := ⟨⟨rfl, rfl⟩, rfl⟩
  have path : Spine retained true true true 1 :=
    .extend (l := []) (t := [false]) split (.skip _ _) child (.hole _)
  exact unbounded (.start (by simp)) path (by decide)

#print axioms synchronize
#print axioms collect
#print axioms upper
#print axioms exact_potential
#print axioms bound_iff
#print axioms marked_iff
#print axioms realize
#print axioms forest_iff
#print axioms additive
#print axioms matching
#print axioms unbounded
#print axioms doubling
#print axioms retained_unbounded

end AlignmentAtHome.R006.Branching
