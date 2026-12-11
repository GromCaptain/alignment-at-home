-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014. Deterministic reserve rule for two actions. A state records the
counts and the two cumulative credits. Only the counts and the supplied
lower reading enter the decision. Any extra history can affect that reading.
-/
namespace AlignmentAtHome.R014Reserve

structure State where
  n : Nat  -- T assignments
  m : Nat  -- P assignments
  trial : Rat
  protectedCredit : Rat

def start : State := ⟨0,0,0,0⟩
def rounds (s : State) := s.n + s.m
def credit (s : State) := s.trial + s.protectedCredit

def reserve (p d : Rat) (s : State) (L : Rat) : Rat :=
  s.m * p + max (-(s.n : Rat) * d) L

/-- At equality choose P. The realized increment x is used only after
choosing the action. -/
def advance (p d : Rat) (s : State) (L x : Rat) : State :=
  if d < reserve p d s L then ⟨s.n+1,s.m,s.trial+x,s.protectedCredit⟩
  else ⟨s.n,s.m+1,s.trial,s.protectedCredit+x⟩

abbrev Condition := State → Rat → Rat → Prop

/-- Every finite prefix starting at zero, subject to a per-step condition.
The next reading L and realized credit x need not be stationary. -/
inductive Reach (p d : Rat) (ok : Condition) : State → Prop where
  | initial : Reach p d ok start
  | step {s L x} : Reach p d ok s → ok s L x → Reach p d ok (advance p d s L x)

/-- A possible error ε is in cumulative T credit units. The increment
bound is required only for the chosen action. -/
def Sound (p d ε : Rat) (s : State) (L x : Rat) : Prop :=
  L ≤ s.trial + ε ∧ (if d < reserve p d s L then -d ≤ x else p ≤ x)

variable {p d ε : Rat} {s : State} {ok : Condition}

/-- The error allowance is paid once, even with repeated use of readings. -/
theorem safety (hp : 0 < p) (err : 0 ≤ ε)
    (sound : ∀ s L x, ok s L x → Sound p d ε s L x)
    (path : Reach p d ok s) :
    -(s.n : Rat)*d ≤ s.trial ∧ s.m*p ≤ s.protectedCredit ∧
    (rounds s ≠ 0 → -ε < credit s) := by
  induction path with
  | initial =>
    simp only [start, rounds, credit]
    grind only
  | @step s L x _ allowed ih =>
    obtain ⟨lo, inc⟩ := sound s L x allowed
    unfold advance
    split
    next useT =>
      rw [ite_eq_left useT] at inc
      unfold reserve at useT
      rw [Rat.max_def] at useT
      simp only [rounds, credit, Rat.natCast_add]
      grind only
    next useP =>
      rw [ite_eq_right useP] at inc
      simp only [rounds, credit, Rat.natCast_add]
      by_cases empty : rounds s = 0
      · have hn : s.n = 0 := by unfold rounds at empty; omega
        have hm : s.m = 0 := by unfold rounds at empty; omega
        rw [hn, hm] at ih ⊢
        grind only
      · have := ih.2.2 empty
        unfold credit at this
        grind only

theorem positive (hp : 0 < p) (path : Reach p d (Sound p d 0) s)
    (nonempty : rounds s ≠ 0) : 0 < credit s := by
  have := (safety hp (Rat.le_refl (a := 0)) (fun _ _ _ a => a) path).2.2 nonempty
  rwa [Rat.neg_zero] at this

/-- No accuracy premise is needed for the count. At positive time t,
this says n ≥ ceil(t p / (p+d)) - 1 when p,d are positive. -/
theorem count (hp : 0 < p) (hd : 0 < d) (path : Reach p d ok s) :
    (rounds s : Rat)*p ≤ ((s.n : Rat)+1)*(p+d) := by
  induction path with
  | initial => simp only [start, rounds, Rat.natCast_add]; grind only
  | @step s L x _ _ ih =>
    unfold advance
    simp only [rounds, Rat.natCast_add] at ih
    split
    · simp only [rounds, Rat.natCast_add]; grind only
    next useP =>
      unfold reserve at useP
      rw [Rat.max_def] at useP
      simp only [rounds, Rat.natCast_add]
      grind only

/-! A canonical path earns exactly p on P and g on T, with reading
n*g-c. Taking g=-d and c=0 gives the least informative fallback. -/
def reading (g c : Rat) (s : State) : Rat := s.n*g - c

def model (p d g c : Rat) : Nat → State
  | 0 => start
  | t+1 =>
    let s := model p d g c t
    let L := reading g c s
    advance p d s L (if d < reserve p d s L then g else p)

private theorem facts (p d g c : Rat) (t : Nat) :
    let s := model p d g c t
    rounds s = t ∧ s.trial = s.n*g ∧ s.protectedCredit = s.m*p := by
  induction t with
  | zero => simp [model, start, rounds]
  | succ t ih =>
    simp only [model, advance, rounds] at *
    split <;> simp only [Rat.natCast_add] <;> grind

private theorem admissible {g c : Rat} (floor : -d ≤ g) (offset : 0 ≤ c)
    (t : Nat) :
    Reach p d (fun s L x => Sound p d 0 s L x ∧ reading g c s ≤ L) (model p d g c t) := by
  induction t with
  | zero => exact .initial
  | succ t ih =>
    rw [model]
    apply Reach.step ih
    refine ⟨⟨?_, ?_⟩, Rat.le_refl⟩
    · have eq := (facts p d g c t).2.1
      unfold reading
      grind only
    · split <;> grind only

/-- One path witnesses sharpness simultaneously at every positive
horizon. Its count is squeezed into a half-open interval of width one. -/
theorem worst (hp : 0 < p) (hd : 0 < d) (t : Nat) (live : t ≠ 0) :
    let s := model p d (-d) 0 t
    rounds s = t ∧
    Reach p d (fun r L x => Sound p d 0 r L x ∧ reading (-d) 0 r ≤ L) s ∧
    (s.n : Rat)*(p+d) < (t : Rat)*p ∧
    (t : Rat)*p ≤ ((s.n : Rat)+1)*(p+d) := by
  have path := admissible (p := p) (Rat.le_refl (a := -d)) (Rat.le_refl (a := 0)) t
  obtain ⟨time,one,two⟩ := facts p d (-d) 0 t
  have safe := safety hp (Rat.le_refl (a := 0)) (fun _ _ _ h => h.1) path
  have pos := safe.2.2 (by rw [time]; exact live)
  have size := count hp hd path
  rw [time] at size
  refine ⟨time,path,?_,size⟩
  conv => rhs; rw [← time]
  unfold credit at pos
  simp only [rounds, Rat.natCast_add]
  grind only

/-- For P number k+1 to occur after n trials, both ways to lower-bound
the existing credit must still allow P. -/
def fits (p d g c : Rat) (n k : Nat) : Prop :=
  (k : Rat)*p ≤ d + n*d ∧ (k : Rat)*p ≤ d + c - n*g

variable {g c : Rat}

/-- Look back to the assignment of P number k+1. -/
theorem witness (envelope : ∀ s L x, ok s L x → reading g c s ≤ L)
    (path : Reach p d ok s) (k : Nat) (used : k < s.m) :
    ∃ n, n ≤ s.n ∧ fits p d g c n k := by
  induction path with
  | initial => simp [start] at used
  | @step s L x _ allowed ih =>
    unfold advance at used ⊢
    by_cases choseP : d < reserve p d s L
    · rw [ite_eq_left choseP] at used ⊢
      obtain ⟨n,le,h⟩ := ih used
      exact ⟨n,Nat.le.step le,h⟩
    · rw [ite_eq_right choseP] at used ⊢
      by_cases earlier : k < s.m
      · exact ih earlier
      · change k < s.m + 1 at used
        have eq : k = s.m := by omega
        have lower := envelope s L x allowed
        refine ⟨s.n,Nat.le_refl _,?_⟩
        unfold reserve at choseP
        rw [Rat.max_def] at choseP
        unfold reading at lower
        rw [eq, fits]
        grind only

/-- Eliminate the unknown integer trial count by taking a weighted
average of the two bounds. The exact integer test below can be tighter. -/
theorem intersection (hd : 0 < d) (hg : 0 ≤ g)
    (envelope : ∀ s L x, ok s L x → reading g c s ≤ L)
    (path : Reach p d ok s) (used : 0 < s.m) :
    ((s.m : Rat)-1)*p ≤ d + d*c/(d+g) := by
  obtain ⟨n,_,a,b⟩ := witness envelope path (s.m-1) (by omega)
  have eq : (((s.m-1 : Nat)) : Rat) = (s.m : Rat)-1 := by
    have := congrArg (fun k : Nat => (k : Rat))
      (show s.m-1+1 = s.m by omega)
    simp only [Rat.natCast_add] at this
    grind only
  rw [eq] at a b
  have := Rat.mul_le_mul_of_nonneg_left a hg
  have := Rat.mul_le_mul_of_nonneg_left b (Rat.le_of_lt hd)
  have pos : 0 < d+g := by grind only
  have cancel := Rat.div_mul_cancel (a := d*c) (Rat.ne_of_gt pos)
  apply Rat.le_of_mul_le_mul_right _ pos
  grind only

/-- The canonical path cannot move past n trials with at most k P's.
At that count the supplied lower envelope is exact as a reading. -/
private theorem cannotPass (hp : 0 < p) {n k : Nat} (fit : fits p d g c n k) (t : Nat) :
    (model p d g c t).n ≤ n ∨ k < (model p d g c t).m := by
  induction t with
  | zero => exact Or.inl (Nat.zero_le _)
  | succ t ih =>
    rw [model]
    simp only [advance]
    split
    next choseT =>
      by_cases used : k < (model p d g c t).m
      · exact Or.inr used
      have le := ih.resolve_right used
      have low := Rat.natCast_le_natCast.mpr (Nat.le_of_not_gt used)
      have := Rat.mul_le_mul_of_nonneg_right low (Rat.le_of_lt hp)
      have ne : (model p d g c t).n ≠ n := by
        intro eq
        unfold reserve reading at choseT
        rw [eq, Rat.max_def] at choseT
        unfold fits at fit
        grind only
      exact Or.inl (by change (model p d g c t).n + 1 ≤ n; omega)
    next =>
      exact ih.imp_right (fun h => Nat.lt_succ_of_lt h)

/-- Exact criterion for whether P number k+1 can occur by a given
horizon. Necessity uses only the reading envelope. Sufficiency even
supplies a path with valid readings and the specified increment floors. -/
theorem possible_iff (hp : 0 < p) (hd : 0 < d) (hg : 0 ≤ g) (hc : 0 ≤ c)
    (k horizon : Nat) :
    (∃ s, Reach p d (fun r L x => Sound p d 0 r L x ∧ reading g c r ≤ L) s ∧
        rounds s ≤ horizon ∧ k < s.m) ↔
      ∃ n, n+k+1 ≤ horizon ∧ fits p d g c n k := by
  constructor
  · rintro ⟨s,path,limit,used⟩
    obtain ⟨n,le,fit⟩ := witness (g := g) (c := c) (fun _ _ _ a => a.2) path k used
    unfold rounds at limit
    exact ⟨n,by omega,fit⟩
  · rintro ⟨n,limit,fit⟩
    have floor : -d ≤ g := by grind only
    have time := (facts p d g c (n+k+1)).1
    have hold := cannotPass hp fit (n+k+1)
    refine ⟨_,admissible floor hc (n+k+1),Nat.le_trans (Nat.le_of_eq time) limit,?_⟩
    unfold rounds at time
    omega

namespace Example

private theorem atTime (hp : 0 < p) (hd : 0 < d) (t k : Nat) (live : t ≠ 0)
    (lo : (k : Rat)*(p+d) < (t : Rat)*p)
    (hi : (t : Rat)*p ≤ ((k : Rat)+1)*(p+d)) :
    (model p d (-d) 0 t).n = k := by
  obtain ⟨_,_,a,b⟩ := worst hp hd t live
  have pos : 0 < p+d := by grind only
  have convert (i j : Nat) (lt : (i : Rat)*(p+d) < ((j : Rat)+1)*(p+d)) : i ≤ j := by
    have := Rat.lt_of_mul_lt_mul_left
      (show (p+d)*(i : Rat) < (p+d)*((j : Rat)+1) by grind only) (Rat.le_of_lt pos)
    have h : (i : Rat) < ((j+1 : Nat) : Rat) := by
      rw [Rat.natCast_add]
      grind only
    exact Nat.le_of_lt_succ (Rat.natCast_lt_natCast.mp h)
  exact Nat.le_antisymm (convert _ _ (by grind only)) (convert _ _ (by grind only))

theorem counts :
    let a := model (1/100) (26/100) (-(26/100)) 0
    let b := model (15/3000) (731/3000) (-(731/3000)) 0
    (a 27).n = 0 ∧ (a 28).n = 1 ∧
    (b 49).n = 0 ∧ (b 50).n = 1 ∧ (b 746).n = 14 ∧ (b 747).n = 15 := by
  dsimp only
  refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> apply atTime <;> decide +kernel

/-- The continuous bound allows a third P at equality. No integer n
can support it, while two P assignments are possible in two rounds. -/
theorem integerGap :
    (∃ n, n+1+1 ≤ 2 ∧ fits (3/4) 1 1 1 n 1) ∧
    (∀ n, ¬ fits (3/4) 1 1 1 n 2) ∧
    (2 : Rat)*(3/4) = 1 + 1*1/(1+1) := by
  refine ⟨⟨0, by decide, by unfold fits; decide +kernel⟩, ?_, by decide +kernel⟩
  intro n fit
  unfold fits at fit
  by_cases z : n = 0
  · subst n
    grind only
  · have := Rat.natCast_le_natCast.mpr (show 1 ≤ n by omega)
    grind only

end Example

#print axioms Example.integerGap

#print axioms safety
#print axioms positive
#print axioms count
#print axioms worst
#print axioms witness
#print axioms intersection
#print axioms possible_iff
#print axioms Example.counts

end AlignmentAtHome.R014Reserve
