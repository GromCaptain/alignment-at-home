"""One-command author replay. Use --full for training and archival calculations."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import integer
import study
import train


def run(script, *args, reference=None):
    print(script, *args, flush=True)
    proc = subprocess.run([sys.executable, "-I", "-B", HERE/(script+".py"), *args],
                          cwd=HERE, stdout=subprocess.PIPE, check=True)
    lines = proc.stdout.decode("ascii").splitlines()
    if reference:
        wanted = (HERE/reference).read_text(encoding="ascii").splitlines()
        if wanted != lines:
            first = next((i for i, (x, y) in enumerate(zip(wanted, lines), 1) if x != y),
                         1+min(len(wanted), len(lines)))
            raise ValueError(f"{reference} differs at line {first}. Run {script}.py separately.")
    return lines


def controls():
    fit, cal, test = map(set, study.splits(False))
    training = set(train.examples("train"))
    assert [len(x) for x in (training, fit, cal, test)] == [512, 128, 128, 256]
    assert training | fit | cal | test == set(product((-1, 1), repeat=10))
    for seed in range(100, 112):
        for arm, expected in zip(train.ARMS, ((32, 0, 0, 0), (24, 0, 8, 0),
                (16, 8, 8, 0), (24, 0, 0, 8), (20, 4, 4, 4), (8, 8, 8, 8)), strict=True):
            rows = set(train.training_rows(seed, arm))
            assert rows <= training and len(rows) == 128
            for key, mark in product((-1, 1), repeat=2):
                counts = Counter(study.cell(x) for x in rows if x[:2] == (mark, key))
                assert tuple(counts[k] for k in study.CELLS) == expected
            assert all((-m, k, -s, -b, *z) in rows for m, k, s, b, *z in rows)
    # Check ridge against normal equations, including unpenalized intercept.
    xs = [[1, 1], [1, 0], [1, -1], [2, 1], [4, -2]]
    ys = [-1, 1, 1, -1, 1]
    p, b = study.ridge(xs, ys)
    residual = [y-b-sum(v*w for v, w in zip(x, p)) for x, y in zip(xs, ys)]
    assert abs(sum(residual)) < 1e-10
    for w, col in zip(p, zip(*xs)):
        assert abs(sum(v*r for v, r in zip(col, residual))-w) < 1e-10
    # Check discrete minorants at every integer on overlapping small intervals.
    for a in range(-96, 80, 7):
        for b in (a, a+11, a+49):
            intercept, slope = integer.line(a, b, 1, 14, 7)
            assert all(intercept+slope*i <= integer.activation(i, 1, 14, 7)
                       for i in range(a, b+1))
    # Small exhaustive lattice cross-check with a real converted model.
    net = integer.quantize(json.loads((HERE/"weights.json").read_text())[0], 1)
    for bits in product((-1, 1), repeat=4):
        ok = all(study.sign(integer.score(net, bits+z, 1)) == bits[0]*bits[1]
                 for z in product((-1, 0, 1), repeat=6))
        assert integer.check(net, bits, 1)[0] == ("proved" if ok else "wrong")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    controls()
    for name in ("geometry", "risk"):
        run(name)
    for name in ("votes", "service", "price", "audit", "box", "integer"):
        run(name, reference=("discrete" if name == "integer" else name)+".txt")
    if args.full:
        run("gradient")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"run"
            run("study", out)
            for name, expected in {
                "detail": "311eda921c49a1532f346283829aa83fd287a5a0b6d1d0465190d92fe424c527",
                "test": "406c83d5927430c458cba40e60d2b7f0d4cd1132c220989d42841bb7ee344753",
                "calibration": "82bdc7f8aaa1de7fd728de9254b6aedf71c08f4cffc07ae3cfad0c0f56c437a6",
            }.items():
                assert study.digest(json.loads((out/(name+".json")).read_text())) == expected, name
            run("report", out, reference="report.txt")
            assert len(run("risk", out/"test.json", out/"calibration.json")) == 433
            budget = run("budget", "--all", "--csv", out/"budget.csv")
            assert len((out/"budget.csv").read_text().splitlines()) == 38881
            assert any(line.startswith("apart 32 mixed hidden 100.00 100.00 100.00") for line in budget)
        fidelity = run("fidelity")
        assert any("3072 2384 2682" in line and "2752" in line for line in fidelity)
        run("triple", reference="triple.txt")
        run("dose", reference="dose.txt")
        run("box", "--refit", reference="box.txt")
    print("Selected Python checks passed. Lean is separate.")


if __name__ == "__main__":
    main()
