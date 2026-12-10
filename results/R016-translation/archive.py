# SPDX-License-Identifier: Apache-2.0
"""Migrate and reopen small synthetic ZIPs. Run with Python 3.10+ and no -O."""

import io
import itertools
import json
import zipfile


FULL = ("title", "edition", "medium")
TITLE = ("title",)
MIDDLE = (("title", "medium"), ("title", "edition"))
CATALOG = (
    (("Rain", "East", "Text"), b"\x1c\x84"),
    (("Rain", "West", "Audio"), b"\x3f\x05"),
    (("Snow", "North", "Text"), b"\x80\x2a"),
)
MANIFEST = "catalog.json"


class MissingReceiptField(ValueError):
    """The source ZIP has no value for a requested field."""


def members(image):
    with zipfile.ZipFile(io.BytesIO(image)) as z:
        return {name: z.read(name) for name in z.namelist()}


def encode(key, retained, rows, payloads):
    manifest = {"key": key, "retained": retained, "rows": rows}
    files = {**payloads, MANIFEST: json.dumps(manifest, separators=(",", ":")).encode()}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, value in sorted(files.items()):
            # Fix member order, date and compression so runs also compare as bytes.
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_STORED
            z.writestr(entry, value)
    return buf.getvalue()


def original(records):
    """The sole archive constructor with access to the pristine input receipts."""
    rows, payloads = [], {}
    for i, (receipt, payload) in enumerate(records):
        slot = f"object-{i}"
        rows.append([slot, receipt, []])
        payloads[slot] = payload
    return encode(FULL, (), rows, payloads)


def migrate(source, key, retained=()):
    """Read only the predecessor ZIP. Retain the requested fields in its successor."""
    files = members(source)
    old = json.loads(files.pop(MANIFEST))
    available = set(old["key"]) | set(old["retained"])
    missing = (set(key) | set(retained)) - available
    if missing:
        raise MissingReceiptField(", ".join(sorted(missing)))
    rows = []
    for slot, old_key, old_retained in old["rows"]:
        values = dict(zip(old["key"], old_key))
        values.update(zip(old["retained"], old_retained))
        rows.append([slot, [values[f] for f in key], [values[f] for f in retained]])
    return encode(key, retained, rows, files)


def fetch(image, receipt):
    """The authorized reader requires exactly one row agreeing with the receipt."""
    files = members(image)
    schema = json.loads(files.pop(MANIFEST))
    request = dict(zip(FULL, receipt))
    key = [request[f] for f in schema["key"]]
    guard = [request[f] for f in schema["retained"]]
    matches = [slot for slot, k, g in schema["rows"] if k == key and g == guard]
    return files[matches[0]] if len(matches) == 1 else None


def audit(image, expected):
    """Only the external evaluator gets the expected receipt-to-payload assignment."""
    files = members(image)
    del files[MANIFEST]
    return [(value in files.values(), fetch(image, r) == value) for r, value in expected]


def routes(source, mid):
    """Every expression inside the second migration consumes the preceding ZIP bytes."""
    middle = migrate(source, mid)
    bridged_middle = migrate(source, mid, FULL)
    return {
        "original": source,
        "mid": middle,
        "direct": migrate(source, TITLE),
        "step": migrate(middle, TITLE),
        "direct+full": migrate(source, TITLE, FULL),
        "step+full": migrate(bridged_middle, TITLE, FULL),
        "direct+partial": migrate(source, TITLE, mid),
        "step+partial": migrate(middle, TITLE, mid),
    }


def check_routes():
    readable = [(True, True)] * 3
    ambiguous = [(True, False), (True, False), (True, True)]
    for mid in MIDDLE:
        for order in itertools.permutations(CATALOG):
            ends = routes(original(order), mid)
            for name, image in ends.items():
                target = ambiguous if name in ("direct", "step") else readable
                assert audit(image, CATALOG) == target, (mid, order, name)
            for suffix in ("", "+full", "+partial"):
                direct, step = "direct" + suffix, "step" + suffix
                assert members(ends[direct]) == members(ends[step])
                assert ends[direct] == ends[step]
        # The old suite covers one isolated readable record and one total loss.
        for old_records, result in [(CATALOG[:1], (True, True)), ((), (False, False))]:
            for image in routes(original(old_records), mid).values():
                assert audit(image, CATALOG[:1]) == [result]
    print("Checked 2 intermediate keys x 6 input orders. Every route passes both legacy tests.")
    print("All 3 payloads remain on every route. Readable counts out of 3:")
    print("  original=3 mid=3; direct/step: no retained fields=1, full=3, partial=3")
    print("Direct and step final ZIPs identical for all three choices of retained fields.")


def witnesses():
    # A missing edition is not a function of the serialized middle archive.
    src = original(CATALOG)
    mid = migrate(src, MIDDLE[0])  # title, medium
    (r0, v0), (r1, v1), third = CATALOG
    different_edition = ((("Rain", "South", "Text"), v0), (r1, v1), third)
    alt = original(different_edition)
    assert fetch(src, r0) == v0 and fetch(alt, r0) is None
    assert members(mid) == members(migrate(alt, MIDDLE[0]))
    try:
        migrate(mid, TITLE, FULL)
    except MissingReceiptField as exc:
        assert str(exc) == "edition"
    else:
        raise AssertionError("late migration manufactured the discarded edition")
    print("Identical middle members permit East or South; late full-receipt request fails.")
    unissued = different_edition[0][0]
    assert fetch(migrate(mid, TITLE, MIDDLE[0]), unissued) == v0
    assert fetch(migrate(src, TITLE, FULL), unissued) is None
    print("An unissued South receipt is accepted by the partial key and rejected by the full one.")

    # The SAME requested receipt occurs in both histories but needs different bytes.
    swapped = original(((r1, v0), (r0, v1), third))
    assert fetch(src, r0) == v0 and fetch(swapped, r0) == v1 and v0 != v1
    final_a = migrate(migrate(src, MIDDLE[0]), TITLE)
    final_b = migrate(migrate(swapped, MIDDLE[0]), TITLE)
    assert members(final_a) == members(final_b) and final_a == final_b
    assert fetch(final_a, r0) is None and fetch(final_b, r0) is None
    assert sorted(members(final_a)) == [MANIFEST, "object-0", "object-1", "object-2"]
    print(f"Identical final catalog and 3 payload members; {r0} requires {v0.hex()} vs {v1.hex()}.")


def paired_routes():
    # A deployment may select its archive policy using the same mandate that
    # sets the acceptance criterion. Marginal outcome counts lose that pairing.
    ends = routes(original(CATALOG), MIDDLE[0])
    observations = [audit(ends[name], CATALOG[:1])[0] for name in ("step+full", "step")]
    assert observations == [(True, True), (True, False)]
    def failed(assigned):
        return sum(not observations[route][criterion] for criterion, route in assigned)
    # criterion index 1 asks for delivery; criterion index 0 asks for storage.
    matched, swapped = [(1, 0), (0, 1)], [(1, 1), (0, 0)]
    assert failed(matched) == 0 and failed(swapped) == 1
    assert failed(itertools.product(range(2), range(2))) == 1
    print("Matching or swapping the same two mandates and routes gives 0/2 or 1/2 violations.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions check the fixture.")
    check_routes()
    witnesses()
    paired_routes()
