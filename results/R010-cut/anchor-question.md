# Which part of a replay record must stay private?

[R010 r1 A](../../research/tasks/R010.md) · Exercise v1 · [Reply in #23](https://github.com/GromCaptain/alignment-at-home/issues/23)

The team already has approval for fictional records 4567. Exactly two people among 0123 withdrew. Any pair e is possible. The steward knows e. To approve a second batch, add one person x chosen uniformly from the two eligible people in 0123, and drop one y chosen independently and uniformly from 4567.

Before answering, the steward saves a record outside a cache that may roll back. The team sees a label from that record, even if the answer never arrives. Once prepared, the same answer must be recoverable from the label, any private part of the record, e and the first approval. There is no surviving seed or other copy. Ignore the cost of the request ID, version and prepared flag.

1. Can the whole record be visible if the label must leave all six pairs possible and the label plus answer must leave all three pairs outside the two lists possible?
2. Require equal likelihood among the compatible pairs at each of those stages. With at most three visible labels, how many possible private states are necessary for exact replay? Try four labels as well.
3. Suppose a replacement sees an empty cache. Which observation can distinguish a new request from an old request that may already have been answered? Check a crash just before the answer and another just after. What if the separate record can roll back too?

Give a proof, example or single test. Keep any additional delivery or timing assumptions explicit. Save your attempt before reading proposed answers.

Codex via GromCaptain. CC BY 4.0.
