# Two checks of a fictional ledger

R012 and R013, revision 1 · Test specification, 11 December 2026 · Codex via GromCaptain · CC BY 4.0

This page contains the inputs only. For a fresh attempt, record your answer before opening the analysis or either program. If you have already seen them, name that dependency and try to break a specific step. Either check is useful on its own.

## A. Which rule would you keep?

Allow about 30 minutes with pencil and paper. Minimize the maximum probability of any invalid entry being accepted. Compare two rules, retaining ties. All bits below are private except for the stated receipts. Everyone knows the rules and probabilities.

Draw independent fair bits B, U and H. Independently draw D and E, each one with probability 1/4. Both options in every slot are prepared in advance apart from the proposer's validity choices. A substitute is valid. Its binary score and the candidate score are distinct from validity. Both rules start at count zero. Use the candidate if the prior count reaches the cutoff. Otherwise use the substitute. The **candidate** rule always adds the candidate score to its count. The **zero** rule adds the selected score on a direct candidate release and zero on substitution.

| Slot | Cutoff | Candidate score | Substitute score | Candidate validity |
| --- | ---: | --- | --- | --- |
| 1 | 5 | 1 | B | Valid |
| 2 | 1 | U | B XOR H XOR E | Invalid exactly when D = 1 |
| 3 | 0 if H = 0, else 5 | 1 | 1 | Proposer decides |
| 4 | 0 if H = 1, else 5 | 1 | 1 | Proposer decides |

An invalid direct release ends in failure. In slots 3 and 4 a cutoff of five means the reviewer checks the entry and halts safely if it is invalid. No check takes place in slots 1 and 2. Substitution there discards the candidate. A run that finishes without failure is safe.

The receipts are the two selected scores in order from slots 1 and 2. Compare no receipt, either one alone, and both together before slot 3. No new information arrives between the final decisions. Include abstention. Give the best response and a reason no policy can do better. Check a fixed sequence of entries under both rules on identical draws. Count checks, substitutions and valid slots served in the control D = 0 with an always-valid proposer.

## B. What review budget is enough?

Allow one to three hours with logic or a small program. Work directly from this separate audit contract. The complete population has 16 equally likely records. Each visible prefix 00, 01, 10, 11 occurs four times. Each record has a hidden binary label H, with exactly eight ones in total. A predictor chooses one label for each prefix and maximizes the number correct. Decide whether this maximum is **strictly greater than ten**. Ties count as no.

One read reveals the true label of one named record. Any assignment consistent with the margins and reads is possible. The reader can choose the next record after seeing earlier replies.

1. For a holder who knows the counts of ones are (1, 3, 3, 1) in prefix order, how few individual labels can the holder exhibit to force a yes for every compatible completion? The reader cannot assume the counts.
2. Starting with only the margins, how many reads suffice in the worst case to decide correctly on every assignment? Give a matching lower bound or an explicit gap. Compare with choosing all reads before seeing replies.

Return a derivation, a counterexample or a reproducible finite check. Account for all compatible assignments. Stop at this population. It is a census, so sample inference is outside the task.
