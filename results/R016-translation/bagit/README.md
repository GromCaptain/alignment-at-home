# Does a valid BagIt package answer the original receipt?

**R016 r1 · Applied counterexample and conditional repair.** A client presents the request receipt `Rain/East/Text` after an archive migration. Two questions matter. Does the package verify against its manifests? Can the designated reader get the bytes originally associated with that receipt? This experiment gives two different answers to the second question for exactly the same bytes and file names in the final package.

## What the package establishes

[RFC 8493 §2.1](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.1) specifies a declaration, a payload directory and at least one complete payload manifest. A tag manifest is optional. When present it covers all payload manifests, excludes other tag manifests, and should cover other tag files. Custom tag content has no BagIt-level interpretation. [Sections 2.2.1 and 2.2.4](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.2.1) describe those boundaries. Under [§§2.4–3](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.4), tools must support both SHA-256 and SHA-512. An individual bag can use one. Validity requires completeness and successful verification of every checksum. [Section 5.4](https://www.rfc-editor.org/rfc/rfc8493.html#section-5.4) discusses the separate question of authenticity.

The fixture profile uses two five-byte, non-text payloads in fixed slots `data/a.bin` and `data/b.bin`. The two-line `bagit.txt` declares BagIt 1.0 and UTF-8. All tag content and file names here are ASCII. Manifest rows use lowercase hexadecimal, two spaces, forward slashes and LF. The custom tag `request-map.txt` maps two request names to the slots. Each emitted tag manifest covers that catalog, the declaration and every payload manifest. There are no fetch files, nested payload directories or external dependencies. The checker only validates this strict subset and operates on freshly generated files.

## What changed at migration

The old deposit records contain a request name, storage slot and original bytes. The example migration retains the slot-to-bytes relation but recreates the two request names in fixed order. In one history the original East receipt named slot A. In the other it named B. The two payloads remain distinct and in the same slots in both histories. All tested final paths and bytes, including the catalog and both tag manifests, are identical. In either history the final catalog returns A. Only in the first history does that answer the original receipt. Hence no decision rule reading only the final package can always answer correctly across these two histories. No collision or change to a digest is involved.

The table gives predictions for old East = A, both slots readable by the designated reader. A deposit pin is the separately fixed SHA-256 digest of the *payload manifest bytes* for each algorithm present. The last column certifies service by using the external binding below. A refusal leaves open whether another reader could recover the bytes. Checking the pins for the algorithms present does not establish that the original set of algorithms survived.

| Fixture | BagIt validity | Payload manifest matches deposit pin | Catalog serves original | External binding certifies service |
|---|---|---|---|---|
| tagged | valid | yes | yes | yes |
| untagged | valid | yes | yes | yes |
| untagged-remap | valid | yes | no | yes |
| stale-tag | invalid | yes | no | no |
| retagged-remap | valid | yes | no | yes |
| repacked-payload | valid | no | no | no |
| stale-payload | invalid | yes | no | no |
| sha512-only | valid | yes | yes | yes |

The remap cases exchange East and West in the catalog. Changing a covered catalog alone is detected. Packaging the changed catalog with matching tag manifests verifies successfully. Both catalog versions refer to the same payload inventory. The repacked-payload case instead exchanges the two slot contents and recreates the manifests. A stable path alone would return the wrong bytes. With stale payload checksums the old manifest still matches its independent pin, while its claims about the files fail verification.

## A conditional bridge to the application

Suppose an authoritative deposit record outside the migration fixes an archive lineage and binds each issued receipt to a stable slot and the expected digest of its original bytes. In this example the checker takes the deposit binding as input, validates the package, checks the pinned manifest for this lineage, and uses the **external** slot to request bytes through the designated reader's endpoint. It compares the bytes delivered by that endpoint against the receipt digest. Assuming a correct deposit record, a faithful endpoint for this reader at this time, and the usual computational assurance of digest comparison, acceptance supplies evidence for the original-byte retrieval claim. The pinned full inventory is deliberately stronger than necessary when only one object's bytes matter. For the finite examples the two distinct payloads also have distinct SHA-256 values.

When East originally names B, the external record retrieves B from the unchanged package and the in-bag catalog still returns A. In a third history the same physical package and the same original East = A deposit survive, but the designated reader can read neither slot. The validator still reads everything. The endpoint returns no bytes and the bridge refuses. The access endpoint, receipt issuer, lineage selection and independent preservation of the historical record are model inputs. No operating-system access controls, signed receipts or plaintext decoding were tested. Byte identity alone cannot distinguish two deposits of the same bytes if occurrence identity matters. A digest of a discarded receipt map can test a recovered candidate mapping if one is available. The digest does not furnish the lookup on its own.

**Decision for R016.** If the governing constraint is continued retrieval by the original receipt, defer retiring the old lookup until the receipt binding survives migration and retrieval works for the designated reader. The package check remains useful for changes in the stored bytes. It cannot settle which success predicate the owner intended, whether the owner chose the right original binding, or whether the reader will retain access through a later deadline.

## Reproduce or cross-check

A [positive control using a public OCFL object](../ocfl/README.md) checks an existing format that explicitly binds a logical path to content at a fixed version. The [information bound](witness_budget.md) quantifies the cost of restoring service when those historical associations are missing.

Run from this directory with CPython and its standard library. The default uses a temporary subdirectory. Optional export creates a new directory and refuses to overwrite an existing destination.

~~~sh
python -I bagit_fixture.py
python -I bagit_fixture.py --export bagit-examples
~~~

`bagit-examples/expectations.json` contains the eight relative fixture names, the predicted format and application verdicts, and three external histories all referring to the `tagged` fixture. To cross-check, pass each named bag directory individually to a separate BagIt 1.0 validator using full checksum validation. Compare only its format result with `expected_valid_bagit`. The other columns require the application evidence described here. The JSON file stays outside every bag.

The CPython 3.12.2 run checked eight on-disk fixtures, three histories with identical final contents, six algorithm/tag configurations and twelve manifest controls covering missing or duplicate entries and prohibited targets. A second export to the same path exited with code 2 and left all 57 exported files byte-for-byte unchanged. An [external reference implementation](reference.md) subsequently returned the expected format verdicts for all eight directories. The [trusted-label calculation](witness_budget.md) gives the amount of missing historical information under a specified service requirement. Production custody and availability remain open. The sample and checker are original, and the structural references above are to Kunze et al., *The BagIt File Packaging Format (V1.0)*, October 2018.
