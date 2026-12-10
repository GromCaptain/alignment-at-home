-- SPDX-License-Identifier: Apache-2.0
/- R006 r1. See results/R006-joint/formal.md for the model and scope. -/
namespace AlignmentAtHome.R006.Joint

variable {P : Type}

abbrev Mark (P : Type) := P → Nat

def Below (x y : Mark P) := ∀ p, x p ≤ y p

structure Rule (P : Type) where
  take : Mark P
  give : Mark P

def fire (r : Rule P) (x : Mark P) : Mark P :=
  fun p => x p - r.take p + r.give p

/-- Take the input even where the output alone meets the target. -/
def need (r : Rule P) (y : Mark P) : Mark P :=
  fun p => r.take p + (y p - r.give p)

theorem predecessor (r : Rule P) (x y : Mark P) :
    Below (need r y) x ↔ Below r.take x ∧ Below y (fire r x) := by
  unfold Below need fire
  constructor
  · intro h
    constructor <;> intro p <;> have := h p <;> omega
  · rintro ⟨enabled, enough⟩ p
    have := enabled p
    have := enough p
    omega

def Up (basis : List (Mark P)) (x : Mark P) :=
  ∃ y, y ∈ basis ∧ Below y x

private theorem self {a : List (Mark P)} {x} (mem : x ∈ a) : Up a x :=
  ⟨x, mem, fun _ => Nat.le_refl _⟩

private theorem lift_up {a : List (Mark P)} {x y} (h : Up a x) (le : Below x y) :
    Up a y := by
  obtain ⟨z, mem, sub⟩ := h
  exact ⟨z, mem, fun p => Nat.le_trans (sub p) (le p)⟩

variable (rules : List (Rule P)) (goal : List (Mark P))

/-- Actual finite rule sequences, including the empty sequence.
    Each application is atomic and consumes all its inputs at once. -/
inductive Hits (rules : List (Rule P)) (goal : List (Mark P)) :
    Mark P → List (Rule P) → Prop where
  | now {x} : Up goal x → Hits rules goal x []
  | step {x r tail} : r ∈ rules → Below r.take x →
      Hits rules goal (fire r x) tail → Hits rules goal x (r :: tail)

def Bad (x : Mark P) := ∃ trace, Hits rules goal x trace

def expand (a : List (Mark P)) :=
  a ++ rules.flatMap (fun r => a.map (need r))

theorem expand_iff (a : List (Mark P)) (x : Mark P) :
    Up (expand rules a) x ↔ Up a x ∨
      ∃ r, r ∈ rules ∧ Below r.take x ∧ Up a (fire r x) := by
  constructor
  · rintro ⟨z, mem, le⟩
    rcases List.mem_append.mp mem with old | new
    · exact .inl ⟨z, old, le⟩
    obtain ⟨r, hr, found⟩ := List.mem_flatMap.mp new
    obtain ⟨y, hy, rfl⟩ := List.mem_map.mp found
    obtain ⟨enabled, enough⟩ := (predecessor r x y).mp le
    exact .inr ⟨r, hr, enabled, y, hy, enough⟩
  · rintro (⟨y, mem, le⟩ | ⟨r, hr, enabled, y, hy, enough⟩)
    · exact ⟨y, List.mem_append.mpr (.inl mem), le⟩
    · refine ⟨need r y, List.mem_append.mpr (.inr ?_), (predecessor r x y).mpr ⟨enabled, enough⟩⟩
      exact List.mem_flatMap.mpr ⟨r, hr, List.mem_map.mpr ⟨y, hy, rfl⟩⟩

/-- A basis may be compacted after every round. The only required property
    is equality of upward closures. The identity function also suffices. -/
structure Reduce (P : Type) where
  trim : List (Mark P) → List (Mark P)
  same : ∀ a x, Up (trim a) x ↔ Up a x

def plain (P : Type) : Reduce P := ⟨id, fun _ _ => Iff.rfl⟩

variable (red : Reduce P)

def stage : Nat → List (Mark P)
  | 0 => goal
  | n + 1 => red.trim (expand rules (stage n))

theorem stage_iff (n : Nat) (x : Mark P) :
    Up (stage rules goal red n) x ↔ ∃ trace, Hits rules goal x trace ∧ trace.length ≤ n := by
  induction n generalizing x with
  | zero =>
    constructor
    · intro h
      exact ⟨[], .now h, Nat.le_refl _⟩
    · rintro ⟨trace, h, le⟩
      cases h with
      | now done => exact done
      | step => simp at le
  | succ n ih =>
    rw [stage, red.same, expand_iff]
    constructor
    · rintro (old | ⟨r, hr, enabled, next⟩)
      · obtain ⟨trace, h, le⟩ := (ih x).mp old
        exact ⟨trace, h, Nat.le_succ_of_le le⟩
      · obtain ⟨trace, h, le⟩ := (ih _).mp next
        exact ⟨r :: trace, .step hr enabled h, Nat.succ_le_succ le⟩
    · rintro ⟨trace, h, le⟩
      cases h with
      | now done => exact .inl ((ih _).mpr ⟨[], .now done, Nat.zero_le _⟩)
      | @step x r tail hr enabled rest =>
        exact .inr ⟨r, hr, enabled, (ih _).mpr ⟨tail, rest, Nat.le_of_succ_le_succ le⟩⟩

theorem union_iff (x : Mark P) :
    (∃ n, Up (stage rules goal red n) x) ↔ Bad rules goal x := by
  constructor
  · rintro ⟨n, mem⟩
    obtain ⟨trace, hit, _⟩ := (stage_iff rules goal red n x).mp mem
    exact ⟨trace, hit⟩
  · rintro ⟨trace, hit⟩
    exact ⟨trace.length, (stage_iff rules goal red _ x).mpr ⟨trace, hit, Nat.le_refl _⟩⟩

/-- A negative certificate can overapproximate Bad. Check only generators
    and their single-step needs, then exclude the proposed starting point. -/
def Closed (a : List (Mark P)) :=
  (∀ y, y ∈ goal → Up a y) ∧ (∀ r, r ∈ rules → ∀ y, y ∈ a → Up a (need r y))

theorem closed_sound {a : List (Mark P)} (closed : Closed rules goal a)
    (x : Mark P) (bad : Bad rules goal x) : Up a x := by
  obtain ⟨trace, h⟩ := bad
  induction h with
  | now done =>
    obtain ⟨y, mem, le⟩ := done
    exact lift_up (closed.1 y mem) le
  | @step x r tail hr enabled _ ih =>
    obtain ⟨y, mem, enough⟩ := ih
    exact lift_up (closed.2 r hr y mem) ((predecessor r x y).mpr ⟨enabled, enough⟩)

theorem fixed_exact (n : Nat) (closed : Closed rules goal (stage rules goal red n))
    (x : Mark P) : Up (stage rules goal red n) x ↔ Bad rules goal x :=
  ⟨fun h => (union_iff rules goal red x).mp ⟨n, h⟩, closed_sound rules goal closed x⟩

/- Dickson's lemma. Extract a nondecreasing subsequence in one coordinate
   by repeatedly choosing a minimum over the remaining infinite tail. -/
private theorem minimum (p : Nat → Prop) (n : Nat) (w : p n) :
    ∃ k, p k ∧ ∀ j, p j → k ≤ j := by
  have aux (m : Nat) (ex : ∃ j, p j ∧ j ≤ m) : ∃ k, p k ∧ ∀ j, p j → k ≤ j := by
    induction m with
    | zero =>
      obtain ⟨j, h, le⟩ := ex
      exact ⟨j, h, by intros; omega⟩
    | succ m ih =>
      by_cases small : ∃ j, p j ∧ j ≤ m
      · exact ih small
      obtain ⟨j, h, le⟩ := ex
      refine ⟨j, h, ?_⟩
      intro i pi
      have : ¬ i ≤ m := fun e => small ⟨i, pi, e⟩
      omega
  exact aux n ⟨n, w, Nat.le_refl n⟩

private def Increasing (g : Nat → Nat) := ∀ ⦃i j⦄, i < j → g i < g j

private theorem subsequence (a : Nat → Nat) :
    ∃ g, Increasing g ∧ ∀ ⦃i j⦄, i < j → a (g i) ≤ a (g j) := by
  have ex (lo : Nat) : ∃ k, lo ≤ k ∧ ∀ j, lo ≤ j → a k ≤ a j := by
    obtain ⟨_, ⟨k, ge, rfl⟩, le⟩ :=
      minimum (fun v => ∃ j, lo ≤ j ∧ a j = v) (a lo) ⟨lo, Nat.le_refl _, rfl⟩
    exact ⟨k, ge, fun j h => le _ ⟨j, h, rfl⟩⟩
  let g : Nat → Nat := Nat.rec (Classical.choose (ex 0))
    (fun _ prev => Classical.choose (ex (prev + 1)))
  have spec (i : Nat) : ∀ j, g i ≤ j → a (g i) ≤ a j := by
    cases i with
    | zero =>
      intro j _
      exact (Classical.choose_spec (ex 0)).2 j (Nat.zero_le _)
    | succ i =>
      intro j le
      have h := Classical.choose_spec (ex (g i + 1))
      exact h.2 j (Nat.le_trans h.1 le)
  have inc : Increasing g := by
    intro i j lt
    induction j with
    | zero => omega
    | succ j ih =>
      have next : g j < g (j+1) := (Classical.choose_spec (ex (g j + 1))).1
      by_cases e : i = j
      · exact e.symm ▸ next
      exact Nat.lt_trans (ih (by omega)) next
  exact ⟨g, inc, fun i _ h => spec i _ (Nat.le_of_lt (inc h))⟩

private theorem refine_places (places : List P) (a : Nat → Mark P) :
    ∃ g, Increasing g ∧ ∀ p, p ∈ places → ∀ ⦃i j⦄, i < j → a (g i) p ≤ a (g j) p := by
  induction places with
  | nil => exact ⟨id, fun _ _ h => h, by simp⟩
  | cons p ps ih =>
    obtain ⟨g, inc, ordered⟩ := ih
    obtain ⟨h, inc', mono⟩ := subsequence (fun i => a (g i) p)
    refine ⟨fun i => g (h i), fun _ _ le => inc (inc' le), ?_⟩
    intro q mem i j le
    rcases List.mem_cons.mp mem with rfl | old
    · exact mono le
    · exact ordered q old (inc' le)

theorem dickson (places : List P) (all : ∀ p, p ∈ places) (a : Nat → Mark P) :
    ∃ i j, i < j ∧ Below (a i) (a j) := by
  obtain ⟨g, inc, le⟩ := refine_places places a
  exact ⟨g 0, g 1, inc (by decide), fun p => le p (all p) (by decide)⟩

private theorem grows {n m : Nat} (le : n ≤ m) {x : Mark P}
    (h : Up (stage rules goal red n) x) : Up (stage rules goal red m) x := by
  obtain ⟨trace, hit, short⟩ := (stage_iff rules goal red n x).mp h
  exact (stage_iff rules goal red m x).mpr ⟨trace, hit, Nat.le_trans short le⟩

private theorem closed_if (n : Nat)
    (stop : ∀ x, Up (stage rules goal red (n+1)) x → Up (stage rules goal red n) x) :
    Closed rules goal (stage rules goal red n) := by
  constructor
  · exact fun _ mem => grows rules goal red (Nat.zero_le n) (self mem)
  · intro r hr y mem
    apply stop
    rw [stage, red.same]
    exact self (List.mem_append.mpr (.inr
      (List.mem_flatMap.mpr ⟨r, hr, List.mem_map.mpr ⟨y, mem, rfl⟩⟩)))

/-- Termination is on upward closure. Raw lists may keep duplicates forever. -/
theorem termination (places : List P) (all : ∀ p, p ∈ places) :
    ∃ n, Closed rules goal (stage rules goal red n) := by
  apply Classical.byContradiction
  intro never
  have ex (n : Nat) : ∃ x, Up (stage rules goal red (n+1)) x ∧ ¬ Up (stage rules goal red n) x := by
    apply Classical.byContradiction
    intro none
    apply never
    refine ⟨n, closed_if rules goal red n ?_⟩
    intro x h
    exact Classical.byContradiction (fun old => none ⟨x, h, old⟩)
  let a := fun n => Classical.choose (ex n)
  have added (n) : Up (stage rules goal red (n+1)) (a n) ∧ ¬ Up (stage rules goal red n) (a n) :=
    Classical.choose_spec (ex n)
  obtain ⟨i, j, lt, le⟩ := dickson places all a
  exact (added j).2 (lift_up (grows rules goal red lt (added i).1) le)

theorem safe_iff (places : List P) (all : ∀ p, p ∈ places) (x : Mark P) :
    ¬ Bad rules goal x ↔ ∃ a, Closed rules goal a ∧ ¬ Up a x := by
  constructor
  · intro safe
    obtain ⟨n, done⟩ := termination rules goal (plain P) places all
    exact ⟨_, done, fun h => safe ((fixed_exact rules goal (plain P) n done x).mp h)⟩
  · rintro ⟨a, closed, outside⟩ hit
    exact outside (closed_sound rules goal closed x hit)

/- A replay witness at a basis point also works at every larger marking.
   Together with closure this verifies exact coverage without trusting
   the order of the search, pruning, or the choice of a stopping round. -/
theorem replay {x : Mark P} {trace} (hit : Hits rules goal x trace) :
    ∀ y, Below x y → Hits rules goal y trace := by
  induction hit with
  | now done => exact fun _ le => .now (lift_up done le)
  | @step x r tail hr enabled _ ih =>
    intro y le
    refine .step hr (fun p => Nat.le_trans (enabled p) (le p)) (ih _ ?_)
    intro p
    unfold fire
    have := le p
    omega

theorem certificate {a : List (Mark P)} (closed : Closed rules goal a)
    (witness : ∀ y, y ∈ a → Bad rules goal y) (x : Mark P) :
    Up a x ↔ Bad rules goal x := by
  refine ⟨?_, closed_sound rules goal closed x⟩
  rintro ⟨y, mem, le⟩
  obtain ⟨trace, hit⟩ := witness y mem
  exact ⟨trace, replay rules goal hit x le⟩

def MinimalBad (x : Mark P) :=
  Bad rules goal x ∧ ∀ y, Bad rules goal y → Below y x → x = y

private theorem antisymm {x y : Mark P} (a : Below x y) (b : Below y x) : x = y :=
  funext (fun p => Nat.le_antisymm (a p) (b p))

theorem minimal_iff {a : List (Mark P)} (closed : Closed rules goal a)
    (witness : ∀ y, y ∈ a → Bad rules goal y)
    (anti : ∀ u, u ∈ a → ∀ v, v ∈ a → Below u v → u = v) (x : Mark P) :
    x ∈ a ↔ MinimalBad rules goal x := by
  constructor
  · intro mem
    refine ⟨witness _ mem, ?_⟩
    intro y bad le
    obtain ⟨z, mz, sub⟩ := closed_sound rules goal closed y bad
    have eq := anti z mz x mem (fun p => Nat.le_trans (sub p) (le p))
    exact antisymm (eq ▸ sub) le
  · rintro ⟨bad, least⟩
    obtain ⟨y, mem, le⟩ := closed_sound rules goal closed x bad
    rw [least y (witness _ mem) le]
    exact mem

/- Compile one global closure into ordinary rules. A phase step tests and
   returns its control token. Only the switch moves it to the other place.
   No transition ever consumes cumulative weight. -/
inductive Place (P : Type) where
  | stock (p : P)
  | opened
  | closed
  | score

structure State (P : Type) where
  stock : Mark P
  active : Bool
  score : Nat

inductive Action (P : Type) where
  | before (r : Rule P)
  | close
  | after (r : Rule P) (weight : Nat)

def vector (x : Mark P) (a b k : Nat) : Mark (Place P)
  | .stock p => x p
  | .opened => a
  | .closed => b
  | .score => k

def encode (s : State P) : Mark (Place P) :=
  vector s.stock s.active.toNat (!s.active).toNat s.score

def compile : Action P → Rule (Place P)
  | .before r => ⟨vector r.take 1 0 0, vector r.give 1 0 0⟩
  | .close => ⟨vector (fun _ => 0) 1 0 0, vector (fun _ => 0) 0 1 0⟩
  | .after r w => ⟨vector r.take 0 1 0, vector r.give 0 1 w⟩

def Enabled (s : State P) : Action P → Prop
  | .before r => s.active = true ∧ Below r.take s.stock
  | .close => s.active = true
  | .after r _ => s.active = false ∧ Below r.take s.stock

def advance (s : State P) : Action P → State P
  | .before r => {s with stock := fire r s.stock}
  | .close => {s with active := false}
  | .after r w => {s with stock := fire r s.stock, score := s.score + w}

inductive Reaches (acts : List (Action P)) (limit : Nat) : State P → Prop where
  | now {s} : limit ≤ s.score → Reaches acts limit s
  | step {s a} : a ∈ acts → Enabled s a → Reaches acts limit (advance s a) →
      Reaches acts limit s

private theorem controls (x y : Mark P) (a b c d i j : Nat) :
    Below (vector x a b i) (vector y c d j) ↔
      Below x y ∧ a ≤ c ∧ b ≤ d ∧ i ≤ j := by
  constructor
  · exact fun h => ⟨fun p => h (.stock p), h .opened, h .closed, h .score⟩
  · rintro ⟨stocks, op, cl, sc⟩ p
    cases p with
    | stock v => exact stocks v
    | opened => exact op
    | closed => exact cl
    | score => exact sc

private theorem enabled_iff (s : State P) (a : Action P) :
    Below (compile a).take (encode s) ↔ Enabled s a := by
  rcases s with ⟨x, b, i⟩
  cases a <;> cases b <;> simp [encode, compile, controls, Enabled] <;> simp [Below]

private theorem advance_eq (s : State P) (a : Action P) (h : Enabled s a) :
    fire (compile a) (encode s) = encode (advance s a) := by
  funext p
  rcases s with ⟨x, b, i⟩
  cases a <;> cases b <;> cases p <;>
    simp [Enabled, advance, encode, compile, fire, vector] at h ⊢

def target (P : Type) (limit : Nat) : Mark (Place P) :=
  vector (fun _ => 0) 0 0 limit

private theorem target_iff (s : State P) (limit : Nat) :
    Up [target P limit] (encode s) ↔ limit ≤ s.score := by
  simp [Up, target, encode, controls]
  simp [Below]

/-- For a closed-prefix threshold query use limit = K + 1 and initial
    state with active = true and score = 0. Include Action.close. -/
theorem phase_iff (acts : List (Action P)) (limit : Nat) (s : State P) :
    Bad (acts.map compile) [target P limit] (encode s) ↔ Reaches acts limit s := by
  constructor
  · rintro ⟨trace, hit⟩
    generalize eq : encode s = x at hit
    induction hit generalizing s with
    | now done => exact .now ((target_iff s limit).mp (eq.symm ▸ done))
    | step mem enabled _ ih =>
      obtain ⟨a, ha, rfl⟩ := List.mem_map.mp mem
      subst_vars
      have h := (enabled_iff s a).mp enabled
      exact .step ha h (ih _ (advance_eq s a h).symm)
  · intro reaches
    induction reaches with
    | now done => exact ⟨[], .now ((target_iff _ _).mpr done)⟩
    | @step s a mem enabled _ ih =>
      obtain ⟨trace, hit⟩ := ih
      rw [← advance_eq s a enabled] at hit
      exact ⟨_, .step (List.mem_map.mpr ⟨_, mem, rfl⟩) ((enabled_iff s a).mpr enabled) hit⟩

#print axioms predecessor
#print axioms expand_iff
#print axioms stage_iff
#print axioms union_iff
#print axioms closed_sound
#print axioms fixed_exact
#print axioms dickson
#print axioms termination
#print axioms safe_iff
#print axioms certificate
#print axioms minimal_iff
#print axioms phase_iff

end AlignmentAtHome.R006.Joint
