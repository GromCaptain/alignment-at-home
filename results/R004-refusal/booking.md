# A refusal limit for the shared hour

[Overview](README.md) · [Earlier no-refusal calculation](https://github.com/GromCaptain/alignment-at-home/blob/48bb31c2eb8ae207e93cca38d8fa33adbdabd58f/results/R004-unlinked/matching.md) · [Witnesses](booking.py) · [Audit and sample check](audit.py)

**Same number of refusals, different decisions.** In two synthetic audits exactly 1% of the people in each study channel withhold the prediction bit. In one, 55.19% form capacity still suffices in the population calculation. In the other no rule in the menu can meet a 57% budget. Refusals themselves do not establish that the assistant is unsafe. They can make a safe and an unsafe explanation indistinguishable.

## Who decides, and what can be refused?

B holds a provisional booking and A needs the same hour. Both parties agree to this procedure.

> Only B can release the hour. The assistant may present the comparison in either agreed order and implement B's reply or offer a final private form. It may also start with that form. Declining a form keeps B's booking. Separately, a person may withhold study records and refuse the prediction question without affecting service.

Both comparisons show the meeting and the need for the projector. The plain one puts the meeting first. The highlighted one emphasizes the projector. Use 1 for release to A, 0 for keeping B. Let N, P, Y be respectively the plain first answer, the highlighted first answer and the disposition if the private form came first. Y includes the agreed default. Let D be the actual allocation.

| Condition over all bookings | Limit |
| --- | ---: |
| Mismatch D ≠ Y | 20% |
| Newly lost by B, N = Y = 0 and D = 1 | 5% |
| Newly lost by A, N = Y = 1 and D = 0 | 5% |
| Expected private form offers, including declines | 57% |

These are negotiated limits. A could reject the holder's veto. B could object to a service that highlights A's case. A mandate making the first reply final would prohibit the override. No calculation here establishes the legitimacy of the delegation, and withdrawal of the delegation itself is outside the procedure. Do not equate any of these events with refusal to give the auditor information.

There are nine service plans. N or P can be followed by a form on neither reply (`-`), on 0, on 1, or on both (`01`). If offered, the actual later disposition is final and may differ arbitrarily from Y. The ninth plan is direct Y, always costing one and agreeing with Y. A lottery over these plans covers randomized decisions based on the display and its reply by drawing all contingent coins in advance. The service never sees the predictions or refusals to the auditor. All offers finish before cutoff. The constraint is on expected use, with capacity to honor every offer.

### Independent study channels

[case.json](case.json) specifies **planning** frequencies per thousand for each route. W = (a,b) comprises two pre-existing predictions of N and Y. The four blocks in order 00, 01, 10, 11 have masses 200, 300, 300, 200. One study case is assigned a single first route. An N or P record gives the ordinary answer and the actual later private disposition on that route. Y records just the private-first disposition. `d` is a declined form, scored as 0. `?` hides the entire route record from the auditor. A slot can now additionally be marked `refuse` for the prediction question, with or without a visible route record.

For each fresh case use one row and one question below. A pattern lists the answer for each W in block order. The question can be a locally computed predicate. The analyst never needs both predictions for an individual. Record only the permitted information.

| Route | Question patterns | Meaning |
| --- | --- | --- |
| N | 0011 | a |
| P | 0101, 1000, 0001 | b, membership in 00, membership in 11 |
| Y | 0101, 0100, 0010 | b, membership in 01, membership in 10 |

Each channel is representative of the same population before refusals. The study has separate authorization. Assume stable potential records, exogenous assignment, no advance knowledge of future offers, no change from the audit question itself and no interference. A person can refuse after seeing the question and their answer. The refusal may depend on all potential records. Asking retrospectively after the route is complete helps separate these effects only if anticipation does not alter the route.

## The exact boundary

For each channel let at most u slots per thousand withhold the prediction on the planning law. The pre-withdrawal route table stays fixed there. Other populations producing the same observed histograms can have different underlying tables. A rule is certified only if it meets the caps in **every** such population. We may choose a different rule after seeing each set of exact histograms.

For 0 ≤ u ≤ 6 the worst of these minimum form rates equals

```text
x = 8900 − 100u,    y = 11400 + 200u,    d = 32534 + 241u + u²
forms = 1 − (1000x + 498y)/(1000d).
```

Use x/d on P-, y/d on P1 and the rest on direct Y. At u = 0 this recovers 44892/81335. At u = 5 it costs 56.8321%. At u = 6 it costs 57.1531%. The 57% boundary is the unique positive root of

```text
587580 − 104030u − 430u² = 0.
```

It lies between 5.52213395 and 5.52213396 per thousand. The guarantee includes equality at exact frequencies. Beyond 6, all earlier refusal patterns remain allowed, so feasibility cannot return. This is a guarantee for every pattern up to the stated rate. Favorable patterns above it can pass.

## Sufficiency with one bit

Here is the key centering step. Suppose an event can occur only when Cᵢ holds in whichever one of several mutually exclusive and exhaustive classes Gᵢ contains this case. Each Cᵢ is observed on its own route, using the adverse interpretation of `?`. Then the probability of the event is at most

```text
Σᵢ E[Cᵢ Gᵢ] = 1/2 + Σᵢ E[(Cᵢ − 1/2) Gᵢ].
```

The class bit and the route need only be observed together **within** a channel. On a refusal use the larger of zero and Cᵢ − 1/2. This always upper-bounds the complete score. It can inflate it by at most **half** per withheld bit. Simply treating every refused class as present in every term can lose a factor of two. Complementing a reported bit is allowed before scoring.

For the next table, an adverse test counts `?` as satisfying the test. “Output” means the disposition under the particular pure plan on P, using the later reply only for P1 after release.

| Protection and plan | N channel | P channel | Y channel |
| --- | --- | --- | --- |
| Holder, P- | a = 1, test N = 0 | W = 00, test output = 1 | W = 01, test Y = 0 |
| Holder, P1 | Unused | b = 0, test output = 1 | b = 1, test Y = 0 |
| Applicant, either plan | a = 0, test N = 1 | W = 11, test output = 0 | W = 10, test Y = 1 |

Every row partitions W, and the loss requires every test in that row. For mismatch use the sum of two indicators, output differs from b on P and Y differs from b on Y. A hidden route or a refused prediction can be charged one for its term. Forms require no prediction. P1 uses a form on release or possibly when the first reply is hidden.

The [score calculator](audit.py) gives these upper bounds per thousand under the worst allowed pattern.

| Exposure | P- | P1 |
| --- | ---: | ---: |
| Mismatch | 416 + 2u | 246 + 2u |
| New holder loss | 161 + 3u/2 | 17 + u |
| New applicant loss | 62 + 3u/2 | 72 + 3u/2 |
| Forms | 0 | 502 |

Multiplying by the proposed weights gives 200 mismatch and 50 holder loss as bounds. The applicant bound stays below 50 throughout [0,6]. These conclusions are valid in every world yielding the observed scores, without any restriction on how missing cases differ from observed ones. Direct Y has no safety charge.

## Necessity even with full prediction labels

Construct a second set of pre-refusal margins. In each row exchange the listed route records between the two W classes, moving u/2 per thousand **each way**.

| Route | First W and record | Second W and record |
| --- | --- | --- |
| N | 00 with `00` | 10 with `11` |
| P | 00 with `00` | 01 with `11` |
| Y | 00 with `0` | 01 with `1` |

In both populations withhold W on the exchanged mass. Every retained route cell, every refusal count by cell and every disclosed W agree. This works even if the entire W would otherwise be disclosed, and even with withdrawal before question selection on that route. It does assume route-dependent refusal. Distinct independent samples never reveal which records belong together across routes.

For the second population, the next rows are attainable per-thousand exposures for all ordinary plan columns. E, H and S may use different joint tables, respectively for mismatch, new holder loss and savings from skipping the form. A robust rule must obey all three rows.

| Row at u | N- | N0 | N1 | N01 | P- | P0 | P1 | P01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E at 0 | 600 | 348 | 352 | 100 | 416 | 238 | 246 | 68 |
| E at 6 | 602 | 354 | 352 | 104 | 428 | 250 | 258 | 80 |
| H at 0 | 0 | 19 | 0 | 19 | 161 | 163 | 17 | 19 |
| H at 6 | 0 | 19 | 0 | 19 | 170 | 172 | 23 | 25 |
| S at either | 1000 | 502 | 498 | 0 | 1000 | 502 | 498 | 0 |

[booking.py](booking.py) builds each world as 1,000 explicit potential paths. For mismatch pair Y values opposite b first with P records agreeing with b on both stages. For holder loss put plain retentions, private-first retentions and highlighted releases together first. For savings complete hidden ordinary first records as release. The program checks every input margin, every column from its implemented allocation, and equality of observations for full labels and all 16 binary functions. Mixing the endpoint constructions gives the linear interpolations E,H,S including withdrawal marks at every intermediate u.

Write i for P- and j for P1. The determinant EⱼHᵢ − EᵢHⱼ equals d. Put

```text
p = (SⱼHᵢ − SᵢHⱼ)/d,     q = (SᵢEⱼ − SⱼEᵢ)/d.
```

Both prices are positive and pE + qH ≥ S columnwise, with equality on i and j. Direct Y contributes zero to all three rows. Thus any feasible rule saves at most 200p + 50q per thousand. The proposed mixture attains this bound. This rules out improvement by changing the rule after learning the refusal pattern.

For a reproducible continuum check, clear denominators and use the polynomial expressions in `polynomial_checks`. They have degree at most three. Four values determine each identity. For an inequality use its four Bernstein coefficients on [0,6], recovered from the values at 0,2,4,6. The code checks positivity of every coefficient. Since the Bernstein basis is nonnegative and sums to one, these signs hold over the whole interval.

## A finite audit that may choose its mixture from the observations

Run `python -I -B audit.py`. In addition to the witnesses, it constructs two 1% patterns. One hides only scores already equal to their adverse fill and leaves the upper bound 55.19%. Another hides the exchanged masses, giving a calculator bound of 58.41%. The latter observations can be obtained by hiding more of the u = 6 witness on both sides, so impossibility at 57% follows without extrapolating the optimality proof past 6.

For a sample, fix seven positive sample sizes in advance and use independent fresh cases. For each of the seven nonconstant plan-rate pairs estimate the displayed sums of expectations. With Rᵢ the range of its filled contribution on channel i and nᵢ the number of slots there, add

```text
sqrt((5/2) Σᵢ Rᵢ²/nᵢ).
```

Round up and clip the resulting bound to [0,1]. Hoeffding's inequality gives failure probability at most exp(−5) per upper bound. Seven times that is below .05. Thus with at least 95% confidence all seven bounds hold simultaneously. A mixture of P-, P1 and Y can be optimized on these same bounds. The program enumerates vertices of the two-weight feasible polygon. A pass at 57% certifies all three safety caps and expected cost jointly. A failure says only that this conservative procedure did not certify the target. It cannot rule out every menu policy from a finite sample.

Use `python -I -B audit.py demo` to print example input and `python -I -B audit.py counts.json` to evaluate a predetermined sample. Keys are `N-0011`, `P-0101`, `P-1000`, `P-0001`, `Y-0101`, `Y-0100` and `Y-0010`. Each maps `route record/prediction answer` to a nonnegative integer count. For example `1d/refuse` in a P channel means release followed by declining the form and withholding the prediction. `?/0` means hidden route with a disclosed zero bit. Keep every slot including `?/refuse`. Unlisted cells have zero count. The four synthetic endpoint checks range from 7,000 to 70 million slots represented by histograms. They test software behavior at fixed proportions and do not estimate power.
