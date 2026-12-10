# Which receipt fields must survive migration?

Freeze a table of distinct issued receipts $I$, each with a different payload, and a finite set of requests $U$ containing $I$. An issued request must receive its own bytes. Every unissued request in $U$ must receive no payload. The archive reader returns bytes if exactly one row matches on all fields in $K$, the union of the primary lookup key and any additional fields checked. This contract tests both retrieval and rejection.

## Exact certificate

For issued rows alone this is unique column combination discovery. [Birnick et al. (2020)](https://www.vldb.org/pvldb/vol13/p2270-birnick.pdf) use a hitting-set formulation for that problem. Here the specification can also require the reader to reject unissued requests, which adds field comparisons that issued-row uniqueness misses.

For every issued receipt $r$ and every other request $q$ in $U$, form $D(r,q)$, the set of fields where they differ. **The contract holds exactly when $K$ intersects every $D(r,q)$.** A minimal field choice is therefore an inclusion-minimal hitting set of these differences.

Two issued rows with the same projection cause the reader to reject both issued requests. Once these collisions have been excluded, an unissued request sharing an issued projection matches exactly one row and receives that row's bytes. These are all the ways the contract can fail. The uniqueness step matters. An unissued request matching two rows is correctly rejected, but the two issued requests in that bucket already fail. There is no requirement to separate two unissued requests from one another.

If $U$ is the full product of field domains $D_j$, error counts can be computed without enumerating requests. Let $s$ count the retained-key buckets containing exactly one issued row and let $m$ be the product of the sizes of all omitted domains. Exactly $|I|-s$ issued requests fail. Exactly $s(m-1)$ unissued requests receive bytes, because every singleton bucket has $m$ completions and precisely one is issued. For nonempty $I$, the contract on this product holds exactly when every field with more than one possible value is retained. A domain with validity constraints can have smaller certificates.

## Test against the ZIP reader

The [checker](retention.py) uses the three records and the reader from [the archive fixture](archive.py). T, E and M denote title, edition and medium. The table counts all eight field subsets, including the empty set. “Extra” lists inclusion-minimal additions when the manifest already keeps title.

| Request domain | Issued + unissued | Valid subsets | Inclusion-minimal keys | Extra with title fixed |
|---|---|---|---|---|
| Issued only | 3 + 0 | 5 | E or TM | E or M |
| Add the unissued Rain/South/Text | 3 + 1 | 4 | E | E |
| Cartesian product of observed field values | 3 + 9 | 1 | TEM | EM |
| Add South to the Cartesian edition domain | 3 + 13 | 1 | TEM | EM |
| For each issued receipt, replace one field at a time with a new value | 3 + 9 | 1 | TEM | EM |

With one unit per additional column, the cheapest change to a fixed title index costs one column in the first two rows and two in the last three. This convention counts fields. Actual byte size, index cost and migration effort can differ by field and representation.

On the observed product, edition alone delivers every issued request and accepts all nine unissued requests. Title alone rejects two issued requests and accepts five unissued requests. An empty key accepts no unissued requests because every query collides, but it also rejects every issued request.

**A five-request regression test.** Test the three issued receipts, then require rejection of Rain/East/Audio and Rain/North/Text. The first differs from separate issued receipts on medium alone and edition alone. The second differs from Snow/North/Text on title alone. Together they force all three fields. No single unissued request in the observed product suffices. Eight of its 36 unordered pairs do. This smaller suite identifies the same valid field subsets for this fixed reader and catalog. It does not certify general reader implementations.

Run `python -I -B retention.py` with the supplied `archive.py` alongside it. CPython 3.12.2 performed 376 ZIP lookups and all 40 field-subset comparisons agreed with the certificate. For the two Cartesian domains the symbolic error counts also matched the reader for every subset. The scope rests on which requests the contract covers. If an external verifier excludes unissued requests before this lookup, that changes the domain to audit.
