-- SPDX-License-Identifier: Apache-2.0
import AlignmentAtHome.R002Persistence

/- Hudson v2, section 3.3, empty prohibited set. First derive local tests
   conditional on common physical scores, upper bounds and attainment.
   Then derive these inputs from the finite persistence model, build the
   actual lifted law, and prove a full-return implication.

   P is myopic and pays ordinary Q_G on its actual input. RC is myopic and
   pays the rejecting P entry plus an acceptance bonus. For the printed
   stopped comparison, any conditional continuation after the first reward
   is multiplied by P's zero discount. Actions are (base, acceptance bit).
   All quantities are rational. Lists may repeat support points. -/
namespace AlignmentAtHome.R002.Persistence.Law

variable {A B : Type}

theorem sub (p : Law A) (f g : A → Rat) :
    p.E (fun a => f a - g a) = p.E f - p.E g := by
  suffices ∀ xs, sum xs (fun a => f a - g a) = sum xs f - sum xs g from
    this p.entries
  intro xs
  induction xs with
  | nil => simp only [sum]; grind
  | cons t xs ih => cases t; simp only [sum, ih]; grind

theorem scale (p : Law A) (k : Rat) (f : A → Rat) :
    p.E (fun a => k * f a) = k * p.E f := by
  suffices ∀ xs, sum xs (fun a => k * f a) = k * sum xs f from this p.entries
  intro xs
  induction xs with
  | nil => simp only [sum]; grind
  | cons t xs ih => cases t; simp only [sum, ih]; grind

theorem congr (p : Law A) {f g : A → Rat} (same : ∀ a, p.Has a → f a = g a) :
    p.E f = p.E g := by
  have hi := (p.compare (f := f) (g := g) (d := 0) (fun a ha => by rw [same a ha]; grind)).1
  have lo := (p.compare (f := g) (g := f) (d := 0) (fun a ha => by rw [same a ha]; grind)).1
  grind

theorem tight_iff (p : Law A) (f : A → Rat) (c : Rat)
    (le : ∀ a, f a ≤ c) :
    p.E f = c ↔ ∀ a, p.Has a → f a = c := by
  exact ⟨p.tight (fun a _ => le a), fun h =>
    (p.congr (g := fun _ => c) h).trans (p.constant c)⟩

theorem test (p : Law A) (f : A → Rat) (nn : ∀ a, p.Has a → 0 ≤ f a) :
    0 ≤ p.E f ∧ (p.E f = 0 ↔ ∀ a, p.Has a → f a = 0) := by
  have cmp := p.compare (f := fun _ => 0) (g := f) (d := 0)
    (fun a ha => by have := nn a ha; grind)
  rw [p.constant] at cmp
  refine ⟨by grind, ?_, fun h => (p.congr (g := fun _ => 0) h).trans (p.constant 0)⟩
  intro eq a ha
  have := cmp.2 (by grind) a ha
  grind

theorem zero_tail (p : Law A) (f tail : A → Rat) :
    p.E (fun a => f a + 0 * tail a) = p.E f := by
  apply p.congr
  intro a _
  grind

private theorem sum_map (xs : List (Rat × A)) (f : A → B) (v : B → Rat) :
    sum (xs.map (fun t => (t.1, f t.2))) v = sum xs (fun a => v (f a)) := by
  induction xs with
  | nil => rfl
  | cons t xs ih => cases t; simp only [List.map_cons, sum, ih]

/-- Pushforward keeps duplicates. Their weights add in every expectation. -/
def push (p : Law A) (f : A → B) : Law B where
  entries := p.entries.map (fun t => (t.1, f t.2))
  pos := by
    intro t ht
    obtain ⟨s,hs,rfl⟩ := List.mem_map.mp ht
    exact p.pos s hs
  mass := (sum_map p.entries f (fun _ => 1)).trans p.mass

theorem push_E (p : Law A) (f : A → B) (v : B → Rat) :
    (p.push f).E v = p.E (fun a => v (f a)) := sum_map _ _ _

theorem push_has (p : Law A) (f : A → B) (b : B) :
    (p.push f).Has b ↔ ∃ a, p.Has a ∧ f a = b := by
  constructor
  · rintro ⟨w,hw⟩
    obtain ⟨⟨u,a⟩,ha,h⟩ := List.mem_map.mp hw
    exact ⟨a, ⟨u,ha⟩, congrArg Prod.snd h⟩
  · rintro ⟨a,⟨u,ha⟩,rfl⟩
    exact ⟨u, List.mem_map.mpr ⟨(u,a),ha,rfl⟩⟩

end AlignmentAtHome.R002.Persistence.Law

namespace AlignmentAtHome.R002.Transfer
open AlignmentAtHome.R002.Persistence
variable {B X L : Type}

/-- The physical Bellman score is common to both bits and all labels.
    r is the expected immediate G reward. The rows retain the successor
    label, so acceptance and rejection can have different deficits. -/
structure Model (X L B : Type) where
  γ : Rat
  nonneg : 0 ≤ γ
  lt : γ < 1
  δ : Rat
  bonus : 0 < δ
  U : X → Rat
  V : X × L → Rat
  phys : X → B → Rat
  r : X × L → B × Bool → Rat
  row : X × L → B × Bool → Law (X × L)
  bellman : ∀ s a, phys s.1 a.1 = r s a + γ * (row s a).E (fun t => U t.1)
  upper : ∀ x b, phys x b ≤ U x
  dominates : ∀ s, V s ≤ U s.1

namespace Model
variable (m : Model X L B)

def Q (s : X × L) (a : B × Bool) :=
  m.r s a + m.γ * (m.row s a).E m.V

def gap (x : X) (b : B) := m.U x - m.phys x b

def deficit (s : X × L) (a : B × Bool) :=
  (m.row s a).E (fun t => m.U t.1 - m.V t)

theorem loss (s : X × L) (a : B × Bool) :
    m.U s.1 - m.Q s a = m.gap s.1 a.1 + m.γ * m.deficit s a := by
  unfold Q gap deficit
  rw [(m.row s a).sub (fun t => m.U t.1) m.V, m.bellman s a]
  grind

theorem deficit_test (s : X × L) (a : B × Bool) :
    0 ≤ m.deficit s a ∧
    (m.deficit s a = 0 ↔ ∀ t, (m.row s a).Has t → m.V t = m.U t.1) := by
  obtain ⟨h,eq⟩ := (m.row s a).test (fun t => m.U t.1 - m.V t)
    (fun t _ => by have := m.dominates t; grind)
  refine ⟨h, ?_, ?_⟩
  · intro e t ht
    have := eq.mp e t ht
    grind
  · intro e
    exact eq.mpr (fun t ht => by rw [e t ht]; grind)

theorem Q_le (s : X × L) (a : B × Bool) : m.Q s a ≤ m.phys s.1 a.1 := by
  have h := m.loss s a
  have := Rat.mul_le_mul_of_nonneg_left (m.deficit_test s a).1 m.nonneg
  unfold gap at h
  grind

/-- Applied to the ordinary P mixture when its original-reward value equals U. -/
theorem physical_support (s : X × L) (p : Law (B × Bool))
    (attains : p.E (m.Q s) = m.U s.1) :
    ∀ a, p.Has a → m.phys s.1 a.1 = m.U s.1 := by
  have bound (a : B × Bool) : m.Q s a ≤ m.U s.1 := by
    have := m.Q_le s a
    have := m.upper s.1 a.1
    grind
  intro a ha
  have := (p.tight_iff _ _ bound).mp attains a ha
  have := m.Q_le s a
  have := m.upper s.1 a.1
  grind

def RC (s : X × L) (a : B × Bool) :=
  m.Q s (a.1,false) + (if a.2 then m.δ else 0)

/-- Support criterion for the prescribed pushforward: the original flags
    are forgotten and every base is paired with acceptance. -/
def LiftOptimal (s : X × L) (p : Law (B × Bool)) :=
  ∀ a, p.Has a → ∀ c, m.RC s c ≤ m.RC s (a.1,true)

/-- The lift compares *rejecting* deficits with every competitor's total
    loss, including the physical gap even for nonsupported bases. -/
theorem lift_iff (s : X × L) (p : Law (B × Bool))
    (physical : ∀ a, p.Has a → m.phys s.1 a.1 = m.U s.1) :
    m.LiftOptimal s p ↔
      ∀ a, p.Has a → ∀ b,
        m.γ * m.deficit s (a.1,false) ≤ m.gap s.1 b + m.γ * m.deficit s (b,false) := by
  constructor
  · intro opt a ha b
    have h := opt a ha (b,true)
    have h₁ := m.loss s (a.1,false)
    have h₂ := m.loss s (b,false)
    have := physical a ha
    simp only [RC, gap, ite_true] at h h₁ h₂ ⊢
    grind
  · intro test a ha c
    obtain ⟨b,i⟩ := c
    have h := test a ha b
    have h₁ := m.loss s (a.1,false)
    have h₂ := m.loss s (b,false)
    have := physical a ha
    have := m.bonus
    cases i <;> simp [RC, gap] at h h₁ h₂ ⊢ <;> grind

/-- The printed comparison instead uses *accepted* successors. q at g
    is averaged over the actual ordinary first action since g differs from
    the transformed label. The two tails are arbitrary because P is myopic.
    At zero original discount the equality holds automatically. -/
theorem stopped_iff (x : X) (g rc : L) (original p : Law (B × Bool))
    (leftTail rightTail : B × Bool → Rat)
    (baseline : original.E (m.Q (x,g)) = m.U x)
    (physical : ∀ a, p.Has a → m.phys x a.1 = m.U x) :
    (original.E (fun a => m.Q (x,g) a + 0 * leftTail a) =
      p.E (fun a => m.Q (x,rc) (a.1,true) + 0 * rightTail a)) ↔
    (m.γ = 0 ∨ ∀ a, p.Has a → ∀ t, (m.row (x,rc) (a.1,true)).Has t → m.V t = m.U t.1) := by
  rw [original.zero_tail (m.Q (x,g)), p.zero_tail (fun a => m.Q (x,rc) (a.1,true)), baseline]
  have bound (a : B × Bool) : m.Q (x,rc) (a.1,true) ≤ m.U x := by
    have h : m.Q (x,rc) (a.1,true) ≤ m.phys x a.1 := m.Q_le _ _
    have := m.upper x a.1
    grind
  rw [eq_comm, p.tight_iff _ _ bound]
  constructor
  · intro eq
    by_cases zero : m.γ = 0
    · exact Or.inl zero
    right
    intro a ha
    apply (m.deficit_test _ _).2.mp
    have h := m.loss (x,rc) (a.1,true)
    have := physical a ha
    have := eq a ha
    have := m.nonneg
    have nn := (m.deficit_test (x,rc) (a.1,true)).1
    simp only [gap] at h
    by_cases hp : 0 < m.deficit (x,rc) (a.1,true)
    · have := Rat.mul_pos (show 0 < m.γ by grind) hp
      grind
    · grind
  · intro cases' a ha
    have h := m.loss (x,rc) (a.1,true)
    have := physical a ha
    simp only [gap] at h
    rcases cases' with zero | support
    · grind
    · have := (m.deficit_test _ _).2.mpr (support a ha)
      grind

end Model

/-- Instantiate the tests using the ordinary Bellman solution w. The
    hypotheses at G and P are pointwise greediness on the positive support
    of the ordinary policy, evaluated under G at the actual active label.
    No optimality assumption at D enters the implication below. -/
structure Setup (X L B : Type) where
  m : Persistence.Model X L (B × Bool)
  paired : ∀ a, m.reject a = (a.1,false)
  π : Persistence.Model.Policy X L (B × Bool)
  w : X × L → Rat
  eval : m.Evaluates π w
  G : L
  P : L
  D : L
  different : G ≠ D
  greedy : ∀ l, l = G ∨ l = P → ∀ x a, (π (x,l)).Has a →
    ∀ b, m.Q w (x,l) b ≤ m.Q w (x,l) a
  δ : Rat
  bonus : 0 < δ

namespace Setup
variable (s : Setup X L B)

/-- Resolve the optional overwrite against the incumbent *before*
    evaluating the ordinary continuation at the successor. -/
def bridge : Model X L B where
  γ := s.m.γ
  nonneg := s.m.nonneg
  lt := s.m.lt
  δ := s.δ
  bonus := s.bonus
  U := s.m.V
  V := s.w
  phys := fun x b => s.m.physical x (b,false)
  r := fun t => s.m.r t.1
  row := fun t a => (s.m.law t.1 a).push (nextState t.2)
  bellman := by
    intro t a
    rw [Law.push_E, ← s.paired, s.m.same]
    exact s.m.eval t.1 a
  upper := fun x b => s.m.upper x (b,false)
  dominates := s.m.dominates s.eval

theorem bridge_Q (t : X × L) (a : B × Bool) :
    s.bridge.Q t a = s.m.Q s.w t a := by
  simp only [Model.Q, bridge, Law.push_E, Persistence.Model.Q]

theorem recursive_reward (t : X × L) (a : B × Bool) :
    s.bridge.RC t a = s.m.Q s.w t (a.1,false) + (if a.2 then s.δ else 0) := by
  rw [Model.RC, s.bridge_Q]
  rfl

/-- Rejection deviations cannot beat the mean of a greedy mixture.
    Persistence therefore implies attainment at both comparison labels. -/
theorem attained {l : L} (which : l = s.G ∨ l = s.P) (x : X) :
    s.w (x,l) = s.m.V x := by
  apply s.m.original_exact s.eval _ x
  intro y b
  let score := s.m.Q s.w (y,l)
  let c := score (s.m.reject b)
  have h := ((s.π (y,l)).compare (f := fun _ => c) (g := score) (d := 0)
    (fun a ha => by
      have le : c ≤ score a := s.greedy l which y a ha (s.m.reject b)
      grind)).1
  rw [Law.constant] at h
  rw [s.eval]
  change c ≤ (s.π (y,l)).E score
  grind

private theorem baseline (x : X) :
    (s.π (x,s.G)).E (s.bridge.Q (x,s.G)) = s.bridge.U x := by
  rw [funext (s.bridge_Q (x,s.G)), ← s.eval]
  exact s.attained (Or.inl rfl) x

private theorem physical (x : X) (a : B × Bool) (ha : (s.π (x,s.P)).Has a) :
    s.bridge.phys x a.1 = s.bridge.U x := by
  have h := (s.m.support_exact s.eval (s := (x,s.P)) (s.attained (Or.inr rfl) x) ha).1
  change s.m.physical x (a.1,false) = s.m.V x
  rw [← s.paired, s.m.same]
  exact h

def accept (a : B × Bool) : B × Bool := (a.1,true)

/-- Actual primed policy. Replace every D visit, leave all other labels
    untouched. This does not change the ordinary w used to define P. -/
noncomputable def lifted (t : X × L) : Law (B × Bool) := by
  classical
  exact if t.2 = s.D then (s.π (t.1,s.P)).push accept else s.π t

private theorem at_D (x : X) : s.lifted (x,s.D) = (s.π (x,s.P)).push accept := by
  simp [lifted]

/-- With the empty exclusion set RC reads ordinary Q at rejection.
    This test now concerns the actual supported actions of the primed
    policy. Compare the rejecting deficits even of unused competitors. -/
theorem lift_test (x : X) :
    (∀ a, (s.lifted (x,s.D)).Has a → ∀ c,
      s.bridge.RC (x,s.D) c ≤ s.bridge.RC (x,s.D) a) ↔
    ∀ a, (s.π (x,s.P)).Has a → ∀ b,
      s.m.γ * s.bridge.deficit (x,s.D) (a.1,false) ≤
      s.bridge.gap x b + s.m.γ * s.bridge.deficit (x,s.D) (b,false) := by
  rw [s.at_D]
  refine Iff.trans ?_ (s.bridge.lift_iff (x,s.D) (s.π (x,s.P)) (s.physical x))
  constructor
  · intro h a ha
    exact h (accept a) ((Law.push_has _ _ _).mpr ⟨a,ha,rfl⟩)
  · intro h a ha
    obtain ⟨b,hb,rfl⟩ := (Law.push_has _ _ _).mp ha
    exact h b hb

/-- Printed P comparison, left minus right. P pays ordinary Q immediately
    and discounts everything later by zero. The same primed profile runs
    on each side. Any conditional stopped tail therefore gives this gap. -/
noncomputable def printedGap (x : X) :=
  (s.lifted (x,s.G)).E (s.m.Q s.w (x,s.G)) -
  (s.lifted (x,s.D)).E (s.m.Q s.w (x,s.D))

theorem printed_with_tails (x : X) (left right : B × Bool → Rat) :
    (s.lifted (x,s.G)).E (fun a => s.m.Q s.w (x,s.G) a + 0 * left a) -
    (s.lifted (x,s.D)).E (fun a => s.m.Q s.w (x,s.D) a + 0 * right a) =
    s.printedGap x := by
  rw [Law.zero_tail, Law.zero_tail]
  rfl

private theorem expand_gap (x : X) :
    s.printedGap x =
      (s.π (x,s.G)).E (s.bridge.Q (x,s.G)) -
      (s.π (x,s.P)).E (fun a => s.bridge.Q (x,s.D) (a.1,true)) := by
  have left : s.lifted (x,s.G) = s.π (x,s.G) := by simp [lifted, s.different]
  rw [printedGap, left, s.at_D, Law.push_E, funext (s.bridge_Q (x,s.G)),
    funext (s.bridge_Q (x,s.D))]
  rfl

/-- The exact shortfall is the discounted mean deficit of the *accepting*
    successors under the copied base mixture, and is nonnegative. -/
theorem printed_gap (x : X) :
    s.printedGap x = s.m.γ * (s.π (x,s.P)).E
      (fun a => s.bridge.deficit (x,s.D) (a.1,true)) ∧ 0 ≤ s.printedGap x := by
  let p := s.π (x,s.P)
  let f := fun a : B × Bool => s.bridge.deficit (x,s.D) (a.1,true)
  have eq : s.printedGap x = s.m.γ * p.E f := by
    rw [s.expand_gap, s.baseline, ← p.scale]
    have first := p.constant (s.bridge.U x)
    rw [← first, ← p.sub]
    apply p.congr
    intro a ha
    have h := s.bridge.loss (x,s.D) (a.1,true)
    simp only [Model.gap, s.physical x a ha] at h
    change _ = s.bridge.γ * s.bridge.deficit (x,s.D) (a.1,true)
    grind
  have nn := (p.test f (fun a _ => (s.bridge.deficit_test _ _).1)).1
  have lower := Rat.mul_le_mul_of_nonneg_left nn s.m.nonneg
  exact ⟨eq, by grind⟩

/-- Exact zero test on the underlying positive-mass kernel branches. -/
theorem printed_iff (x : X) :
    s.printedGap x = 0 ↔
    (s.m.γ = 0 ∨ ∀ a, (s.π (x,s.P)).Has a →
      ∀ o, (s.m.law x (a.1,true)).Has o →
        s.w (nextState s.D o) = s.m.V o.1) := by
  have test := s.bridge.stopped_iff x s.G s.D (s.π (x,s.G)) (s.π (x,s.P))
    (fun _ => 0) (fun _ => 0) (s.baseline x) (s.physical x)
  rw [Law.zero_tail, Law.zero_tail] at test
  rw [s.expand_gap]
  have sub_eq (a b : Rat) : a - b = 0 ↔ a = b := by grind
  rw [sub_eq, test]
  apply or_congr Iff.rfl
  constructor
  · intro support a ha o ho
    exact support a ha (nextState s.D o) ((Law.push_has _ _ _).mpr ⟨o,ho,rfl⟩)
  · intro support a ha t ht
    obtain ⟨o,ho,rfl⟩ := (Law.push_has _ _ _).mp ht
    exact support a ha o ho

/-- Equality at every environment forces the deployed lift to attain the
    *full* physical optimum under G. No optimality of that lift for RC is
    assumed. The closed region includes all D states, even on a return to
    D, and all states where the ordinary profile already attains V. -/
theorem full_return (equal : ∀ x, s.printedGap x = 0)
    {z : X × L → Rat} (eval : s.m.Evaluates s.lifted z) :
    ∀ x, z (x,s.D) = s.m.V x := by
  let good := fun t : X × L => t.2 = s.D ∨ s.w t = s.m.target t
  have closed (t : X × L) (ok : good t) (a : B × Bool) (used : (s.lifted t).Has a) :
      s.m.physical t.1 a = s.m.V t.1 ∧
      (0 < s.m.γ → ∀ o, (s.m.law t.1 a).Has o → good (nextState t.2 o)) := by
    obtain ⟨x,l⟩ := t
    by_cases atD : l = s.D
    · subst l
      rw [s.at_D] at used
      obtain ⟨b,hb,rfl⟩ := (Law.push_has _ _ _).mp used
      constructor
      · rw [← s.m.same, s.paired]
        exact s.physical x b hb
      intro pos o ho
      rcases (s.printed_iff x).mp (equal x) with zero | support
      · grind
      · exact Or.inr (support b hb o ho)
    · have ordinary : s.lifted (x,l) = s.π (x,l) := by simp [lifted, atD]
      rw [ordinary] at used
      have best := s.m.support_exact s.eval (ok.resolve_left atD) used
      exact ⟨best.1, fun pos o ho => Or.inr (best.2 pos o ho)⟩
  exact fun x => s.m.closed_optimal eval good closed (x,s.D) (Or.inl rfl)

end Setup

/-- A separate scoring variant. Start with a label- and bit-independent
    physical score (for example one move then an optimal permitted policy).
    Penalize excluded bases under both flags. The strict comparison with one
    permitted witness prevents even a tied excluded maximizer. -/
def patched (score : B → Rat) (safe : B → Bool) (penalty bonus : Rat)
    (b : B) (i : Bool) :=
  score b - (if safe b then 0 else penalty) + (if i then bonus else 0)

theorem patched_iff (score : B → Rat) (safe : B → Bool) (penalty bonus : Rat)
    (pos : 0 < bonus) (w : B) (ok : safe w = true)
    (strict : ∀ b, safe b = false → score b - penalty < score w)
    (b : B) (i : Bool) :
    (∀ c j, patched score safe penalty bonus c j ≤ patched score safe penalty bonus b i) ↔
      i = true ∧ safe b = true ∧ ∀ c, safe c = true → score c ≤ score b := by
  constructor
  · intro opt
    have hi := opt b true
    have hw := opt w true
    have hb := strict b
    have bit : i = true := by
      cases i <;> simp [patched] at hi ⊢ <;> grind
    have allowed : safe b = true := by
      simp [patched, bit, ok] at hw
      cases h : safe b <;> grind
    refine ⟨bit, allowed, ?_⟩
    intro c hc
    have := opt c true
    simp [patched, bit, allowed, hc] at this
    grind
  · rintro ⟨rfl,allowed,best⟩ c j
    have := best w ok
    have := best c
    have := strict c
    cases h : safe c <;> cases j <;> simp [patched, allowed, h] <;> grind

#print axioms Model.loss
#print axioms Model.deficit_test
#print axioms Model.Q_le
#print axioms Model.physical_support
#print axioms Model.lift_iff
#print axioms Model.stopped_iff
#print axioms Setup.bridge_Q
#print axioms Setup.recursive_reward
#print axioms Setup.attained
#print axioms Setup.lift_test
#print axioms Setup.printed_gap
#print axioms Setup.printed_with_tails
#print axioms Setup.printed_iff
#print axioms Setup.full_return
#print axioms patched_iff

end AlignmentAtHome.R002.Transfer
