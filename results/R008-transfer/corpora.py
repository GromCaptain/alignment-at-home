"""Read pinned data as data. See sources.md for scope and rights."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile

FILES = {
    "sick.zip": ("https://zenodo.org/records/2787612/files/SICK.zip",
                 "da272af924399fc2de4889ed55383e38822c10d16c4a949a89d597d09a0b7912"),
    "rte.zip": ("https://raw.githubusercontent.com/nltk/nltk_data/"
                "550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages/corpora/rte.zip",
                "2f806ead4d53171601254747c3b7c97d758e63a6ef54e3c010a6d62885ab214a"),
}


def checked(data, name):
    if sha256(data).hexdigest() != FILES[name][1]:
        raise ValueError(f"Different source bytes for {name}")
    return data


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, (url, _) in FILES.items():
        path = folder/name
        if path.exists():
            checked(path.read_bytes(), name)
            continue
        with urlopen(url, timeout=60) as response:
            data = checked(response.read(5_000_001), name)
        with path.open("xb") as f:
            f.write(data)


def archive(folder, name):
    return ZipFile(BytesIO(checked((folder/name).read_bytes(), name)))


def normalized(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def components(families):
    """Transitive links through any shared nonempty normalized string."""
    parent = list(range(len(families)))
    owner = {}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, family in enumerate(families):
        for text in family:
            key = normalized(text)
            if key:
                a, b = root(i), root(owner.setdefault(key, i))
                parent[max(a, b)] = min(a, b)
    return [str(root(i)) for i in range(len(parent))]


def sick(folder):
    with archive(folder, "sick.zip") as z:
        rows = list(csv.DictReader(z.read("SICK.txt").decode("utf-8-sig").splitlines(),
                                   delimiter="\t", quoting=csv.QUOTE_NONE))
    groups = components([[r["sentence_"+side+suffix] for side in "AB"
                          for suffix in ("", "_original")] for r in rows])
    assert len(rows) == len({r["pair_ID"] for r in rows}) == 9840
    out = dict(TRAIN=[], TRIAL=[], TEST=[])
    for r, group in zip(rows, groups):
        a, b = r["sentence_A"], r["sentence_B"]
        y = int(r["entailment_label"] == "ENTAILMENT")
        assert y == int(r["entailment_AB"] == "A_entails_B")
        assert r["entailment_BA"] in ("B_entails_A", "B_neutral_A", "B_contradicts_A")
        rev = int(r["entailment_BA"] == "B_entails_A")
        out[r["SemEval_set"]].append((group, r["pair_ID"], a, b, y, rev))
    assert list(map(len, out.values())) == [4439, 495, 4906]
    return out


def rte(folder):
    with archive(folder, "rte.zip") as z:
        for i in (1, 2, 3):
            data = z.read(f"rte/rte{i}_test.xml")
            # No external DTD resolution. Only the pinned XML is accepted.
            root = ET.fromstring(data)
            rows = []
            for item in root:
                label = item.get("value") or item.get("entailment")
                assert label in ("TRUE", "FALSE", "YES", "NO")
                p, h = ["".join(item.find(tag).itertext()).strip() for tag in ("t", "h")]
                assert p and h
                rows.append((item.get("id"), p, h, int(label in ("TRUE", "YES"))))
            assert len(rows) == 800
            groups = components([r[1:3] for r in rows])
            for group, row in zip(groups, rows):
                yield (f"RTE{i}", group, *row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.fetch:
        fetch(args.data)
    for name, rows in sick(args.data).items():
        print(name, len(rows), len({r[0] for r in rows}))
    print("RTE test rows", len(list(rte(args.data))))
