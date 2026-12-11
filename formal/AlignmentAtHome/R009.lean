-- SPDX-License-Identifier: Apache-2.0
import Init

/-! R009 r1. Optimal probe order under symmetric movement costs.
See access.md for the busy-set interpretation and separate count. -/
namespace AlignmentAtHome.R009

variable {X S : Type}

structure Model (X S : Type) where
  busy : S → X → Prop
  cost : S → S → Nat
  cap : Nat → Nat  -- per transition, indexed by number of earlier probes
  swap : X → X → S → S
  rename : X → X → X → X
  target : ∀ a b, rename a b a = b
  back : ∀ a b x, rename a b (rename a b x) = x
  covers : ∀ a b s x, busy s x → busy (swap a b s) (rename a b x)
  fixed : ∀ a b s, busy s a → busy s b → swap a b s = s
  other : ∀ a b x, x ≠ a → x ≠ b → rename a b x = x
  same : ∀ a b s t, cost (swap a b s) (swap a b t) = cost s t
  cheaper : ∀ a b s t, ¬ (busy s a ∧ ¬ busy s b) →
    busy t a → ¬ busy t b → cost s (swap a b t) ≤ cost s t

variable (m : Model X S)

/-- Prefix ending in the given state within budget. History newest first.
For zero diagonal costs the free initial state may equal the first busy set. -/
def reach : List X → S → Nat → Prop
  | [], _, _ => True
  | x :: h, t, n => m.busy t x ∧
      ∃ s k, reach h s k ∧ m.cost s t ≤ m.cap h.length ∧ k + m.cost s t ≤ n

/-- Neither appeared or b was the more recent. Equality is allowed. -/
def older (a b : X) : List X → Prop
  | [] => True
  | x :: h => x = b ∨ (x ≠ a ∧ older a b h)

private theorem step (a b x y : X) (h : List X) (t : S) (n : Nat)
    (prev : ∀ s k, reach m h s k → m.busy s a → ¬ m.busy s b →
      reach m h (m.swap a b s) k)
    (r : reach m (x :: h) t n) (ha : m.busy t a) (hb : ¬ m.busy t b)
    (hit : m.busy (m.swap a b t) y) :
    reach m (y :: h) (m.swap a b t) n := by
  obtain ⟨_, s, k, p, cap, le⟩ := r
  refine ⟨hit, ?_⟩
  by_cases hot : m.busy s a ∧ ¬ m.busy s b
  · exact ⟨_, k, prev s k p hot.1 hot.2, by rw [m.same]; exact cap, by rw [m.same]; exact le⟩
  · exact ⟨s, k, p, Nat.le_trans (m.cheaper a b s t hot ha hb) cap, Nat.le_trans (Nat.add_le_add_left
      (m.cheaper a b s t hot ha hb) k) le⟩

/-- An old-only ending can always be replaced by a recent-only ending. -/
theorem bias (a b : X) (h : List X) (ord : older a b h)
    (t : S) (n : Nat) (r : reach m h t n)
    (ha : m.busy t a) (hb : ¬ m.busy t b) :
    reach m h (m.swap a b t) n := by
  induction h generalizing t n with
  | nil => trivial
  | cons x h ih =>
    have xb : x ≠ b := fun e => hb (e ▸ r.1)
    have o := (show x = b ∨ (x ≠ a ∧ older a b h) from ord).resolve_left xb
    have hit := m.covers a b t x r.1
    rw [m.other a b x o.1 xb] at hit
    exact step m a b x x h t n (ih o.2) r ha hb hit

theorem first (a b : X) (h : List X) (ord : older a b h)
    (t : S) (n : Nat) (r : reach m (a :: h) t n) :
    reach m (b :: h) (m.swap a b t) n := by
  have ha := r.1
  have hit := m.covers a b t a ha
  rw [m.target] at hit
  by_cases hb : m.busy t b
  · rw [m.fixed a b t ha hb]
    exact ⟨hb, r.2⟩
  · exact step m a b a b h t n (bias m a b h ord) r ha hb hit

/-- Probe words run in chronological order. -/
def block (h w : List X) (n : Nat) := ∃ s, reach m (w.reverse ++ h) s n

def greedy : List X → List X → Prop
  | _, [] => True
  | h, a :: w => (∀ b, older a b h) ∧ greedy (a :: h) w

theorem transport (a b : X) (h v : List X) (ord : older a b h)
    (t : S) (n : Nat)
    (r : reach m (v.map (m.rename a b) ++ a :: h) t n) :
    reach m (v ++ b :: h) (m.swap a b t) n := by
  induction v generalizing t n with
  | nil => exact first m a b h ord t n r
  | cons x v ih =>
    obtain ⟨hit, s, k, prev, cap, le⟩ := r
    have hit' := m.covers a b t (m.rename a b x) hit
    rw [m.back] at hit'
    exact ⟨hit', _, k, ih s k prev, by simpa [m.same] using cap, by rw [m.same]; exact le⟩

/-- If some schedule denies every probe in the greedy word, each equally
long word admits a denying schedule within that same budget. -/
theorem optimal (h w : List X) (n : Nat) (g : greedy h w) (r : block m h w n)
    (v : List X) (len : v.length = w.length) : block m h v n := by
  induction w generalizing h v with
  | nil =>
    have : v = [] := by simpa using len
    subst v
    exact r
  | cons a w ih =>
    cases v with
    | nil => simp at len
    | cons b v =>
      have rr : block m (a :: h) w n := by simpa [block] using r
      obtain ⟨t, ht⟩ := ih (a :: h) g.2 rr (v.map (m.rename a b)) (by simpa using len)
      rw [← List.map_reverse] at ht
      have hh := transport m a b h v.reverse (g.1 b) t n ht
      exact ⟨_, by simpa using hh⟩

#print axioms optimal
end AlignmentAtHome.R009
