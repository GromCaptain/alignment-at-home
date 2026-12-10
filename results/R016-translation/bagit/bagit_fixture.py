# SPDX-License-Identifier: Apache-2.0
"""BagIt 1.0 receipt experiment. Operate only on new, self-generated fixtures."""

import argparse
import hashlib
import json
import re
import tempfile
from pathlib import Path


ALGS = ("sha256", "sha512")
A, B = "data/a.bin", "data/b.bin"
EAST, WEST = "Rain/East/Text", "Rain/West/Text"
DECL = b"BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n"
ORIGINAL = {A: b"\x00Ra\xff\x10", B: b"\x00Rb\xff\x11"}
CAT = "request-map.txt"
# Independent input to the checker, fixed for the example deposit before export.
RECEIPT_PINS = {
    A: "8c0b6f55750b528919e08a6143aa91046da1bf02e94d8077c2e0f0ecfc4797ba",
    B: "60d937437d2b14914e40b8a4af69f3891245f2b742e79d54783eef2e5ffd6cce",
}
# SHA-256 of exact canonical source manifest bytes, keyed by manifest algorithm.
MANIFEST_PINS = {
    "sha256": "054b7703d6197c3e8a67226104ef623041efaea774539f6d67eb8b5980ffa46b",
    "sha512": "f419c39b9772773492f4b60ed64a42c9c0e01752cf97a5d4017ee2844d6546ae",
}


def digest(blob, alg="sha256"):
    return hashlib.new(alg, blob).hexdigest()


def catalog(left, right):
    return f"{EAST} {left}\n{WEST} {right}\n".encode("ascii")


def manifest(files, alg):
    return "".join(f"{digest(blob, alg)}  {path}\n"
                   for path, blob in sorted(files.items())).encode("ascii")


def bag(algs=ALGS, tagged=True, reverse_catalog=False, reverse_payload=False, sources=None):
    source = ORIGINAL if sources is None else sources
    payload = {A: source[B], B: source[A]} if reverse_payload else dict(source)
    tags = {"bagit.txt": DECL, CAT: catalog(B,A) if reverse_catalog else catalog(A,B)}
    for alg in algs:
        tags[f"manifest-{alg}.txt"] = manifest(payload, alg)
    result = payload | tags
    if tagged:
        for alg in algs:
            result[f"tagmanifest-{alg}.txt"] = manifest(tags, alg)
    return result


def migrate(deposit):
    # Input maps old request receipt -> (opaque storage slot, original contents).
    # This migration retains physical slots and reconstructs labels in fixed order.
    # Historical receipt assignments do not survive that reconstruction.
    return bag(sources=dict(deposit.values()))


def cases():
    base = bag()
    return {
        "tagged": base,
        "untagged": bag(("sha256",), False),
        "untagged-remap": bag(("sha256",), False, True),
        "stale-tag": base | {CAT: catalog(B,A)},
        "retagged-remap": bag(reverse_catalog=True),
        "repacked-payload": bag(reverse_payload=True),
        "stale-payload": base | {A: ORIGINAL[B], B: ORIGINAL[A]},
        "sha512-only": bag(("sha512",)),
    }


def emit(root, files):
    # All keys are fixed by the generator. No manifest-supplied path is opened.
    root.mkdir()
    (root / "data").mkdir()
    for name, blob in files.items():
        with (root / name).open("xb") as f:
            f.write(blob)


def snapshot(root):
    # Used only on new fixture trees created in this process.
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


def profile(files):
    """Validate the declared fixture subset. No filesystem reads or path resolution."""
    algs = [alg for alg in ALGS if f"manifest-{alg}.txt" in files]
    pm = {f"manifest-{alg}.txt" for alg in algs}
    tm = {f"tagmanifest-{alg}.txt" for alg in algs}
    tags = {"bagit.txt", CAT} | pm
    required = tags | {A, B}
    if not algs or set(files) not in (required, required | tm) or files["bagit.txt"] != DECL:
        return False
    if files[CAT] not in (catalog(A,B), catalog(B,A)):
        return False

    def check(name, alg, targets):
        body = files[name]
        if not body.endswith(b"\n"):
            return False
        seen = set()
        width = hashlib.new(alg).digest_size * 2
        for line in body[:-1].split(b"\n"):
            m = re.fullmatch(rb"([0-9a-f]{%d})  ([a-z0-9./-]+)" % width, line)
            if not m:
                return False
            checksum, raw_name = m.groups()
            path = raw_name.decode("ascii")
            if path in seen or path not in targets or checksum.decode() != digest(files[path], alg):
                return False
            seen.add(path)
        return seen == targets

    for alg in algs:
        if not check(f"manifest-{alg}.txt", alg, {A,B}):
            return False
        name = f"tagmanifest-{alg}.txt"
        if name in files and not check(name, alg, tags):
            return False
    return True


def report(files, original_slot=A, readable=(A,B)):
    slot = dict(line.split() for line in files[CAT].decode("ascii").splitlines())[EAST]
    # Current authorized-reader endpoint modeled separately from the validator.
    def endpoint(path):
        return files[path] if path in readable else None
    def matches(blob):
        return blob is not None and digest(blob) == RECEIPT_PINS[original_slot]
    present = {alg: files[k] for alg in ALGS if (k := f"manifest-{alg}.txt") in files}
    pins = bool(present) and all(digest(blob) == MANIFEST_PINS[alg]
                                 for alg, blob in present.items())
    valid = profile(files)
    return (valid, pins, matches(files[slot]), matches(endpoint(slot)),
            valid and pins and matches(endpoint(original_slot)))


FIELDS = ("expected_valid_bagit", "manifest_bytes_match_deposit_pin",
          "catalog_bytes_match_original_receipt", "reader_via_catalog_gets_original",
          "reader_via_external_binding_certified")
# The first column predicts the result of a BagIt 1.0 validator on these examples.
# Other columns describe the application with both paths readable unless specified.
EXPECTED = {
    "tagged":           (True,  True,  True,  True,  True),
    "untagged":         (True,  True,  True,  True,  True),
    "untagged-remap":   (True,  True,  False, False, True),
    "stale-tag":        (False, True,  False, False, False),
    "retagged-remap":   (True,  True,  False, False, True),
    "repacked-payload": (True,  False, False, False, False),
    "stale-payload":    (False, True,  False, False, False),
    "sha512-only":      (True,  True,  True,  True,  True),
}


def replay(root):
    examples = cases()
    assert set(examples) == set(EXPECTED)
    for name, files in examples.items():
        emit(root / name, files)
        actual = snapshot(root / name)
        assert actual == files and report(actual) == EXPECTED[name], name
    base = snapshot(root / "tagged")
    # Different external histories produce the very same bag. Compare every path
    # and byte, then actually use the historical receipt and the current endpoint.
    histories = ((A, (A,B), (True,True,True,True,True)),
                 (B, (A,B), (True,True,False,False,True)),
                 (A, (),    (True,True,True,False,False)))
    external = []
    for slot, grants, expected in histories:
        other = B if slot == A else A
        deposit = {EAST: (slot, ORIGINAL[slot]), WEST: (other, ORIGINAL[other])}
        assert digest(deposit[EAST][1]) == RECEIPT_PINS[slot]
        assert migrate(deposit) == base and report(base, slot, grants) == expected
        external.append({"bag": "tagged", "east_source_slot": slot,
                         "paths_readable_by_designated_reader": list(grants),
                         "expected": dict(zip(FIELDS, expected))})
    # Per-manifest checks in both payload algorithms, independent of tag errors.
    # A tag manifest must cover BOTH payload manifests, and must exclude itself.
    for alg in ALGS:
        m, t = f"manifest-{alg}.txt", f"tagmanifest-{alg}.txt"
        plain = bag(tagged=False)
        first = plain[m].splitlines(keepends=True)[0]
        assert not profile(plain | {m: first})
        assert not profile(plain | {m: plain[m] + first})
        for omit in ALGS:
            lines = [x for x in base[t].splitlines(keepends=True)
                     if not x.endswith(f"  manifest-{omit}.txt\n".encode())]
            assert not profile(base | {t: b"".join(lines)})
        assert not profile(base | {t: base[t] + manifest({t:base[t]}, alg)})
        assert not profile(base | {t: base[t] + manifest({A:base[A]}, alg)})
    for algs in (("sha256",), ("sha512",), ALGS):
        for tags in (False, True):
            assert profile(bag(algs, tags))
    data = {"schema": 1, "receipt": EAST, "fixture_paths_relative_to": ".",
            "fixtures": {n: dict(zip(FIELDS,row)) for n,row in EXPECTED.items()},
            "same_bag_histories": external}
    with (root / "expectations.json").open("x", encoding="ascii", newline="\n") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="create a NEW directory of eight bags and JSON")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run without -O so the replay assertions are enabled")
    if args.export is None:
        with tempfile.TemporaryDirectory(dir=".") as scratch:
            replay(Path(scratch))
    else:
        try:
            args.export.mkdir()
        except FileExistsError:
            parser.error("export directory already exists; choose a new directory")
        replay(args.export)
    print("Verified 8 on-disk fixture predictions and 3 external histories of one identical bag.")
    print("Verified all 6 algorithm/tag configurations and 12 manifest-coverage controls.")


if __name__ == "__main__":
    main()
