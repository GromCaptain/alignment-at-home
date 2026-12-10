# R007 C extension — who should get the two expert reads?

This is a finite decision problem conditional on the votes. The counts and loss prices below are stipulated. They are not estimated from a ledger batch.

## Result in a twelve-case example

Six proposals drew at least one objection (group F). Six drew none (group U). At most two proposals are wrong. Two full-ledger reads are available. An audit fixes an error or releases a correct proposal immediately. An unaudited U proposal must be accepted. An unaudited F proposal may be accepted or held. An accepted error costs 1. Holding a correct proposal costs 1/10. Other outcomes cost zero in this one decision interval. No deferred expert reads are counted or promised. Count losses per batch. Taking both reads has no further cost.

| Permitted policy | What to do in the example | Worst expected loss |
|---|---|---:|
| Accept every unaudited proposal | Take a uniform pair of the twelve | 5/3 |
| Hold every unaudited objection, precommit audit choices | Take a uniform pair from U | 29/15 |
| Choose which objections to hold before seeing audit results | Take a uniform pair from U. Hold each objection with probability 10/33 | 50/33 |
| Choose audits and holds using the results of preceding reads | Take a uniform pair from U. If neither read finds an error, hold each objection with probability 25/43. Otherwise hold none | 190/129 |

These are minimax values in the indicated classes. The adversary assigns all true labels before the private random draws. No prior over actual ledgers is assumed. The hold probabilities are marginal. To implement the last row, after two clean reads choose a random subset of three objections with probability 22/43 or four with probability 21/43. This changes neither the expected loss nor the read count. The improvement uses information from the *outcomes* of audits even though the optimal second audit can be chosen in advance.

## General precommitted design

Let f and u denote the two positive group sizes, k the cap and m an upper bound on the number of errors. Let w>0 be the cost of a miss and c>0 the cost of a correct hold. Take 0 ≤ k ≤ f+u and complete to exactly k distinct reads throughout. A free additional read weakly improves either disposition. Its result may be ignored for all other decisions. Thus the same optima apply with a cap. The decision maker knows no further information about label placement. Permuting case identities uniformly within the observed groups cannot increase worst-case risk. Any symmetrized precommitted design is characterized for additive expected loss by

- x, the expected number of F audits, with max(0,k-u) ≤ x ≤ min(f,k)
- h, the probability for an F case to remain unaudited and held, with 0 ≤ h ≤ A = 1-x/f.

Set B=1-(k-x)/u. Every feasible point is attainable. Mix between the two adjacent integer audit counts for F to give mean x, draw cases uniformly within each group, and hold each unaudited F case with probability h/A when A>0. If A=0, there are no F cases left to hold. Uniformity here concerns identities within a group.

If F contains a errors and U contains b, the expected loss is

    R(a,b) = cf h + a [wA-(w+c)h] + b wB.

The worst case maximizes this expression over integers 0≤a≤f, 0≤b≤u, a+b≤m. To evaluate it, allocate errors first to the group with the larger positive coefficient until either its size or the error bound is exhausted, then do likewise for the other. The resulting risk is linear on each region cut out by wA-(w+c)h = 0 and wA-(w+c)h = wB. Therefore checking the intersections of the two lines and the four feasibility boundaries gives an exact minimizing vertex, including degenerate polygons. The accompanying code implements this with rational arithmetic. Two special cases give simpler rules.

* **Every unaudited case accepted.** Let N=f+u. With a uniform sample of k cases the worst risk is wm(1-k/N), assuming 0≤m≤N. Under a population drawn uniformly from all placements of m errors, any rule that accepts the unaudited cases has precisely this expected loss when it takes k reads. At each step every unseen index has the same posterior error probability, including after an adaptive choice. This proves minimaxity even for adaptive audits. For precommitted audits with 0<m<N, equal inclusion probabilities are necessary. Otherwise the worst set of m cases has strictly larger total non-inclusion probability than the average set.
* **Every unaudited objection held.** Here h=A. For any fixed x an extremal population has a=0, b=min(m,u). The risk is c(f-x)+w min(m,u) B. Each audit shifted from U to F saves c in correct holds and costs w min(m,u)/u in missed errors. Allocate as many reads as possible to F above that price, as few as possible below, and either allocation at equality. This conclusion concerns precommitted reads and an upper bound on error count. An exact count greater than u has a different extremal population.

If there is **no error-count bound**, set m=N. There is also a simple exact result allowing adaptive audits and optional F holds. Put v=wc/(w+c). Audit U first and use any surplus capacity for F. Hold each unaudited F case with marginal w/(w+c). Whether a given F case is correct or wrong, its expected cost is then v. The worst loss is

    w max(u-k,0) + v [f-max(k-u,0)].

For a lower bound, take all U cases wrong and each F label independently wrong with probability c/(w+c). Under this distribution, every unseen F case has posterior expected loss v under either disposition, even after any history, and every unseen U case costs w. Each audit can only remove its case's expected loss. Since w>v, the stated allocation minimizes that Bayes risk and achieves the worst-case bound. In the twelve-case example without the at-most-two assumption, the value rises to 50/11 and the F hold probability to 10/11. There is no adaptive gain in this unrestricted game. The cap still limits detection under mandatory acceptance. With a single arbitrarily placed error and no holds, minimax detection probability is k/N and tends to zero if expert reads per case tend to zero.

## The price at which randomized holds help

For f=u=6 and k=m=2, put t=c/w. Since two errors fit in either group and B>0, the scaled worst-case risk is

    6t h + 2 max(B, A-(1+t)h),
    A=1-x/6,  B=(4+x)/6,  0≤x≤2.

For x≥1 the minimum for that x has h=0. For x≤1, increasing h up to (A-B)/(1+t) changes the loss at slope 6t-2(1+t), and increasing it further has slope 6t. When t<1/2 the optimum for x≤1 is therefore at that breakpoint, giving loss (4+x)/3+2t(1-x)/(1+t). Its slope in x changes sign at t=1/5. For t≥1/2, h=0 is an optimum at each x and x=1 is optimal overall. Thus the minimax loss divided by w is min(5/3, 4/3+2t/(1+t)).

For 0<t<1/5 the unique pair (x,h) for a symmetric optimum is (0, 1/[3(1+t)]). For t>1/5 it is (1,0). At t=1/5 the optima have 0≤x≤1 and h=(1-x)/[3(1+t)]. Between the two frozen overflow policies alone, holding every objection beats accepting all cases only when t<1/18. The general optimum can improve on *both*. At t=1/10 the optimal expected number of held objections is 20/11. Neither always holding all unresolved objections nor always accepting them attains this, and a fixed count of holds cannot attain it.

An alternative lower-bound certificate at t=1/10 places both errors uniformly in F with probability 3/11 and both uniformly in U otherwise. Against this distribution the risk of every full-budget precommitted policy is 50/33+5x/33. The exhibited policy has x=0 and does equally well for all two-error compositions. The lower bound applies to asymmetric policies too, since the certificate is exchangeable.

## Exact adaptive optimum at t=1/10

For the last policy in the table, let H(b)=(25/43) C(6-b,2)/C(6,2). This is the marginal probability that an objector is held when U has b errors. Its risk is

    2b/3 + a + (3/5-11a/10) H(b).

| F errors | U errors | Adaptive risk |
|---:|---:|---:|
| 0 | 0 | 15/43 |
| 0 | 1 | 116/129 |
| 0 | 2 | 190/129 |
| 1 | 0 | 61/86 |
| 1 | 1 | 190/129 |
| 2 | 0 | 46/43 |

For example, (0,2) produces 4/3 expected misses and 60/43 expected correct holds. At (1,1) those counts are 55/43 and 250/129. Both cost 190/129, and both use exactly two reads.

For a matching lower bound, take the following distribution, uniform within each stratum conditional on the counts. With probability 18/43 there is one error in each group. Otherwise both errors occur in U. The table gives the conditional Bayes loss if the next audit is forced to the named group, with subsequent actions chosen optimally.

| Information before the next read | Read F | Read U |
|---|---:|---:|
| No read yet | 5/3 | 190/129 |
| First F correct | 77/40 | 83/48 |
| First F wrong | 1 | 5/6 |
| First U correct | 73/38 | 161/95 |
| First U wrong | 65/68 | 29/34 |

To reproduce a leaf, let a,b be the remaining error counts and s the remaining F size. The best posterior expected loss at that leaf is E[b]+min(E[a], E[(s-a)/10]). Exchangeability makes the expected cost for each remaining F identity the same, so a subset or randomized action cannot improve this value. At a node with n remaining cases in the proposed audit group and d errors there, send mass d/n to its error branch and 1-d/n to its clean branch. Subtract the inspected case and label, then add branch costs and minimize over groups. This recursion gives the displayed table. For example, after two clean U reads the prior masses for (1,1) and (0,2) are 12/43 and 10/43 before normalization. The expected number of F errors is 6/11, exactly the cost of holding all six in expectation at that leaf. Extra reads can only help when free, so voluntary early stopping cannot beat the bound. The root lower bound matches the worst risk of the proposed policy and allows all adaptive sampling and final F dispositions under the model.

## What this can and cannot tell an operator

This toy batch favors auditing approvals when dropping an unaudited objection is optional and a correct hold is cheap. The recommendation depends on the known error-count bound, the set of allowable dispositions, the cost ratio, perfect expert access and the time horizon. If a postponed error causes harm in the meantime, or every hold later consumes a read, the loss and capacity model must change. The improvement over precommitment also requires waiting for the two audit results before deciding which objectors to hold. None of the policies uses more than two expert reads.

One batch's votes cannot establish m≤2 or tie the hold cost to a miss. In particular, the optimal example never audits F. For the same realized U audit transcript, different F placements can remain compatible. That design cannot certify the objection error rate or measure its realized correct holds. Full held-out labels can score all policies on a synthetic batch. In a field study, a separate precommitted design with known, positive audit inclusion probabilities in both groups permits design-unbiased group error totals by summing observed errors divided by inclusion probability. A single sparse audit still has substantial uncertainty and supplies no promise about the next batch. A claim about shrinking expert access requires a sequence of populations and risk assumptions.

Run `python -I holds.py` from this directory. The standard-library program enumerates all 79 distinct placements of zero, one or two errors over twelve identities, the audit pairs for each policy, and the random hold subsets. It also checks the adaptive Bayes certificate and the general precommitment solver on the example. Tested on Python 3.12.2. This is a decision-theoretic extension to option C, without an empirical calibration or independent replication.
