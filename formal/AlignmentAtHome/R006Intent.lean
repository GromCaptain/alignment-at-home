-- SPDX-License-Identifier: Apache-2.0
/- R006 r1. See results/R006-intent/formal.md for the model and scope. -/
namespace AlignmentAtHome.R006.Intent

variable {V E : Type}

/-- Weak precedence on events. Each charged effect has an event and a
    collection of required probes strictly preceding that event. -/
structure Plan (V E : Type) where
  le : V → V → Prop
  refl : ∀ v, le v v
  trans : ∀ ⦃u v w⦄, le u v → le v w → le u w
  event : E → V
  probe : E → V → Prop
  prior : ∀ ⦃e p⦄, probe e p → le p (event e) ∧ ¬ le (event e) p

variable (p : Plan V E)

def Down (d : V → Prop) : Prop := ∀ ⦃u v⦄, p.le u v → d v → d u

/-- Partial information about the cut. Close known predecessors under le
    before using this interface. The excluded set needs no closure. -/
structure Evidence (p : Plan V E) where
  before : V → Prop
  excluded : V → Prop
  down : Down p before
  consistent : ∀ v, before v → ¬ excluded v

def unknown : Evidence p :=
  ⟨fun _ => False, fun _ => False, fun _ _ _ h => h, fun _ h => h.elim⟩

variable {p} (b : Evidence p)

def Cut (d : V → Prop) : Prop :=
  Down p d ∧ (∀ v, b.before v → d v) ∧ (∀ v, d v → ¬ b.excluded v)

def Late (p : Plan V E) (d : V → Prop) (e : E) : Prop :=
  ¬ d (p.event e) ∧ ∀ v, p.probe e v → d v

def Needs (p : Plan V E) (e : E) (u : V) : Prop :=
  ∃ v, p.probe e v ∧ p.le u v

/-- If e must occur by a required probe of f, the two cannot both be late. -/
def Earlier (p : Plan V E) (e f : E) := Needs p f (p.event e)

theorem strict (p : Plan V E) :
    (∀ e, ¬ Earlier p e e) ∧
    (∀ e f g, Earlier p e f → Earlier p f g → Earlier p e g) := by
  constructor
  · rintro e ⟨_, probe, h⟩
    exact (p.prior probe).2 h
  · rintro e f g ⟨_, probe, h⟩ ⟨v, check, k⟩
    exact ⟨v, check, p.trans (p.trans h (p.prior probe).1) k⟩

def Antichain (p : Plan V E) (a : E → Prop) : Prop :=
  ∀ e f, a e → a f → ¬ Earlier p e f

def Eligible (e : E) : Prop :=
  ¬ b.before (p.event e) ∧ ∀ v, Needs p e v → ¬ b.excluded v

def Allowed (a : E → Prop) : Prop :=
  Antichain p a ∧ ∀ e, a e → Eligible b e

theorem cut_to_antichain {d : V → Prop} (cut : Cut b d) : Allowed b (Late p d) := by
  have need (e) (late : Late p d e) (u) (h : Needs p e u) : d u := by
    obtain ⟨v, probe, le⟩ := h
    exact cut.1 le (late.2 v probe)
  exact ⟨fun e f x y h => x.1 (need f y _ h),
    fun e x => ⟨fun h => x.1 (cut.2.1 _ h), fun u h => cut.2.2 _ (need e x u h)⟩⟩

/-- Include the forced past and every predecessor of every required probe
    of the target effects. This can leave additional effects late. -/
def closureCut (a : E → Prop) (v : V) : Prop :=
  b.before v ∨ ∃ e, a e ∧ Needs p e v

theorem antichain_to_cut {a : E → Prop} (ok : Allowed b a) :
    Cut b (closureCut b a) ∧ ∀ e, a e → Late p (closureCut b a) e := by
  refine ⟨⟨?_, fun _ h => .inl h, ?_⟩, ?_⟩
  · rintro u v le (known | ⟨e, mem, w, probe, prior⟩)
    · exact .inl (b.down le known)
    · exact .inr ⟨e, mem, w, probe, p.trans le prior⟩
  · rintro v (known | ⟨e, mem, need⟩)
    · exact b.consistent v known
    · exact (ok.2 e mem).2 v need
  · intro e mem
    refine ⟨?_, fun v probe => .inr ⟨e, mem, v, probe, p.refl v⟩⟩
    rintro (known | ⟨f, member, earlier⟩)
    · exact (ok.2 e mem).1 known
    · exact ok.1 e f mem member earlier

/-- Exact simultaneous possibility. Equality of the late set is unnecessary. -/
theorem simultaneous (a : E → Prop) :
    (∃ d, Cut b d ∧ ∀ e, a e → Late p d e) ↔ Allowed b a := by
  constructor
  · rintro ⟨_, cut, inc⟩
    obtain ⟨anti, eligible⟩ := cut_to_antichain b cut
    exact ⟨fun e f x y => anti e f (inc e x) (inc f y),
      fun e x => eligible e (inc e x)⟩
  · exact fun ok => ⟨_, antichain_to_cut b ok⟩

theorem eligible_iff (e : E) :
    (∃ d, Cut b d ∧ Late p d e) ↔ Eligible b e := by
  constructor
  · rintro ⟨d, cut, late⟩
    exact (cut_to_antichain b cut).2 e late
  · intro eligible
    have ok : Allowed b (fun f => f = e) := by
      constructor
      · rintro _ _ rfl rfl
        exact (strict p).1 _
      · rintro _ rfl
        exact eligible
    obtain ⟨d, cut, inc⟩ := (simultaneous b _).2 ok
    exact ⟨d, cut, inc e rfl⟩

theorem unrestricted (p : Plan V E) (a : E → Prop) :
    (∃ d, Down p d ∧ ∀ e, a e → Late p d e) ↔ Antichain p a := by
  simpa [Cut, Allowed, Eligible, unknown] using simultaneous (unknown p) a

/- Only the scored effect list must be finite. Natural weights keep the
   objective nonnegative and discrete. List repetitions add their weights. -/
def total {I : Type} (xs : List I) (w : I → Nat) : Nat := (xs.map w).sum

noncomputable def whenIn (s : Prop) (n : Nat) : Nat := by
  classical
  exact if s then n else 0

private theorem yes {s : Prop} (h : s) (n : Nat) : whenIn s n = n := by
  classical
  simp [whenIn, h]

private theorem no {s : Prop} (h : ¬ s) (n : Nat) : whenIn s n = 0 := by
  classical
  simp [whenIn, h]

private theorem small (s : Prop) (n : Nat) : whenIn s n ≤ n := by
  by_cases h : s <;> simp [yes, no, h]

private theorem total_le {I : Type} (xs : List I) {u v : I → Nat}
    (le : ∀ i, u i ≤ v i) : total xs u ≤ total xs v := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons i xs ih => exact Nat.add_le_add (le i) ih

noncomputable def weight (es : List E) (w : E → Nat) (a : E → Prop) :=
  total es (fun e => whenIn (a e) (w e))

private theorem weight_le (es : List E) (w : E → Nat) {a c : E → Prop}
    (inc : ∀ e, a e → c e) : weight es w a ≤ weight es w c := by
  apply total_le
  intro e
  by_cases h : a e
  · rw [yes h, yes (inc e h)]; exact Nat.le_refl _
  · rw [no h]; exact Nat.zero_le _

def CutBound (es : List E) (w : E → Nat) (k : Nat) :=
  ∀ d, Cut b d → weight es w (Late p d) ≤ k

def AntichainBound (es : List E) (w : E → Nat) (k : Nat) :=
  ∀ a, Allowed b a → weight es w a ≤ k

theorem bound_iff (es : List E) (w : E → Nat) (k : Nat) :
    CutBound b es w k ↔ AntichainBound b es w k := by
  constructor
  · intro safe a ok
    obtain ⟨cut, inc⟩ := antichain_to_cut b ok
    exact Nat.le_trans (weight_le es w inc) (safe _ cut)
  · exact fun bound d cut => bound _ (cut_to_antichain b cut)

private theorem peak (P : Nat → Prop) (ex : ∃ n, P n)
    (k : Nat) (cap : ∀ n, P n → n ≤ k) : ∃ n, P n ∧ ∀ j, P j → j ≤ n := by
  induction k with
  | zero =>
    obtain ⟨n, h⟩ := ex
    exact ⟨n, h, fun j p => Nat.le_trans (cap j p) (Nat.zero_le _)⟩
  | succ k ih =>
    by_cases h : P (k + 1)
    · exact ⟨_, h, cap⟩
    apply ih
    intro n pn
    have := cap n pn
    have ne : n ≠ k + 1 := fun e => h (e ▸ pn)
    omega

/-- The forced past itself is a cut. Its score and all others lie in a
    bounded integer range. The maximizing late set is an allowed antichain. -/
theorem exact_max (es : List E) (w : E → Nat) :
    ∃ d, Cut b d ∧ Allowed b (Late p d) ∧
      CutBound b es w (weight es w (Late p d)) ∧
      AntichainBound b es w (weight es w (Late p d)) := by
  let P := fun n => ∃ d, Cut b d ∧ weight es w (Late p d) = n
  have ex : ∃ n, P n := ⟨_, b.before, ⟨b.down, fun _ h => h, b.consistent⟩, rfl⟩
  have cap : ∀ n, P n → n ≤ total es w := by
    rintro _ ⟨_, _, rfl⟩
    exact total_le es (fun _ => small _ _)
  obtain ⟨_, ⟨d, cut, rfl⟩, top⟩ := peak P ex _ cap
  have safe : CutBound b es w (weight es w (Late p d)) :=
    fun u hu => top _ ⟨u, hu, rfl⟩
  exact ⟨d, cut, cut_to_antichain b cut, safe, (bound_iff b es w _).1 safe⟩

/- Weighted chain certificates. Only eligible, scored effects need coverage.
   The proof checks a supplied witness and makes no completeness claim. -/
variable {J : Type}

def Chain (p : Plan V E) (c : E → Prop) : Prop :=
  ∀ e f, c e → c f → e ≠ f → Earlier p e f ∨ Earlier p f e

private theorem sum_bound {I : Type} (xs : List I) {u v : I → Nat}
    (le : ∀ i, i ∈ xs → u i ≤ v i) : total xs u ≤ total xs v := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons i xs ih =>
    exact Nat.add_le_add (le i (by simp)) (ih (fun j h => le j (List.mem_cons_of_mem _ h)))

private theorem sum_zero {I : Type} (xs : List I) (u : I → Nat)
    (zero : ∀ i, i ∈ xs → u i = 0) : total xs u = 0 := by
  induction xs with
  | nil => rfl
  | cons i xs ih =>
    change u i + total xs u = 0
    rw [zero i (by simp), ih (fun j h => zero j (List.mem_cons_of_mem _ h))]

private theorem sum_mul {I : Type} (xs : List I) (u : I → Nat) (q : Nat) :
    q * total xs u = total xs (fun i => q * u i) := by
  induction xs with
  | nil => simp [total]
  | cons i xs ih => simp [total, Nat.mul_add] at ih ⊢; exact ih

private theorem sum_add {I : Type} (xs : List I) (u v : I → Nat) :
    total xs (fun i => u i + v i) = total xs u + total xs v := by
  induction xs with
  | nil => rfl
  | cons i xs ih =>
    change (u i + v i) + total xs _ = (u i + total xs u) + (v i + total xs v)
    rw [ih]
    omega

private theorem exchange (es : List E) (js : List J) (u : E → J → Nat) :
    total es (fun e => total js (u e)) = total js (fun j => total es (fun e => u e j)) := by
  induction es with
  | nil =>
    symm
    exact sum_zero js _ (fun _ _ => rfl)
  | cons e es ih =>
    change total js (u e) + total es _ =
      total js (fun j => u e j + total es (fun f => u f j))
    rw [ih, sum_add]

private theorem one_charge (es : List E) (nd : es.Nodup) {a c : E → Prop}
    (anti : Antichain p a) (chain : Chain p c) (k : Nat) :
    total es (fun e => whenIn (a e ∧ c e) k) ≤ k := by
  induction es with
  | nil => exact Nat.zero_le _
  | cons e es ih =>
    obtain ⟨absent, tail⟩ := List.nodup_cons.mp nd
    change whenIn (a e ∧ c e) k + total es (fun f => whenIn (a f ∧ c f) k) ≤ k
    by_cases h : a e ∧ c e
    · have zero (f) (mem : f ∈ es) : whenIn (a f ∧ c f) k = 0 := by
        apply no
        rintro ⟨af, cf⟩
        have ne : e ≠ f := fun eq => absent (eq.symm ▸ mem)
        exact (chain e f h.2 cf ne).elim (anti e f h.1 af) (anti f e af h.1)
      rw [yes h, sum_zero es _ zero, Nat.add_zero]
      exact Nat.le_refl _
    · rw [no h, Nat.zero_add]
      exact ih tail

/-- Multiply all charges by a common denominator q. If the chains cover
    each required charge, their total capacity bounds every scaled loss. -/
theorem chain_bound (es : List E) (nd : es.Nodup) (w : E → Nat)
    (js : List J) (c : J → E → Prop) (cap : J → Nat) (q : Nat)
    (chains : ∀ j, j ∈ js → Chain p (c j))
    (cover : ∀ e, e ∈ es → Eligible b e →
      q * w e ≤ total js (fun j => whenIn (c j e) (cap j)))
    (d : V → Prop) (cut : Cut b d) :
    q * weight es w (Late p d) ≤ total js cap := by
  obtain ⟨anti, eligible⟩ := cut_to_antichain b cut
  let charge := fun e j => whenIn (Late p d e ∧ c j e) (cap j)
  unfold weight
  rw [sum_mul]
  apply Nat.le_trans (m := total es (fun e => total js (charge e)))
  · apply sum_bound
    intro e mem
    by_cases h : Late p d e
    · rw [yes h]
      simpa only [charge, h, true_and] using cover e mem (eligible e h)
    · rw [no h, Nat.mul_zero]
      exact Nat.zero_le _
  · rw [exchange]
    exact sum_bound js (fun j mem => one_charge es nd anti (chains j mem) (cap j))

/-- A feasible antichain matching a chain certificate proves the optimum
    and gives an explicit maximizing cut, even with zero weights. -/
theorem matching (es : List E) (nd : es.Nodup) (w : E → Nat)
    (js : List J) (c : J → E → Prop) (cap : J → Nat) (q : Nat) (pos : 0 < q)
    (chains : ∀ j, j ∈ js → Chain p (c j))
    (cover : ∀ e, e ∈ es → Eligible b e →
      q * w e ≤ total js (fun j => whenIn (c j e) (cap j)))
    (a : E → Prop) (ok : Allowed b a) (eq : total js cap = q * weight es w a) :
    CutBound b es w (weight es w a) ∧ Cut b (closureCut b a) ∧
      weight es w (Late p (closureCut b a)) = weight es w a := by
  have safe : CutBound b es w (weight es w a) := by
    intro d cut
    have le := chain_bound b es nd w js c cap q chains cover d cut
    rw [eq] at le
    exact Nat.le_of_mul_le_mul_left le pos
  obtain ⟨cut, inc⟩ := antichain_to_cut b ok
  exact ⟨safe, cut, Nat.le_antisymm (safe _ cut) (weight_le es w inc)⟩

/- Two effects at positions 2 and 4 on the natural time order. Include all
   earlier probes. Move one probe from 1 to 3, keeping the other at 0. -/
def two (fresh : Bool) : Plan Nat Bool where
  le := fun u v => u ≤ v
  refl := Nat.le_refl
  trans := fun _ _ _ a b => Nat.le_trans a b
  event := fun e => if e then 4 else 2
  probe := fun e v => v = 0 ∨ (v = (if fresh then 3 else 1) ∧ (e = true ∨ fresh = false))
  prior := by
    rintro e v (rfl | ⟨rfl, h⟩)
    · cases e <;> decide
    · cases fresh <;> cases e <;> simp_all

theorem two_check (fresh : Bool) :
    (∃ d, Down (two fresh) d ∧ ∀ e, Late (two fresh) d e) ↔ fresh = false := by
  constructor
  · rintro ⟨d, cut, late⟩
    cases fresh with
    | false => rfl
    | true =>
      have early : Earlier (two true) false true := ⟨3, by simp [two], by simp [two]⟩
      have anti := (unrestricted (two true) (fun _ => True)).1
        ⟨d, cut, fun e _ => late e⟩
      exact (anti false true trivial trivial early).elim
  · rintro rfl
    refine ⟨fun v => v ≤ 1, fun _ _ h hv => Nat.le_trans h hv, ?_⟩
    intro e
    cases e <;> simp [Late, two]

#print axioms strict
#print axioms simultaneous
#print axioms eligible_iff
#print axioms unrestricted
#print axioms bound_iff
#print axioms exact_max
#print axioms chain_bound
#print axioms matching
#print axioms two_check

end AlignmentAtHome.R006.Intent
