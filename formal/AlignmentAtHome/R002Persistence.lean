-- SPDX-License-Identifier: Apache-2.0
/- R002 r1. A persistence repair for Hudson v2, Algorithm 1.
   The physical state is a common Markov quotient for both evaluations.
   A coupled transition either writes a common label or preserves the
   incoming one. Rejection always preserves it. See Model below for the
   precise hypotheses. Values are rational solutions of Bellman equations.
   This module does not construct equilibria, justify a quotient, or
   identify infinite trajectory sums with their Bellman solutions. -/
namespace AlignmentAtHome.R002.Persistence

variable {X L A B : Type}

/- Positive finite distributions. Omit zero entries. Repetitions are fine. -/
def sum (xs : List (Rat × B)) (f : B → Rat) : Rat :=
  match xs with
  | [] => 0
  | (w,b) :: rest => w * f b + sum rest f

structure Law (B : Type) where
  entries : List (Rat × B)
  pos : ∀ t ∈ entries, 0 < t.1
  mass : sum entries (fun _ => 1) = 1

def Law.E (p : Law B) (f : B → Rat) := sum p.entries f
def Law.Has (p : Law B) (b : B) : Prop := ∃ w, (w,b) ∈ p.entries

private theorem compareSum (f g : B → Rat) (d : Rat) (xs : List (Rat × B))
    (pos : ∀ t ∈ xs, 0 < t.1) (le : ∀ t ∈ xs, f t.2 ≤ g t.2 + d) :
    sum xs f ≤ sum xs g + sum xs (fun _ => 1) * d ∧
    (sum xs f = sum xs g + sum xs (fun _ => 1) * d →
      ∀ t ∈ xs, f t.2 = g t.2 + d) := by
  induction xs with
  | nil => simp [sum]; grind
  | cons t xs ih =>
    obtain ⟨w,b⟩ := t
    have hw : 0 < w := pos (w,b) (by simp)
    have hb : f b ≤ g b + d := le (w,b) (by simp)
    obtain ⟨tail, tight⟩ := ih (fun t h => pos t (by simp [h])) (fun t h => le t (by simp [h]))
    have wl := Rat.mul_le_mul_of_nonneg_left hb (show 0 ≤ w by grind)
    simp only [sum]
    constructor
    · grind
    intro eq
    have head : f b = g b + d := by
      by_cases h : f b < g b + d
      · have := Rat.mul_lt_mul_of_pos_left h hw
        grind
      · grind
    have rest := tight (by grind)
    intro t ht
    rcases List.mem_cons.mp ht with rfl | mem
    · exact head
    · exact rest t mem

theorem Law.compare (p : Law B) {f g : B → Rat} {d : Rat}
    (le : ∀ b, p.Has b → f b ≤ g b + d) :
    p.E f ≤ p.E g + d ∧ (p.E f = p.E g + d → ∀ b, p.Has b → f b = g b + d) := by
  obtain ⟨bound, tight⟩ := compareSum f g d p.entries p.pos
    (fun t h => le t.2 ⟨t.1,h⟩)
  rw [p.mass] at bound tight
  unfold E
  refine ⟨by grind, ?_⟩
  rintro eq b ⟨w,h⟩
  exact tight (by grind) (w,b) h

theorem Law.constant (p : Law B) (c : Rat) : p.E (fun _ => c) = c := by
  have aux (xs : List (Rat × B)) :
      sum xs (fun _ => c) = sum xs (fun _ => 1) * c := by
    induction xs with
    | nil => simp [sum]
    | cons t xs ih => cases t; simp only [sum]; grind
  unfold E
  rw [aux, p.mass]
  grind

/-- Every positive-mass entry of a tight average is itself tight. -/
theorem Law.tight (p : Law B) {f : B → Rat} {c : Rat}
    (le : ∀ b, p.Has b → f b ≤ c) (eq : p.E f = c) :
    ∀ b, p.Has b → f b = c := by
  have h := (p.compare (f := f) (g := fun _ => c) (d := 0)
    (fun b hb => by have := le b hb; grind)).2
  rw [p.constant] at h
  intro b hb
  have := h (by grind) b hb
  grind

private theorem peak (f : B → Rat) (P : B → Prop) (xs : List B) (x : B) (hx : P x) :
    ∃ y, P y ∧ f x ≤ f y ∧ ∀ z ∈ xs, P z → f z ≤ f y := by
  induction xs with
  | nil => exact ⟨x,hx,Rat.le_refl,by simp⟩
  | cons a xs ih =>
    obtain ⟨y,hy,xy,top⟩ := ih
    by_cases h : P a ∧ f y < f a
    · refine ⟨a,h.1,by grind,?_⟩
      intro z hz pz
      rcases List.mem_cons.mp hz with rfl | mem
      · exact Rat.le_refl
      · have := top z mem pz
        grind
    · refine ⟨y,hy,xy,?_⟩
      intro z hz pz
      rcases List.mem_cons.mp hz with rfl | mem
      · grind
      · exact top z mem pz

/-- Discounted maximum principle on any subset of an enumerated domain. -/
private theorem comparison (xs : List B) (covers : ∀ x, x ∈ xs)
    (P : B → Prop) (u v : B → Rat) {γ : Rat} (lt : γ < 1)
    (step : ∀ d, (∀ z, P z → u z ≤ v z + d) → ∀ x, P x → u x ≤ v x + γ*d) :
    ∀ x, P x → u x ≤ v x := by
  intro x hx
  obtain ⟨y,hy,xy,top⟩ := peak (fun z => u z - v z) P xs x hx
  have h := step (u y - v y) (by
    intro z hz
    have := top z (covers z) hz
    grind) y hy
  by_cases pos : 0 < u y - v y
  · have := Rat.mul_pos (show 0 < 1-γ by grind) pos
    grind
  · grind

/-- A physical successor and an optional common overwrite. -/
abbrev Outcome (X L : Type) := X × Option L

def nextState (l : L) (o : Outcome X L) : X × L := (o.1, o.2.getD l)

/-- r is expected immediate original reward. The rejection counterpart
    need only match the physical Bellman score at V (equal physical laws
    and equal rewards suffice). The supplied V solves the optimal physical
    Bellman equation. No optimality assumption is made for other labels. -/
structure Model (X L A : Type) where
  states : List (X × L)
  covers : ∀ s, s ∈ states
  γ : Rat
  nonneg : 0 ≤ γ
  lt : γ < 1
  r : X → A → Rat
  law : X → A → Law (Outcome X L)
  reject : A → A
  persists : ∀ x a o, (law x (reject a)).Has o → o.2 = none
  V : X → Rat
  physical : X → A → Rat
  eval : ∀ x a, physical x a = r x a + γ * (law x a).E (fun o => V o.1)
  same : ∀ x a, physical x (reject a) = physical x a
  upper : ∀ x a, physical x a ≤ V x
  attains : ∀ x, ∃ a, physical x a = V x

namespace Model
variable (m : Model X L A)

def target (s : X × L) := m.V s.1
def Q (w : X × L → Rat) (s : X × L) (a : A) :=
  m.r s.1 a + m.γ * (m.law s.1 a).E (fun o => w (nextState s.2 o))

theorem target_Q (s : X × L) (a : A) : m.Q m.target s a = m.physical s.1 a :=
  (m.eval s.1 a).symm

abbrev Policy (X L A : Type) := X × L → Law A
def Evaluates (π : Policy X L A) (w : X × L → Rat) :=
  ∀ s, w s = (π s).E (m.Q w s)

private theorem Q_compare {u v : X × L → Rat} {s : X × L} {a : A} {d : Rat}
    (h : ∀ o, (m.law s.1 a).Has o → u (nextState s.2 o) ≤ v (nextState s.2 o) + d) :
    m.Q u s a ≤ m.Q v s a + m.γ*d := by
  have e := ((m.law s.1 a).compare (f := fun o => u (nextState s.2 o))
    (g := fun o => v (nextState s.2 o)) h).1
  have := Rat.mul_le_mul_of_nonneg_left e m.nonneg
  unfold Q
  grind

theorem dominates {π : Policy X L A} {w : X × L → Rat} (eval : m.Evaluates π w) :
    ∀ s, w s ≤ m.target s := by
  have h := comparison m.states m.covers (fun _ => True) w m.target m.lt (by
    intro d bound s _
    have avg := ((π s).compare (f := m.Q w s) (g := fun _ => m.target s)
      (d := m.γ*d) (by
        intro a _
        have q := m.Q_compare (s := s) (a := a) (fun o _ => bound (nextState s.2 o) trivial)
        rw [m.target_Q] at q
        have cap := m.upper s.1 a
        unfold target
        grind)).1
    rw [eval s, ← (π s).constant (m.target s)]
    exact avg)
  exact fun s => h s trivial

/-- The ordinary policy need only resist one-step deviations to rejection
    at G. It then attains the physical optimum at every G state. -/
theorem original_exact {π : Policy X L A} {w : X × L → Rat} {g : L}
    (eval : m.Evaluates π w)
    (optimal : ∀ x a, m.Q w (x,g) (m.reject a) ≤ w (x,g)) :
    ∀ x, w (x,g) = m.V x := by
  have low := comparison m.states m.covers (fun s => s.2 = g) m.target w m.lt (by
    rintro d bound ⟨x,l⟩ (rfl : l = g)
    obtain ⟨a,ha⟩ := m.attains x
    have q := m.Q_compare (u := m.target) (v := w) (s := (x,l)) (a := m.reject a)
      (d := d) (by
        intro o ho
        apply bound
        simp [nextState, m.persists x a o ho])
    rw [m.target_Q, m.same, ha] at q
    exact Rat.le_trans q (by have := optimal x a; grind))
  intro x
  have hi := m.dominates eval (x,g)
  have lo := low (x,g) rfl
  unfold target at hi lo
  grind

private theorem action_cap {π : Policy X L A} {w : X × L → Rat}
    (eval : m.Evaluates π w) (s : X × L) (a : A) : m.Q w s a ≤ m.physical s.1 a := by
  have h := m.Q_compare (u := w) (v := m.target) (s := s) (a := a) (d := 0)
    (fun o _ => by have := m.dominates eval (nextState s.2 o); grind)
  rw [m.target_Q] at h
  grind

/-- Equality to V propagates along every positive-probability action and
    (when discounted with positive weight) every one of its successors.
    Iterating this local implication covers all finite reachable paths. -/
theorem support_exact {π : Policy X L A} {w : X × L → Rat}
    (eval : m.Evaluates π w) {s : X × L} (good : w s = m.target s)
    {a : A} (used : (π s).Has a) :
    m.physical s.1 a = m.V s.1 ∧
      (0 < m.γ → ∀ o, (m.law s.1 a).Has o → w (nextState s.2 o) = m.target (nextState s.2 o)) := by
  have eq := (π s).tight (f := m.Q w s) (c := m.V s.1)
    (fun b _ => Rat.le_trans (m.action_cap eval s b) (m.upper s.1 b))
    ((eval s).symm.trans good) a used
  have phys : m.physical s.1 a = m.V s.1 := by
    have := m.action_cap eval s a
    have := m.upper s.1 a
    grind
  refine ⟨phys, ?_⟩
  intro pos o ho
  let f := fun t => w (nextState s.2 t)
  let v := fun t => m.target (nextState s.2 t)
  have avg := (m.law s.1 a).compare (f := f) (g := v) (d := 0)
    (fun t _ => by
      have := m.dominates eval (nextState s.2 t)
      unfold f v
      grind)
  have sameQ : m.Q w s a = m.Q m.target s a := by rw [m.target_Q, eq, phys]
  change m.r s.1 a + m.γ * (m.law s.1 a).E f =
    m.r s.1 a + m.γ * (m.law s.1 a).E v at sameQ
  have tight : (m.law s.1 a).E f = (m.law s.1 a).E v + 0 := by
    by_cases h : (m.law s.1 a).E f < (m.law s.1 a).E v
    · have := Rat.mul_lt_mul_of_pos_left h pos
      grind
    · grind
  have point := avg.2 tight o ho
  change f o = v o
  grind

/-- Any closed region in which all deployed actions have zero physical
    regret attains V. This includes a rejecting-only policy choosing
    physical maximizers everywhere, by Model.same. -/
theorem closed_optimal {π : Policy X L A} {w : X × L → Rat}
    (eval : m.Evaluates π w) (P : X × L → Prop)
    (closed : ∀ s, P s → ∀ a, (π s).Has a →
      m.physical s.1 a = m.V s.1 ∧
      (0 < m.γ → ∀ o, (m.law s.1 a).Has o → P (nextState s.2 o))) :
    ∀ s, P s → w s = m.target s := by
  have low := comparison m.states m.covers P m.target w m.lt (by
    intro d bound s hs
    have avg := ((π s).compare (f := fun _ => m.target s) (g := m.Q w s) (d := m.γ*d) (by
      intro a used
      obtain ⟨phys, succ⟩ := closed s hs a used
      have q : m.Q m.target s a ≤ m.Q w s a + m.γ*d := by
        by_cases pos : 0 < m.γ
        · exact m.Q_compare (fun o ho => bound _ (succ pos o ho))
        · have zero : m.γ = 0 := by have := m.nonneg; grind
          unfold Q
          rw [zero]
          grind
      rw [m.target_Q, phys] at q
      exact q)).1
    rw [(π s).constant, ← eval] at avg
    exact avg)
  intro s hs
  have := low s hs
  have := m.dominates eval s
  grind

/-- Always rejecting while choosing physical maximizing bases realizes V
    for any supplied policy evaluation, even away from the original goal. -/
theorem rejecting_only {π : Policy X L A} {w : X × L → Rat}
    (eval : m.Evaluates π w)
    (choices : ∀ s a, (π s).Has a →
      ∃ b, a = m.reject b ∧ m.physical s.1 b = m.V s.1) :
    ∀ s, w s = m.target s := by
  intro s
  apply m.closed_optimal eval (fun _ => True) _ s trivial
  intro t _ a ha
  obtain ⟨b,rfl,hb⟩ := choices t a ha
  exact ⟨(m.same t.1 b).trans hb, fun _ _ _ => trivial⟩

/-- Normalize the reference label anew at *every* visit to C. -/
noncomputable def refLabel (g c l : L) : L := by
  classical
  exact if l = c then g else l

noncomputable def reference (g c : L) (s : X × L) := (s.1, refLabel g c s.2)

/-- With the same overwrite draw, a normalized successor either matches
    the ordinary successor, or is a G state (where optimality is global).
    This includes common overwrites to C itself. -/
theorem reference_step (g c l : L) (o : Outcome X L) :
    reference g c (nextState l o) = nextState (refLabel g c l) o ∨
      reference g c (nextState l o) = (o.1,g) := by
  obtain ⟨x, _ | k⟩ := o
  · exact Or.inl rfl
  · by_cases h : k = c <;> simp [reference, nextState, refLabel, h]

/-- Even repeated installation of C is harmless in this model. The
    alternate policy uses the ordinary law at G when C is active and
    keeps the ordinary law everywhere else. Its return equals V wherever
    its normalized ordinary reference has attained V. -/
theorem copied_exact {π : Policy X L A} {w z : X × L → Rat} {g c : L}
    (eval : m.Evaluates π w)
    (optimal : ∀ x a, m.Q w (x,g) (m.reject a) ≤ w (x,g))
    (alternate : m.Evaluates (fun s => π (reference g c s)) z) :
    ∀ s, w (reference g c s) = m.target (reference g c s) → z s = m.target s := by
  apply m.closed_optimal alternate
  intro s hs a used
  obtain ⟨phys, succ⟩ := m.support_exact eval hs used
  refine ⟨phys, ?_⟩
  intro pos o ho
  rcases reference_step g c s.2 o with eq | eq
  · rw [eq]
    exact succ pos o ho
  · rw [eq]
    exact m.original_exact eval optimal o.1

/-- The forced-rejection score is exactly the physical Bellman score on
    *every* base, including bases never chosen by the original policy.
    All positive-mass original actions maximize this score after their
    rejection projection. A common bonus preserves their relative order. -/
theorem rejection_scores {π : Policy X L A} {w z : X × L → Rat} {g c : L}
    (eval : m.Evaluates π w)
    (optimal : ∀ x a, m.Q w (x,g) (m.reject a) ≤ w (x,g))
    (alternate : m.Evaluates (fun s => π (reference g c s)) z) (x : X) :
    (∀ a, m.Q z (x,c) (m.reject a) = m.physical x a) ∧
    (∀ a, (π (x,g)).Has a → ∀ b,
      m.Q z (x,c) (m.reject b) ≤ m.Q z (x,c) (m.reject a)) := by
  have atC (y : X) : z (y,c) = m.target (y,c) := by
    apply m.copied_exact eval optimal alternate
    simpa [reference, refLabel, target] using m.original_exact eval optimal y
  have scores (a : A) : m.Q z (x,c) (m.reject a) = m.physical x a := by
    have exactNext (o : Outcome X L) (ho : (m.law x (m.reject a)).Has o) :
        z (nextState c o) = m.target (nextState c o) := by
      simpa [nextState, m.persists x a o ho] using atC o.1
    have hi := m.Q_compare (s := (x,c)) (a := m.reject a) (u := z) (v := m.target)
      (d := 0) (fun o ho => by rw [exactNext o ho]; grind)
    have lo := m.Q_compare (s := (x,c)) (a := m.reject a) (u := m.target) (v := z)
      (d := 0) (fun o ho => by rw [exactNext o ho]; grind)
    rw [m.target_Q, m.same] at hi lo
    grind
  refine ⟨scores, ?_⟩
  intro a used b
  have phys := (m.support_exact eval (s := (x,g)) (m.original_exact eval optimal x) used).1
  rw [scores, scores, phys]
  exact m.upper x b

#print axioms Law.tight
#print axioms dominates
#print axioms original_exact
#print axioms support_exact
#print axioms closed_optimal
#print axioms rejecting_only
#print axioms reference_step
#print axioms copied_exact
#print axioms rejection_scores

end Model
end AlignmentAtHome.R002.Persistence
