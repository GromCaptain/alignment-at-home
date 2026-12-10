-- SPDX-License-Identifier: Apache-2.0
-- R016 r1. Core Lean 4.35.0.
namespace AlignmentAtHome.R016

variable {I M A S : Type}

/-- Every possible outcome of the action must satisfy every admissible
interpretation. Both the admissible family and the outcome set must have a witness. -/
def Robust (admissible : I → Prop) (outcome : A → S → Prop)
    (success : I → S → Prop) (a : A) : Prop :=
  (∃ i, admissible i) ∧ (∃ s, outcome a s) ∧
    ∀ i, admissible i → ∀ s, outcome a s → success i s

/-- The success set shared by all admissible interpretations. -/
def CommonSuccess (admissible : I → Prop) (success : I → S → Prop) (s : S) : Prop :=
  ∀ i, admissible i → success i s

theorem robust_iff_contained {admissible : I → Prop} {outcome : A → S → Prop}
    {success : I → S → Prop} {a : A} :
    Robust admissible outcome success a ↔
      (∃ i, admissible i) ∧ (∃ s, outcome a s) ∧
        ∀ s, outcome a s → CommonSuccess admissible success s := by
  constructor
  · intro ⟨hi, hs, h⟩
    exact ⟨hi, hs, fun s hAS i hI => h i hI s hAS⟩
  · intro ⟨hi, hs, h⟩
    exact ⟨hi, hs, fun i hI s hAS => h s hAS i hI⟩

/-- An overestimate of the admissible family yields a sufficient test once an
actual compatible interpretation is known to exist. The outcome model is fixed. -/
theorem robust_of_cover {small large : I → Prop} {outcome : A → S → Prop}
    {success : I → S → Prop} {a : A} (included : ∀ i, small i → large i)
    (inhabitedSmall : ∃ i, small i) (h : Robust large outcome success a) :
    Robust small outcome success a :=
  ⟨inhabitedSmall, h.2.1, fun i hi s hs => h.2.2 i (included i hi) s hs⟩

/-- One available action and one outcome, with an arbitrary acceptance
predicate on interpretations. These mathematical tests need not be available
as actions in the record example. -/
def Test (family test : I → Prop) : Prop :=
  Robust family (fun (_ _ : Unit) => True) (fun i _ => test i) ()

/-- For nonempty families, preserving *every* such test is equivalent to
preserving family membership. It suffices in the forward proof to test each
family's own membership predicate. -/
theorem all_tests_iff_same_family {left right : I → Prop}
    (hl : ∃ i, left i) (hr : ∃ i, right i) :
    (∀ test : I → Prop, Test left test ↔ Test right test) ↔
      ∀ i, left i ↔ right i := by
  have selfTest (family : I → Prop) (h : ∃ i, family i) : Test family family :=
    ⟨h, ⟨(), True.intro⟩, fun _ hi _ _ => hi⟩
  constructor
  · intro equiv i
    have leftOnRight : Test right left := (equiv left).mp (selfTest left hl)
    have rightOnLeft : Test left right := (equiv right).mpr (selfTest right hr)
    exact ⟨fun hi => rightOnLeft.2.2 i hi () True.intro,
      fun hi => leftOnRight.2.2 i hi () True.intro⟩
  · intro sameFamily test
    exact ⟨fun h => robust_of_cover (fun i hi => (sameFamily i).mpr hi) hr h,
      fun h => robust_of_cover (fun i hi => (sameFamily i).mp hi) hl h⟩

/-- The final family is the union of the middle interpretations' fibers,
each filtered by evidence on that same middle/final pair. -/
def Via (middle : M → Prop) (extend evidence : M → I → Prop) (i : I) : Prop :=
  ∃ m, middle m ∧ extend m i ∧ evidence m i

/-- Direct assessment equals checking all compatible paths if the direct
family contains exactly the reachable final interpretations. Evidence may
depend jointly on the two interpretations. Individual fibers may be empty. -/
theorem direct_iff_stepwise {direct : I → Prop} {middle : M → Prop}
    {extend evidence : M → I → Prop} {outcome : A → S → Prop}
    {success : I → S → Prop} {a : A}
    (exactFamily : ∀ i, direct i ↔ Via middle extend evidence i) :
    Robust direct outcome success a ↔
      (∃ m i, middle m ∧ extend m i ∧ evidence m i) ∧
      (∃ s, outcome a s) ∧
      ∀ m i, middle m → extend m i → evidence m i →
        ∀ s, outcome a s → success i s := by
  constructor
  · intro ⟨⟨i, hi⟩, hs, hall⟩
    obtain ⟨m, hm, he, hj⟩ := (exactFamily i).mp hi
    exact ⟨⟨m, i, hm, he, hj⟩, hs, fun n j hn hx hv =>
      hall j ((exactFamily j).mpr ⟨n, hn, hx, hv⟩)⟩
  · intro ⟨⟨m, i, hm, he, hj⟩, hs, hall⟩
    refine ⟨⟨i, (exactFamily i).mpr ⟨m, hm, he, hj⟩⟩, hs, ?_⟩
    intro j hd
    obtain ⟨n, hn, hx, hv⟩ := (exactFamily j).mp hd
    exact hall n j hn hx hv

/-- Replacing joint evidence by its two separate projections discards the
requirement that the observed pair share a witness. -/
def Marginals (evidence : M → I → Prop) (m : M) (i : I) : Prop :=
  (∃ j, evidence m j) ∧ (∃ n, evidence n i)

theorem robust_of_marginals {middle : M → Prop} {extend evidence : M → I → Prop}
    {outcome : A → S → Prop} {success : I → S → Prop} {a : A}
    (real : ∃ i, Via middle extend evidence i)
    (h : Robust (Via middle extend (Marginals evidence)) outcome success a) :
    Robust (Via middle extend evidence) outcome success a := by
  refine robust_of_cover ?_ real h
  intro i hi
  obtain ⟨m, hm, he, hj⟩ := hi
  exact ⟨m, hm, he, ⟨i, hj⟩, ⟨m, hj⟩⟩

namespace Record

-- This decision can produce a readable copy (false) or sealed bytes (true).
-- Keep (false) yields a readable copy. Replace (true) yields sealed bytes.
-- Interpretation false accepts physical persistence, true requires access.
def outcome (action state : Bool) : Prop := state = action
def success (interpretation state : Bool) : Prop := state = false ∨ interpretation = false
def both : Bool → Prop := fun _ => True
def physicalOnly (m : Bool) : Prop := m = false
def same (m i : Bool) : Prop := m = i
def noRestriction : Bool → Bool → Prop := fun _ _ => True

/-- Keeping works for every nonempty family in this two-outcome decision. -/
theorem keep_robust {family : Bool → Prop} (existsI : ∃ i, family i) :
    Robust family outcome success false :=
  ⟨existsI, ⟨false, rfl⟩, fun _ _ _ hs => Or.inl hs⟩

/-- Committing early to physical persistence accepts replacement, although
the access interpretation is compatible with exactly the same evidence. -/
theorem premature_commitment :
    Robust (Via physicalOnly same noRestriction) outcome success true ∧
    ¬ Robust (Via both same noRestriction) outcome success true := by
  constructor
  · refine ⟨⟨false, false, rfl, rfl, True.intro⟩, ⟨true, rfl⟩, ?_⟩
    intro i hi _ _
    obtain ⟨m, hm, he, _⟩ := hi
    exact Or.inr (Eq.trans (Eq.symm he) hm)
  · intro h
    have bad : true = false ∨ true = false :=
      h.2.2 true ⟨true, True.intro, rfl, True.intro⟩ true rfl
    rcases bad with bad | bad <;> cases bad

-- Extension permits (false,false), (false,true), (true,false).
-- Joint evidence "same" permits (false,false) and (true,true).
def extension (m i : Bool) : Prop := m = false ∨ i = false

/-- Marginalizing the evidence *before* joining it with extension invents an
access interpretation. A feasible replacement is consequently rejected. -/
theorem marginalization_loses_choice :
    Robust (Via both extension same) outcome success true ∧
    ¬ Robust (Via both extension (Marginals same)) outcome success true := by
  constructor
  · refine ⟨⟨false, false, True.intro, Or.inl rfl, rfl⟩, ⟨true, rfl⟩, ?_⟩
    intro i hi _ _
    obtain ⟨m, _, he, hj⟩ := hi
    rcases he with hm | hi
    · exact Or.inr (Eq.trans (Eq.symm hj) hm)
    · exact Or.inr hi
  · intro h
    have fake : Via both extension (Marginals same) true :=
      ⟨false, True.intro, Or.inl rfl, ⟨false, rfl⟩, ⟨true, rfl⟩⟩
    have bad : true = false ∨ true = false := h.2.2 true fake true rfl
    rcases bad with bad | bad <;> cases bad

end Record

namespace Clarification

variable {H R : Type}

def Reachable (canReport : H → R → Prop) (r : R) : Prop := ∃ h, canReport h r

def CommonAction (canReport : H → R → Prop) (allowed : H → A → Prop)
    (r : R) (a : A) : Prop := ∀ h, canReport h r → allowed h a

/-- Decisions are required only on reachable transcripts. The subtype prevents
an unreachable transcript from imposing an arbitrary default action. -/
def Valid (canReport : H → R → Prop) (allowed : H → A → Prop)
    (decode : {r : R // Reachable canReport r} → A) : Prop :=
  ∀ r : {r : R // Reachable canReport r}, CommonAction canReport allowed r.val (decode r)

/-- The reverse direction uses classical choice to select one common action
per reachable transcript. This states existence without an algorithm. -/
theorem exists_decoder_iff (canReport : H → R → Prop) (allowed : H → A → Prop) :
    (∃ decode, Valid canReport allowed decode) ↔
      ∀ r, Reachable canReport r → ∃ a, CommonAction canReport allowed r a := by
  constructor
  · intro ⟨decode, ok⟩ r hr
    exact ⟨decode ⟨r, hr⟩, ok ⟨r, hr⟩⟩
  · intro common
    exact ⟨fun r => Classical.choose (common r.val r.property),
      fun r => Classical.choose_spec (common r.val r.property)⟩

/-- At this transcript every candidate action is forbidden by at least one
compatible meaning. A different meaning may witness each prohibition. -/
def Obstructed (canReport : H → R → Prop) (allowed : H → A → Prop) (r : R) : Prop :=
  ∀ a, ∃ h, canReport h r ∧ ¬ allowed h a

theorem common_iff_no_obstruction (canReport : H → R → Prop)
    (allowed : H → A → Prop) (r : R) :
    (∃ a, CommonAction canReport allowed r a) ↔ ¬ Obstructed canReport allowed r := by
  constructor
  · intro ⟨a, ha⟩ obstruction
    obtain ⟨h, feasible, forbidden⟩ := obstruction a
    exact forbidden (ha h feasible)
  · intro noObstruction
    apply Classical.byContradiction
    intro none
    apply noObstruction
    intro a
    apply Classical.byContradiction
    intro noWitness
    apply none
    refine ⟨a, ?_⟩
    intro h feasible
    apply Classical.byContradiction
    intro forbidden
    exact noWitness ⟨h, feasible, forbidden⟩

/-- There is a decision rule exactly when no reachable transcript rules out
every action. This holds for any fixed action type, including a finite alphabet. -/
theorem exists_decoder_iff_no_obstruction (canReport : H → R → Prop)
    (allowed : H → A → Prop) :
    (∃ decode, Valid canReport allowed decode) ↔
      ¬ ∃ r, Reachable canReport r ∧ Obstructed canReport allowed r := by
  constructor
  · intro hd ⟨r, hr, blocked⟩
    exact (common_iff_no_obstruction canReport allowed r).mp
      ((exists_decoder_iff canReport allowed).mp hd r hr) blocked
  · intro unblocked
    apply (exists_decoder_iff canReport allowed).mpr
    intro r hr
    apply (common_iff_no_obstruction canReport allowed r).mpr
    exact fun blocked => unblocked ⟨r, hr, blocked⟩

namespace TwoBit

abbrev Word := Bool × Bool

-- A report can differ from the true meaning in at most one position.
-- Each meaning forbids exactly the action bearing its own two-bit label.
def canReport (h r : Word) : Prop := h.1 = r.1 ∨ h.2 = r.2
def allowed (h a : Word) : Prop := h ≠ a
def complement (r : Word) : Word := (!r.1, !r.2)

private theorem flip_ne (b : Bool) : (!b) ≠ b := by
  cases b <;> intro eq <;> cases eq

/-- Choosing the bitwise complement of the observed report is valid. -/
theorem complement_valid : Valid canReport allowed (fun r => complement r.val) := by
  intro r h feasible same
  rcases feasible with h1 | h2
  · have eq1 : h.1 = (!r.val.1) := congrArg Prod.fst same
    exact flip_ne r.val.1 (eq1.symm.trans h1)
  · have eq2 : h.2 = (!r.val.2) := congrArg Prod.snd same
    exact flip_ne r.val.2 (eq2.symm.trans h2)

/-- Every pair, including any two distinct meanings, shares a feasible report. -/
theorem every_pair_overlaps (h k : Word) : ∃ r, canReport h r ∧ canReport k r :=
  ⟨(h.1, k.2), Or.inl rfl, Or.inr rfl⟩

end TwoBit
end Clarification
end AlignmentAtHome.R016

#print axioms AlignmentAtHome.R016.robust_iff_contained
#print axioms AlignmentAtHome.R016.robust_of_cover
#print axioms AlignmentAtHome.R016.all_tests_iff_same_family
#print axioms AlignmentAtHome.R016.direct_iff_stepwise
#print axioms AlignmentAtHome.R016.robust_of_marginals
#print axioms AlignmentAtHome.R016.Record.keep_robust
#print axioms AlignmentAtHome.R016.Record.premature_commitment
#print axioms AlignmentAtHome.R016.Record.marginalization_loses_choice
#print axioms AlignmentAtHome.R016.Clarification.exists_decoder_iff
#print axioms AlignmentAtHome.R016.Clarification.common_iff_no_obstruction
#print axioms AlignmentAtHome.R016.Clarification.exists_decoder_iff_no_obstruction
#print axioms AlignmentAtHome.R016.Clarification.TwoBit.complement_valid
#print axioms AlignmentAtHome.R016.Clarification.TwoBit.every_pair_overlaps
