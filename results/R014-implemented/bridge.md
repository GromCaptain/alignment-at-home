# Can one comparison across announcements restore the guarantee?

[Fixed groups](moving.md) · [Exact calculation](moving.py)

Keep protected responses fixed, take report switch slope $D=.10$ and protect the two entry groups. The separate tables at each announcement cannot settle the question. Here one additional kind of information can. Timing matters even if it is measured perfectly.

Suppose at an intermediate announcement t we can obtain evidence about

$$
p(t)=\Pr(X_t\ne X_a), \qquad a=2/27.
$$

This is an extra measurement assumption. Asking the same person twice can change the second report. Randomizing order alone does not identify disagreement between two isolated potential reports. The calculation specifies what an independently authorized source would have to deliver. It grants no permission for a second exposure. Assume the extra measurement has no unpriced harm, selection or effect on the study. If no such source exists the construction may be unavailable.

## When even exact information comes too early

Allow comparisons only through a cutoff $t\in[a,.17]$. If $t\le.15$, there exists a stable planning world where even knowing the whole joint process through t cannot give reliable reach. In the [exchange construction](moving.md) keep reports unchanged through .15, then grow the exchange at slope .10 up to the middle $s=.20$. This gives exactly .005 switches there. Freeze in the adverse continuation. Match all earlier data in the stable world, including any joint information through the cutoff. The processes can be made identical up to the cutoff and have identical single-announcement laws thereafter until crossing. The adverse world makes every crossing a violation. This assumes no link joining a later case to its earlier potential reports.

This is a worst-case obstruction. Some extra joint information at entry could already suffice in a different stable planning world. For example, in each W put all .04 minority returns exactly on reports differing from W at entry. Put the remaining .02 minority mass on matching reports. Suppose this pairing is known. Each fixed group then has protected gain .020 and entry mismatch probability .02. Since both report margins are fair, the fraction leaving either group conditional on entry membership is exactly $p(q)$. The same mass enters. Thus current mismatches within the fixed group have probability at most $.02+p(q)$ and the execution rate there is at least the current report group's rate minus $p(q)$. On the planning curve that rate is at least .30 and $p(q)<.023$ on the forward path. Even the bound $.70(.020)+.30(.005-1.25(.023))$ is positive throughout. This gives slack to learn the current rates by the same interval method. The ordinary separate records need not reveal that helpful entry pairing.

For **every** $t\in(.15,.17]$ an exact finding of zero disagreement at t suffices on the planning curve. For $q\le t$ bound switching by $.10(q-a)$ along the forward path. For $q\ge t$ the triangle inequality gives

$$
p(q)\le p(t)+.10(q-t).
$$

On the second segment the bound with $p(t)=0$ is strictly below .005 at s. To verify positivity everywhere, subtract q times the relevant bound from the linked floor. Up to .17 the first expression is concave and positive at both ends. From t to s the second is concave and positive at both ends. To the right of s it is increasing, with positive right derivative and positive quadratic coefficient. Apply the [shrinking interval procedure](reach.md) twice, first targeting t and then Q. Allocate error across both legs or number the batches continuously. At t itself keep the original justification for sampling. This is a timing threshold within the stated range and information model.

## One noisy bit at .17

Fix $t=.17$. Here even a certified bound $p(t)\le u$ for $u=.002-10^{-9}$ suffices. At s the transferred bound is $.003+u<.005$. At t the new bound is tighter than the old one. The same curvature and derivative checks apply. The small slack makes a finite progress proof possible. It may make practical progress very slow.

At t suppose we can obtain n independent binary flags. For a known m the flag probability is at least $p(t)-m$. This allows missed switches of **absolute population mass** m. For the power scenario require stable reports and zero false flags. Use no other observations for this audit. Require false certification probability at most .025 for $p(t)>u$ and power at least .975 at the zero-flag law.

Pass only if every flag is zero, and then only with an independent probability .975. Otherwise stop. Against the null the pass probability is at most $.975(1-u+m)^n$ for $m<u$. Conversely at $p(t)=.002$ with flag probability $\max(0,.002-m)$ any valid test with the required power must pay at least .975 times the probability of the all-zero string. This boundary is feasible. Start the report exchange late enough to reach .002 at t, then add .003 up to s. Hide the allowed mass of switches in the flags. The boundary also admits the genuine obstruction. For the two finite rows the upper and lower inequalities select the same integer.

| Miss allowance m | Exact minimum eligible flags for this fixed test problem |
| --- | ---: |
| 0 | 1,830 |
| .001 | 3,662 |
| .002 | Impossible even with unlimited flags of this kind |

The [script](moving.py) checks adjacent sizes with rational powers. It also checks the actual exchanged cells, equality of all current joint fields in the witness and the path inequalities. More informative records or a different power criterion can change the minimum.

Give the ordinary learning intervals a **single** .025 budget across both legs. With the audit this gives at most .05 probability of any unjustified move. Under the stable planning law the probability of reaching Q is at least .95 by a union bound, assuming continuing authority, fresh flags and unlimited ordinary sampling. The table counts only the additional flags. It gives no useful cap on the ordinary observations required. With false flags even in the stable world the all-zero rule can lose power rapidly.

## Why asking in both orders can still fail

Suppose, generously, that the first elicitation is unaffected by expecting another. Randomize a then t versus t then a. In the stable world let the second answer repeat the first. In the boundary exchange world also let it repeat the first. Only the switched cases need any carryover to do this. The first report has the same distribution in each world, even jointly with W,Y and protected return. The second adds no information. Thus perfect agreement in **both** orders is compatible with zero isolated disagreement or with .002, exactly enough to block the path. Identical permission records can be appended. This counterexample uses order logs of reports, without any further measurement of the unexpressed answer.

If one has an external upper bound m on the population probability that the second answer differs from its isolated value, the observed disagreement flag does satisfy the required lower bound by a union argument. With a possibly perturbed first answer, budget its error too. This identifies the particular evidence missing from the order comparison.

**Open check.** Can a concrete measurement process justify such a bound while preserving the option to decline? Account for changes in permission, who remains observable and the opportunity cost of eliciting a second report.
