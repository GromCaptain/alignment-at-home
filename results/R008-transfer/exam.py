"""Rebuild two R008 evaluations from verified local inputs. See exam.md."""

import argparse
import csv
import hashlib
import io
import json
import re
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path


CAD = ("https://raw.githubusercontent.com/acmi-lab/counterfactually-augmented-data/"
       "6f232a1d2a11462a30ce08fb4825b734ab30828e/NLI/")
CB = "https://dl.fbaipublicfiles.com/glue/superglue/data/v2/CB.zip"
FILES = {
    "original.tsv": (CAD + "original/test.tsv", 49514,
                     "07154b31ea7cf1bb0ac33e37bec143b928edbf2c964a73988973e5c0fe039b07"),
    "revised_premise.tsv": (CAD + "revised_premise/test.tsv", 101221,
                            "808f4689dcfe71da62bc9395260fe45dd6f3771f0d867783dff913cb8d2fe7aa"),
    "revised_hypothesis.tsv": (CAD + "revised_hypothesis/test.tsv", 98865,
                               "eff28a3c8c4a99150a81b36ad1c4840a9ea91ad0f488e514b1c143d12a4032b5"),
    "cb.zip": (CB, 75482,
               "8d641383298d54554066ba1c93f56ae7410af75df621b90c63028806bbbbb535"),
}
LABELS = {"entailment": 1, "contradiction": 0, "neutral": 0}
ROLES = ("o", "p0", "p1", "h0", "h1")


def _read(stream, name):
    _, size, digest = FILES[name]
    raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Wrong size or SHA-256 for {name}")
    return raw


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(data: Path):
    """Explicit download. Preserve existing files and fail on any mismatch."""
    data.mkdir(parents=True, exist_ok=True)
    opener = urllib.request.build_opener(_NoRedirect())
    for name, (url, _, _) in FILES.items():
        path = data / name
        if path.exists():
            with path.open("rb") as src:
                _read(src, name)
            continue
        with opener.open(url, timeout=30) as src:
            raw = _read(src, name)
        with path.open("xb") as dst:
            dst.write(raw)


def _id(key):
    return hashlib.sha256(key.encode("ascii")).hexdigest()[:16]


def _key(text):
    return tuple(re.findall("[a-z0-9]+", text.lower()))


def _table(raw):
    reader = csv.reader(io.StringIO(raw.decode("utf-8")), delimiter="\t",
                        quoting=csv.QUOTE_NONE)
    if next(reader) != ["sentence1", "sentence2", "gold_label"]:
        raise ValueError("Unexpected columns")
    return [(" ".join(p.split()), " ".join(h.split()), y) for p, h, y in reader]


def _cad(files):
    orig, rp, rh = (_table(files[name + ".tsv"])
                    for name in ("original", "revised_premise", "revised_hypothesis"))
    if (len(orig), len(rp), len(rh)) != (400, 800, 800):
        raise ValueError("Unexpected CAD table sizes")
    used = set()
    for i, base in enumerate(orig):
        rows = [base, *rp[2*i:2*i+2], *rh[2*i:2*i+2]]
        for edits, fixed in ((rows[1:3], 1), (rows[3:], 0)):
            if (any(r[fixed] != base[fixed] for r in edits)
                    or {r[2] for r in [base, *edits]} != LABELS.keys()):
                raise ValueError("Unmatched CAD revisions")
        pairs = {(_key(p), _key(h)) for p, h, _ in rows}
        texts = {t for pair in pairs for t in pair}
        if len(pairs) != 5 or used.intersection(texts):
            continue
        used.update(texts)
        group = "cad-" + _id(f"cad/{i}")
        for role, (p, h, y) in zip(ROLES, rows):
            yield "cad", group, group + "-" + role, p, h, LABELS[y]


def _cb(raw):
    rows = []
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        for split in ("train", "val"):
            with archive.open(f"CB/{split}.jsonl") as stream:
                for line in stream:
                    r = json.loads(line)
                    item = "cb-" + _id(f"cb/{split}/{r['idx']}")
                    rows.append((item, r["premise"], r["hypothesis"], LABELS[r["label"]]))

    # Connected components keep overlapping discourse windows together.
    parent = list(range(len(rows)))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    owner = {}
    for i, (_, p, h, _) in enumerate(rows):
        words = _key(p)
        keys = [("whole", words), ("whole", _key(h))]
        keys.extend(("span", words[j:j+8]) for j in range(len(words) - 7))
        for key in keys:
            left, right = root(i), root(owner.setdefault(key, i))
            parent[max(left, right)] = min(left, right)
    for i, row in enumerate(rows):
        yield "cb", rows[root(i)][0], *row


def load(data: Path):
    """Yield suite, group, item, premise, hypothesis, binary label. Always offline."""
    files = {}
    for name in FILES:
        with (data / name).open("rb") as src:
            files[name] = _read(src, name)
    rows = [*_cad(files), *_cb(files["cb.zip"])]
    if (len({r[2] for r in rows}) != len(rows)
            or Counter((r[0], r[-1]) for r in rows)
            != {("cad", 0): 1298, ("cad", 1): 622, ("cb", 0): 168, ("cb", 1): 138}):
        raise ValueError("Unexpected item IDs or class counts")
    yield from sorted(rows, key=lambda r: (r[0], _id(r[2])))


def contrasts(data: Path):
    """Yield CAD group, original item, revised item, edited side for direct comparisons."""
    for suite, group, item, *_ in load(data):
        if suite == "cad" and item != group + "-o":
            side = "premise" if item.startswith(group + "-p") else "hypothesis"
            yield group, group + "-o", item, side


def pair_ids(rows):
    """Choose one direct revision per CAD family, independent of labels and predictions."""
    ids = {item for suite, _, item, *_ in rows if suite == "cad"}
    pairs = []
    for anchor in sorted(item for item in ids if item.endswith("-o")):
        group = anchor[:-2]
        role = ROLES[1 + int(_id("pair/" + group), 16) % 4]
        revision = group + "-" + role
        if revision not in ids:
            raise ValueError("Expected complete families")
        pairs.append((anchor, revision))
    return pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--fetch", action="store_true", help="download missing inputs")
    args = parser.parse_args()
    if args.fetch:
        fetch(args.data)
    rows = list(load(args.data))
    for suite in ("cad", "cb"):
        part = [r for r in rows if r[0] == suite]
        print(suite, len(part), "items,", len({r[1] for r in part}), "groups,",
              sum(r[-1] for r in part), "positive")
    print("Ordered UTF-8 JSONL SHA-256", hashlib.sha256(b"".join(
        (json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        for r in rows)).hexdigest())
