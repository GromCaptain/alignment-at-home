# A versioned receipt that survives a change of storage layout

This is the positive control for the [R016 BagIt receipt experiment](../bagit/README.md). It exercises a versioned logical reference against public file bytes.

The [Oxford Common File Layout 1.1 specification](https://ocfl.io/1.1/spec/) defines a logical file name at a particular object version independently of the physical name of the stored bytes. This audit used the 7 November 2024 revision, [release 1.1.1](https://github.com/OCFL/spec/releases/tag/1.1.1). Sections 3.3–3.7 give the requirements. [Section 1](https://ocfl.io/1.1/spec/#conformance) makes all examples non-normative.

## What the receipt must bind

At issuance, bind a trusted repository namespace, object ID, fixed version and exact logical path to authenticated inventory bytes, or to their independently authenticated digest **with the matching inventory still retrievable**. Object IDs are unique locally and stable across versions. A URI used as an ID need not resolve. The root inventory records the current head. Each version's state associates logical paths with content digests. A logical path is unique within its version. The manifest associates each digest with one or more physical content paths. [§3.5.1](https://ocfl.io/1.1/spec/#basic-structure), [§3.5.2](https://ocfl.io/1.1/spec/#manifest), [§3.5.3.1](https://ocfl.io/1.1/spec/#version).

Recover the expected digest from the issuance inventory. Locate the object after migration, confirm that the same historical reference yields that digest and read a candidate supplied by its current manifest. Verify the bytes using the bound algorithm. This suffices if the original receipt was correct, the digest uniquely identifies the bytes among the candidates and a readable matching copy is available. The [digest rules](https://ocfl.io/1.1/spec/#digests) allow SHA-512 or SHA-256 for content addressing. The replay uses SHA-512 throughout.

Normal movement of an entire object preserves its relative paths. A separately reconstructed copy can use another physical layout and be checked against the historical binding. OCFL expects existing version directories to remain immutable. The root inventory is required. Inventories within version directories are recommended. When present, their historical logical states must agree with the corresponding states in the current inventory, and the most recent version inventory must match the root inventory. Each inventory has a checksum sidecar. A sidecar obtained from the same untrusted copy cannot authenticate a rewritten inventory. [§3.3](https://ocfl.io/1.1/spec/#version-directories), [§3.6](https://ocfl.io/1.1/spec/#inventory-digest), [§3.7](https://ocfl.io/1.1/spec/#version-inventory-and-inventory-digest).

## A check against public fixture bytes

[Example 5.2](https://ocfl.io/1.1/spec/#versioned-ocfl-object) illustrates changing contents at one logical path and abbreviates the digests. For the check we used the corresponding [complete fixture](https://github.com/OCFL/fixtures/tree/d323fc207126becec066998b43408d998bf0fb1b/1.1/good-objects/spec-ex-full) and its [full inventory](https://github.com/OCFL/fixtures/blob/d323fc207126becec066998b43408d998bf0fb1b/1.1/good-objects/spec-ex-full/inventory.json). The object ID is `ark:/12345/bcd987`. Prefixes below are solely for display. The checker used all 128 hexadecimal digits.

| Version and logical request | Content path used | Observed bytes | SHA-512 prefix |
|---|---|---:|---|
| v1, foo/bar.xml | v1/content/foo/bar.xml | 272 | `7dcc352f96c5` |
| v2 and v3, foo/bar.xml | v2/content/foo/bar.xml | 272 | `4d27c86b026f` |
| v2, empty2.txt | v1/content/empty.txt | 0 | `cf83e1357eef` |

We resolved each receipt first in its own version inventory against a frozen SHA-512 value, then through the v3 root inventory to the actual payload. Thus the v1 lookup still uses the original binding when reading the later object. Root and version inventories each matched their own sidecars, and root and v3 inventory bytes were identical. The frozen digest values come from the same public fixture and are reproducibility anchors. They provide no independent evidence of issuance by an archival authority. The file received by following “latest” at v3 differs from the original v1 bytes despite the unchanged logical path and file length. Separate synthetic checks recovered the original in a second layout and refused an unrecognized inventory, a changed historical binding, missing or corrupted bytes, and an absent logical path.

**Boundary.** The earlier archive needed a custom receipt-to-slot index. OCFL supplies a standard relation from a versioned *logical path* through a digest to candidate storage locations. An external Rain/East/Text receipt must still be correctly mapped to that logical reference by its issuer. A mistaken but authenticated binding can consistently return the wrong intended item. A readable file and authorized access are also separate conditions. [§4.6](https://ocfl.io/1.1/spec/#filesystem-features) treats filesystem permissions as non-portable. Neither successful fixture checks nor a digest gives a user credentials, restores a lost decryption key or establishes institutional adoption.

Run `python -I -B ocfl_receipt.py` for the synthetic controls. For the [public-data checks](ocfl_receipt.py), supply the fixture's object root as the final argument. The 11 Git files needed are at revision `d323fc207126becec066998b43408d998bf0fb1b` in `OCFL/fixtures`, under `1.1/good-objects/spec-ex-full/`. They are `inventory.json` and `inventory.json.sha512` in each of the root, `v1/`, `v2/` and `v3/` directories, plus the three content paths in the table. Read the original bytes without newline conversion. Both code paths ran under CPython 3.12.2. Only selected inventory relations, sidecars and payloads were checked. No OCFL implementation was executed or certified, and the fixture payloads are not reproduced here.

One way to obtain the pinned data is to create a fresh checkout with Git's automatic newline conversion disabled. Run the final command from this result directory, using the path of that checkout.

~~~sh
git -c core.autocrlf=false clone --no-checkout --filter=blob:none https://github.com/OCFL/fixtures.git ocfl-input
git -C ocfl-input -c core.autocrlf=false checkout d323fc207126becec066998b43408d998bf0fb1b -- 1.1/good-objects/spec-ex-full
python -I -B ocfl_receipt.py ocfl-input/1.1/good-objects/spec-ex-full
~~~
