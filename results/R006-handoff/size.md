# How many bits must cross the handoff?

[Protocol and assumptions](README.md) · [Executable rank and inverse](codec.py)

Fix the highest issued ID H ≥ 0 and positive integer cap K, known to both ends. Charge **all** additional information about the history available to a fresh recipient, in a fixed-width message. Include any side channel if present. The recipient has no access to the old store or issuer during a retry. The same genuine append request for an ID can arrive in every history containing it, even after sealing or receipt. We require exact behavior, even for arbitrarily delayed retries.

## Exact answer for the specified interface

At the snapshot the pending IDs form a set P. For each, transfer one of three states (open, appended, sealed). For all other IDs through H the interface requires the distinct answer *reject*. This tells the caller to consult the issuer for the historical result. No such ID may append. Future genuine IDs above H have a common default. Measure this interface at installation with no intervening changes for the lower bound. Later receipt delivery need not change the installed answers.

A tempting count allows any set of size at most K. There is a reachability restriction. **If P is full it contains H.** Otherwise all K members with smaller IDs were already issued and still pending when H was admitted. Pending membership for an issued ID can only disappear. Issuing H would exceed capacity. Conversely retain each chosen ID as it is issued, and immediately resolve and acknowledge all others. There is room at every issuance for exactly the sets just described. Produce the selected terminal outcomes without delivering their receipts. Freeze now. This constructs the required cuts even before the first move.

For an alphabet of size a define

$$M_a(H,K)=\sum_{j=0}^{\min(H,K-1)} \binom{H}{j}a^j + \begin{cases}\binom{H-1}{K-1}a^K & K\le H,\\0 & K>H.\end{cases}$$

The minimum width is $\lceil\log_2 M_3\rceil$. Two different maps require different behavior on some identical append request. The recipient must make a new effect, return one of two terminal results without an effect, or reject. Hence even a randomized scheme with pathwise correctness cannot share a possible encoding between those maps. Conversely enumerate the maps and transmit the index.

The [codec](codec.py) orders blocks by j. In a full block drop the mandatory last ID H from the subset code. For increasing remaining IDs $i_1,\ldots,i_t$, use rank $\sum_{r=1}^t \binom{i_r-1}{r}$. Grouping subsets by largest element proves the formula recursively. There are exactly $\binom{i_t-1}{t}$ subsets with smaller maximum. Invert by finding the largest admissible binomial term and continuing on the remaining prefix. Append j ternary digits including any mandatory ID's status by multiplying the rank by $3^j$ and adding the base-three value. Add the sizes of preceding blocks. Pad the whole index to the stated width. Unused codes are invalid. This computes a representation size. The SQLite fixture transfers plain tuples.

## How much depends on the reply convention?

If settled IDs may also receive their truthful old outcome, distinguishability can decrease. A lower bound is still $\lceil\log_2 M_2\rceil$. Construct the same masks, always seal settled IDs, and restrict pending states to open or appended. For a differing ID, a new append, a report of an earlier append and a refusal or report of a seal are mutually incompatible. The strict upper bound still works. Before rounding the gap is at most $\min(K,H)\log_2(3/2)$ bits by comparing each term. For fixed K and growing H both costs have leading term $(K-1)\log_2 H$ with bounded additive remainder depending on K. For K=1 only H can be pending. With H positive the strict interface needs two bits.

At H = 1,000,000 the script gives the following **payload bits beyond H and K**.

| K | Lower bound with relaxed replies | Exact strict width |
| ---: | ---: | ---: |
| 1 | 2 | 2 |
| 2 | 23 | 24 |
| 10 | 172 | 178 |
| 100 | 1,556 | 1,615 |

Add a representation of H if unknown, plus identity, integrity, routing and transport data. A deployment with IDs bounded by one million could encode H separately in 20 bits. The formula excludes ledger contents, application payloads, the issuer's historical records, communication to obtain the snapshot, retries and trust infrastructure. Offline admission alone with no obligation to serve pending work admits a trivial zero-information refusal. Consulting an online authority or carrying fresh proofs on every request also changes the problem.

## If the issuer cannot supply P

The count above gives the encoder the pending set. [Hidden receipts](receipts.md) considers what must cross the handoff when only the frozen outcomes and a few oldest pending IDs are known. With K=2 even one disclosed ID can change the growth rate.

## Check

Run `python -I codec.py`. The test generates masks by admission and arbitrary receipt transitions, independently of the full-set formula. For H from 0 through 7 and K from 1 through 9 it expands every reachable status map, verifies decoding, uniqueness and contiguous coverage, and reports **103,761** round trips. It also checks one full map at each large row above. These counts and widths were obtained on CPython 3.12.2. The large rows use exact integers, without enumerating their state spaces.
