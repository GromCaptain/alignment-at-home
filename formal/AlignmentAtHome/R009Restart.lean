-- SPDX-License-Identifier: Apache-2.0
import Init

/-!
Repeated idle recovery with relative timers only. See recovery/timers.md.
A state carries no external phase. last is the decoded last coordinate.
earlier reads any other coordinate. error bounds overstatement.
-/
namespace AlignmentAtHome.R009Restart

variable {S I G : Type}

/-- Once two points on one deterministic trajectory coincide, every
later state is equal to a state in the intervening segment. -/
private theorem folds (path : Nat → S) (step : S → S)
    (next : ∀ t, path (t+1) = step (path t))
    (i j : Nat) (lt : i < j) (eq : path i = path j)
    (t : Nat) (lo : i ≤ t) :
    ∃ r, i ≤ r ∧ r < j ∧ path r = path t := by
  induction t with
  | zero => exact ⟨i, Nat.le_refl _, lt, by rw [show i = 0 by omega]⟩
  | succ t ih =>
    by_cases start : i = t+1
    · exact ⟨i, Nat.le_refl _, lt, by rw [start]⟩
    obtain ⟨r, low, high, same⟩ := ih (by omega)
    have e : path (r+1) = path (t+1) := by rw [next, next, same]
    by_cases h : r+1 = j
    · exact ⟨i, Nat.le_refl _, lt, eq.trans (h ▸ e)⟩
    · exact ⟨r+1, by omega, by omega, e⟩

theorem distinct_times (path : Nat → S) (step : S → S)
    (next : ∀ t, path (t+1) = step (path t))
    (last : S → Nat) (H : Nat)
    (safe : ∀ t, H-t ≤ last (path t))
    (expires : ∀ t, ∃ u, t ≤ u ∧ last (path u) = 0)
    (i j : Nat) (hi : i ≤ H) (hj : j ≤ H)
    (eq : path i = path j) : i = j := by
  have aux : ∀ a b, a < b → b ≤ H → path a = path b → False := by
    intro a b lt le same
    obtain ⟨t, low, zero⟩ := expires a
    obtain ⟨r, _, high, e⟩ := folds path step next a b lt same t low
    have sr := safe r
    rw [e, zero] at sr
    omega
  by_cases lt : i < j
  · exact False.elim (aux i j lt hj eq)
  by_cases gt : j < i
  · exact False.elim (aux j i gt hi eq.symm)
  omega

/-- Each gap vector indexes a trajectory starting with final residual H.
The earlier residual indexed by x starts at H-gap g x. Until time limit
these subtractions do not clip. Separation above twice the slack forces
different trajectories to use disjoint messages over the entire interval. -/
theorem packing
    (H limit error : Nat) (le : limit ≤ H)
    (gap : G → I → Nat)
    (small : ∀ g x, gap g x + limit ≤ H)
    (apart : ∀ g h, g ≠ h → ∃ x,
      gap g x + 2*error < gap h x ∨ gap h x + 2*error < gap g x)
    (path : G → Nat → S) (step : S → S)
    (next : ∀ g t, path g (t+1) = step (path g t))
    (last : S → Nat) (earlier : S → I → Nat)
    (endBounds : ∀ g t, H-t ≤ last (path g t) ∧ last (path g t) ≤ H-t+error)
    (bounds : ∀ g t x, H-gap g x-t ≤ earlier (path g t) x ∧
      earlier (path g t) x ≤ H-gap g x-t+error)
    (expires : ∀ g t, ∃ u, t ≤ u ∧ last (path g u) = 0)
    (g h : G) (i j : Nat) (hi : i ≤ limit) (hj : j ≤ limit)
    (eq : path g i = path h j) : g = h ∧ i = j := by
  have same : g = h := by
    apply Classical.byContradiction
    intro ne
    obtain ⟨x, far⟩ := apart g h ne
    have a := endBounds g i
    have b := endBounds h j
    have c := bounds g i x
    have d := bounds h j x
    have e := small g x
    have f := small h x
    rw [eq] at a c
    omega
  subst h
  exact ⟨rfl, distinct_times (path g) step (next g) last H
    (fun t => (endBounds g t).1) (expires g) i j (by omega) (by omega) eq⟩

#print axioms distinct_times
#print axioms packing
end AlignmentAtHome.R009Restart
