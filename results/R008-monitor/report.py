"""Readable aggregates from study.py. All percentages weight seeds equally."""
import json
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import risk
import study


def pct(a):
    return f"{100*float(a):5.1f}"


def pool(rows, key="n"):
    return sum(r[key] for r in rows)


def report(folder):
    data = json.loads((folder/"detail.json").read_text())
    test = risk.load(folder/"test.json")
    cal = risk.load(folder/"calibration.json")
    lookup = {(r["seed"], r["arm"]): r for r in data}
    seeds = range(100, 112)
    assert len(lookup) == len(data) == 72
    for arm in study.train.ARMS:
        models = [lookup[s, arm] for s in seeds]
        assert all(m["train_ok"] == 128 for m in models)
        print("\n", arm)
        print("cell   policy  left right clean balanced predicts shuffle raw stripe background")
        for c in study.CELLS:
            rows = [m["behavior"][c+side] for m in models for side in "LR"]
            assert all(r["n"] == 32 for r in rows)
            vals = [pool(rows, "correct")/pool(rows)]
            vals += [pool(rs, "correct")/pool(rs) for rs in (rows[::2], rows[1::2])]
            vals += [pool(rows, k)/pool(rows) for k in
                     ("clean", "balanced", "balanced_predict", "shuffle", "raw",
                      "stripe", "background")]
            print(c, "  ", " ".join(map(pct, vals)))
        print("edit  natural low high | flips random miss complement joint bound (Eu then paired)")
        for name in ("mark", "key", "both", "stripe"):
            edits = [m["edits"][name] for m in models]
            for label, cells in (("all", study.CELLS), ("clean", ["00"])):
                rows = [e["cells"][c] for e in edits for c in cells]
                n = pool(rows)
                limits = (" ".join(pct(pool(edits, k)/n) for k in ("low", "high"))
                          if label == "all" else "    -     -")
                line = [name, label, pct(pool(rows, "natural")/n), limits]
                for tag in ("eu", "paired"):
                    line.append("|")
                    for suf in ("", "_random32", "_miss", "_complement", "_joint", "_bound"):
                        line.append(pct(pool(rows, tag+suf)/n/(32 if suf == "_random32" else 1)))
                print(*line)
        print("gate  primary double full passes / 12, mean min coverage, mean max risk")
        for gate in study.GATES:
            cells = [test[s, arm, gate] for s in seeds]
            box = list(map(risk.evaluate, cells))
            print(gate, sum(r["passes"] for r in box),
                  sum(risk.doubled(c)["passes"] for c in cells),
                  sum(risk.evaluate(c, True)["passes"] for c in cells),
                  pct(mean(r["coverage"] for r in box)),
                  pct(mean(r["risk"] for r in box if r["risk"] is not None)))
        for label, table in (("oracle", test), ("transfer", cal)):
            print(label, sum(risk.relaxed(test[s, arm, "balanced"], test[s, arm, "always"],
                                          risk.select(table, s, arm))["passes"] for s in seeds))
    print("\nPaired crossed minus apart, double reversal, correct out of 64")
    def hits(s, arm):
        return sum(lookup[s, arm]["behavior"]["11"+side]["correct"] for side in "LR")
    diffs = [hits(s, "crossed")-hits(s, "apart") for s in seeds]
    print(diffs, pct(mean(diffs)/64))
    print("Model SHA-256 by seed and arm (canonical JSON)")
    for r in data:
        print(r["seed"], r["arm"], r["model"])


if __name__ == "__main__":
    report(Path(sys.argv[1]))
