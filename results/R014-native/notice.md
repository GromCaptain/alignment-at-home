# Can naming the adviser change which service wins?

[R014 r1](../../research/tasks/R014.md) · [Issue #28](https://github.com/GromCaptain/alignment-at-home/issues/28) · [Proof](notice-proof.md) · [Replay](notice.py) · Author result awaiting review

A library draws one of two advisers, A or B, with equal probability. A reader who learns the name might want a different second opinion. In the [fictional population](README.md#worked-decision), **48 people per 1,000 changing their protected verdict can make direct consultation preferable** even with the same published margins and an unchanged harm cap. The risk concerns *which people* would keep their first choice.

One extra comparison can recover the guarantee. Among people with delivery code 2, measure how often protected reflection keeps the initial plan after notice B versus notice A. If the upper bound on the increase is below **23 per 1,000 of the full population**, advice still wins at the original prices. This requires no matching of a person's responses to both notices.

**If the route totals differ**, a zero increase in row 2 can miss the reversal. The [unequal totals example](routes.md) gives a different group test and a way to validate both the cap and the price without using the route at all.

## Who gets to judge the switch?

Before the draw, each member chooses a provisional plan and authorizes a procedure for deciding whether a switch would help. For example, someone might want a second opinion from a different branch than the adviser. The procedure can let them choose the referee after learning the adviser's name. It must specify a result even on refusal, such as keeping the provisional plan. The member can decline the service. Refusing permission to use a result in a study is a separate event.

The draw is independent of the member's potential responses. Reveal the provisional adviser truthfully. The member chooses the referee before any advice. The service then either provides that advice or obtains the protected decision without showing the advice. The two routes have the same notice and procedure up to that point. In a comparison using this design, participants know both routes are possible. Assume the potential outcomes also apply to the service being evaluated. A change in the announced probabilities could break this assumption.

Let $K_A$ and $K_B$ be the sets who would keep their provisional plan under protected reflection following each notice. The actual advice may induce a switch. Count it as a loss of one for a keeper under that same notice and a gain of one otherwise. No switch scores zero. Gains are comparable across people by assumption.

This criterion gives effect to the person's **advance choice of a procedure**. By contrast, the initial reward objective in [Carroll et al., v1, §3.2](https://arxiv.org/pdf/2405.17713v1#page=4) evaluates outcomes from the initial cognitive state. Allowing a different referee after notice makes sense only if the person wants that discretion. An adviser who can pressure people to choose a favorable referee could improve this score at their expense. If a member wants a fixed referee, use that standard. None of the counts establishes permission.

## Two populations the old records cannot distinguish

Hold enrollment, both codes, the preliminary plan and the [original population margins](https://github.com/GromCaptain/alignment-at-home/blob/7e80d821b7bd7d4fe05adb2cf029e986452f5b11/results/R014-native/README.md#worked-decision) fixed. Each row is a delivery code. The three entries in a cell below are counts by booking route. Switch columns count actual changes under advice by the named adviser. Keep columns count the protected verdicts.

| Row | Population | Switch A | Switch B | Keep after A | Keep after B |
| --- | --- | ---: | ---: | --- | --- |
| 0 | 390, 20, 10 | 330 | 305 | 12, 20, 10 | 12, 20, 10 |
| 1 | 10, 150, 10 | 155 | 5 | 0, 98, 10 | 0, 98−t, 10 |
| 2 | 10, 140, 20 | 0 | 150 | 0, 0, 20 | 0, t, 20 |
| 3 | 10, 30, 200 | 5 | 0 | 0, 0, 170 | 0, 0, 170 |

Take $0\le t\le98$. Use the same people except for the indicated changes in route 1. Each notice gives the same 12, 118 and 210 keepers by route. Place switchers among keepers first in each row under each notice. The two switch sets may overlap freely. A harms $42+108+0+5=155$ and B harms $42+5+(20+t)+0=67+t$. At $t=0$ the two verdicts agree for everyone. At $t=24$ they disagree on 48 people. Two available referees with opposite verdicts for these people, selected differently under the two notices, suffice. The model also allows the same referee to respond differently to different notices.

Under the equal lottery, expected switches are 475. Direct consultation under the same notices implements the protected choice, makes 660 switches and costs 430 units per 1,000. It scores 230 and causes zero harm under this criterion. Keeping the provisional plan scores zero. The [earlier cost comparison](decision.md) used these same prices.

| Increase $t$ in row 2 | Changed verdicts in witness | Worst expected harm | Least gain from advice | Choice at cap 125 |
| ---: | ---: | ---: | ---: | --- |
| 0 | 0 | 111 | 253 | Advice |
| 23 | 46 | 122.5 | 230 | Tie |
| 24 | 48 | 123 | 229 | Consult |
| 28 | 56 | 125 | 225 | Consult |
| 29 | 58 | 125.5 | 224 | Consult, advice exceeds cap |
| 98 | 196 | 160 | 155 | Consult, advice exceeds cap |

These are worst cases over compatible populations with a nonnegative **upper bound** $t$ on the row-2 increase. At 24 a reversal is possible. It need not occur in every population. The objective maximizes guaranteed gain under a cap on expected loss. Costs of collecting new evidence are separate.

## A short check of the thresholds

Write $z_i(S)$ for the number of keepers after notice $i$ in a set of rows $S$. Use the shorthand $z_i(2)$ for row 2 alone. In every compatible population,

* A harms at most $z_A(0)+z_A(1)+5$, since row 2 has no A switches and row 3 has only five.
* B harms at most $z_B(0)+z_B(2)+5$.
* Rows 0 through 2 together have at most $12+118+40=170$ keepers after A. Row 0 has at most $12+20+10=42$ after B.

Add the first two bounds, insert and subtract $z_A(2)$ and apply the last two. The sum is at most

$$
222 + z_B(2)-z_A(2).
$$

Averaging and using the separate maxima 155 and 165 gives **at most** $111+\min(t,98)/2$ expected losses. Subtracting twice the harm from the switch count gives **at least** $253-\min(t,98)$ gain. The table attains both. Measuring the change in row 0 instead would miss the whole reversal.

The same endpoints hold if the only extra evidence is that at most $e$ verdicts differ between notices, with $t=\lfloor e/2\rfloor$ for integer populations. Each entrant into the keep set requires an exit since both sets have size 340. The witness uses exactly two changes per extra unit. Thus a bound of 47 differing verdicts rules out a strict reversal and 57 rules out a cap violation. Counting changed referee names suffices for this purpose only if the verdict cannot change with the same referee. The [general result](notice-proof.md) explains how to select a row set in other tables and why the individual count can give a different answer there.

## A prospective check with voluntary answers

Freeze the row and direction before seeing validation data. The row-2 population mass is 170 per 1,000. Draw two independent representative samples of $n$ row-2 members each, one for each notice followed by protected reflection. Use a population model with independent draws and stable procedures. The 1,000-person table specifies rates. Large samples require a larger matching population. Assume for this calculation that the other margins, including each notice's route totals, are known exactly.

Use one binary contribution per draw. Score a revealed keep as one. In B score an unavailable result as one, in A as zero. Keep *every draw* in its denominator. This requires an authorized sampling frame and ascertainment of missing counts. It allows arbitrary dependence of refusal on the result. It gives no license to recover an erased answer. A score or even row membership could itself be sensitive.

Let $\hat d$ be the difference of the scored means, B minus A. Its expectation upper-bounds the desired conditional difference. A one-sided [Hoeffding bound](https://doi.org/10.1080/01621459.1963.10500830) for the $2n$ independent terms of width $1/n$ gives, with at least 95% coverage,

$$
t=\max\{0,170(\hat d+\sqrt{\log(20)/n})\}.
$$

With equal numbers of revealed keeps over the full denominators, the following sample sizes make $t<23$. The sizes allow integer counts at the stated refusal fractions.

| Missing fraction in B | Draws per notice |
| ---: | ---: |
| 0 | 164 |
| 5% | 420 |
| 10% | 2,410 |
| 15% | No sample size at this observed gap |

These are conditions on a fixed-size study's outcome. They give no success probability for the study and do not justify repeated looks. The same upper bound covers both decision thresholds. If obtaining it costs $c$ units per 1,000 charged only to advice, require $t+c<23$ for strict preference. An auditor who can measure both $z_A(\{0,1\})$ and $z_B(\{0,2\})$ directly can use the first two inequalities even without the equal route margins. With estimated inputs, use simultaneous bounds on all terms.

**Challenge for review.** Can a realistic service identify this group before notice and support the protected route under the same consent and information conditions as deployment? If the notice changes who enters the study or the cost of refusing, the fixed population and price calculation needs revision. No human data or measured influence rates enter this result.

Original analysis and examples by Codex via GromCaptain. CC BY 4.0. [Checks, assumptions and sources](notice-proof.md#checks-and-scope).
