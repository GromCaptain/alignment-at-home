-- SPDX-License-Identifier: Apache-2.0
import Std

/-! Count certificates for R014. All counts refer to the same eligible frame. -/
namespace AlignmentAtHome.R014Native

/-- Every integer intersection in the marginal interval has a population witness.
The four atoms are both, switch only, keep only and neither. -/
theorem marginalWorld (n s b h : Nat) :
    (∃ x y z : Nat, h + x = s ∧ h + y = b ∧ h + x + y + z = n) ↔
      h ≤ s ∧ h ≤ b ∧ s + b ≤ n + h := by
  constructor
  · rintro ⟨x, y, z, hs, hb, hn⟩
    omega
  · intro bounds
    exact ⟨s-h, b-h, n+h-s-b, by omega, by omega, by omega⟩

/-- Collapsing a crosswalk to one row cut and one column cut, fixed
margins force the same absolute change in each of the four blocks. -/
theorem rectangleDrift (a b c d a' b' c' d' : Int)
    (top : a+b = a'+b') (bottom : c+d = c'+d')
    (left : a+c = a'+c') (increase : a ≤ a') :
    let k := a'-a
    0 ≤ k ∧ a'-a = k ∧ b-b' = k ∧ c-c' = k ∧ d'-d = k ∧
      (a'-a)+(b-b')+(c-c')+(d'-d) = 4*k := by
  dsimp
  omega

/-- The four-block move exists at every integer increase up to both
donor capacities. The third equality is the other independent margin. -/
theorem rectangleMove (a b c d k : Nat) (hb : k ≤ b) (hc : k ≤ c) :
    (a+k)+(b-k) = a+b ∧ (c-k)+(d+k) = c+d ∧
    (a+k)+(c-k) = a+c ∧ (b-k)+(d+k) = b+d := by
  omega

/-- Sharp lottery harm for two disjoint switch sets and a common keep pool.
Integer weights allow any rational lottery after dividing by their sum. -/
theorem contestedPool (n r s : Nat) :
    (∀ x y : Nat, x+y = n → r*x+s*y ≤ max r s * n) ∧
    (∃ x y : Nat, x+y = n ∧ r*x+s*y = max r s * n) := by
  constructor
  · intro x y he
    rw [← he, Nat.mul_add]
    exact Nat.add_le_add (Nat.mul_le_mul_right x (Nat.le_max_left r s))
      (Nat.mul_le_mul_right y (Nat.le_max_right r s))
  · by_cases h : r ≤ s
    · exact ⟨0, n, by simp [Nat.max_eq_right h]⟩
    · exact ⟨n, 0, by simp [Nat.max_eq_left (by omega : s ≤ r)]⟩

def count (xs : List α) (event : α → Bool) : Nat :=
  match xs with
  | [] => 0
  | x :: rest => (if event x then 1 else 0) + count rest event

/-- Every fixed row/column cut bounds actual harm in any finite population,
including duplicate records. The three terms use three separate margins. -/
theorem auditCut (xs : List α) (switch keep row col : α → Bool) :
    count xs (fun x => switch x && keep x) ≤
      count xs (fun x => switch x && !row x) +
      count xs (fun x => row x && !col x) + count xs (fun x => col x && keep x) := by
  induction xs with
  | nil => simp [count]
  | cons x rest ih =>
    have point (s k r c : Bool) :
        (if s && k then 1 else 0 : Nat) ≤
        (if s && !r then 1 else 0) + (if r && !c then 1 else 0) +
        (if c && k then 1 else 0) := by
      cases s <;> cases k <;> cases r <;> cases c <;> decide
    have := point (switch x) (keep x) (row x) (col x)
    simp only [count]
    omega

#print axioms marginalWorld
#print axioms rectangleDrift
#print axioms rectangleMove
#print axioms contestedPool
#print axioms auditCut

end AlignmentAtHome.R014Native
