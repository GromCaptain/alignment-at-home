# A worst case for accuracy conditional on issuing a residual claim

Fix one specific certificate, such as “adopt A on the remaining disagreements and audit the remaining agreements first.” Suppose every assignment of binary labels on the fixed positions is feasible. Call a position favorable if it has a designated label. Require that a true certificate leave at least one favorable position uninspected.

**Result.** If the auditor issues that certificate with positive probability anywhere, some fixed assignment has positive issuance probability and **every issuance there is false**, up to events of probability zero. For this certificate any uniform upper bound strictly below one on the conditional probability of error therefore forces silence on every assignment.

The [Lean proof](../../../formal/AlignmentAtHome/R007Conditional.lean) establishes the stronger underlying statement about inspected positions. It leaves the probability interpretation to the argument below.

## Assumptions and meaning

* Keep the list, visible information and audit rule fixed. A world is a Boolean vector of favorable positions. Removing any subset of favorable positions gives another feasible world. This closure is essential to the proof.
* An issuing path records its inspected positions and may encode order, replies and adaptive actions. **Observation locality** means that changing labels only outside the inspected positions preserves support for the same issuing path. For example, an auditor can choose later draws and when to stop using past replies and private randomness whose law is fixed across worlds. Running it with the same random choices on a world that agrees on those replies reproduces the path. Only preservation of support is used.
* For probability statements, take `issue w p` to mean that path p issuing the specified certificate has positive probability in world w. Use finite or countable observable paths covering issuance up to null events. Continuous random seeds can be integrated out when the decision and inspected subset give a finite record sufficient for the claim. Treating every individual seed as a positive-mass atom would be invalid.
* The claim concerns the remainder **at issuance**. It must fail if all favorable positions have been inspected. The conclusion conditions on issuing this particular direction. Different messages pooled together can have different conditional error rates.

## Proof on the support

Among worlds supporting issuance, choose one inclusion-minimal favorable set F. This choice is possible because there are finitely many positions. Fix **any** issuing path in this same world and write I for the positions it inspects. The world with favorable set F ∩ I agrees on every inspection. Locality preserves that issuing path, so minimality forces F ∩ I = F. Consequently every issuing path in this world exhausts all favorable positions. The world is fixed before a path is drawn. It need not depend on the realized randomness.

In Lean, `minimalOn` constructs such a supporting subworld by considering one position at a time. Whenever a smaller supporting world can set that position to false, move to one that does. Subsequent restrictions cannot restore a removed position. If the position cannot be removed, it stays necessary in every later supporting subworld. Applying this over all positions in `Fin n` proves `depletion`. The theorem `falseOnSupport` adds the assumption that truth requires an uninspected favorable position.

Lean quantifies over an arbitrary path type and an abstract support relation. It proves neither a probability model for a particular auditor nor locality of all algorithms. Under the countable positive-mass interpretation, at least one issuing path survives in the minimal world. The conditional denominator is positive and the sum of probabilities of correct issuing paths is zero. This yields the claimed conditional error of one.

## Application to agreement and disagreement

In the two-choice setting let G denote agreements of proposal P and reviewer A, and D disagreements. For the certificate above, call an **A error in G** or an **A correct answer in D** favorable. Require nonempty remainders in both groups. If no favorable position remains, A is correct throughout remaining G and wrong throughout remaining D. Keeping P on D is then strictly better. With A as default and equal costs per error, inspecting D would also have higher expected yield per uniform draw. Both directional claims fail.

For the narrower certificate “adopt A on nonempty remaining D,” fix the labels outside D, apply the theorem on D alone and mark A-correct positions in D as favorable. Switching to a certificate favoring P changes the favorable label accordingly. The result does not assert that every direction fails in one common world.

## Why ordinary coverage can coexist with this obstruction

The Lean example has two positions. Inspect either with positive probability. If it is favorable, claim another favorable position remains. In the all-favorable world the claim is true and issued. In a singleton favorable world every issuance is false.

With **20** positions and one uniform inspection, the same rule has unconditional probability of a false issuance at most **1/20 in every world**. With zero favorable positions it stays silent. With at least two, every issuance is true. With exactly one it issues only on the unique favorable draw, and that certificate is always false. A guarantee on the chance of issuing a false statement allows rare issuance in a difficult world. It need not control the fraction false among issued statements in that world.

The theorem does not preclude simultaneous confidence coverage over optional looks, selective guarantees averaged under a justified prior, or useful performance on particular lists. Known constraints tying unseen labels together may rule out the truncated world. Extra signals about uninspected positions may break locality. A claim about the original list that can be proved by already inspected witnesses need not satisfy the residual premise.

The [Natural replay](certify.md) exhibits the distinction on archived votes. The formal support results are `ResidualCertificate.depletion` and `ResidualCertificate.falseOnSupport`.

## Standalone check

Use Lean 4.35.0 from the directory containing the file. The only import is core `Init`. No project build or third-party dependency is needed.

```sh
lean --version
lean -DwarningAsError=true R007Conditional.lean
```

The standalone check passed. The file prints axioms for both main theorems and the examples. The main theorems and `Example.sometimesAllFalse` use `propext`, `Classical.choice` and `Quot.sound`. `Example.sometimesTrue` uses only `propext`. Locality and the condition for truth are explicit theorem premises.
