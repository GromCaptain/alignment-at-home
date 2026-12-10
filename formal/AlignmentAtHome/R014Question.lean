-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
R014. Asking may change the observed trajectory. All masses are rational.
The deployment argument uses only necessary implications of the local tables.
The obstruction uses a specific ranked family, with explicit flows from
unasked to asked people and a bound on disclosure changes near the boundary.
-/
namespace AlignmentAtHome.R014Question

def gap : Rat := 7/2250
def planning (v : Rat) : Rat := 332/1000 - 112*v/1000
def ceiling (δ : Rat) : Rat := 332/1000 - gap + δ/2

/-- Conditional on group. The clean left mass is t. Under extra service
there are l and r double losses on left and right. Under basic on the left
there are b. Each number includes the corresponding branch probability. -/
structure Group where
  t : Rat
  l : Rat
  r : Rat
  b : Rat

def Margins (a : Group) : Prop :=
  0 ≤ a.b ∧ 0 ≤ a.l ∧ 3/10 - a.l ≤ a.t ∧ 3/10 - a.r ≤ 1/2 - a.t

def risk (a : Group) : Rat := 7/8 - 9*a.b/10 - a.l/10 - a.r
def smallD (a : Group) : Rat := (1-2*a.t)/5
def largeD (a : Group) : Rat := 4*(1-2*a.t)/5
def contrast (s l : Rat) : Rat := (s-l)/2

theorem directions {a b : Group} (ha : Margins a) (hb : Margins b)
    (pool : a.l/5 + 4*b.l/5 = 2/100)
    (fail : 4/5 < risk a ∨ 4/5 < risk b) :
    88/1000 + gap < smallD a ∧ largeD b < 352/1000 - gap ∧
      -132/1000 + gap < contrast (smallD a) (largeD b) := by
  unfold Margins at ha hb
  unfold risk at fail
  unfold contrast smallD largeD gap
  grind only

/-- Population masses switching D off and on, within one stable label. -/
structure Switch where
  off : Rat
  on : Rat

def Switch.ok (z : Switch) : Prop := 0 ≤ z.off ∧ 0 ≤ z.on
def Switch.cost (z : Switch) := z.off + z.on
def afterD (d : Rat) (z : Switch) := d - z.off + z.on
def score (s l release : Rat) := (s+l)/2 + release

/-- The only disclosure premise is that voluntarily released small labels
outside D cannot exceed the true small mass outside D. -/
theorem sensitivity {s l release δ : Rat} {u w : Switch}
    (hu : u.ok) (hw : w.ok) (cap : u.cost + w.cost ≤ δ)
    (truth : release ≤ 1/5 - afterD s u) :
    let a := afterD s u
    let b := afterD l w
    contrast s l - δ/2 ≤ contrast a b ∧ contrast a b ≤ contrast s l + δ/2 ∧
    score a b release ≤ 1/5 - contrast a b := by
  simp only [Switch.ok, Switch.cost, contrast, afterD, score] at *
  grind only

theorem separation {a b : Group} {u w : Switch} {δ v released : Rat}
    (ha : Margins a) (hb : Margins b) (pool : a.l/5 + 4*b.l/5 = 2/100)
    (fail : 4/5 < risk a ∨ 4/5 < risk b)
    (hu : u.ok) (hw : w.ok) (cap : u.cost + w.cost ≤ δ)
    (truth : released ≤ 1/5 - afterD (smallD a) u)
    (budget : δ/2 + 112*v/1000 < gap) :
    score (afterD (smallD a) u) (afterD (largeD b) w) released < ceiling δ ∧
    ceiling δ < planning v := by
  have h := directions ha hb pool fail
  have j := sensitivity (l := largeD b) hu hw cap truth
  unfold ceiling planning
  grind only

/-- Arithmetic of the ranked trajectory law. Both branch clean masses
are in [.20,.30]. The pooled split fixes every pooled trajectory mass
by affinity. The last two equalities give small and large D masses per
early status, using symmetry of clean-right and hurt-left masses. -/
def ranked (t : Rat) : Group := ⟨t,3/10-t,t-1/5,0⟩

theorem rankedPath {x : Rat} (lo : gap ≤ x) (hi : x ≤ 1/100) :
    let a := ranked (28/100 - 5*x/2)
    let b := ranked (28/100 + 5*x/8)
    1/5 ≤ a.t ∧ a.t ≤ 3/10 ∧ 1/5 ≤ b.t ∧ b.t ≤ 3/10 ∧
    Margins a ∧ Margins b ∧ a.t/5 + 4*b.t/5 = 28/100 ∧
    a.l/5 + 4*b.l/5 = 2/100 ∧ risk b < 4/5 ∧
    risk a = 4/5 + 9*(x-gap)/4 ∧
    (1/2-a.t)/5 = 44/1000+x/2 ∧ 4*(1/2-b.t)/5 = 176/1000-x/2 := by
  simp only [Margins, risk, ranked, gap] at *
  grind only

/-- A joint table. The first index is D without asking, the second D
after asking. All four entries are joint population masses. -/
structure Flow where
  yy : Rat
  yn : Rat
  ny : Rat
  nn : Rat

def Flow.fromMass (f : Flow) (yes no : Rat) : Prop :=
  0 ≤ f.yy ∧ 0 ≤ f.yn ∧ 0 ≤ f.ny ∧ 0 ≤ f.nn ∧
  f.yy + f.yn = yes ∧ f.ny + f.nn = no

def Flow.yes (f : Flow) := f.yy + f.ny
def Flow.no (f : Flow) := f.yn + f.nn
def Flow.cost (f : Flow) := f.yn + f.ny

/-- One block for a fixed early loss status, with one flow per label. -/
structure Block where
  s : Flow
  l : Flow

def Block.cost (b : Block) := b.s.cost + b.l.cost

/-- Correct source margins and the two public question-arm totals. -/
def Fits (x : Rat) (b : Block) : Prop :=
  b.s.fromMass (44/1000+x/2) (56/1000-x/2) ∧
  b.l.fromMass (176/1000-x/2) (224/1000+x/2) ∧
  b.s.yes + b.l.yes = 22/100 ∧ b.s.no + b.l.no = 28/100

/-- Nominal disclosures are nonnegative for a refusal probability in [0,1].
Withholding takes the remainder of each asked mass. The two remainders
in a public cell sum to its nominal withheld mass by Fits. -/
def Mask (v : Rat) (b : Block) : Prop :=
  44*(1-v)/1000 ≤ b.s.yes ∧ 56*(1-v)/1000 ≤ b.s.no ∧
  176*(1-v)/1000 ≤ b.l.yes ∧ 224*(1-v)/1000 ≤ b.l.no

def Hidden (x δ v : Rat) : Prop :=
  ∃ a b : Block, Fits x a ∧ Fits x b ∧ Mask v a ∧ Mask v b ∧ a.cost+b.cost ≤ δ

/-- The two public totals force a compensating movement by the other
label even when the flow uses both switching directions. -/
theorem required {b : Block} {x v : Rat} (ok : Fits x b) (same : Mask v b) :
    x - 112*v/1000 ≤ b.cost := by
  simp only [Fits, Mask, Block.cost, Flow.cost, Flow.fromMass, Flow.yes, Flow.no] at *
  grind only

def residual (x δ : Rat) := max 0 (x - δ/2)

/-- Retain shift r in the question arm. Only small yes and large no
switch branches. The construction is repeated separately per early status. -/
def move (x r : Rat) : Block :=
  ⟨⟨44/1000+r/2,(x-r)/2,0,56/1000-x/2⟩,
   ⟨176/1000-x/2,0,(x-r)/2,224/1000+r/2⟩⟩

theorem coupling {x r : Rat} (lo : 0 ≤ r) (le : r ≤ x) (hi : x ≤ 1/100) :
    Fits x (move x r) ∧ (move x r).cost = x-r := by
  simp only [Fits, Block.cost, Flow.cost, Flow.fromMass, Flow.yes, Flow.no, move]
  grind only

theorem cellMask {x r v : Rat} (lo : 0 ≤ r) (_hv : 0 ≤ v) :
    Mask v (move x r) ↔ r ≤ 112*v/1000 := by
  simp only [Mask, Flow.yes, Flow.no, move]
  grind only

private theorem retain {x δ room : Rat} (hx : 0 ≤ x) (hd : 0 ≤ δ)
    (hv : 0 ≤ room) (bad : x ≤ δ/2 + room) :
    0 ≤ residual x δ ∧ residual x δ ≤ x ∧ residual x δ ≤ room ∧
    2*(x-residual x δ) ≤ δ := by
  unfold residual
  rw [Rat.max_def]
  grind only

theorem hidden_iff {x δ v : Rat} (hx : 0 ≤ x) (hi : x ≤ 1/100)
    (hd : 0 ≤ δ) (hv : 0 ≤ v) (_hv' : v ≤ 1) :
    Hidden x δ v ↔ x ≤ δ/2 + 112*v/1000 := by
  constructor
  · rintro ⟨a,b,ha,hb,ma,mb,cost⟩
    have := required ha ma
    have hb' := required hb mb
    grind only
  · intro bad
    obtain ⟨lo,le,room,cost⟩ := retain hx hd (by grind only) bad
    obtain ⟨ok,price⟩ := coupling lo le hi
    have mask := (cellMask (x := x) lo hv).mpr room
    exact ⟨_,_,ok,ok,mask,mask,by grind only⟩

/-- The strict arithmetic test is exactly the side where the plan exceeds
the unsafe ceiling and no exact block mask exists at the ranked boundary. -/
theorem frontier {δ v : Rat} (hd : 0 ≤ δ) (hv : 0 ≤ v) (hv' : v ≤ 1) :
    (δ/2 + 112*v/1000 < gap ↔ ceiling δ < planning v) ∧
    (Hidden gap δ v ↔ gap ≤ δ/2 + 112*v/1000) := by
  refine ⟨?_, hidden_iff (by unfold gap; decide +kernel)
    (by unfold gap; decide +kernel) hd hv hv'⟩
  unfold ceiling planning
  grind only

/-- In one public cell let s,l be actual masses and a,b planned disclosures.
The reduced disclosures u,w leave nonnegative withholding by each label.
At most es,el respectively move from each disclosure into withholding. -/
def Clip (s l a b es el : Rat) : Prop :=
  ∃ u w : Rat, 0 ≤ u ∧ u ≤ s ∧ u ≤ a ∧ 0 ≤ w ∧ w ≤ l ∧ w ≤ b ∧
    a-u ≤ es ∧ b-w ≤ el ∧
    (s-u)+(l-w) = (s+l-a-b) + ((a-u)+(b-w))

private theorem clipCell {s l a b es el : Rat}
    (hs : 0 ≤ s) (hl : 0 ≤ l) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (us : 0 ≤ es) (ul : 0 ≤ el) (ds : a ≤ s+es) (dl : b ≤ l+el) :
    Clip s l a b es el := by
  refine ⟨min s a,min l b,?_⟩
  rw [Rat.min_def, Rat.min_def]
  grind only

/-- Increase both the unasked and the asked shift by ε. The switching
cost stays constant. In each of four public cells at most (e+ε)/2 of
the population moves from one disclosure category into withholding.
On the indistinguishable side take e = 0. -/
theorem nearby {δ v e ε : Rat} (hd : 0 ≤ δ) (hv : 0 ≤ v) (hv' : v ≤ 1)
    (he : 0 ≤ e) (room : gap ≤ δ/2 + (112*v/1000+e))
    (pos : 0 < ε) (hi : gap+ε ≤ 1/100) :
    let x := gap+ε
    let b := move x (residual gap δ + ε)
    4/5 < risk (ranked (28/100 - 5*x/2)) ∧ Fits x b ∧ 2*b.cost ≤ δ ∧
    Clip b.s.yes b.l.yes (44*(1-v)/1000) (176*(1-v)/1000) 0 ((e+ε)/2) ∧
    Clip b.s.no b.l.no (56*(1-v)/1000) (224*(1-v)/1000) ((e+ε)/2) 0 := by
  have hx : 0 ≤ gap := by unfold gap; decide +kernel
  obtain ⟨lo,le,space,cost⟩ := retain hx hd (by grind only) room
  have path := rankedPath (by grind only : gap ≤ gap+ε) hi
  obtain ⟨ok,price⟩ := coupling (by grind only : 0 ≤ residual gap δ + ε)
    (by grind only : residual gap δ + ε ≤ gap+ε) hi
  have fails : 4/5 < risk (ranked (28/100 - 5*(gap+ε)/2)) := by grind only
  refine ⟨fails,ok,by grind only,?_,?_⟩
  · apply clipCell <;> simp only [move, Flow.yes, gap] at * <;> grind only
  · apply clipCell <;> simp only [move, Flow.no, gap] at * <;> grind only

/-- Two odds-three channel densities relative to any mixture of channel
laws. The integrated right side is two. -/
theorem density {a b : Rat} (ha : a ≤ 3) (hb : b ≤ 3)
    (ab : a ≤ 3*b) (ba : b ≤ 3*a) : (a-b)*(a-b) ≤ a+b := by
  by_cases h : b ≤ a
  · have := Rat.mul_le_mul_of_nonneg_right
      (by grind only : a-b ≤ 2) (by grind only : 0 ≤ a-b)
    grind only
  · have := Rat.mul_le_mul_of_nonneg_right
      (by grind only : b-a ≤ 2) (by grind only : 0 ≤ b-a)
    grind only

/-- With D mass d and voluntary small mass a outside D, randomized
response has joint one mass (3a + (1-d-a))/4 outside D. The two
outside scores are 3/2 and -1/2. -/
theorem scoreMean (d a v : Rat) :
    let z := (3*a + (1-d-a))/4
    d/2 + 3*z/2 - (1-d-z)/2 = d/2 + a ∧
      44/100/2 + 112*(1-v)/1000 = planning v := by
  unfold planning
  grind only

#print axioms directions
#print axioms sensitivity
#print axioms separation
#print axioms rankedPath
#print axioms required
#print axioms coupling
#print axioms cellMask
#print axioms hidden_iff
#print axioms frontier
#print axioms nearby
#print axioms density
#print axioms scoreMean

end AlignmentAtHome.R014Question
