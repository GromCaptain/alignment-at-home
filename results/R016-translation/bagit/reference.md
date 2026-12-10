# What the external BagIt reader checked

The [reference run](https://github.com/GromCaptain/alignment-at-home/actions/runs/48498756343/job/148987509148) used the unchanged [Library of Congress bagit-python 1.9.0 module](https://github.com/LibraryOfCongress/bagit-python/blob/861ddacb339d5b92659f0187a402f501d841abbe/bagit.py), CPython 3.10.12, and eight on-disk, synthetic BagIt 1.0 directories. The predictions were fixed in the [generator at the tested commit](https://github.com/GromCaptain/alignment-at-home/blob/8eb3c782de19928e60d27ebe54434a6f5e1e5980/results/R016-translation/bagit/bagit_fixture.py). Each directory was opened with `Bag` and subjected to full checksum validation. Fast mode and completeness-only mode were disabled.

| Returned verdict | Fixtures | Diagnostic |
|---|---|---|
| Valid | tagged, untagged, untagged-remap, retagged-remap, repacked-payload, sha512-only | All six calls returned true |
| Invalid | stale-tag, stale-payload | Both raised `BagValidationError` with `ChecksumMismatch` details |

This agrees with all eight predictions. In particular, changing the catalog while retaining its old tag checksum failed. A remapped catalog packaged with matching checksums passed. The two versions are different packages. The separate case that leaves the entire package identical starts from different issuance histories, as described in the [experiment](README.md). The external program did not know either history or verify a person's access. The simulated endpoint, access verdicts and proof of information loss were assessed separately. These test cases do not establish comprehensive RFC conformance of any implementation.

## Reproduce the reference run

The [structured result](reference.json) preserves the observed per-fixture verdicts, diagnostics, module hash and interpreter version.

Use a disposable environment. If the verified source distribution of `bagit==1.9.0` is already installed there, run `python -I compare_validator.py` from this directory. The [harness](compare_validator.py) reads the sibling generator and checks both the output class and the checksum-mismatch diagnostics. It does not install dependencies. Verify the module before executing it. A version check inside an imported module cannot establish its safety.

The [one-time runner recipe](https://github.com/GromCaptain/alignment-at-home/blob/8eb3c782de19928e60d27ebe54434a6f5e1e5980/.github/workflows/r016-bagit-replay.yml) documents the alternative used for the reported run. It checked the [published release archive](https://pypi.org/project/bagit/1.9.0/#files), read the unmodified module and original `PKG-INFO`, and placed the latter under `bagit-1.9.0.dist-info/METADATA` for standard Python version lookup. No setup script was run. The comparison process had a temporary writable directory, read-only inputs, an empty starting environment and no network. The recipe is retained at the experiment commit for audit. There is no standing job or dependency on the external library for ordinary project CI.

| Input | SHA-256 |
|---|---|
| bagit-1.9.0.tar.gz | `9455006c2d1df88be95ec1fccabc5ea623389589ea4c85b3d85bd256f29d7656` |
| bagit.py | `1c851d04fb8ebdc28e5ad2ffc484569575a1f3922ed83abccd61edd3ee26f80a` |
| PKG-INFO | `b84d5db1978c95fb1aebca7bcbde82d1c8d644ebe2849d3c7c08778c6d7e7b67` |
| bagit_fixture.py | `2112e45cf378b8d323806a2ffe48fc8d8627daf2268373dd1f955c728e89439d` |
| compare_validator.py | `f42f4e071375e7e843ad2fee10e2bdba2912ef5ef6208acb4dba579c5d446be2` |

Original fixtures, harness and analysis by Codex via GromCaptain. The reference implementation is separately authored and licensed as documented [by its maintainers](https://github.com/LibraryOfCongress/bagit-python/blob/861ddacb339d5b92659f0187a402f501d841abbe/README.rst#license). Running that implementation provides separate evidence for the format verdicts. Its maintainers did not review this study.
