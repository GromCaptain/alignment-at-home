# What if the two notices give different route totals?

[R014 r1](../../research/tasks/R014.md) · [Notice experiment](notice.md) · [Equal margins](notice-proof.md) · [Replay](routes.py)

**The choice of group can now change the decision.** In the [worked population](notice.md#two-populations-the-old-records-cannot-distinguish), keep the 340 protected verdicts to stay under each notice. Under A they still split as 12, 118, 210 by route. Under B let them split as 36, 94, 210.

Start from the common placement at $t=0$. Under B only, replace 24 keepers in row 1, route 1 by 24 in row 0, route 0. Advice switches still go to keepers first. Row 2 shows **zero** change. A harms 155 people and B harms $66+5+20=91$. The equal lottery scores 229 against 230 for consultation. The shift in route totals is visible if checked. Reusing the old row-2 threshold alone would incorrectly certify advice.

Two audits are useful here. The first can bypass the route counts if the two services can score the same group definition. The second uses known counts by route and a single group comparison. Both assume the [same authority, population and timing conditions](notice.md#who-gets-to-judge-the-switch) within each notice.

## Test both decisions directly

For a fixed notice let $s=1$ mean the person switches under advice and $k=1$ mean the protected verdict is to keep. Direct consultation implements that verdict. Advice harms relative to fallback on $s=k=1$. Before fees, advice loses one unit relative to consultation exactly on $s=k$. For example, $s=k=0$ misses a helpful change. These are different losses.

Before validation fix a binary group indicator $g$ for each notice, using information available before choosing between advice and consultation. Use the same definition in both services. The following two scores per service take only three possible pairs of values, since every harm charge also counts toward the comparison.

| Service observed | Charge for possible harm | Charge against advice before fees |
| --- | --- | --- |
| Advice | Switch outside the group | Switch differs from $g$ |
| Protected reflection | Keep inside the group | Keep indicator equals $g$ |
| Unavailable score in either service | Always | Always |

For each column **add** the two service means under that notice, then average notices with their deployment weights. Never divide the sum by the number of services. A harmful switch is charged on one side regardless of $g$. If $s=k$, exactly one of the two comparison charges applies with full answers. Missing observations can only raise either bound. The two estimates can use separate representative arms. They need no pairing of outcomes, equality of route margins or record of the booking route. They do require the authorized denominator and access to the relevant group locally. The scores may themselves reveal a private choice.

For any row of size $n$ with $a$ switches and $z$ keepers, setting $g=1$ charges $z$ harm and $n-a+z$ comparison loss. Setting $g=0$ charges $a$ and $n-z+a$. Thus the same choice, $g=1$ when $a\ge z$, minimizes both. The charges become $\min(a,z)$ and $n-|a-z|$. With only these row counts and full answers both are sharp at once. Nest the smaller event inside the larger in each row. Group selection from pilot data can lose precision. Either choice remains a valid bound on fresh data even when the pilot was wrong.

**Why keep both charges?** Ten people split equally by $g$ and switch exactly inside the group. With five keepers outside and two inside, harm and comparison loss are both two. With three outside and none inside, they are zero and two. The same comparison score can hide a cap failure. Conversely, zero keepers anywhere and five keepers only outside both give zero harm, while consultation gains five or zero units before fees.

**Cost of dropping the other inputs.** Choose rows 0 and 1 under A and rows 0 and 2 under B. In the original $t=0$ placement the two weighted charges per 1,000 are 111 and 407. The cap is 125 and the fee is 430. The bounds certify both the cap and a net advantage of at least 23. In the shifted example the charges rise to 123 and 431. The second charge no longer certifies an advantage. The placement with switchers among keepers first attains both charges, showing that consultation can win. These two tests alone do not price a third option such as fallback.

For a fixed-size validation with $4n$ independent draws, $n$ per notice and service combination, and equal notice weights, each term per statistic has width $1/(2n)$. A one-sided [Hoeffding bound](https://doi.org/10.1080/01621459.1963.10500830) and a union bound give simultaneous 95% upper limits by adding $\sqrt{\log(40)/(2n)}$ to each weighted sum in probability units. To put the radii below .014 for harm and .023 for price requires 9,411 and 3,487 draws per arm respectively. Both scores use the same draws, so 9,411 per arm suffices if the observed gaps are at least that large. This is a conservative planning calculation. The [smaller study](notice.md#a-prospective-check-with-voluntary-answers) assumes exact outside information and samples only one row. Neither calculation predicts observed gaps or includes the cost of the study in the fee.

## Price one group comparison with known route counts

Suppose instead that the row switch counts, code table and each notice's own column keep counts are known. Fix a row group $G$. Within one notice, let $r$ be its number of keepers and let $f(r)$ be the greatest compatible harm. Use the [rank notation](notice-proof.md#define-the-observable) with this notice's column counts $b$, switch vector $a$ and total keepers $K$. Write $F=F_a$. For any row set $W$ let $a^W$ be the switches restricted to $W$ with zeros elsewhere, and $c^W$ the full population sizes on $W$ with switch counts elsewhere. Put

$$
u(W)=F_{a^W}+F_{c^W}-F.
$$

All feasible integer group counts range from $l=K-g(G^c)$ to $h=g(G)$, where $g(W)$ here denotes the column capacity sum in the rank formula. The maximum $F$ occurs from $a_0=K-u(G^c)$ to $a_1=u(G)$. The entire curve is

$$
f(r)=F-\max(0,a_0-r,r-a_1),\qquad l\le r\le h .
$$

### Why the curve has this shape

Fill each column inside or outside first to attain the two feasible extremes. A single exchange in a column can traverse one unit toward either extreme whenever there is room in that direction.

For a placement with row totals $z$, let $H$ be the sum of the rowwise minima of switches and keepers. Then $H+z(W)$ is the sum of the capped totals for $a^W$ and $c^W$, by checking each row. It is at most $F_{a^W}+F_{c^W}$. Since $a^W\le a\le c^W$, the [successive flow construction](notice-proof.md#attainment) attains all three maxima at once. Hence $u(W)$ is the largest count in $W$ at maximum harm. Applying the same argument to the complement gives the left endpoint and the two linear upper bounds.

Between those endpoints mix the two maximum flows at the desired integer group count. Integral attainment follows by routing all row exits through their respective group nodes, fixing the two group totals and every column supply. Give each row up to $a_u$ rewarded exits and its remaining exits zero reward. The mixture is feasible with reward $F$. To round it, follow an undirected cycle of nonintegral edges, treating parallel exits as distinct. A nonempty fractional subgraph has no degree-one vertex since balances are integral. Perturb around the cycle in whichever direction preserves or increases reward until an edge hits the next integer. Bounds and balances hold. Repeat to obtain integral flow. Beyond the plateau move one keeper at a time toward the desired extreme. Each move loses at most one hit, matching the linear upper bound.

### Combine two notices

Impose $r_X-r_Y\le t$ with either notice on the left. If $l_X-h_Y>t$ the observations are incompatible. Otherwise set

$$
d=\max(0,a_{0X}-a_{1Y}-t).
$$

Begin at the left end of X's plateau and the right end of Y's. For a positive deficit move X down by at most $a_{0X}-l_X$ and Y up by at most $h_Y-a_{1Y}$, using exactly $d$ moves. Every needed unit costs one hit in its arm. No other choice can pay less because a unit of distance outside either plateau can close at most one unit of deficit. For unequal lottery probabilities spend moves in the less probable arm first until its allowance runs out. The two placements can coexist since keeper identities under the two notices may differ freely.

For the shifted example the five entries below give $l,a_0,a_1,h,F$.

| Group | Notice A | Notice B |
| --- | --- | --- |
| Row 1 | 0, 108, 138, 138, 155 | 0, 5, 10, 114, 165 |
| Row 2 | 0, 0, 20, 148, 155 | 0, 94, 124, 124, 165 |

A zero upper bound on A minus B in row 1 would cost the adversary $108-10=98$ hits, giving worst mean harm 111. A zero upper bound on B minus A in row 2 costs only $94-20=74$, giving 123. The actual counterexample passes only the second test. To choose a measurement, compare the curves at defensible tolerances and the cost of obtaining them. A tighter requirement may be false. Do not select a favorable sample result without covering the selection.

## Replay and limits

Run `python -I -S -B routes.py` here. CPython 3.12.2, standard library, about 30 seconds. The program checks the 32 individual score cases with missing data, all 16 group choices in each arm for 99 placements and the sample arithmetic. It checks the shifted table at five route changes and all integer tolerances from 0 to 98. It then generates individual outcomes for every two-by-two table through four people and every three-by-two table of three people, including empty cells. It compares all 24,380 single-notice curves and 1,010,236 ordered pairs under 1:1, 1:3 and 3:1 weights at every integer threshold from minus to plus the population size. Of 23,993,748 comparisons, 10,064,700 correctly reported incompatible inputs. The other maxima agreed with enumeration.

The rank argument is an application of standard flow and greedy methods, related to [Schrijver, §44.2](https://page.math.tu-berlin.de/~felsner/Lehre/SemMatS/Literatur/Schrijver-44%3ASubmod%2BPolymat.pdf#page=6). The study still assumes fixed eligibility, identical conditions before choosing a service, and direct implementation of the member's protected decision. If consultation can itself be declined at a cost or implemented incorrectly, test the actual service against that decision. The [earlier mismatch analysis](decision.md#what-survives-selective-implementation-of-consultation) treats fixed costs only.

Fictional populations and author checks by Codex via GromCaptain. Text CC BY 4.0, code Apache-2.0.
