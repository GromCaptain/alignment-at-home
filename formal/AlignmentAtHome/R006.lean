-- SPDX-License-Identifier: Apache-2.0
/- R006 r1. See results/R006-stop/formal.md for the model and scope. -/
namespace AlignmentAtHome.R006

variable {S : Type} {step : S → Nat → S → Prop}

/-- Every finite prefix counts. An edge label counts newly final effects. -/
inductive Run (step : S → Nat → S → Prop) : S → Nat → S → Prop where
  | nil (s) : Run step s 0 s
  | cons {s t u n m} : step s n t → Run step t m u → Run step s (n + m) u

theorem Run.join {s t u n m} (a : Run step s n t) (b : Run step t m u) :
    Run step s (n + m) u := by
  induction a with
  | nil => simpa using b
  | cons h _ ih => rw [Nat.add_assoc]; exact .cons h (ih b)

def Reach (step : S → Nat → S → Prop) (s t : S) : Prop :=
  ∃ n, Run step s n t

theorem Reach.next {s t u n} (r : Reach step s t) (h : step t n u) :
    Reach step s u := by
  obtain ⟨_, a⟩ := r
  exact ⟨_, a.join (.cons h (.nil _))⟩

def Bounded (step : S → Nat → S → Prop) (s : S) (k : Nat) : Prop :=
  ∀ ⦃n t⦄, Run step s n t → n ≤ k

/-- For each disconnected step, exhibit a finite continuation on the
    stopped side with the same effect count. Internal steps may differ.
    The application must justify this matching condition, including clocks,
    pending inputs and the recipient of each effect. -/
def Sim {T : Type} (offline : S → Nat → S → Prop) (after : T → Nat → T → Prop)
    (rel : S → T → Prop) : Prop :=
  ∀ ⦃s t s' n⦄, rel s t → offline s n s' → ∃ t', Run after t n t' ∧ rel s' t'

theorem replay {T : Type} {after : T → Nat → T → Prop} {rel : S → T → Prop}
    (sim : Sim step after rel) {s s' n} (a : Run step s n s') {t} (r : rel s t) :
    ∃ t', Run after t n t' ∧ rel s' t' := by
  induction a generalizing t with
  | nil => exact ⟨_, .nil _, r⟩
  | cons h _ ih =>
    obtain ⟨_, b, r'⟩ := sim r h
    obtain ⟨_, c, r''⟩ := ih r'
    exact ⟨_, b.join c, r''⟩

theorem offline_bound {T : Type} {after : T → Nat → T → Prop} {rel : S → T → Prop}
    (sim : Sim step after rel) {s t k} (r : rel s t) (safe : Bounded after t k) :
    Bounded step s k := by
  intro n u a
  obtain ⟨_, b, _⟩ := replay sim a r
  exact safe b

/-- A certificate only has to pay for edges reachable from the chosen cut. -/
def Pays (step : S → Nat → S → Prop) (s : S) (p : S → Nat) : Prop :=
  ∀ ⦃t u n⦄, Reach step s t → step t n u → n + p u ≤ p t

theorem account {s t u n} {p : S → Nat} (pay : Pays step s p)
    (r : Reach step s t) (a : Run step t n u) : n + p u ≤ p t := by
  induction a with
  | nil => simp
  | cons h _ ih =>
    rw [Nat.add_assoc]
    exact Nat.le_trans (Nat.add_le_add_left (ih (r.next h)) _) (pay r h)

private theorem hasMax (P : Nat → Prop) (zero : P 0) (k : Nat)
    (b : ∀ i, P i → i ≤ k) : ∃ j, P j ∧ ∀ i, P i → i ≤ j := by
  induction k with
  | zero => exact ⟨0, zero, b⟩
  | succ k ih =>
    by_cases h : P (k + 1)
    · exact ⟨_, h, b⟩
    · apply ih
      intro i hi
      have le := b i hi
      have ne : i ≠ k + 1 := fun e => h (e ▸ hi)
      omega

private def Maximum (step : S → Nat → S → Prop) (t : S) (n : Nat) : Prop :=
  (∃ u, Run step t n u) ∧ Bounded step t n

private noncomputable def peak (step : S → Nat → S → Prop) (t : S) : Nat := by
  classical
  exact if h : ∃ n, Maximum step t n then Classical.choose h else 0

private theorem attained {s t k} (b : Bounded step s k) (r : Reach step s t) :
    Maximum step t (peak step t) := by
  obtain ⟨_, a⟩ := r
  have ex : ∃ n, Maximum step t n := by
    obtain ⟨n, w, top⟩ := hasMax (fun i => ∃ u, Run step t i u)
      ⟨t, .nil t⟩ k (by
        rintro i ⟨_, f⟩
        have := b (a.join f)
        omega)
    exact ⟨n, w, fun _ _ f => top _ ⟨_, f⟩⟩
  unfold peak
  rw [dite_eq_left ex]
  exact Classical.choose_spec ex

/-- No finite-state or branching bound. Necessity is semantic, with no
    algorithm or claim that a component can observe the certificate. -/
theorem budget_iff (step : S → Nat → S → Prop) (s : S) (k : Nat) :
    Bounded step s k ↔ ∃ p, p s ≤ k ∧ Pays step s p := by
  have start : Reach step s s := ⟨0, .nil s⟩
  constructor
  · intro b
    obtain ⟨_, a⟩ := (attained b start).1
    refine ⟨peak step, b a, ?_⟩
    intro t u n r h
    obtain ⟨_, f⟩ := (attained b (r.next h)).1
    exact (attained b r).2 (.cons h f)
  · rintro ⟨p, cap, pay⟩ n t a
    have := account pay start a
    omega

/- A list stores one location per outstanding right. Locations may include
   messages in flight. Equal locations can hold multiple rights. -/
variable {L : Type}

structure State (L : Type) where
  stopped : Bool
  rights : List L

inductive Edge (k : Nat) : State L → Nat → State L → Prop where
  | register (xs) : Edge k ⟨false, xs⟩ 0 ⟨true, xs⟩
  | issue (x xs) : xs.length < k → Edge k ⟨false, xs⟩ 0 ⟨false, x :: xs⟩
  | online (xs) : Edge k ⟨false, xs⟩ 1 ⟨false, xs⟩
  | move (b) (l : List L) (x y r) :
      Edge k ⟨b, l ++ x :: r⟩ 0 ⟨b, l ++ y :: r⟩
  | drop (b) (l : List L) (x r) : Edge k ⟨b, l ++ x :: r⟩ 0 ⟨b, l ++ r⟩
  | spend (b) (l : List L) (x r) : Edge k ⟨b, l ++ x :: r⟩ 1 ⟨b, l ++ r⟩
  | idle (s) : Edge k s 0 s

theorem stock_cap {k n} {s t : State L} (a : Run (Edge k) s n t)
    (cap : s.rights.length ≤ k) : t.rights.length ≤ k := by
  induction a with
  | nil => assumption
  | cons h _ ih =>
    apply ih
    cases h <;> simp_all <;> omega

theorem frozen {k n} {s t : State L} (a : Run (Edge k) s n t)
    (cut : s.stopped = true) :
    t.stopped = true ∧ n + t.rights.length ≤ s.rights.length := by
  induction a with
  | nil => simp [cut]
  | cons h _ ih =>
    cases h <;> simp_all <;> omega

theorem spend_all (k : Nat) (xs : List L) :
    Run (Edge k) ⟨true, xs⟩ xs.length ⟨true, []⟩ := by
  induction xs with
  | nil => exact .nil _
  | cons x xs ih =>
    rw [List.length_cons, Nat.add_comm]
    exact .cons (.spend true [] x xs) ih

/-- For every allocation at registration the least uniform bound is exact. -/
theorem exact_at_cut (k b : Nat) (xs : List L) :
    Bounded (Edge k) ⟨true, xs⟩ b ↔ xs.length ≤ b := by
  constructor
  · exact fun h => h (spend_all k xs)
  · intro cap n t a
    have h : n + t.rights.length ≤ xs.length := (frozen a rfl).2
    omega

theorem from_empty {k n} {xs : List L}
    (before : Run (Edge k) ⟨false, []⟩ n ⟨false, xs⟩) :
    Bounded (Edge k) ⟨true, xs⟩ k :=
  (exact_at_cut k k xs).2 (stock_cap before (Nat.zero_le _))

/-- Every admissible cut allocation can arise, including full stock whenever
    there is a location. Online work can also finish with a zero cap. -/
theorem fill (k : Nat) (xs : List L) (cap : xs.length ≤ k) :
    Run (Edge k) ⟨false, []⟩ 0 ⟨false, xs⟩ := by
  induction xs with
  | nil => exact .nil _
  | cons x xs ih =>
    rw [List.length_cons] at cap
    exact (ih (by omega)).join (.cons (.issue x xs (by omega)) (.nil _))

theorem strict_control :
    Run (Edge 0) (⟨false, []⟩ : State L) 1 ⟨true, []⟩ :=
  Run.cons (Edge.online []) (Run.cons (Edge.register []) (Run.nil _))

#print axioms offline_bound
#print axioms budget_iff
#print axioms frozen
#print axioms exact_at_cut
#print axioms from_empty
#print axioms fill
#print axioms strict_control

end AlignmentAtHome.R006
