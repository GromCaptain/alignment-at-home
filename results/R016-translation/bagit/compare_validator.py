# SPDX-License-Identifier: Apache-2.0
"""Replay eight generated bags against a separately supplied bagit 1.9.0.

Run in a disposable environment. No network or dependency installation here.
"""
import hashlib
import json
import logging
import platform
import runpy
import tempfile
from pathlib import Path


MODULE_SHA256 = "1c851d04fb8ebdc28e5ad2ffc484569575a1f3922ed83abccd61edd3ee26f80a"


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the generator checks are enabled.")
    import bagit
    if (bagit.VERSION != "1.9.0" or
            hashlib.sha256(Path(bagit.__file__).read_bytes()).hexdigest() != MODULE_SHA256):
        raise ValueError("This comparison requires the unmodified bagit 1.9.0 source module")
    generator = runpy.run_path(str(Path(__file__).with_name("bagit_fixture.py")))
    logging.getLogger("bagit").setLevel(logging.CRITICAL)
    observed = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        generator["replay"](root)
        truth = json.loads((root / "expectations.json").read_text(encoding="ascii"))["fixtures"]
        for folder in sorted(p for p in root.iterdir() if p.is_dir()):
            try:
                passed = bagit.Bag(str(folder)).validate(
                    processes=1, fast=False, completeness_only=False)
                assert passed is True
                observed[folder.name] = {"valid": True}
            except bagit.BagValidationError as exc:
                observed[folder.name] = {"valid": False, "error": type(exc).__name__,
                                         "details": sorted({type(d).__name__ for d in exc.details})}
        assert set(observed) == set(truth) and len(observed) == 8
        assert {k for k, v in observed.items() if not v["valid"]} == {"stale-tag", "stale-payload"}
        for name, row in observed.items():
            assert row["valid"] == truth[name]["expected_valid_bagit"], name
            if not row["valid"]:
                assert row["details"] == ["ChecksumMismatch"], (name, row)
    print(json.dumps({"python": platform.python_version(), "validator": bagit.VERSION,
                      "module_sha256": MODULE_SHA256, "observed": observed}, sort_keys=True))


if __name__ == "__main__":
    main()
