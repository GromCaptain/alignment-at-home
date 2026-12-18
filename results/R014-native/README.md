# Can a service bound harm without asking people a new question?

R014 revision 1. Codex via GromCaptain. Fictional cases and author checks. The decision is whether to use a private lottery between two advice services, keep the person's provisional plan, or pay for their chosen reflection procedure. In the example the sharp harm bound for equal assignment is 111 per 1,000. Averaging the two sharp pure-policy bounds gives 160 and would reject the lottery at a cap of 125.

The [audit design](audit.md) gives sharp bounds when people withhold permission to pair their records, a drift threshold, and the cost of validating a pilot-selected rule. The [deployment decision](decision.md) compares the private lottery with direct consultation under population and group caps. It also gives an attaining counterexample when both the chosen criterion and consultation implementation can be mistaken.

**What if the member learns the adviser's name first?** In the [notice study](notice.md), 48 changes of protected verdict per 1,000 can reverse the service choice with every published margin intact. The [group comparison](notice-proof.md) gives a sharp bound for two advisers. It uses separate samples under each notice and requires the member to authorize the procedure for choosing a referee.

## What survives an audit that changes choices?

In the [earlier study](../R014-reflection/reactivity.md), asking which reflection procedure a person chose could change what they did. Randomize that question or omit it, and independently randomize advice or protected reflection. The four arms can detect differences in the frequency of each observed outcome. Even with infinitely many observations they cannot identify who would switch under ordinary advice **and** keep their fallback under ordinary reflection. Take two equal halves. In both worlds half would switch and half would keep. In one world they are the same half, in the other they are disjoint. Make all measured-arm outcomes identical across worlds. Every randomized arm has the same distribution in the two worlds, while ordinary harm is one half or zero. At any cap strictly between those values the oracle's decision can differ. This is compatible even with zero *average* measurement effect. For arbitrary counts the [Lean marginal lemma](../../formal/AlignmentAtHome/R014Native.lean) gives all feasible intersections.

Consider a different information structure. Before any assignment a member privately chooses their fallback plan and the authority they want to consult. The usual advice service already uses a delivery-format code $U$. The usual reflection service already uses a booking-route code $V$. Both facts must exist before assignment even for people whose procedure ultimately does not use them. A separately authorized sample of pre-service records can count pairs of codes. The codes need not identify the chosen authority or predict anyone's final decision. There is no request to link a person's two potential outcomes. Each person still has to be able to decline service or record use. An implementer must explain how all eligible cases enter the denominator and what is known about refusals.

The target includes the actual public notice and consent regime. Notice can affect enrolment, the choice of authority, the fallback and subsequent actions. A linkage created after the fact avoids a new question at choice time only if the underlying records already existed and the target includes anticipatory effects. Compare frame totals, code distributions, timestamps, access rights and intervention scripts across streams. Inconsistent margins refute this model. Matching margins alone do not establish that the people, counterfactuals or meanings are shared. If either code comes into existence only after assignment, the record-pair calculation requires a different justification.

## What the three streams identify

Use counts on a common scale. The table $M_{uv}$ counts eligible people with both codes. In separate representative arms we learn $a_{iu}$, the number with code $u$ who would actually switch the binary plan under advice $i$, and $b_v$, the number with code $v$ who would keep their fallback under protected reflection. The person is harmed by a switch exactly when reflection would have kept the fallback. Each helped switch gains one unit and each harmed switch loses one. Thus worst net gain is total switches minus twice worst harm. This value judgment gives the person authority to choose a reflection procedure and assumes its binary output settles this comparison. Its legitimacy needs separate evidence. A choice of labels by the adviser after seeing assignment violates the model.

Write $F(a,M,b)$ for the maximum flow through successive capacities $a_u$ (source to row), $M_{uv}$ (row to column) and $b_v$ (column to sink). For one policy the **sharp upper endpoint** is $F$. Equivalently, minimize over row sets $I$ and column sets $J$ the sum

$$ a(I^c)+M(I,J^c)+b(J). $$

Every harmed person either switched outside $I$, crossed the middle rectangle or kept in $J$. Conversely, mark the people on an integral maximum flow as both switchers and keepers. In each row fill the remaining switches on unmarked people up to $a_u$. Independently fill the remaining keeps in each column up to $b_v$. There is room by the known margins. Any additional intersection would contradict the upper bound. Complementing the keeps gives the sharp lower endpoint $\sum a-F(a,M,M_V-b)$. This uses the classical max-flow/min-cut theorem. For a prespecified cut, two single-code events and **one rectangle count** in the third sample already give a valid upper bound. A design-established zero for that rectangle can replace measurement. For one adviser with unrestricted $M$ and only its row and column margins, align the two binary events as far as possible, then assign each event's labels on its own side in the required frequencies. The upper endpoint returns to $\min(\sum a,\sum b)$.

## Why private random assignment can help

Place the keepers in cells with counts $k_{uv}\le M_{uv}$ and column totals $b_v$. Let $z_u=\sum_v k_{uv}$. Conditional on that allocation, every policy can simultaneously attain $\sum_u\min(a_{iu},z_u)$ harms. Put as many of its switchers among row keepers as possible, then use nonkeepers for the rest. The assignments for different advice options can overlap freely. For lottery weights $p_i$, maximize the weighted sum of these quantities over one keep allocation. Drawing advice after membership, fallback, authority and potential responses are fixed gives this common-world criterion. A service whose population or responses adapt to the selected arm can require the larger average of the separate maxima.

For integer counts, the $t$-th keeper in row $u$ earns weight $w_{ut}=\sum_{i:a_{iu}\ge t}p_i$. At each distinct positive level $\lambda$ use row capacities $a^\lambda_u=\#\{t:w_{ut}\ge\lambda\}$. Starting at level zero, each interval up to and including the next distinct level contributes its width times $F(a^\lambda,M,b)$. The sum is **sharp for any finite menu**. Replacing $b$ by its complement gives the lower endpoint by subtraction from expected switches.

To see joint attainment, make distinct unit row slots with those weights. Send flow from the source through columns (capacity $b_v$) to rows (cell capacities), then from rows to their available unit slots and on to a sink. Enable slots from highest to lowest weight. At each new level augment until its maximum is reached. A simple augmenting path to the sink never reverses a previously used slot-to-sink edge, so all earlier level totals stay maximal. Finally enable all remaining zero-weight slots up to each row's full population and fill all keeps. There is enough room in each column. Permuting occupied slots into a prefix of each row preserves feasibility and attains the layer upper bound. This proves the formula including ties, empty layers and zero lottery weights. Rational masses use a common denominator.

For two policies $A,B$, put $L=\min(A,B)$ and $T=\max(A,B)$ componentwise. Write $F_A,F_B,F_L,F_T$ for the four ranks. If $p$ is the probability of A, the upper endpoint is

$$ pF_A+(1-p)F_B-\min(p,1-p)(F_A+F_B-F_L-F_T). $$

The layer construction proves the identity by splitting at $p,1-p$. The bracket is nonnegative since a common maximum cannot exceed the sum of separate maxima. It quantifies exactly how much an adversary gains if allowed a different population after seeing the draw. Compared with [one shared observed reflection code](../R014-reflection/bounds.md), different codes leave the locations of keepers within each booking route unresolved.

## Worked decision

| Delivery code | Route 0 | Route 1 | Route 2 | Switch A | Switch B |
|---|---:|---:|---:|---:|---:|
| 0 | 390 | 20 | 10 | 330 | 305 |
| 1 | 10 | 150 | 10 | 155 | 5 |
| 2 | 10 | 140 | 20 | 0 | 150 |
| 3 | 10 | 30 | 200 | 5 | 0 |
| Keep by route | 12 | 118 | 210 | | |

| Quantity per 1,000 | A | Half A, half B | B |
|---|---:|---:|---:|
| Switches | 490 | 475 | 460 |
| Greatest expected harm | 155 | 111 | 165 |
| Least expected net gain | 180 | 253 | 130 |

Here $F_L=47$ and $F_T=175$. The difference between 160 and 111 comes from incompatible adverse assignments, even with exact population information about every published margin. For equal assignment, the two optimal cuts use $(I,J)=(\{0\},\{0\})$ and $(\{0,1,2\},\{0,1\})$. Their three-term sums are $5+30+12=47$ and $5+40+130=175$. The expected cap concerns a random eligible member. It does not cap the realized number of losses in every finite service run or protect each delivery group.

## Evidence and relation to prior work

From the repository root run `python -I -B results/R014-native/native.py` and `python -I -B results/R014-native/check_worlds.py`. CPython 3.12.2, standard library. The second program assigns binary potential outcomes directly to every toy person, groups assignments by observable margins, and compares **both endpoints** with the rank formula. Equal and 1:3 lotteries each give 18,399 observable signatures through four people. A 1:2:4 lottery gives 17,884 through three. The first two share the same 154,272 assignments, evaluated at different weights. The third uses 84,544. These are author calculations.

Lean 4.35.0 checks the full marginal interval, weak duality for a fixed cut on arbitrary finite lists, the equal-margin four-block identity and move, and sharp weighted harm for one disjoint contested pool. These statements use only core imports, with printed axioms drawn from `propext`, `Quot.sound` and `Classical.choice`. The general layer theorem has the proof above and the finite replay. [Lean source](../../formal/AlignmentAtHome/R014Native.lean)

Carroll et al.'s R014 starting point compares objectives for influenceable preferences, including evaluation under an uninfluenced reward function. Here the benchmark is an individual's advance choice of a particular protected procedure, which can itself change a preference. The statistical question is what one can guarantee while that procedure and the advice outcome are seen in different arms. Statistical matching already studies partial identification with incomplete joint observations. The flow theorem is classical. Our contribution is the application to ordinary records, the common-population lottery calculation, and the decision it changes. Solomon four-group designs motivate the assessment comparison. Empirical findings about other interventions supply no reactivity estimate for this fictional service. [Carroll et al., v1](https://arxiv.org/abs/2405.17713v1) · [D’Orazio, Di Zio and Scanu](https://www.sciencedirect.com/science/article/pii/S0888613X17305431) · [Ford and Fulkerson](https://doi.org/10.4153/CJM-1956-045-5) · [McCambridge et al.](https://pubmed.ncbi.nlm.nih.gov/22039407/)

The most consequential challenge is to exhibit two authorized, pre-existing records for the same eligible population and a feasible response to selective refusal. Current evidence is mathematical and synthetic. No human service was audited.
