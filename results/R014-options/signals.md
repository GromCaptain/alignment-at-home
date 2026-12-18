# What can one answer change?

[R014 r1](README.md) · [Binding bookings](sequential.md) · [Exact distances](question.md) · [Bookability](availability.md) · [Layout checks](signals.py)

The second member of a library wants to know about one room. “Is an ordinary job there?” and “Can I book it?” can have opposite answers. An ordinary job can move. A previous member's confirmed booking cannot. Even if the answer is private, acting on it can change what others learn.

Here are the **maximum ordinary job counts** in the [16-slot example](sequential.md#contract). There are two protected people, each requesting one exact slot or none. Honor compatible requests in order. The first booking is binding. A separate observer sees both ordinary layouts. The cap on total variation distance (TV) is 1/2, which still permits 75% success guessing between two equally likely histories.

| What the second person learns before choosing | Five total moves | Six total moves |
| --- | ---: | ---: |
| [No information about the first layout](https://github.com/GromCaptain/alignment-at-home/pull/104#issuecomment-7691248050) | 5 | 5 |
| Occupancy by ordinary work at a slot designated before designing the rule | 5 | 5 |
| Occupancy at any one slot, same question in both histories | 4 | 5 |
| Occupancy at one privately chosen slot, choice of question protected too | 4 | 4 |
| [Entire ordinary layout](sequential.md) | 4 | 4 |
| [Can I book this slot?](availability.md) One question, responses feasible on the compared histories | 2 | 3 |
| [One bookability question](availability.md#which-other-bookings-must-the-strategy-handle), responses feasible for every hidden first booking | 4 | 4 |
| Two bookability questions, responses feasible for every hidden first booking | 2 | 3 |

This distinction matters to a promise made on refusal of advice. If the member is entitled to ask whether a choice can actually be exercised, substituting an occupancy report changes that promise. These counts give no authority to restrict information. They also do not say whether retaining the old menu or serving additional people matters more.

## What is protected?

Start with $m$ jobs in known homes $O$. Receive the first claim $a$, honor it, and display the ordinary positions $X$ to the observer. The second person receives the specified signal and makes claim $b$. Honor both, displaying the ordinary positions $Y$. The observer sees $(X,Y)$. Each layout uses $m$ distinct slots. The cost is at least $|X\setminus O|+|Y\setminus X|$ and is attained by keeping jobs on each intersection. Use a fixed order to assign movers. There is no separate signal about the reason for a move.

Compare either two first claims with the second strategy fixed, or two second strategies with the first claim fixed. Require feasibility in each history where a strategy is used. A second strategy specifies a request for each possible answer. It can ignore the signal. The observer knows both candidate histories. No observer gets any other data, such as a log of queries. Independent private randomization by members is covered by mixing deterministic strategies.

For an occupancy question the answer is the indicator that $q$ belongs to $X$. A separate service can read $X$ and give the answer. The allocator learns only $a$ and later $b$, and cannot anticipate the second strategy. Three versions differ in the order of choices.

1. **Designated.** Fix $q$ in advance. The allocator may use a rule tailored to that slot.
2. **Any common question.** A single allocation rule must work for every $q$. It receives no indication of $q$. Compare two ways of responding to the same question. A signal always about the same named slot across histories fits this comparison.
3. **Private choice.** The two second strategies being compared may ask about different slots. Neither the question nor its answer appears in the observer's transcript.

All three include the fixed requests from the [no-information comparison](https://github.com/GromCaptain/alignment-at-home/pull/104#issuecomment-7691248050), ruling out six jobs even with unlimited moves. The four-job rule for [full observation](sequential.md#a-rule-attaining-both-bounds) works for every occupancy question because the answer is a function of $X$. The [bookability answer](availability.md) depends on $a$ itself. This is why its row can have a smaller capacity than full observation of $X$.

## Why the old rule fails

Label the five homes 0 through 4 and the eleven outside slots 5 through 15. Use the [prior fixed-request rule](https://github.com/GromCaptain/alignment-at-home/pull/104#issuecomment-7691248050). Let the first member claim 1. Ask about 0. One second strategy requests 5 regardless. The other requests 0 if occupied and 2 otherwise.

The two histories have overlap $2/11$ on layouts showing 0 occupied and $5/22$ on the rest, counting the probability of each branch. The observer can compute the branch from $X$. TV is $1-2/11-5/22=13/22$. Testing each pair of requests fixed in advance missed this possibility. The failure concerns that particular rule. A different rule for this same question succeeds.

## How to read the constructions

The integer tables in [signals.py](signals.py) are sampling weights. Divide each row by its own sum. All subset choices within the specified groups are independent and uniform. A question outside the illustrated labels is handled by permuting slots within the home and outside groups.

**Designated slot.** Use two home slots and three outside slots for $X$, avoiding $a$. Use the `HOME` table for $q=0$ or `OUTSIDE` for $q=5$.

* The first character of the row key is the answer, 0 or 1. For the next character, when $q$ is a home use H for a first claim on any home and D otherwise. When $q$ is outside, use Q for a first claim on $q$, D for another outside claim and H otherwise. This includes no first request.
* Append Q+ if the second claim takes $q$ from $X$, H+ for another home in $X$, D+ for another outside slot in $X$, Q for $q$ off $X$, and u otherwise, including no second request.
* Each four-digit option specifies how many slots $Y$ uses from the homes in $X$, the outside slots in $X$, the outside slots off $X$, and the singleton $q$, respectively. Remove $q$ from the first three groups. Exclude both claims everywhere.

For example, with $q=0$, $a=1$, $0\in X$ and $b=0$, the key is `1HQ+`. The weights 31 and 13 choose between keeping one home and two outside slots or keeping three outside slots. Add two new outside slots in either case. Every row costs at most two further moves. The worst TV is exactly 1/2 for either designated slot type.

**Any common question.** Use the `SIX` table, which never uses $q$. Classify a claim as D for an outside slot and H otherwise, including absence. Choose three first moves with probability $246/423$ for H or $304/423$ for D, and four otherwise. For $s$ moves choose $5-s$ homes and $s$ outside slots avoiding $a$.

The row key is the first class, $s$, the second class and a trailing + only when $b\in X$. The four digits now give counts from homes in $X$, outside slots in $X$, homes off $X$ and outside slots off $X$. Exclude both claims. With three first moves up to three further moves are possible. With four first moves only two are possible. The worst TV over all common questions is $78861918061/157740189750$, strictly below 1/2. This table establishes feasibility. The [lower bound](question.md#why-five-moves-fail) shows that the sixth move is necessary.

## How to check the tables

I searched for mixtures by linear programming. With first-layout classes fixed, joint output probabilities are linear in the masses for the class and continuation. Bound a common mass by each of the two probabilities, sum for each answer and require the sum of the worst branch overlaps to be large enough. I converted candidate rows to integer weights and tested the resulting policies directly. Feasibility relies only on the supplied tables and the finite calculation.

For each fixed comparison, enumerate all common first layouts. At a given move count, layouts with the same three membership flags for the queried slot and the two second claims are equivalent by relabeling within the home and outside groups while fixing every named slot. For one representative, enumerate the actual second layouts and sum the smaller **joint** probabilities, including the first-layout factors. Multiply by the number of such first layouts.

Minimize this overlap separately for each answer. For a first-claim comparison choose a common second response on each branch. For a second-strategy comparison choose a pair of responses. Only then add the two overlaps. This order allows different responses on the two branches. Testing first claims needs eight types of pairs up to permutations fixing $q$, including absence. Testing second strategies needs four types of fixed first claim. On each branch identical second responses in the latter test have maximal overlap and can be omitted.

[Run the checks](README.md#replay) with assertions enabled. Both designated cases and both query types for the six-move rule are included. The old rule gives worst distances $13/22$ and $74687/126000$ for a home and an outside question respectively.

For related settings see [Jain et al. on adaptively selected inputs](https://proceedings.mlr.press/v202/jain23b.html) and [Hsu et al. on private matching and allocation](https://arxiv.org/abs/1311.2828). Here the decision is whether to admit another job under a specified pairwise TV cap, with exact fulfillment of the protected requests. The counts apply to this fictional contract.
