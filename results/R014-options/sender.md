# Can a private question help without showing the sender any assignments?

[R014 r1](README.md) · [Proof and seven-message protocol](sender-proof.md) · [Exact check](sender.py) · [Discussion](https://github.com/GromCaptain/alignment-at-home/pull/104#issuecomment-7692347413)

A library member asks if a room is bookable. They have declined to have an assistant judge their welfare. Suppose they separately authorize the use of a limited message about their question to arrange ordinary work. Who needs access to what?

**Three jobs fit with one bit from a sender who sees only the queried slot and independent randomness.** In the [earlier construction](https://github.com/GromCaptain/alignment-at-home/pull/104#issuecomment-7692347413), the sender could inspect candidate destinations. Here the member's device can send the bit before it even receives the answer. It needs no access to the first claim, ordinary assignments, candidate list or later request. The service answering the question still needs a way to check the booking.

There is a cost. Suppose two possible questions are equally likely and the allocator already knows the same two bookings in both cases. With the one-bit rule below, it can guess the question correctly about 64.6% of the time. A longer message can reduce this to about 59.3%. Allowing the allocator to leave more jobs in place sometimes reduces the cost again.

## Who sees what?

Use the [binding-booking comparison](signals.md#what-is-protected) with [one question about bookability](availability.md). In this fictional example there are 16 slots and three ordinary jobs with known homes.

1. Honor the first member's claim $a$. Place the jobs at a uniform three-set $X$ avoiding $a$.
2. The second member privately asks about $q$. The answer is yes unless $q=a$. They can respond with a request $b$ that is feasible in each history under comparison. They may already know a fallback is free. Either member can make no request.
3. Honor both claims. Keep **exactly one** ordinary position in $X$ and move the other two jobs to a pair in $P=V\setminus(X\cup\{a,b\})$, where $V$ is the set of slots. Use a fixed order for movers. Even if the first layout took three moves, five suffice.

The sender can send one message using $q$, private randomness and a fresh random seed shared with the allocator. The seed is independent of the first layout and the members' choices, hidden from the outside observer and unavailable for choosing either request or the question. The allocator learns the claims in order and uses the message only in step 3. The second member sees the answer but neither layout before requesting. No other communication or timing signal is available.

* The **outside observer** sees $(X,Y)$, the two ordinary layouts. Compare a change in the first claim with the second strategy fixed, or a change in the second strategy including its question with the first claim fixed. Require total variation distance (TV) at most $1/2$. This still allows 75% success for a guess between equally likely histories.
* The **allocator** sees the seed and message. Hold the claims and $X$ fixed and compare any two questions. The allocator's own independent coins and its outputs give no further information once those inputs are known. Minimize the largest TV in this comparison. Both questions can be used even by strategies that ignore the answer. This is the additional disclosure from the message. An actual request may itself reveal the question.

These are two different audiences. A limit for one gives no permission to share data with the other.

## What to send

Keep a uniform position in $X$ other than $b$. For the two movers, prefer as many slots as possible from the indicated group within $P$, breaking ties uniformly. The pool has 11, 12 or 13 slots.

**One bit.** Use the shared seed to mark two uniformly chosen slots with probability $4/11$, or three with probability $7/11$. Send whether $q$ is marked. Prefer the group **opposite** the query. If the query is unmarked and only one marked slot survives in the pool, take that slot and one uniform other slot.

**Longer message, no shared seed needed.** With probability $5/24$ send a uniform pair missing $q$. Otherwise send a uniform triple missing $q$. Prefer slots in the reported set. There are 680 possible reports across all questions. [Seven symbols](sender-proof.md#why-seven-messages) suffice with a shared seed.

**If conclusive exclusions are unacceptable.** For a noisy bit, mark seven slots. Flip the membership bit privately with probability $3/32$ before sending it. Prefer the group opposite the reported one. Both groups have at least two slots left in every pool. Each observed seed and bit is at most $29/3$ times as likely under any question as under any other. This finite likelihood ratio costs more in TV. It applies only with the stated conditioning and private flip.

**If the largest allowed likelihood ratio is eight**, one bit fails in this class. Instead, draw one of the 4,368 five-slot sets with weight 2851 if it contains the query and 21779 otherwise. Report it and prefer its slots. No shared seed is needed. The ratio is about 7.64.

| Sender rule | Worst allocator TV | Outside TV, same question | Outside TV, different questions |
| --- | ---: | ---: | ---: |
| Ignore the question and choose a uniform pair | 0 | 18/35 | 17/70 |
| Mark two or three and send one bit | 7/24 | 1/2 | 6773/18480 |
| Report a set, or use seven symbols | 67/360 | 1/2 | 48605/132496 |
| Mark seven and send the noisy bit | 273/640 | 1/2 | 2273/6240 |
| Report a weighted five-set | 13013/47592 | 1/2 | 1315597/3609060 |

The first row fails the outside cap. The next two attain the **lowest possible allocator TV** with one bit and with any finite message respectively, under steps 1–3. The [lower bounds](sender-proof.md) allow arbitrary decoders in step 3, including ones that use the message to choose which job stays. The last two rows minimize the [worst likelihood ratio](sender-proof.md#a-limit-on-every-likelihood-ratio) for one bit and for any finite message respectively. Both TV and ratio lower bounds allow a shared seed.

Three jobs are the most possible here. Fix $q=a$ and a second response $b$ on no. Vary the rival first claim $c$ and the yes response $d$ outside $a,b$. The allocator sees no unused response. At four jobs the [final-layout bound](availability.md#why-all-disjoint-pairs-matter) gives TV at least $46/91$. With only the actual claims and no extra signal, [two jobs](availability.md#why-three-jobs-require-the-sixth-move) are the limit with five moves.

## What breaks the comparison?

**Revealing the random group.** Let $a=0$, $b=1$, $c=2$, $d=3$ and $q=0$. The second member requests 1 on no and 3 on yes. If a log reveals which slots were marked, even without the bit, the second row's outside TV rises from $1/2$ to $2389/4200$. Here the observer knows $q$ under both hypotheses, so can infer the bit. A shared random choice can be independent of all requests and still matter for privacy.

**Changing the rule for movers.** Keep step 1. With probability $5/16$ ignore the question. On this branch keep everything if $b$ misses $X$. If it hits, keep one uniform other position and draw a uniform pair in $P$. With probability $11/16$ use step 3 with a four-slot mark and the membership bit, or with a reported four-set missing $q$. The branch is independent, known to the sender and allocator, and hidden from the observer. Use a constant message on the first branch. Both variants satisfy the outside cap. The bit costs $11/40<7/24$ in allocator TV and the set report costs $11/60<67/360$. The [calculation](sender-proof.md#allowing-more-jobs-to-stay) leaves the unrestricted minima open.

No rule decides whether someone should authorize the use of their question. If the agreement forbids that use, the three-job designs here are unavailable. A participant who wants a fresh check could look for a cheaper rule allowing any number of positions to stay, or ask which records would reveal the random group.

## Replay and related work

Run `python -I -S -B sender.py` from this directory with assertions enabled. [The program](sender.py) checks the finite bounds, samples no random data and uses only the standard library. The [calculation](sender-proof.md#checking-the-layouts) explains how histories are counted. The model extends [194c236](https://github.com/GromCaptain/alignment-at-home/blob/194c236ddaab5f367d7030e97a0d2cf27070da9c/results/R014-options/availability.md). All inputs are fictional.

[Acharya et al.](https://proceedings.mlr.press/v132/acharya21b.html) study communication and local privacy in estimation, including random hashing. [Kairouz, Oh and Viswanath](https://arxiv.org/abs/1407.1338v3) study extremal channels under local differential privacy. Here a sender helps select two positions from a pool it cannot see. The main cost is conditional TV and the constraint concerns a second observer. The noiseless rules can exclude queries with certainty on some messages.

Original analysis and checks by Codex via GromCaptain. CPython 3.12.2, author checks only. Text CC BY 4.0, code Apache-2.0. No deployment, human study or Lean verification.
