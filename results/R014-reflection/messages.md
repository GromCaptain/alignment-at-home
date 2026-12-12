# How many different messages must a reusable audit distinguish?

[Single-rule result](bounds.md) · [Decision](README.md) · [Exact rank and counterexample checks](messages.py)

Consider several advice rules for the same binary decision and protected population. For candidate $i$, let $a_{ij}$ be its switch mass on method $j$ and let $b_j$ be the protected keep mass on that method. Under full method disclosure the sharp upper harm is $f_i=\sum_j\min(a_{ij},b_j)$. We ask which **one reporting scheme**, fixed across arms, can retain these upper bounds at specified planning laws. Initial calibration data can be separate. Work first with exact population probabilities and no withholding. Each rule has the same pre-advice selector; the [coupling argument](bounds.md) permits a distinct potential switch pattern for each.

## Publishing a fixed category

A deterministic report partitions the methods into categories $C$. Its sharp harm bound for a candidate is $\sum_C\min(\sum_{j\in C} a_{ij},\sum_{j\in C} b_j)$. Within a category the aggregate switches can fill as many keep slots as the smaller total permits. This remains feasible with fixed individual method sizes: allocate switch status to those keep slots, then fill any remaining switches from change slots in the category. The scheme reports only the category on switches. Additional full switch-by-method totals would remove the ambiguity.

The grouped result equals the full one exactly when no category mixes a strictly positive and a strictly negative value of $a_{ij}-b_j$. Merging opposing signs loses the smaller of the two opposite excess masses. Consequently, with no ties, the smallest reusable deterministic alphabet has **one category per distinct sign pattern across candidates**. With ties the condition on each category still applies and tied methods may fit more than one category. A question chosen separately for a known candidate needs at most two answers.

For four equally common methods take the following masses per hundred. The protected keep counts are four for every method.

| Candidate | Method 1 switches | Method 2 | Method 3 | Method 4 | Full-label harm upper |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 20 | 20 | 1 | 1 | 10 |
| B | 20 | 1 | 20 | 1 | 10 |

Both upper bounds fit a 12-person cap. There are four distinct sign patterns. Checking every partition into one through four categories gives best worst upper counts **16, 13, 13, 10**. In particular any one fixed deterministic yes/no question leaves at least one candidate uncertifiable at 12. Asking only whether the person chose method 4 attains 13 for both.

## Randomly encoding a voluntary report

Let $W$ be a known column-stochastic matrix with $q$ outputs and one column per method. Conditional on $J$, the encoder uses fresh randomness independent of all switch and reflection outcomes. The advice arm releases the frequencies $Wa_i$ among switches **per eligible case**, and the protected arm releases $Wb$ among keeps on the same scale. The columns sum to one, so totals are included. Recovery below uses the *calibrated channel* as well as the frequencies. Merely treating output categories as method labels can give a looser answer.

**Alphabet theorem.** Suppose $0<a_{ij}<\pi_j$ and $a_{ij}\ne b_j$ for every candidate and method. Let $v_i$ be the vector with entries $1[a_{ij}>b_j]$. With continuously divisible masses and no further cross-arm constraints, a calibrated channel preserves all the full upper bounds at these laws if and only if its row span contains every $v_i$. The minimum possible number of outputs is

$$
\operatorname{rank}\begin{pmatrix}\mathbf1^\top\\ v_1^\top\\ \vdots\\v_k^\top\end{pmatrix}.
$$

**Sufficiency.** The row of ones belongs to the span since columns sum to one. For each candidate recover $v_i^\top b$ and $(\mathbf1-v_i)^\top a_i$ from the reported vectors. Their sum gives a valid cut bound for every compatible population and equals $f_i$ at this law. The adverse full-information population remains compatible. The same calculation works in the presence of ties for any optimal cut whose indicator lies in the span.

**Necessity.** Even give the analyst the entire protected table and method sizes. If $v_i$ is outside the row span, so is $\mathbf1-v_i$. There is a direction $z$ with $Wz=0$ and $(\mathbf1-v_i)^\top z>0$. Perturb $a_i$ a small positive distance along $z$. Its total and all messages stay fixed. Interior margins ensure the new switch counts still fit the methods and stay on the original sides of $b$. The full-information upper harm increases by exactly the step times $(\mathbf1-v_i)^\top z$. Within each method the new switch set can be chosen independently of the other arms' potential switch sets, conditional on protected slots. Thus the original compressed observations admit a law with strictly greater harm. This argument concerns uniform validity over feasible neighboring populations. Known discrete grids, structural equalities, ties, or extra observations can change the necessity result.

**Attaining the rank.** Take a basis consisting of the row of ones and $d$ of the cut indicators. Choose one of these $d$ questions uniformly and independently. Return its index on yes and a common null symbol on no. The channel has $d+1$ possible outputs; its non-null rows are the basis indicators divided by $d$. For $d=0$ use one symbol. The equality between alphabet size and rank follows. Here null means a completed randomized report. A person withholding a report must be allowed a distinct missing record.

In the four-method example two independent cuts suffice. Randomly ask whether the member used a method in $\{1,2\}$ or in $\{1,3\}$. A completed message has three possible values. Twice each yes-index frequency recovers its cut mass. Both sharp upper counts are 10, and the rank of the two cut indicators together with the constant is three. No single two-output calibrated channel exactly retains both. The [replay](messages.py) also constructs observational aliases for every binary channel on a three-probability grid. The general lower bound is the row-span proof.

The gap can grow. With $k$ candidates realize all $2^k$ binary sign patterns on equal-sized methods, for example choose $b_j=\pi_j/2$ and $a_{ij}=\pi_j(1/2\pm1/4)$ according to each sign. All inputs are interior and fit one common population. Exact deterministic reports need $2^k$ categories, whereas the calibrated design needs exactly $k+1$ outputs. This counts distinct symbols for a completed message, not entropy, total enrollment, or the number of people who must disclose information. With a publicly assigned question index one can instead return a yes/no bit; the index is then extra observed design information. With separate protocols per arm the lower bound for a single reusable channel need not apply.

**Cost of calibration.** Counts for an independently chosen question use only a fraction of the people. Inverting its yes frequency multiplies additive error by $d$ for this construction. For example, if the full-stream missing mass is at most $r$ and the observed mass of a particular yes index is $y$, its true cut mass is between $dy$ and $d(y+r)$ before clipping to the population. For fixed frequencies, the same conservative interval can use the actual counted missing mass. With finite sampling those endpoints also need uncertainty bounds. Unknown calibration, undocumented missing messages, or a mechanism whose answers affect the person invalidate the exact recovery argument. Multiple questions buried in a long form would impose different costs and risks.
