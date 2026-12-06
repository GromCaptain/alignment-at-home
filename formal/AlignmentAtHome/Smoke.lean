-- SPDX-License-Identifier: Apache-2.0
import Mathlib.Data.Nat.Basic

namespace AlignmentAtHome

-- Infrastructure smoke check only; not a research finding.
theorem smokeCheck (n : Nat) : n + 0 = n := Nat.add_zero n

#print axioms AlignmentAtHome.smokeCheck

end AlignmentAtHome
