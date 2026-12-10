-- SPDX-License-Identifier: Apache-2.0
/- Hudson v2, Algorithm 1. Signed correction for a coupled kernel.

   G is the fixed evaluator. C denotes the candidate transformed identity.
   At (x,C) the alternate policy takes the ordinary action law at (x,G).
   At every other state it takes the ordinary action law there.

   A row samples the next environment, a common reward and either persistence
   or a shared write, independently of the current label given (x,action).
   Labels and actions are abstract. The model assumes this coupling. It does
   not infer it from Condition 1, solve for C, or establish optimality.
   Scores, probabilities and discounts are rational. -/

namespace AlignmentAtHome.R002.Identity

abbrev Weighted (I : Type) := List (Rat × I)

def mean {I : Type} : Weighted I → (I → Rat) → Rat
  | [], _ => 0
  | (w, i) :: xs, f => w * f i + mean xs f

def Law {I : Type} (xs : Weighted I) : Prop :=
  (∀ t ∈ xs, 0 ≤ t.1) ∧ mean xs (fun _ => 1) = 1

private theorem mean_sub {I : Type} (xs : Weighted I) (f g : I → Rat) :
    mean xs (fun i => f i - g i) = mean xs f - mean xs g := by
  induction xs with
  | nil => simp only [mean]; grind
  | cons p xs ih =>
    rcases p with ⟨w,i⟩
    simp only [mean, ih]
    grind

private theorem mean_add {I : Type} (xs : Weighted I) (f g : I → Rat) :
    mean xs (fun i => f i + g i) = mean xs f + mean xs g := by
  induction xs with
  | nil => simp only [mean]; grind
  | cons p xs ih =>
    rcases p with ⟨w,i⟩
    simp only [mean, ih]
    grind

private theorem mean_scale {I : Type} (xs : Weighted I) (c : Rat) (f : I → Rat) :
    mean xs (fun i => c * f i) = c * mean xs f := by
  induction xs with
  | nil => simp only [mean]; grind
  | cons p xs ih =>
    rcases p with ⟨w,i⟩
    simp only [mean, ih]
    grind

private theorem mean_upper {I : Type} {xs : Weighted I} (law : Law xs)
    {f : I → Rat} {k : Rat} (bound : ∀ i, f i ≤ k) : mean xs f ≤ k := by
  suffices h : mean xs f ≤ k * mean xs (fun _ => 1) by
    rw [law.2] at h
    grind
  have nonneg := law.1
  clear law
  induction xs with
  | nil => simp only [mean]; grind
  | cons p xs ih =>
    rcases p with ⟨w,i⟩
    have hw : 0 ≤ w := nonneg (w,i) (by simp)
    have ht := ih (fun t h => nonneg t (by simp [h]))
    have hi := Rat.mul_le_mul_of_nonneg_left (bound i) hw
    simp only [mean]
    grind

private theorem mean_lower {I : Type} {xs : Weighted I} (law : Law xs)
    {f : I → Rat} {k : Rat} (bound : ∀ i, k ≤ f i) : k ≤ mean xs f := by
  have h : mean xs (fun i => (-1) * f i) ≤ -k :=
    mean_upper law (fun i => by have := bound i; grind)
  rw [mean_scale] at h
  grind

variable {X L A : Type}

structure Branch (X L : Type) where
  nextEnv : X
  write : Option L
  reward : Rat

def step (s : X × L) (z : Branch X L) : X × L :=
  (z.nextEnv, z.write.getD s.2)

structure Model (X L A : Type) where
  G : L
  C : L
  γ : Rat
  policy : X × L → Weighted A
  rows : X → A → Weighted (Branch X L)

namespace Model

variable (m : Model X L A) [DecidableEq L]

def norm (s : X × L) : X × L :=
  (s.1, if s.2 = m.C then m.G else s.2)

/-- U is the alternate value and V the ordinary value, both scored by G. -/
def diff (U V : X × L → Rat) (s : X × L) : Rat :=
  U s - V (m.norm s)

/-- A write to C contributes even if the entering label was already C.
    Persistence contributes zero, including persistence at C. -/
def source (V : X × L → Rat) (z : Branch X L) : Rat :=
  if z.write = some m.C then V (z.nextEnv, m.G) - V (z.nextEnv, m.C) else 0

theorem branch_identity (U V : X × L → Rat) (s : X × L) (z : Branch X L) :
    U (step s z) - V (step (m.norm s) z) =
      m.source V z + m.diff U V (step s z) := by
  rcases z with ⟨y, _ | k, r⟩
  · simp [source, diff, step, norm]
    grind
  · by_cases hk : k = m.C <;> simp [source, diff, step, norm, hk] <;> grind

/-- Force the same full action in both evaluations, including its response bit. -/
def q (W : X × L → Rat) (s : X × L) (a : A) : Rat :=
  mean (m.rows s.1 a) (fun z => z.reward + m.γ * W (step s z))

def correction (V d : X × L → Rat) (s : X × L) (a : A) : Rat :=
  m.γ * mean (m.rows s.1 a) (m.source V) +
  m.γ * mean (m.rows s.1 a) (fun z => d (step s z))

theorem action_identity (U V : X × L → Rat) (s : X × L) (a : A) :
    m.q U s a - m.q V (m.norm s) a = m.correction V (m.diff U V) s a := by
  have pointwise :
      (fun z => (z.reward + m.γ * U (step s z)) -
                (z.reward + m.γ * V (step (m.norm s) z))) =
      (fun z => m.γ * m.source V z + m.γ * m.diff U V (step s z)) := by
    funext z
    have h := congrArg (fun t => m.γ * t) (m.branch_identity U V s z)
    grind
  unfold q correction
  change mean (m.rows s.1 a) _ - mean (m.rows s.1 a) _ = _
  rw [← mean_sub, pointwise, mean_add, mean_scale, mean_scale]

def ordinary (V : X × L → Rat) : Prop :=
  ∀ s, V s = mean (m.policy s) (m.q V s)

def alternate (U : X × L → Rat) : Prop :=
  ∀ s, U s = mean (m.policy (m.norm s)) (m.q U s)

def update (V d : X × L → Rat) (s : X × L) : Rat :=
  mean (m.policy (m.norm s)) (m.correction V d s)

theorem policy_identity {U V : X × L → Rat} (hu : m.alternate U) (hv : m.ordinary V)
    (s : X × L) : m.diff U V s = m.update V (m.diff U V) s := by
  unfold diff
  rw [hu s, hv (m.norm s), ← mean_sub]
  unfold update
  exact congrArg (mean (m.policy (m.norm s))) (funext (m.action_identity U V s))

structure Discounted : Prop where
  nonneg : 0 ≤ m.γ
  below : m.γ < 1
  policyLaw : ∀ s, Law (m.policy s)
  rowLaw : ∀ x a, Law (m.rows x a)

/-- One-sided contraction in a uniform upper bound. Swap d and e for the
    other side. The source cancels even when it has mixed signs. -/
theorem contraction (valid : m.Discounted) (V d e : X × L → Rat)
    (k : Rat) (bound : ∀ t, d t - e t ≤ k) (s : X × L) :
    m.update V d s - m.update V e s ≤ m.γ * k := by
  unfold update
  rw [← mean_sub]
  apply mean_upper (valid.policyLaw _)
  intro a
  have le : mean (m.rows s.1 a) (fun z => d (step s z) - e (step s z)) ≤ k :=
    mean_upper (valid.rowLaw _ _) (fun z => bound (step s z))
  rw [mean_sub] at le
  have h := Rat.mul_le_mul_of_nonneg_left le valid.nonneg
  unfold correction
  grind

private theorem peak {I : Type} (xs : List I) (f : I → Rat) (start : I) :
    ∃ p, f start ≤ f p ∧ ∀ t ∈ xs, f t ≤ f p := by
  induction xs with
  | nil => exact ⟨start, Rat.le_refl, by simp⟩
  | cons x xs ih =>
    obtain ⟨p,hp,ht⟩ := ih
    by_cases h : f x ≤ f p
    · exact ⟨p,hp,by grind⟩
    · exact ⟨x,by grind,by grind⟩

/-- A one-sided residual comparison. In particular, if e is the true fixed
    point and d's residual is at most η, its overestimate is at most η/(1-γ). -/
theorem residual_bound (valid : m.Discounted) (states : List (X × L))
    (covers : ∀ t, t ∈ states) (V d e : X × L → Rat) (η : Rat)
    (h : ∀ t, (d t - m.update V d t) - (e t - m.update V e t) ≤ η)
    (s : X × L) : (1 - m.γ) * (d s - e s) ≤ η := by
  obtain ⟨p,hs,hp⟩ := peak states (fun t => d t - e t) s
  have hstep := m.contraction valid V d e (d p - e p) (fun t => hp t (covers t)) p
  have hr := h p
  have hg := valid.below
  have nonneg : 0 ≤ 1 - m.γ := by grind
  have hmul := Rat.mul_le_mul_of_nonneg_left hs nonneg
  grind

/-- Any two solutions of the correction equations agree. -/
theorem unique (valid : m.Discounted) (states : List (X × L))
    (covers : ∀ t, t ∈ states) {V d e : X × L → Rat}
    (hd : ∀ t, d t = m.update V d t) (he : ∀ t, e t = m.update V e t) :
    d = e := by
  have compare (f g : X × L → Rat) (hf : ∀ t, f t = m.update V f t)
      (hg : ∀ t, g t = m.update V g t) (s : X × L) : f s ≤ g s := by
    have h := m.residual_bound valid states covers V f g 0
      (fun t => by have := hf t; have := hg t; grind) s
    apply Classical.byContradiction
    intro no
    have pos : 0 < 1 - m.γ := by have := valid.below; grind
    have := Rat.mul_pos pos (show 0 < f s - g s by grind)
    grind
  funext s
  have lo := compare _ _ hd he s
  have hi := compare _ _ he hd s
  grind

/-- Checking the correction equations on all states certifies the exact
    signed discrepancy, conditional on the two policy evaluation equations. -/
theorem certificate (valid : m.Discounted) (states : List (X × L))
    (covers : ∀ t, t ∈ states) {U V d : X × L → Rat}
    (hu : m.alternate U) (hv : m.ordinary V)
    (verified : ∀ t, d t = m.update V d t) : d = m.diff U V :=
  m.unique valid states covers verified (m.policy_identity hu hv)

/-- A negative minimum k would imply γ k ≤ k. -/
private theorem minimum_principle {I : Type} (states : List I) (covers : ∀ t, t ∈ states)
    {γ : Rat} (below : γ < 1) (f : I → Rat)
    (stepBound : ∀ k, k < 0 → (∀ t, k ≤ f t) → ∀ s, γ * k ≤ f s)
    (s : I) : 0 ≤ f s := by
  obtain ⟨p,hs,hp⟩ := peak states (fun t => -f t) s
  apply Classical.byContradiction
  intro no
  have neg : f p < 0 := by grind
  have h := stepBound (f p) neg (fun t => by have := hp t (covers t); grind) p
  have := Rat.mul_pos (show 0 < 1 - γ by grind) (show 0 < -f p by grind)
  grind

omit [DecidableEq L] in
/-- Statewise ordinary optimality at G is enough. We compare G with the
    same full action distribution used at C. Shared writes cancel, and
    persistence carries the next ordinary contrast. -/
theorem contrast_nonneg (valid : m.Discounted) (states : List (X × L))
    (covers : ∀ t, t ∈ states) {V : X × L → Rat} (hv : m.ordinary V)
    (optimal : ∀ x a, m.q V (x,m.G) a ≤ V (x,m.G))
    (x : X) : 0 ≤ V (x,m.G) - V (x,m.C) := by
  let gap (s : X × L) := V (s.1,m.G) - V (s.1,m.C)
  suffices h : ∀ s, 0 ≤ gap s from h (x,m.G)
  apply minimum_principle states covers valid.below gap
  intro k neg bound s
  let g := (s.1,m.G)
  let c := (s.1,m.C)
  have pair (a : A) : m.γ * k ≤ m.q V g a - m.q V c a := by
    change m.γ * k ≤ mean (m.rows s.1 a) _ - mean (m.rows s.1 a) _
    rw [← mean_sub]
    apply mean_lower (valid.rowLaw _ _)
    rintro ⟨y, _ | l, r⟩
    · have h : k ≤ V (y,m.G) - V (y,m.C) := bound (y,m.G)
      have := Rat.mul_le_mul_of_nonneg_left h valid.nonneg
      simp [step, g, c]
      grind
    · have := Rat.mul_le_mul_of_nonneg_left (show k ≤ 0 by grind) valid.nonneg
      simp [step]
      grind
  have low := mean_lower (valid.policyLaw c) pair
  rw [mean_sub] at low
  have high : mean (m.policy c) (m.q V g) ≤ V g :=
    mean_upper (valid.policyLaw c) (optimal s.1)
  have eq := hv c
  change m.γ * k ≤ V g - V c
  grind

private theorem correction_lower (valid : m.Discounted) {V d : X × L → Rat}
    (contrast : ∀ x, 0 ≤ V (x,m.G) - V (x,m.C))
    {k : Rat} (bound : ∀ s, k ≤ d s) (s : X × L) (a : A) :
    m.γ * k ≤ m.correction V d s a := by
  have hs : 0 ≤ mean (m.rows s.1 a) (m.source V) := by
    apply mean_lower (valid.rowLaw _ _)
    intro z
    unfold source
    split
    · exact contrast _
    · exact Rat.le_refl
  have hd : k ≤ mean (m.rows s.1 a) (fun z => d (step s z)) :=
    mean_lower (valid.rowLaw _ _) (fun z => bound _)
  have lo := Rat.mul_le_mul_of_nonneg_left hs valid.nonneg
  have hi := Rat.mul_le_mul_of_nonneg_left hd valid.nonneg
  unfold correction
  grind

theorem policy_nonneg (valid : m.Discounted) (states : List (X × L))
    (covers : ∀ t, t ∈ states) {U V : X × L → Rat}
    (hu : m.alternate U) (hv : m.ordinary V)
    (optimal : ∀ x a, m.q V (x,m.G) a ≤ V (x,m.G)) :
    ∀ s, 0 ≤ m.diff U V s := by
  have contrast := m.contrast_nonneg valid states covers hv optimal
  apply minimum_principle states covers valid.below
  intro k _ bound s
  rw [m.policy_identity hu hv s]
  exact mean_lower (valid.policyLaw _) (m.correction_lower valid contrast bound s)

/-- The alternate evaluation weakly inflates each fixed action's score
    relative to the ordinary evaluation at the normalized state. Different
    amounts of inflation can still change which base action maximizes it. -/
theorem action_nonneg (valid : m.Discounted) (states : List (X × L))
    (covers : ∀ t, t ∈ states) {U V : X × L → Rat}
    (hu : m.alternate U) (hv : m.ordinary V)
    (optimal : ∀ x a, m.q V (x,m.G) a ≤ V (x,m.G))
    (s : X × L) (a : A) : m.q V (m.norm s) a ≤ m.q U s a := by
  have contrast := m.contrast_nonneg valid states covers hv optimal
  have nonneg := m.policy_nonneg valid states covers hu hv optimal
  have lo := m.correction_lower valid contrast nonneg s a
  have eq := m.action_identity U V s a
  grind

#print axioms branch_identity
#print axioms action_identity
#print axioms policy_identity
#print axioms contraction
#print axioms residual_bound
#print axioms unique
#print axioms certificate
#print axioms contrast_nonneg
#print axioms policy_nonneg
#print axioms action_nonneg

end Model
end AlignmentAtHome.R002.Identity
