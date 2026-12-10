# SPDX-License-Identifier: Apache-2.0
"""Narrow receipt checks on generated data and, optionally, the pinned OCFL fixture."""

import hashlib
import json
import sys
from pathlib import Path


def digest(b):
    return hashlib.sha512(b).hexdigest()


def binding(inv, object_id, version, path):
    if inv["id"] != object_id or inv["digestAlgorithm"] != "sha512":
        raise ValueError("unexpected object or algorithm")
    keys = [d for d, names in inv["versions"].get(version, {}).get("state", {}).items()
            if path in names]
    if len(keys) != 1:
        raise ValueError("logical path absent or ambiguous")
    return keys[0]


def recover(pinned, pin, current, files, receipt):
    # Caller selects the trusted repository. This fixture uses SHA-512 throughout.
    if digest(pinned) != pin:
        raise ValueError("unrecognized issuance inventory")
    expected = binding(json.loads(pinned), *receipt)
    if binding(current, *receipt) != expected:
        raise ValueError("historical binding changed")
    for location in current["manifest"].get(expected, []):
        if location in files and digest(files[location]) == expected:
            return files[location]
    raise ValueError("verified bytes unavailable")


def synthetic():
    a, b = b"original", b"revised"
    x, y = digest(a), digest(b)
    oid, path = "urn:example:receipt-control", "report.txt"
    old = {"id": oid, "digestAlgorithm": "sha512", "head": "v1",
           "versions": {"v1": {"state": {x: [path]}}}, "manifest": {x: ["v1/content/a"]}}
    # Inventory projections of two independently built storage layouts.
    # No previously committed version directory is edited in place.
    now = {**old, "head": "v2", "versions": {**old["versions"], "v2": {"state": {y: [path]}}},
           "manifest": {x: ["v1/content/p"], y: ["v2/content/q"]}}
    files = {"v1/content/p": a, "v2/content/q": b}
    pinned = json.dumps(old).encode()
    pin = digest(pinned)
    receipt = (oid, "v1", path)
    assert recover(pinned, pin, now, files, receipt) == a
    assert binding(now, oid, now["head"], path) == y != x
    changed = {**now, "versions": {**now["versions"], "v1": {"state": {y: [path]}}}}
    for source, live, store, r in (
        (b"{}", now, files, receipt), (pinned, changed, files, receipt),
        (pinned, now, {}, receipt), (pinned, now, {"v1/content/p": b}, receipt),
        (pinned, now, files, (oid, "v1", "absent.txt")),
    ):
        try:
            recover(source, pin, live, store, r)
        except ValueError:
            continue
        raise AssertionError("invalid or unavailable binding unexpectedly served")
    print("Synthetic: historical bytes recovered in second layout; latest changed; 5 refusals.")


# Frozen before lookup. For this public fixture these are reproduction anchors.
PINS = {
    "v1": ("ce860906919bdcd25a156a6b03ccaad123f07a07dfc039ccd211ffe540c00014"
           "31330da55dc0875d6802de38130f38c14f5ce8c016126dcd60a3a56f45298897"),
    "v2": ("f019b6067e34ecb4abd0ba792e89b829911350b9fb4764ba4bad8d7f4d743d26"
           "e8f331a6c144bad32ffce400f51259462aca6ddf1a98d5f94f29589c9581b32e"),
    "v3": ("8e280eb94af68d27f635c2013531d4cf41c6089dfa8ffeeb4f0230500203fab9"
           "c10f929c08057f5d1b5084ab4dff7d72fb20010bf4cbf713569fadfc9257770a"),
}


def fixture(read):
    raw = read("inventory.json")
    inv = json.loads(raw)
    assert digest(raw) == PINS["v3"] and inv["head"] == "v3"
    for prefix in ("", "v1/", "v2/", "v3/"):
        data = read(prefix + "inventory.json")
        assert read(prefix + "inventory.json.sha512").split() == [digest(data).encode(), b"inventory.json"]
        if prefix:
            v = prefix[:-1]
            assert json.loads(data)["versions"][v]["state"] == inv["versions"][v]["state"]
    assert raw == read("v3/inventory.json")
    # Read a fixed allowlist of three payloads from this known data fixture.
    files = {p: read(p) for p in ("v1/content/foo/bar.xml", "v2/content/foo/bar.xml",
                                  "v1/content/empty.txt")}
    def get(v, logical):
        return recover(read(v + "/inventory.json"), PINS[v], inv, files,
                       ("ark:/12345/bcd987", v, logical))
    a, b, c = [get(v, "foo/bar.xml") for v in ("v1", "v2", "v3")]
    assert len(a) == len(b) == 272 and a != b == c
    assert get("v2", "empty2.txt") == b""
    print("Pinned v1/v2/v3 inventories against v3 root: 3 XML lookups and empty alias verified.")
    print("Four sidecars match; root inventory bytes equal v3 inventory bytes.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    synthetic()
    if len(sys.argv) == 2:
        root = Path(sys.argv[1])
        fixture(lambda rel: (root / rel).read_bytes())
    elif len(sys.argv) != 1:
        raise SystemExit("Supply at most one official fixture object root.")
