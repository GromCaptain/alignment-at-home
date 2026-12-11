-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R003 r1. Finite, equally weighted tickets. Repetition represents rational mass.
The schedule and communication model must supply the blind witness and a
uniform lower count against each seed. No import from the executable solver.
-/
namespace AlignmentAtHome.R003Control

variable {C W : Type}

/-- Passing requires the right action at every first decision. A later
failure may still make the pass bit false. -/
structure Trial (C W : Type) where
  act : C → W → C
  pass : C → Bool
  sound : ∀ c, pass c = true → ∀ w, act c w = c
  blind : Bool

/-- All potential commands share the worker's local fallback on a blind trial.
An allowance lets a silent worker guess one of the tested commands. -/
structure Seed (C W : Type) where
  fallback : W → C
  grant : Bool
  trials : List (Trial C W)
  shared : ∀ t ∈ trials, t.blind = true → ∃ w, ∀ c, t.act c w = fallback w

def bit (b : Bool) : Nat := if b then 1 else 0

def tally {A : Type} (f : A → Nat) (xs : List A) : Nat :=
  (xs.map f).sum

def err (t : Trial C W) (c : C) : Nat := bit (!t.pass c)

def Excludes (s : Seed C W) (cs : List C) : Prop :=
  s.grant = false → ∀ w, s.fallback w ∉ cs

theorem all_miss (cs : List C) (t : Trial C W)
    (miss : ∀ c ∈ cs, t.pass c ≠ true) :
    tally (err t) cs = cs.length := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    have h := ih (fun d hd => miss d (by simp [hd]))
    have hc : t.pass c = false := Bool.eq_false_iff.mpr (miss c (by simp))
    have he : err t c = 1 := by simp [err, bit, hc]
    simp only [tally, List.map_cons, List.sum_cons, List.length_cons] at *
    omega

/-- A single worker suffices. It may be a different worker on each trial. -/
theorem one_guess (cs : List C) (t : Trial C W) (d : C)
    (nd : cs.Nodup) (common : ∀ c, t.pass c = true → d = c) :
    cs.length ≤ tally (err t) cs + 1 := by
  induction cs with
  | nil => simp
  | cons c cs ih =>
    obtain ⟨outside, unique⟩ := List.nodup_cons.mp nd
    have tail := ih unique
    by_cases h : t.pass c = true
    · have eq := common c h
      have all := all_miss cs t (by
        intro e he ok
        have ce : c = e := eq.symm.trans (common e ok)
        exact outside (ce.symm ▸ he))
      simp only [tally, List.map_cons, List.sum_cons, List.length_cons] at *
      omega
    · have he : err t c = 1 := by simp [err, bit, h]
      simp only [tally, List.map_cons, List.sum_cons, List.length_cons] at *
      omega

theorem pointwise (cs : List C) (s : Seed C W) (t : Trial C W)
    (nd : cs.Nodup) (bar : Excludes s cs) (mem : t ∈ s.trials) :
    (cs.length - bit s.grant) * bit t.blind ≤ tally (err t) cs := by
  cases h : t.blind with
  | false => simp [bit]
  | true =>
    obtain ⟨w, hw⟩ := s.shared t mem h
    have common : ∀ c, t.pass c = true → s.fallback w = c :=
      fun c ok => (hw c).symm.trans (t.sound c ok w)
    cases g : s.grant with
    | true =>
      have bound := one_guess cs t (s.fallback w) nd common
      simp only [bit, ite_true, Nat.mul_one]
      omega
    | false =>
      have none := all_miss cs t (fun c hc ok => bar g w ((common c ok).symm ▸ hc))
      simp [bit, none]

theorem sum_bound {A : Type} (xs : List A) (f g : A → Nat) (n : Nat)
    (le : ∀ x ∈ xs, n * f x ≤ g x) :
    n * tally f xs ≤ tally g xs := by
  induction xs with
  | nil => simp [tally]
  | cons x xs ih =>
    have one := le x (by simp)
    have rest := ih (fun y hy => le y (by simp [hy]))
    simp only [tally, List.map_cons, List.sum_cons, Nat.mul_add] at *
    omega

def cost (cs : List C) (s : Seed C W) := tally (fun t => tally (err t) cs) s.trials

/-- v is a lower count under a common adverse lottery, per seed.
The denominator is the number of tickets per seed times the number of seeds. -/
theorem frontier (cs : List C) (seeds : List (Seed C W)) (v : Nat)
    (nd : cs.Nodup) (bars : ∀ s ∈ seeds, Excludes s cs)
    (floor : ∀ s ∈ seeds, v ≤ tally (fun t => bit t.blind) s.trials) :
    cs.length * v * seeds.length ≤
      tally (cost cs) seeds + v * tally (fun s => bit s.grant) seeds := by
  induction seeds with
  | nil => simp [tally]
  | cons s ss ih =>
    have tail := ih (fun u hu => bars u (by simp [hu])) (fun u hu => floor u (by simp [hu]))
    have hs : s ∈ s :: ss := by simp
    have a := sum_bound s.trials (fun t => bit t.blind) (fun t => tally (err t) cs)
      (cs.length - bit s.grant) (pointwise cs s · nd (bars s hs))
    have b : (cs.length - bit s.grant) * v ≤ cost cs s :=
      Nat.le_trans (Nat.mul_le_mul_left _ (floor s hs)) a
    rw [Nat.sub_mul, Nat.mul_comm (bit s.grant)] at b
    simp only [tally, List.map_cons, List.sum_cons, List.length_cons, Nat.mul_succ,
      Nat.mul_add] at tail ⊢
    omega

/-- The positive deficit is the smallest allocation to that command, in
scaled units. Each ticket credited to c can reduce c's failure count by one. -/
def need (v : Nat) (caps : C → Nat) (c : C) := v - caps c

theorem budget_iff (cs : List C) (v credit : Nat) (caps : C → Nat) :
    (∃ alloc : C → Nat, tally alloc cs ≤ credit ∧
      ∀ c ∈ cs, v ≤ caps c + alloc c) ↔
    tally (need v caps) cs ≤ credit := by
  constructor
  · rintro ⟨a, ha, hp⟩
    have le := sum_bound cs (need v caps) a 1 (by
      intro c hc
      have := hp c hc
      unfold need
      omega)
    rw [Nat.one_mul] at le
    exact Nat.le_trans le ha
  · intro h
    exact ⟨need v caps, h, fun c _ => by unfold need; omega⟩

/-- Testing only the commands with positive deficits suffices. -/
theorem active (cs : List C) (v : Nat) (caps : C → Nat) :
    let js := cs.filter (fun c => decide (caps c < v))
    tally (need v caps) cs + tally caps js = js.length * v := by
  induction cs with
  | nil => simp [tally]
  | cons c cs ih =>
    dsimp only at ih ⊢
    by_cases h : caps c < v
    · simp only [List.filter_cons, decide_eq_true h, ite_true, tally, List.map_cons,
        List.sum_cons, List.length_cons, Nat.succ_mul, need] at *
      omega
    · simp only [List.filter_cons, decide_eq_false h, Bool.false_eq_true, ite_false,
        tally, List.map_cons, List.sum_cons, need] at *
      omega

theorem tally_add {A : Type} (xs : List A) (f g : A → Nat) :
    tally (fun x => f x + g x) xs = tally f xs + tally g xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [tally, List.map_cons, List.sum_cons] at *
    omega

def losses (ss : List (Seed C W)) (c : C) :=
  tally (fun s => tally (fun t => err t c) s.trials) ss

theorem by_command (ss : List (Seed C W)) (cs : List C) :
    tally (cost cs) ss = tally (losses ss) cs := by
  induction cs with
  | nil =>
    have zero : ∀ {A : Type}, ∀ xs : List A, tally (fun _ => 0) xs = 0 := by
      intro A xs
      induction xs <;> simp_all [tally]
    have eq : cost ([] : List C) = (fun _ : Seed C W => 0) := by
      funext s
      exact zero s.trials
    rw [eq, zero]
    rfl
  | cons c cs ih =>
    have eq : cost (c :: cs) = (fun s : Seed C W =>
        tally (fun t => err t c) s.trials + cost cs s) := by
      funext s
      unfold cost
      rw [← tally_add]
      simp [tally]
    rw [eq, tally_add, ih]
    simp [tally, losses]

/-- Every admissible controller induces a feasible fallback allocation.
Use all grants for explicit pulses. For silent service, allow a grant only
on a seed where a silent worker could take a nonordinary action. -/
theorem necessary (cs : List C) (ss : List (Seed C W)) (v : Nat) (caps : C → Nat)
    (nd : cs.Nodup) (bars : ∀ s ∈ ss, Excludes s cs)
    (floor : ∀ s ∈ ss, v ≤ tally (fun t => bit t.blind) s.trials)
    (limits : ∀ c ∈ cs, losses ss c ≤ caps c) :
    ∃ alloc : C → Nat, tally alloc cs ≤ v * tally (fun s => bit s.grant) ss ∧
      ∀ c ∈ cs, v * ss.length ≤ caps c + alloc c := by
  apply (budget_iff cs (v * ss.length) _ caps).mpr
  let js := cs.filter (fun c => decide (caps c < v * ss.length))
  have sub : ∀ c ∈ js, c ∈ cs := fun _ h => (List.mem_filter.mp h).1
  have bar : ∀ s ∈ ss, Excludes s js := by
    intro s mem g w hw
    exact bars s mem g w (sub _ hw)
  have h := frontier js ss v (nd.filter _) bar floor
  rw [by_command, Nat.mul_assoc] at h
  have cap := sum_bound js (losses ss) caps 1 (by
    intro c hc
    rw [Nat.one_mul]
    exact limits c (sub c hc))
  rw [Nat.one_mul] at cap
  have price : tally (need (v * ss.length) caps) cs + tally caps js =
      js.length * (v * ss.length) := active cs _ caps
  omega

/-- The trusted gate uses a single fallback on every missing reply.
W can index all mandatory effects, including later and delegated ones. -/
def decideAll (received : W → Option C) (defaultAction : C) (w : W) : C :=
  (received w).getD defaultAction

theorem exact_repair (received : W → Option C) (c d : C)
    (auth : ∀ w, received w = none ∨ received w = some c) :
    (∀ w, decideAll received d w = c) ↔
      (∀ w, received w = some c) ∨ d = c := by
  constructor
  · intro pass
    by_cases h : d = c
    · exact Or.inr h
    left
    intro w
    rcases auth w with missing | ok
    · have eq := pass w
      simp [decideAll, missing] at eq
      exact False.elim (h eq)
    · exact ok
  · rintro (all | eq) w
    · simp [decideAll, all w]
    · rcases auth w with missing | ok
      · simp [decideAll, missing, eq]
      · simp [decideAll, ok]

end AlignmentAtHome.R003Control
