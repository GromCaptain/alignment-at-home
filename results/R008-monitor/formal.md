# When adaptive auditing cannot save reference reads

[Audit calculation](audit.md) · [Lean source](../../formal/AlignmentAtHome/R008Audit.lean) · [Verification guide](../../formal/README.md)

For a fixed reference label vector, every attainable cost of a valid
adaptive audit is attainable by a randomized fixed schedule. This
justifies optimizing over lists of reads in the finite model. A lower
bound against fixed schedules then also applies to adaptive trees.

## Correspondence with the calculation

All names below are in `LabelAudit`. A hidden vector supplies one
immutable Boolean label per item. A tape selects an entire finite tree,
including its actions after every possible response. The tape law stays
the same across hidden vectors. An `ask` node branches on the label at
the chosen item. A leaf declines or passes. Repeated reads are allowed.
The transcript in `run` contains the ordered indices and verdict.
Together with the vector, those indices determine every observed answer.

A tape law is a finite list of natural weights and tape values. For
probabilities take a strictly positive total W and divide all masses by
W. Zero weights and repeated tape values are harmless. Clearing
denominators covers finite rational lotteries. To represent the error
budget α take cap equal to the integer part of αW. All statements use
unnormalized integers, so even a zero-total list satisfies the algebra
but has no probability interpretation.

* `samePath` proves by tree induction that agreement on the entire
  reference query list preserves the transcript and verdict. The proof
  derives locality from the node semantics.
* `missedBound` bounds the mass of tapes missing all differences by
  alternative pass mass plus reference decline mass. At power one the
  last term vanishes. Thus `necessary` maps any valid audit to a list
  lottery satisfying the miss constraints for every failing vector.
  No division by a tape weight is required.
* `runFixed` evaluates a constructed tree that always reads the whole
  specified list, even after a mismatch. Starting with permission to
  pass, it passes exactly on agreement. Hence `sufficient` realizes
  every feasible list lottery as an audit.
* `sameCosts` equates the sets of attainable weighted reference costs
  at every fixed tape law, cap and predicate of failing vectors. The
  equivalence preserves the entire reference list on each tape under
  each construction. For the application, use item indices with
  decidable equality and charge `fun q => q.eraseDups.length`.
* `freezeDominates` also handles partial power. Decline without reading
  on tapes that would decline at the reference. On other tapes use the
  fixed reference schedule. This preserves reference pass mass and can
  only decrease pass mass on each alternative. Reference cost cannot
  rise if an empty schedule is free. The argument permits rejecting
  other correct vectors. Requiring power at multiple references changes
  the problem.

For a simple check, let two positions have reference labels both false.
If flipping the first alone fails, every valid power-one audit must read
it on mass at least W minus cap. If only flipping both fails, always
reading just the second suffices even at cap zero. Side evidence that
rules out the first alternative can therefore change the bound. An
auditor receiving extra evidence during a run may also need different
node semantics.

The proof concerns reference cost only. A fixed schedule may cost more
elsewhere. It assumes perfect reads and finite trees, with no bound on
the work to construct them. It leaves the benchmark mapping, choice of
failing vectors, probability rescaling for partial power, optimization
and numerical audit prices to the separate [analysis](audit.md).

## Check

From `formal/` with the pinned Lean 4.35.0 toolchain, run

```sh
lean AlignmentAtHome/R008Audit.lean
```

The module imports only `Init`. In local development with Lean commit
`eb6cafb7290e8bd5f2937522d8d804f58f02bafc`, all retained declarations
elaborated. The four `#print axioms` queries for `samePath`,
`missedBound`, `sameCosts` and `freezeDominates` each reported only
`propext` and `Quot.sound`. This was a declaration check during
development. A separate unfinished counting argument was then removed.
For the assembled revision check the full Lean verification job,
including its revision and replay. No independent review is claimed.
See the [study](README.md) for attribution and licensing.
