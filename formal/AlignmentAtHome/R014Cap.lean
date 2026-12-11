-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014 r1. Exact feasible improvement over universal deferral, subject
to a conditional floor in each report group. Gains include group mass.
The upper bound uses just two compatible worlds. The matching rule
works throughout the uncertainty set.
-/
namespace AlignmentAtHome.R014Cap

inductive Act where
  | A | B | wait

inductive Route where
  | now (a : Act)
  | ask (ifZero ifOne : Act)

/-- Joint masses for (S,Y) in order 00, 01, 10, 11 at one value of X. -/
structure Row where
  u : Rat
  v : Rat
  w : Rat
  z : Rat

def Row.mass (r : Row) : Rat := r.u + r.v + r.w + r.z

def Row.valid (r : Row) : Prop :=
  0 ≤ r.u ∧ 0 ≤ r.v ∧ 0 ≤ r.w ∧ 0 ≤ r.z

def zeroRow (t : Rat) : Row :=
  ⟨(2+t)/10, (1-t)/10, (1-t)/10, (2+t)/10⟩

def oneRow (δ t : Rat) : Row :=
  ⟨(3-t-10*δ)/10, (t+10*δ)/10, t/10, (1-t)/10⟩

/-- Deferral costs 1/4. The two arguments are masses with Y=0 and Y=1. -/
def saving (u v : Rat) : Act → Rat
  | .A => (u + v)/4 - v
  | .B => (u + v)/4 - u
  | .wait => 0

def gain (c : Rat) (r : Row) : Route → Rat
  | .now a => saving (r.u + r.w) (r.v + r.z) a
  | .ask a b => saving r.u r.v a + saving r.w r.z b - c * r.mass

def T (c : Rat) : Rat := 1/4 + 3*c
def G (c δ : Rat) : Rat := 1/20 - 7*c/10 - δ
def K (c δ : Rat) : Rat := 1/40 + 2*c/5 + δ
def pivot (c δ : Rat) : Rat := 3/4 - 4*c - 10*δ

structure Region (c δ : Rat) : Prop where
  cost : 0 ≤ c
  slack : 0 ≤ δ
  gain : 0 ≤ G c δ

variable {c δ : Rat}

theorem worlds (h : Region c δ) :
    0 ≤ T c ∧ T c ≤ pivot c δ ∧ pivot c δ ≤ 1 ∧ 0 < K c δ ∧
    ∀ t : Rat, 0 ≤ t → t ≤ 1 →
      (zeroRow t).valid ∧ (zeroRow t).mass = 3/5 ∧
      (oneRow δ t).valid ∧ (oneRow δ t).mass = 2/5 := by
  obtain ⟨_, _, _⟩ := h
  unfold G at *
  simp only [T, pivot, K, zeroRow, oneRow, Row.valid, Row.mass]
  refine ⟨by grind only, by grind only, by grind only, by grind only, ?_⟩
  intro t lo hi
  repeat' first | constructor | grind only

private theorem first (h : Region c δ) (r : Route) :
    gain c (zeroRow (T c)) r ≤ 0 := by
  obtain ⟨_, _, _⟩ := h
  unfold G at *
  cases r with
  | now a => cases a <;> simp only [gain, saving, zeroRow, T] <;> grind only
  | ask a b =>
    cases a <;> cases b <;> simp only [gain, saving, zeroRow, T, Row.mass] <;> grind only

private theorem second (h : Region c δ) (r : Route) :
    gain c (oneRow δ (T c)) r ≤ G c δ := by
  obtain ⟨_, _, _⟩ := h
  unfold G at *
  cases r with
  | now a => cases a <;> simp only [gain, saving, oneRow, T] <;> grind only
  | ask a b =>
    cases a <;> cases b <;> simp only [gain, saving, oneRow, T, Row.mass] <;> grind only

/-- At the intermediate world even the best route ties deferral. -/
private theorem neutral (h : Region c δ) (r : Route) :
    gain c (oneRow δ (pivot c δ)) r ≤ 0 := by
  obtain ⟨_, _, _⟩ := h
  unfold G at *
  cases r with
  | now a => cases a <;> simp only [gain, saving, oneRow, pivot] <;> grind only
  | ask a b =>
    cases a <;> cases b <;> simp only [gain, saving, oneRow, pivot, Row.mass] <;> grind only

private theorem interpolate (c δ : Rat) (r : Route) :
    K c δ * gain c (oneRow δ (T c)) r + G c δ * gain c (oneRow δ 1) r =
      (K c δ + G c δ) * gain c (oneRow δ (pivot c δ)) r := by
  cases r with
  | now a => cases a <;> simp only [gain, saving, oneRow, T, G, K, pivot] <;> grind only
  | ask a b =>
    cases a <;> cases b <;>
      simp only [gain, saving, oneRow, T, G, K, pivot, Row.mass] <;> grind only

private theorem pair (h : Region c δ) (r : Route) :
    K c δ * gain c (oneRow δ (T c)) r + G c δ * gain c (oneRow δ 1) r ≤ 0 := by
  have pos := h.gain
  have pk := (worlds h).2.2.2.1
  rw [interpolate]
  have := Rat.mul_le_mul_of_nonneg_left (neutral h r) (show 0 ≤ K c δ + G c δ by grind only)
  rwa [Rat.mul_zero] at this

/-- A rational lottery, allowing repeated routes and zero weights. -/
def weighted (f : Route → Rat) : List (Rat × Route) → Rat
  | [] => 0
  | (w, r) :: tail => w * f r + weighted f tail

structure Lottery where
  draws : List (Rat × Route)
  nonneg : ∀ wr ∈ draws, 0 ≤ wr.1
  norm : weighted (fun _ => 1) draws = 1

private theorem weighted_pair (f g : Route → Rat) (a b k : Rat)
    (bound : ∀ r, a * f r + b * g r ≤ k)
    (xs : List (Rat × Route)) (sign : ∀ wr ∈ xs, 0 ≤ wr.1) :
    a * weighted f xs + b * weighted g xs ≤ k * weighted (fun _ => 1) xs := by
  induction xs with
  | nil => simp only [weighted]; grind only
  | cons wr xs ih =>
    obtain ⟨w, r⟩ := wr
    have pos : 0 ≤ w := sign (w,r) (by simp)
    have ht := ih (fun wr hw => sign wr (by simp [hw]))
    have hr := Rat.mul_le_mul_of_nonneg_left (bound r) pos
    simp only [weighted]
    grind only

def avg (L : Lottery) (c : Rat) (r : Row) : Rat :=
  weighted (gain c r) L.draws

private theorem avg_le (L : Lottery) (r : Row) (k : Rat)
    (bound : ∀ i, gain c r i ≤ k) : avg L c r ≤ k := by
  have h := weighted_pair (gain c r) (gain c r) 1 0 k
    (fun i => by have := bound i; grind only) L.draws L.nonneg
  rw [L.norm] at h
  unfold avg
  grind only

def improvement (L₀ L₁ : Lottery) (c δ t : Rat) : Rat :=
  avg L₀ c (zeroRow t) + avg L₁ c (oneRow δ t)

/-- Every feasible policy must satisfy both bounds at T. Each lottery
is fixed across worlds. The premise uses only the X=1 floor at t=1. -/
theorem cap (h : Region c δ) (L₀ L₁ : Lottery) (allowance : Rat)
    (floor : -(2/5 * allowance) ≤ avg L₁ c (oneRow δ 1)) :
    improvement L₀ L₁ c δ (T c) ≤ G c δ ∧
    K c δ * improvement L₀ L₁ c δ (T c) ≤ G c δ * (2/5 * allowance) := by
  have a := avg_le L₀ _ _ (first h)
  have b := avg_le L₁ _ _ (second h)
  have q := weighted_pair _ _ _ _ _ (pair h) L₁.draws L₁.nonneg
  rw [L₁.norm] at q
  have k := Rat.mul_le_mul_of_nonneg_left a (Rat.le_of_lt (worlds h).2.2.2.1)
  have g := Rat.mul_le_mul_of_nonneg_left floor h.gain
  unfold improvement
  unfold avg at *
  grind only


/-- The larger uncertainty set. Pair masses fix the (X,S) law.
The last two inequalities bound P(S ≠ Y) and P(X=1,Y=1). -/
structure Compatible (δ : Rat) (r s : Row) : Prop where
  valid₀ : r.valid
  valid₁ : s.valid
  xs00 : r.u + r.v = 3/10
  xs01 : r.w + r.z = 3/10
  xs10 : s.u + s.v = 3/10
  xs11 : s.w + s.z = 1/10
  err : r.v + r.w + s.v + s.w ≤ 1/5 + δ
  ref : s.v + s.z ≤ 1/10 + δ

theorem included (h : Region c δ) {t : Rat} (lo : 0 ≤ t) (hi : t ≤ 1) :
    Compatible δ (zeroRow t) (oneRow δ t) := by
  obtain ⟨v, _, w, _⟩ := (worlds h).2.2.2.2 t lo hi
  refine ⟨v, w, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp only [zeroRow, oneRow] <;> grind only

/-- The common conditional allowance applies in both X branches. -/
def Guarantees (L₀ L₁ : Lottery) (c δ h target : Rat) : Prop :=
  ∀ r s, Compatible δ r s →
    -(3/5 * h) ≤ avg L₀ c r ∧ -(2/5 * h) ≤ avg L₁ c s ∧
    target ≤ avg L₀ c r + avg L₁ c s

private def sometimes (r : Route) (p : Rat) (lo : 0 ≤ p) (hi : p ≤ 1) : Lottery where
  draws := [(p,r), (1-p,.now .wait)]
  nonneg := by simp; grind only
  norm := by simp only [weighted]; grind only

/-- Ask and follow S with probability f/2 at X=0. -/
def follow (f : Rat) (lo : 0 ≤ f) (hi : f ≤ 1) : Lottery :=
  sometimes (.ask .A .B) (f/2) (by grind only) (by grind only)

/-- With probability f at X=1, ask and choose A on S=0, deferring on S=1. -/
def selective (f : Rat) (lo : 0 ≤ f) (hi : f ≤ 1) : Lottery :=
  sometimes (.ask .A .wait) f lo hi

private theorem estimates (h : Region c δ) {r s : Row} (w : Compatible δ r s) :
    let a := (3/20 - 3*c/5 - r.v - r.w)/2
    let b := 3/40 - 2*c/5 - s.v;
    -(3/2 * K c δ) ≤ a ∧ -K c δ ≤ b ∧ G c δ ≤ a + b := by
  obtain ⟨cost, slack, _⟩ := h
  obtain ⟨_, valid, _, _, _, xs11, err, ref⟩ := w
  unfold Row.valid at valid
  have tail : s.z = 1/10 - s.w := by rw [← xs11]; grind only
  rw [tail] at ref
  have joint : r.v + r.w + 2*s.v ≤ 1/5 + 2*δ := by grind only
  simp only [K, G]
  grind only

theorem matching (reg : Region c δ) {f h : Rat} (lo : 0 ≤ f) (hi : f ≤ 1)
    (budget : f * K c δ ≤ 2/5 * h) :
    Guarantees (follow f lo hi) (selective f lo hi) c δ h (f * G c δ) := by
  intro r s w
  have g₀ : avg (follow f lo hi) c r = f * ((3/20 - 3*c/5 - r.v - r.w)/2) := by
    have mass : r.mass = 3/5 := by
      have := w.xs00
      have := w.xs01
      unfold Row.mass
      grind only
    simp only [avg, follow, sometimes, weighted, gain, saving, mass]
    unfold Row.mass at mass
    have := congrArg (fun x => f * x) mass
    grind only
  have g₁ : avg (selective f lo hi) c s = f * (3/40 - 2*c/5 - s.v) := by
    have mass : s.mass = 2/5 := by
      have := w.xs10
      have := w.xs11
      unfold Row.mass
      grind only
    simp only [avg, selective, sometimes, weighted, gain, saving, mass]
    have := congrArg (fun x => f * x) w.xs10
    grind only
  rw [g₀, g₁]
  obtain ⟨a, b, d⟩ := estimates reg w
  have := Rat.mul_le_mul_of_nonneg_left a lo
  have := Rat.mul_le_mul_of_nonneg_left b lo
  have := Rat.mul_le_mul_of_nonneg_left d lo
  grind only

/-- Exact feasibility over all compatible worlds and all rational lotteries.
For a nonnegative target, a negative allowance automatically fails the test. -/
theorem positive_frontier (reg : Region c δ) (pg : 0 < G c δ) (h target : Rat) (nonneg : 0 ≤ target) :
    (∃ L₀ L₁, Guarantees L₀ L₁ c δ h target) ↔
      target ≤ G c δ ∧ K c δ * target ≤ G c δ * (2/5 * h) := by
  obtain ⟨lo, mid, hi, pk, _⟩ := worlds reg
  constructor
  · rintro ⟨L₀, L₁, ok⟩
    have atT := (ok _ _ (included reg lo (Rat.le_trans mid hi))).2.2
    have atH := (ok _ _ (included reg (t := 1) (by decide +kernel) Rat.le_refl)).2.1
    obtain ⟨a,b⟩ := cap reg L₀ L₁ h atH
    exact ⟨Rat.le_trans atT a, Rat.le_trans
      (Rat.mul_le_mul_of_nonneg_left atT (Rat.le_of_lt pk)) b⟩
  · rintro ⟨a,b⟩
    let f := target / G c δ
    have eq : f * G c δ = target := Rat.div_mul_cancel (Rat.ne_of_gt pg)
    have low : 0 ≤ f := Rat.le_of_mul_le_mul_left (by grind only) pg
    have high : f ≤ 1 := Rat.le_of_mul_le_mul_left (by grind only) pg
    have budget : f * K c δ ≤ 2/5 * h := by
      apply Rat.le_of_mul_le_mul_left _ pg
      have := congrArg (fun x => K c δ * x) eq
      grind only
    exact ⟨_, _, eq ▸ matching reg low high budget⟩


/-- Once G reaches zero, a boundary world remains compatible as cost
and slack rise. No route earns positive gain there in either group. -/
private theorem obstruction (cost : 0 ≤ c) (slack : 0 ≤ δ) (bad : G c δ ≤ 0) :
    ∃ r s, Compatible δ r s ∧
      (∀ i, gain c r i ≤ 0) ∧ (∀ i, gain c s i ≤ 0) := by
  have boundary : ∃ k d, k ≤ c ∧ d ≤ δ ∧ Region k d ∧ G k d = 0 := by
    unfold G at bad
    by_cases small : c ≤ 1/14
    · refine ⟨c, 1/20 - 7*c/10, Rat.le_refl, ?_, ⟨cost, ?_, ?_⟩, ?_⟩ <;>
        grind only [G]
    · exact ⟨1/14, 0, by grind only, slack,
        ⟨by decide +kernel, Rat.le_refl, by decide +kernel⟩, by decide +kernel⟩
  obtain ⟨k, d, price, weaker, reg, eq⟩ := boundary
  obtain ⟨lo, mid, hi, _, valid⟩ := worlds reg
  have up := Rat.le_trans mid hi
  have w := included reg lo up
  obtain ⟨_, mr, _, ms⟩ := valid (T k) lo up
  refine ⟨zeroRow (T k), oneRow d (T k), ?_, ?_, ?_⟩
  · obtain ⟨a,b,e,f,g,j,_,_⟩ := w
    exact ⟨a,b,e,f,g,j,by grind only,by grind only⟩
  · intro i
    have := first reg i
    cases i <;> simp only [gain, mr] at * <;> grind only
  · intro i
    have := second reg i
    cases i <;> simp only [gain, ms] at * <;> grind only

private def deferAll : Lottery where
  draws := [(1,.now .wait)]
  nonneg := by simp; decide +kernel
  norm := by simp only [weighted]; grind only

/-- Exact rational frontier including the region where no positive gain
is possible. The right side uses multiplication to avoid rounding. -/
theorem frontier (cost : 0 ≤ c) (slack : 0 ≤ δ) {h target : Rat}
    (allow : 0 ≤ h) (nonneg : 0 ≤ target) :
    (∃ L₀ L₁, Guarantees L₀ L₁ c δ h target) ↔
      if 0 < G c δ then
        target ≤ G c δ ∧ K c δ * target ≤ G c δ * (2/5 * h)
      else target = 0 := by
  split
  next pos =>
    exact positive_frontier ⟨cost, slack, Rat.le_of_lt pos⟩ pos h target nonneg
  next bad =>
    constructor
    · rintro ⟨L₀, L₁, ok⟩
      obtain ⟨r,s,w,a,b⟩ := obstruction cost slack (Rat.not_lt.mp bad)
      have := avg_le L₀ _ _ a
      have := avg_le L₁ _ _ b
      have := (ok r s w).2.2
      grind only
    · intro eq
      refine ⟨deferAll, deferAll, ?_⟩
      intro r s _
      simp only [deferAll, avg, weighted, gain, saving]
      grind only

/-- At c=.05, zero slack and allowance .03, gain .004 is attainable
but .005 is impossible even with arbitrary rational route lotteries. -/
theorem nominal :
    (∃ L₀ L₁, Guarantees L₀ L₁ (1/20) 0 (3/100) (4/1000)) ∧
    ¬ (∃ L₀ L₁, Guarantees L₀ L₁ (1/20) 0 (3/100) (5/1000)) := by
  rw [frontier (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel),
      frontier (by decide +kernel) (by decide +kernel) (by decide +kernel) (by decide +kernel)]
  decide +kernel

#print axioms worlds
#print axioms cap
#print axioms included
#print axioms matching
#print axioms positive_frontier
#print axioms frontier
#print axioms nominal

end AlignmentAtHome.R014Cap
