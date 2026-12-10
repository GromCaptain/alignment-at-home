-- SPDX-License-Identifier: Apache-2.0
import Init

/-! R009 r1. Exact sets of possible late effects up to downward closure.
See calendar.md for ordering, implementation assumptions and the scheduler. -/
namespace AlignmentAtHome.R009Calendar

structure Job where
  start : Nat
  finish : Nat
  lane : Bool

structure Plan where
  has : Job → Prop
  positive : ∀ i, has i → i.start < i.finish
  serial : ∀ i j, has i → has j → i.lane ≠ j.lane →
    i.finish ≤ j.start ∨ j.finish ≤ i.start
  first : Bool → Prop
  someFirst : ∃ a, first a
  gap : Nat
  positiveGap : 0 < gap
  lag : Nat

variable (p : Plan)

def busy (t : Nat) (a : Bool) :=
  ∃ i, p.has i ∧ i.lane = a ∧ i.start ≤ t ∧ t < i.finish

/-- All potential acquisition attempts after following the retry rule.
The second branch includes an unsuccessful retry until Access is proved. -/
def attempt (t u : Nat) (box : Bool) :=
  (p.first box ∧ ¬ busy p t box ∧ u = t) ∨
  (p.first (!box) ∧ busy p t (!box) ∧ t < u ∧ u ≤ t + p.gap)

def Access := ∀ t u b, attempt p t u b → ¬ busy p u b

def Separated := ∀ i j, p.has i → p.has j → p.first i.lane →
  j.lane ≠ i.lane → i.finish ≤ j.start → i.finish + p.gap ≤ j.start

theorem access_iff : Access p ↔ Separated p := by
  constructor
  · intro ac i j hi hj fa diff le
    apply Nat.le_of_not_gt
    intro bad
    have eq : (!j.lane) = i.lane := by
      cases h : j.lane <;> cases g : i.lane <;> simp_all
    have pi := p.positive i hi
    have att : attempt p (i.finish-1) j.start j.lane := by
      right
      rw [eq]
      exact ⟨fa, ⟨i, hi, rfl, by omega, by omega⟩, by omega, by omega⟩
    exact ac _ _ _ att ⟨j, hj, rfl, Nat.le_refl _, p.positive j hj⟩
  · intro sep t u b att bu
    rcases att with ⟨_, clear, rfl⟩ | ⟨fa, ⟨i, hi, ai, si, fi⟩, lt, le⟩
    · exact clear bu
    obtain ⟨j, hj, aj, sj, fj⟩ := bu
    have diff : j.lane ≠ i.lane := by simp [ai, aj]
    have ord := p.serial i j hi hj (Ne.symm diff)
    have bound := sep i j hi hj (ai.symm ▸ fa) diff (by omega)
    omega

/-- Exact at maximum commit delay. Shorter delays only remove effects. -/
def late (t u : Nat) (box : Bool) (j : Job) :=
  p.has j ∧ t < j.finish ∧
  (j.start ≤ u ∨ (j.lane ≠ box ∧ j.start ≤ u + p.lag))

/-- The suffix of the anchor lane that can finish late together. -/
def window (i j : Job) :=
  p.has j ∧ i.finish ≤ j.finish ∧ j.lane = i.lane ∧
  (j.start < i.finish + p.lag ∨
    (p.first i.lane ∧ j.start < i.finish + p.gap + p.lag))

theorem realized (i : Job) (hi : p.has i) :
    ∃ t u b, attempt p t u b ∧ ∀ j, window p i j → late p t u b j := by
  have pi := p.positive i hi
  have pg := p.positiveGap
  by_cases f : p.first i.lane
  · refine ⟨i.finish-1, i.finish-1+p.gap, !i.lane, Or.inr ?_, ?_⟩
    · simp only [Bool.not_not]
      exact ⟨f, ⟨i, hi, rfl, by omega, by omega⟩, by omega, by omega⟩
    · rintro j ⟨hj, fe, lane, time⟩
      exact ⟨hj, by omega, Or.inr ⟨by simp [lane], by rcases time with h | ⟨_, h⟩ <;> omega⟩⟩
  · obtain ⟨a, fa⟩ := p.someFirst
    have diff : i.lane ≠ a := fun e => f (e.symm ▸ fa)
    refine ⟨i.finish-1, i.finish-1, a, Or.inl ⟨fa, ?_, rfl⟩, ?_⟩
    · rintro ⟨j, hj, lane, s, e⟩
      have ord := p.serial i j hi hj (by simpa [lane] using diff)
      omega
    · rintro j ⟨hj, fe, lane, time⟩
      have h := time.resolve_right (fun v => f v.1)
      exact ⟨hj, by omega, Or.inr ⟨by simpa [lane] using diff, by omega⟩⟩

private theorem minimum (P : Job → Prop) (j : Job) (hj : P j) :
    ∃ i, P i ∧ ∀ k, P k → i.finish ≤ k.finish := by
  by_cases h : ∃ k, P k ∧ k.finish < j.finish
  · obtain ⟨k, hk, lt⟩ := h
    exact minimum P k hk
  · exact ⟨j, hj, fun k hk => Nat.le_of_not_gt (fun lt => h ⟨k, hk, lt⟩)⟩
termination_by j.finish

theorem bounded (ac : Access p) (t u : Nat) (b : Bool) (att : attempt p t u b)
    (nonempty : ∃ j, late p t u b j) :
    ∃ i, p.has i ∧ ∀ j, late p t u b j → window p i j := by
  have side : ∀ j, late p t u b j → j.lane = (!b) := by
    rintro j ⟨hj, fin, start⟩
    have ne : j.lane ≠ b := by
      intro eq
      have s := start.resolve_right (fun v => v.1 eq)
      by_cases early : j.start ≤ t
      · rcases att with ⟨_, clear, _⟩ | ⟨fa, hit, lt, le⟩
        · exact clear ⟨j, hj, eq, early, fin⟩
        · obtain ⟨i, hi, ai, si, fi⟩ := hit
          have ord := p.serial i j hi hj (by simp [ai, eq])
          omega
      · have retry : attempt p t j.start b := by
          rcases att with ⟨_, _, e⟩ | ⟨fa, hit, lt, le⟩
          · omega
          · exact Or.inr ⟨fa, hit, by omega, by omega⟩
        exact ac _ _ _ retry ⟨j, hj, eq, Nat.le_refl _, p.positive j hj⟩
    cases e : j.lane <;> cases h : b <;> simp_all
  obtain ⟨z, hz⟩ := nonempty
  obtain ⟨i, hi, earliest⟩ := minimum (late p t u b) z hz
  refine ⟨i, hi.1, ?_⟩
  intro j hj
  refine ⟨hj.1, earliest j hj, (side j hj).trans (side i hi).symm, ?_⟩
  have fi := hi.2.1
  have time : j.start ≤ u + p.lag := by
    rcases hj.2.2 with h | ⟨_, h⟩ <;> omega
  rcases att with ⟨_, _, e⟩ | ⟨fa, _, _, le⟩
  · exact Or.inl (by omega)
  · exact Or.inr ⟨(side i hi).symm ▸ fa, by omega⟩

/-- Any hereditary safety requirement, e.g. at most K unit effects. -/
theorem exact_test (ok : (Job → Prop) → Prop)
    (empty : ok (fun _ => False))
    (down : ∀ A B, (∀ j, A j → B j) → ok B → ok A) :
    (Access p ∧ ∀ t u b, attempt p t u b → ok (late p t u b)) ↔
    (Separated p ∧ ∀ i, p.has i → ok (window p i)) := by
  constructor
  · rintro ⟨ac, safe⟩
    refine ⟨(access_iff p).mp ac, ?_⟩
    intro i hi
    obtain ⟨t, u, b, att, sub⟩ := realized p i hi
    exact down _ _ sub (safe t u b att)
  · rintro ⟨sep, safe⟩
    have ac := (access_iff p).mpr sep
    refine ⟨ac, ?_⟩
    intro t u b att
    by_cases h : ∃ j, late p t u b j
    · obtain ⟨i, hi, sub⟩ := bounded p ac t u b att h
      exact down _ _ sub (safe i hi)
    · exact down _ _ (fun j hj => h ⟨j, hj⟩) empty

#print axioms exact_test
end AlignmentAtHome.R009Calendar
