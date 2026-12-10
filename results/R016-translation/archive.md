# What survives an archive migration?

An authorized reader presents a receipt giving the title, edition and medium of a requested item. The reader returns the payload only if exactly one manifest row matches the available fields of the receipt. An evaluator has the original receipts and expected bytes. It asks separately whether those bytes occur anywhere in the archive and whether this reader returns them. Reader authorization is assumed throughout.

The evaluator **refines** the old “stored” state into “stored and retrievable” and “stored but unretrievable” for a given request. The migration **coarsens** the reader's lookup key by dropping columns. The two migrations below are changes to storage format. The evaluator uses the same refined predicates throughout.

## Physical replay

The [program](archive.py) creates an in-memory ZIP with a JSON manifest and three opaque payload members. Only the constructor reads the original records. Each migration opens its predecessor's serialized ZIP, projects the manifest fields and writes a new ZIP. The migration never receives the evaluator's copy of the receipts.

| Title | Edition | Medium | Payload in hex |
|---|---|---|---|
| Rain | East | Text | 1c84 |
| Rain | West | Audio | 3f05 |
| Snow | North | Text | 802a |

Two intermediate keys are tested, title with edition and title with medium. Either identifies all three requests in this catalog. Both final lookup keys reduce to title alone. A manifest can also retain fields against which the reader checks a match.

| Final retained fields | Direct from original | Through a serialized intermediate |
|---|---|---|
| None | All 3 payloads stored, 1 readable | Same final members and ZIP bytes |
| Full original receipt | All 3 stored, 3 readable | Same final members and ZIP bytes when kept from the first migration |
| Fields in the intermediate key | All 3 stored, 3 readable | Same final members and ZIP bytes when those fields are carried forward |

Each comparison fixes the requests, reader and complete final evidence, including the manifest. The program checks both intermediate keys and all six input orders. Every route passes an old suite containing only a readable singleton and total loss. The two Rain records explain the missed failure. Title alone leaves two matching rows, so the reader declines both requests. The Snow request still succeeds.

## What cannot be recovered

* **A missing field at the intermediate stage.** Change only the first edition from East to South, then migrate both originals to title with medium. Every middle ZIP member has identical contents. The archives with full receipts disagree about whether the East receipt exists, so an algorithm given only the middle ZIP cannot always reconstruct the discarded edition. Asking the migration to retain a full receipt at this point raises `MissingReceiptField`. Saving the partial key still retrieves all three issued receipts in the original fixture, but it also accepts the unissued South receipt. Retaining full receipts rejects it.
* **A missing association in the final archive.** Start another history by swapping the two complete Rain receipts between the same two payload slots. After the two plain migrations, both histories have identical `catalog.json`, `object-0`, `object-1` and `object-2` members and identical ZIP bytes. The exact same East/Text receipt requires `1c84` in the first history and `3f05` in the second. No reader given just that receipt and that final ZIP can guarantee the right bytes for both histories. An external trusted index could distinguish them.

## What if the mandate also selects the reader?

Freeze one issued East/Text request and the two serialized routes above. The full route delivers the expected bytes. The plain route retains them but cannot deliver them. One possible archive contract requires access and the other requires storage. In one deployment access uses the full route and storage uses the plain route. Both mandates are satisfied. Swap the assignments and access fails. Both deployments have exactly the same mandates, files and marginal frequencies. The program performs both reads and checks both assignments. Treating every mandate as compatible with every route rejects the working deployment. Assuming the working pairing in the swapped deployment grants an unsafe replacement.

More generally let $\alpha$ be the frequency of the access contract and $\beta$ the frequency of unreadable results, with storage always satisfied. Violation is their intersection. Its sharp range is $[\max(0,\alpha+\beta-1),\min(\alpha,\beta)]$. For any $v$ in this interval the four cell masses $v,\alpha-v,\beta-v,1-\alpha-\beta+v$ realize it. With both marginals one half, the two assignments above realize the two endpoints. In these two deterministic deployments, an East/Text read tied to the actual access mandate distinguishes them. Aggregate retrieval tests cannot. A single successful read cannot exclude stochastic failures.

For the [field-retention test](retention.md), specify which receipts must be rejected as well as which must return a payload. Run `python -I archive.py` here using Python 3.10+ without optimization. This tests the finite archive and fixed reader. The portability of a real reader's credentials, the authority to change its contract and the preservation of other meanings remain open.
