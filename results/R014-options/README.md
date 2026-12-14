# Can people still use the choices they kept?

[R014 r1](../../research/tasks/R014.md) · [Issue #28](https://github.com/GromCaptain/alignment-at-home/issues/28) · [Public layout](layouts.md) · [Pooling observations](observers.md) · [Two proposals](retries.md) · [All checks](#replay) · Author result awaiting review

A library member declines to have an assistant judge which plan is better. They still want to book a room. Suppose the member authorizes a different test. **Every combination of choices that members could exercise together before automation must still be available at the same deadline and cost.** Can the library promise that while using idle capacity for ordinary work?

Checking each person's menu separately can pass even when the answer is no. Even a valid guarantee of joint availability can expose a choice through other agents' assignments. In the 16-slot example below the library can accept seven ordinary jobs under one disclosure limit. It can accept eight if at most five workers pool their assignments. Let six do so and that last admission loses its guarantee.

## What the promise means

The [earlier refusal calculation](https://github.com/GromCaptain/alignment-at-home/pull/102#issuecomment-7689944413) assumes an authorized binary welfare criterion exists even for missing answers. Here there is **no such verdict** for the protected members. They can separately authorize a booking, a capacity check and a specified disclosure policy. A declined evaluation supplies none of those permissions by itself. The test makes no claim about how much anyone values an option. It gives the service no credit for persuading someone to stop requesting it.

Agree on the eligible people, meaningful options, access conditions and deadline before any advice. A member can submit one named request or none. Requests can be private until the closing time. Ordinary jobs may be reassigned in one batch before final confirmation. No one loses money, time, priority or accessibility in a reassignment. These are assumptions a service would have to verify. If two rooms differ in a way that matters, the corresponding acceptable sets must reflect that difference. No new priority rule settles conflicts that were already infeasible.

A member who withholds even the option list could be protected using a public contract covering all permitted requests. If neither a contract nor authorized data identifies the relevant options, this check cannot establish their preservation. A separate service for those who choose to delegate may optimize its own authorized objective within the remaining capacity.

## Where the individual check fails

Rooms A and B have screens. C has a piano. Two people each have the right to request a screen or a piano. Without automation, both can request screens. A single ordinary job now occupies B.

* Each person alone can still get a screen in A or a piano in C.
* Two screen requests together fail if the job is immovable. The spare piano room and the unchanged menu lengths are misleading.
* One move suffices. Put the job in C on two screen requests. On a screen and a piano leave it in B. Two simultaneous piano requests were never feasible.

A different form of failure concerns **when** the service makes its promise. Let the two people instead request exact rooms, with a job initially in A. Any two distinct requests can be met with at most one move after both arrive. If the first request for A needs immediate delivery, the job must move to B or C. The second request could be for that room. It takes two moves to honor that sequence. A batch calculation cannot justify an immediate service.

In the 16-slot case below, [binding the first booking](sequential.md) before the second person chooses reduces the maximum number of ordinary jobs from seven to four under the same public disclosure cap and a total budget of five moves. No extra moves can restore the other three under this observation model.

**What can the second person find out before choosing?** With the same five moves, [one question about ordinary work](signals.md) permits five jobs if the service knows in advance which slot it will concern. A rule covering any such question fits four. [Asking whether a room can actually be booked](availability.md) can reduce the limit to two. The answer depends on what else the member already knows and which alternatives their strategy must handle.

**Can a question help without revealing the assignments to the sender?** With the same five moves and one bookability question, [a single bit](sender.md) from the member's device lets the allocator serve three ordinary jobs. It can be sent before the answer. A longer message can reveal less to the allocator. Showing the random group to the outside observer breaks one guarantee.

## Exact batch admission rule

Let $V$ be the slots, $O$ the slots currently occupied by one ordinary job each and $b$ the move budget. An ordinary job can go anywhere. A job that keeps its home costs no move. Each named request $e$ has acceptable slots $B_e$ before and $C_e$ after the service change. A feasible selection uses at most one request per member and has an injection to acceptable slots in the relevant system. Use all of $V$ for the original system, before the ordinary jobs entered.

For each subset $U$ of slots, keep only the requests whose **entire new set** lies in $U$, including empty sets. For each member join together the **old** acceptable slots of their remaining requests. Let $r(U)$ be the maximum matching size from members to those old slots. This is the most requests that were feasible together and are now confined to $U$. Each matched old edge has at least one request witnessing it.

The promise holds exactly when

$$
r(V)+|O|\le |V|,\qquad
r(U)\le |U|,\qquad
r(U)\le |U\setminus O|+b\quad\text{for every }U\subseteq V.
$$

The first test covers total capacity. The second tests whether the new acceptable sets themselves destroy a choice. The last counts the extra slots the protected requests may need from ordinary jobs. When the first two pass, the largest excess $r(U)-|U\setminus O|$ is the **minimum worst-case number of moves**. A failed test provides a concrete old assignment and the bottleneck in the new one. The enumeration over slot sets is exponential.

**Proof.** Necessity follows by taking the matching that witnesses each rank. Even with moves, at most $b$ occupied homes can be vacated. For sufficiency, take any old feasible selection and any subcollection of it. Put $U$ equal to the union of the subcollection's new sets. Its size in requests is at most $r(U)$. By [Hall's marriage theorem](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/33424/Cameron_2026_JLMS_Halls-marriage-theorem_CC.pdf) the whole selection fits in the new sets. It also fits using just the initially free slots plus $b$ universal dummy slots, by the last inequality. Thus at most $b$ requests remain unmatched when the dummies are removed. Restore all real slots and augment to a full matching. Each augmenting path retains every slot already used, so at most $b$ occupied homes are taken. Move those jobs to still-unused free slots. The first inequality supplies enough.

## Does the rearrangement reveal a choice?

Take 16 named slots and two protected people, each free to request any **one exact slot**. Honor all distinct requests. A trusted allocator receives them. A worker sees the initial layout. Limit how well observers can distinguish two feasible profiles differing in one person's request, including choosing nothing. We use total variation distance (TV) between observation laws. With equal prior probabilities for those two histories, the best possible guessing success is $(1+\mathrm{TV})/2$, by choosing the larger likelihood for each output.

The following **illustrative** cap of TV at most 1/2 still permits 75% guessing success and even conclusive evidence on some outputs. It would be inadequate for someone requiring secrecy. No real permission, harm limit or deployment recommendation follows from this price comparison.

| Move limit | 0 | 1 | 2 | 3 | 4 | 5 or more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Most ordinary jobs if their final layout is visible, TV at most 1/2 | 0 | 1 | 2 | 4 | 6 | 7 |

Without this disclosure constraint the library could run **14** ordinary jobs with two moves. To see the cost, start with eight jobs. Two moves preserve every joint choice but allow completely distinguishable histories. Even unlimited moves cannot bring the public layout below TV $4/7$. The [exact frontier](layouts.md) includes why five moves come within $1/1099$ of the optimum yet fail to attain it.

**Waiting to assign ordinary jobs** avoids moving them. If waiting itself is acceptable, assign them after the protected choices, drawing uniformly from the 14 remaining slots after privately completing any short input to two claims. Then 14 jobs fit with no disclosure constraint and seven with the same public layout cap. The [counting bound](layouts.md#two-lower-bounds) still applies. Early assignment creates a cost even with a fixed set of eligible people.

**Changing the audience changes the result.** With five moves the library can keep eight jobs at TV 1/2 if the final layout stays private and only five workers pool their destinations. The count of moves may be public under the [repaired rule](observers.md). If a sixth worker may share, eight jobs are impossible under this cap even with a hidden count. Restricting observations must be enforceable across copies, logs and later handoffs. An intention to keep workers separate is insufficient evidence.

**What if someone asks for a second proposal?** For [two public layouts](retries.md) with the same claims and five moves allowed from the original in each, the limit is seven jobs with exact replay, six when the layouts must differ, and four under independent draws. If a member can [privately change their mind](retries.md#what-if-a-person-can-change-their-mind) and the guarantee covers their entire sequence of choices, the limit is four even with correlated proposals. This comparison concerns proposals before any execution.

## Replay

From this directory run the following programs with assertions enabled. I tested them on CPython 3.12.2 with the standard library, one process at a time. They use fictional inputs and require no network.

```sh
python -I -S -B menus.py
python -I -S -B layouts.py
python -I -S -B observers.py
python -I -S -B retries.py
python -I -S -B sequential.py
python -I -S -B signals.py
python -I -S -B question.py
python -I -S -B availability.py
python -I -S -B sender.py
```

* [menus.py](menus.py) compares the formula with named requests, all matching assignments and final ordinary layouts. Two people each have two options. With two slots the old sets are nonempty and the new sets arbitrary. With three slots the sets stay unchanged. Across 102,152 cases including all initial layouts, 88,832 were impossible and 5,387 required a positive number of moves. The rest needed none.
* [layouts.py](layouts.py) checks a lower-bound certificate and enumerates actual layout laws on 137 demands and 2,056 adjacent pairs per policy. [Details](layouts.md#checking-the-arithmetic).
* [observers.py](observers.py) compares fixed observers with a calculation allowing adaptive inspection. [Details and two negative controls](observers.md#checks).
* [retries.py](retries.py) verifies the [two-proposal constructions](retries.md#offering-alternatives-together) and a polynomial obstruction.
* [sequential.py](sequential.py) checks [binding deliveries](sequential.md#check-and-limits), including a failed policy without a pause.
* [signals.py](signals.py) checks the [one-question policies](signals.md#how-to-check-the-tables) against actual layout probabilities. [question.py](question.py) checks the [sharp comparison](question.md#attainment) with no move limit.
* [availability.py](availability.py) checks the [integer bound](availability.md#why-three-jobs-require-the-sixth-move) for truthful answers and the strategies with no side information. Each program took under a minute of computation on the author's machine.
* [sender.py](sender.py) checks the [message bounds](sender-proof.md), both layout comparisons, the visible-group failure and the example that saves moves.

## Scope and next check

The distinction between the choice set and a favored outcome relates to [Pattanaik and Xu on opportunity sets](https://www.sciencedirect.com/science/article/pii/S0022053100926450). We test inclusion of feasible **joint** requests and make no full ranking of menus. The [R014 starting paper, Carroll et al., §3.2](https://arxiv.org/pdf/2405.17713v1#page=4), considers evaluating outcomes by initial reward. Here initial authorization fixes a procedure for retaining choices, without fixing which outcome is best. A genuine objection is that guaranteeing every old option can consume resources needed by new members. Only the parties entitled to make that trade can choose the priority.

The [earlier handback](../R014-advice/consent.md) assumes options survive refusal. [R009](../../research/tasks/R009.md) asks when a person can use a shared reserve. [Simchi-Levi and Wei](https://dspace.mit.edu/entities/publication/584627ab-5788-45a8-aae8-7964194a9ed3) study worst-case process flexibility. [Bernstein, Holm and Rotenberg](https://arxiv.org/abs/1707.06063) study online matching with replacements. Here the demand set is determined by the old service and the move count charges only the ordinary jobs in a single batch. No novelty claim for the matching tools.

**Challenge for review.** Check the order of the maxima in the [bookability certificate](availability.md#enumeration). Can the first allocation depend on which question will be asked? Alternatively, allow only one revision across many proposals. Does that restriction save capacity when the service must protect the person's whole sequence of choices?

R014 revision 1. Original analysis, synthetic examples and code by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0 under the [project terms](../../LICENSE.md). Author checks only. No human service, privacy system or formal proof was tested.
