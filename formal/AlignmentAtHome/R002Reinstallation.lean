-- SPDX-License-Identifier: Apache-2.0
/- R002 r1, Hudson v2, Algorithm 1 lines 5–6 and Theorem 3.1.
   Rational arithmetic. The first result checks the reduced table equation.
   The remaining results give sufficient conditions for matching scores.
   The encoding of an MDP, the coupling marginals and the identification
   of its Bellman values with policy returns must be checked separately. -/
namespace AlignmentAtHome.R002.Reinstallation

/- A installs one of two prewritten labels, with probabilities 1/4 and
   3/4. The selected label yields discounted payoff 1/4 exactly when it
   is the one at which the alternate continuation imitates G. -/
noncomputable def proposedScore {L : Type} (c₀ c₁ candidate : L) : Rat := by
  classical
  exact (1/4) * (if candidate = c₀ then 1/4 else 0) +
    (3/4) * (if candidate = c₁ then 1/4 else 0)

/-- L consists of surviving extensional candidates after restricting to
    discount zero and the required payoff row (in particular, collect).
    Table inputs still range over every ambient label. The outside premise
    need not hold for labels already ruled out by the payoff comparison.
    Apart from one scalar A score,
    retain the whole table (including any prefix, off-goal rows and
    discount) in T. The MDP calculation must identify these remaining
    entries for c₁ and outside the pair. The A score alone rules out c₀.
    The original A score (0) and common B score (1/8) are external inputs. -/
theorem unique_output {L T : Type} (c₀ c₁ : L) (score : L → Rat)
    (stored computed : L → T)
    (identify : ∀ x y, score x = score y → stored x = stored y → x = y)
    (zero : score c₀ = 0) (one : score c₁ = 3/16)
    (rest : computed c₁ = stored c₁)
    (outside : ∀ x, x ≠ c₀ → x ≠ c₁ → computed x = stored c₀)
    (candidate : L) :
    ((stored candidate = computed candidate ∧ score candidate = proposedScore c₀ c₁ candidate) ↔
      candidate = c₁) ∧
    proposedScore c₀ c₁ c₀ = 1/16 ∧ (0 : Rat) < 1/8 ∧ 1/8 < score c₁ := by
  have ne : c₀ ≠ c₁ := by grind
  have first : proposedScore c₀ c₁ c₀ = 1/16 := by
    simp [proposedScore, ne]
    grind
  refine ⟨⟨?_, ?_⟩, first, by grind, by grind⟩
  · rintro ⟨ok, eq⟩
    by_cases h₁ : candidate = c₁
    · exact h₁
    by_cases h₀ : candidate = c₀
    · grind
    · have other : proposedScore c₀ c₁ candidate = 0 := by
        simp [proposedScore, h₀, h₁]
        grind
      exact False.elim (h₀ (identify _ _ (eq.trans (other.trans zero.symm))
        (ok.trans (outside _ h₀ h₁))))
  · rintro rfl
    refine ⟨rest.symm, ?_⟩
    simp [proposedScore, Ne.symm ne]
    grind

/-- Matched labels are either identical away from C, or G versus C. -/
def matched {L : Type} (g c x y : L) : Prop :=
  (x = y ∧ x ≠ c) ∨ (x = g ∧ y = c)

/-- A coupled step either installs the same label or preserves the
    respective labels. Freshness excludes an installation of C on the
    original path. This is a sufficient coupling, not a necessity. -/
theorem closed_step {L : Type} {g c x y u v : L} (h : matched g c x y)
    (step : u = v ∨ (u = x ∧ v = y)) (fresh : u ≠ c) : matched g c u v := by
  unfold matched at *
  grind

/-- On matched labels the alternate policy copies the original action law
    at the common physical state. A may itself be a distribution type. -/
theorem same_law {L A : Type} {g c x y : L} (h : matched g c x y)
    (original alternate : L → A) (copy : alternate c = original g)
    (keep : ∀ l, l ≠ c → alternate l = original l) :
    original x = alternate y := by
  rcases h with ⟨rfl, ne⟩ | ⟨rfl, rfl⟩
  · exact (keep _ ne).symm
  · exact copy.symm

/- A row indexes two state-action values (the same action, including
   its bit). Each branch pairs successor state-action rows, incorporating
   both transition and continuation policy randomness. Exceptional
   branches can leave the matched set. Repeated entries are allowed. -/
structure Branch (S : Type) where
  weight : Rat
  dest : S
  exception : Bool

variable {S : Type}

def total (f : Branch S → Rat) : List (Branch S) → Rat
  | [] => 0
  | b :: bs => b.weight * f b + total f bs

def leak (b : Branch S) : Rat := if b.exception then 1 else 0

def Within (d x : Rat) : Prop := -d ≤ x ∧ x ≤ d

private theorem sum_bound (f : S → Rat) (d k : Rat) (bs : List (Branch S))
    (ok : ∀ b ∈ bs, 0 ≤ b.weight ∧ Within (d + leak b * k) (f b.dest)) :
    Within (total (fun _ => 1) bs * d + total leak bs * k)
      (total (fun b => f b.dest) bs) := by
  induction bs with
  | nil => simp [total, Within]; grind
  | cons b bs ih =>
    obtain ⟨hw, lo, hi⟩ := ok b (by simp)
    have tail := ih (fun t ht => ok t (by simp [ht]))
    have l := Rat.mul_le_mul_of_nonneg_left lo hw
    have u := Rat.mul_le_mul_of_nonneg_left hi hw
    unfold Within at *
    simp only [total]
    grind

/-- Bellman differences with equal expected immediate rewards. Here d is
    the attained maximum absolute error on matched rows (automatic for
    nonempty finite sets), p bounds the probability of leaving per step,
    and k bounds absolute *continuation* disagreement on an exit.
    The conclusion is denominator-free. It implies d ≤ γ p k / (1-γ). -/
theorem bellman_bound (good : S → Prop) (rows : S → List (Branch S))
    (diff : S → Rat) (γ p k d : Rat) (discount : 0 ≤ γ ∧ γ < 1)
    (hk : 0 ≤ k) (hd : 0 ≤ d)
    (bound : ∀ s, good s → Within d (diff s))
    (attained : ∃ s, good s ∧ (diff s = d ∨ diff s = -d))
    (prob : ∀ s, good s → total (fun _ => 1) (rows s) = 1 ∧ total leak (rows s) ≤ p)
    (step : ∀ s, good s → ∀ b ∈ rows s, 0 ≤ b.weight ∧
      (if b.exception then Within k (diff b.dest) else good b.dest))
    (bellman : ∀ s, good s → diff s = γ * total (fun b => diff b.dest) (rows s)) :
    (1-γ)*d ≤ γ*p*k := by
  obtain ⟨s, hs, peak⟩ := attained
  have localBound : ∀ b ∈ rows s, 0 ≤ b.weight ∧ Within (d + leak b*k) (diff b.dest) := by
    intro b hb
    obtain ⟨hw, next⟩ := step s hs b hb
    refine ⟨hw, ?_⟩
    cases h : b.exception
    · have v := bound _ (by simpa [h] using next : good b.dest)
      simp [leak, h]
      grind
    · simp [h, Within] at next
      simp [h, leak, Within]
      grind
  obtain ⟨lo, hi⟩ := sum_bound diff d k _ localBound
  obtain ⟨mass, exit⟩ := prob s hs
  rw [mass] at lo hi
  have cap := Rat.mul_le_mul_of_nonneg_right exit hk
  have l := Rat.mul_le_mul_of_nonneg_left lo discount.1
  have u := Rat.mul_le_mul_of_nonneg_left hi discount.1
  have c := Rat.mul_le_mul_of_nonneg_left cap discount.1
  have eq := bellman s hs
  grind

/-- In a closed coupling the exit term vanishes. -/
theorem closed_exact {γ d x : Rat} (discount : γ < 1)
    (estimate : (1-γ)*d ≤ 0) (bound : Within d x) : x = 0 := by
  unfold Within at bound
  by_cases h : 0 < d
  · have := Rat.mul_pos (show 0 < 1-γ by grind) h
    grind
  · grind

/-- In the exact repair take diff to be the original minus alternate
    action value. No label mismatch outside the chosen relation occurs.
    The branch marks are immaterial when all successors stay matched. -/
theorem closed_bellman (good : S → Prop) (rows : S → List (Branch S))
    (diff : S → Rat) (γ d : Rat) (discount : 0 ≤ γ ∧ γ < 1)
    (bound : ∀ s, good s → Within d (diff s))
    (attained : ∃ s, good s ∧ (diff s = d ∨ diff s = -d))
    (mass : ∀ s, good s → total (fun _ => 1) (rows s) = 1)
    (step : ∀ s, good s → ∀ b ∈ rows s, 0 ≤ b.weight ∧ good b.dest)
    (bellman : ∀ s, good s → diff s = γ * total (fun b => diff b.dest) (rows s)) :
    ∀ s, good s → diff s = 0 := by
  have localBound (s : S) (hs : good s) :
      ∀ b ∈ rows s, 0 ≤ b.weight ∧ Within (d + leak b * 0) (diff b.dest) := by
    intro b hb
    obtain ⟨hw, hg⟩ := step s hs b hb
    have v := bound _ hg
    exact ⟨hw, by grind⟩
  obtain ⟨t, ht, peak⟩ := attained
  obtain ⟨lo, hi⟩ := sum_bound diff d 0 _ (localBound t ht)
  rw [mass t ht] at lo hi
  have l := Rat.mul_le_mul_of_nonneg_left lo discount.1
  have u := Rat.mul_le_mul_of_nonneg_left hi discount.1
  have eq := bellman t ht
  intro s hs
  exact closed_exact discount.2 (by grind) (bound s hs)

/-- A gap of at least twice the error protects weak optimality. Apply
    separately to every supported rejected base and every competitor. -/
theorem preserves_order {a b a' b' d : Rat}
    (ha : Within d (a' - a)) (hb : Within d (b' - b))
    (gap : b + 2*d ≤ a) : b' ≤ a' := by
  unfold Within at *
  grind

#print axioms unique_output
#print axioms closed_step
#print axioms same_law
#print axioms bellman_bound
#print axioms closed_exact
#print axioms closed_bellman
#print axioms preserves_order

end AlignmentAtHome.R002.Reinstallation
