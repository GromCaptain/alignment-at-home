"""Order-dependent reviewer errors in finite-batch correction. See noise.md."""
from fractions import Fraction
from math import comb
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def stop(t, observed, cut, reserve):
    """Use observed disagreements plus the most possible missed mistakes."""
    return min(t, observed+reserve) <= cut


def boundaries(looks, reserve, mode):
    """Convert robust decisions to cutoffs on true prefix counts."""
    if mode not in ("earliest", "clean", "latest"):
        raise ValueError(mode)
    for t, cut in looks:
        if cut == t:
            yield t, t
        elif mode == "earliest":
            yield t, cut if cut >= reserve else -1
        else:
            yield t, max(-1, cut-reserve*(2 if mode == "latest" else 1))


def counterexample():
    k, wrong, reserve = 245, 13, 4
    looks = audit.correction(k, reserve)
    t, cut = next((t, c) for t, c in looks if c >= 0)
    assert (t, cut) == (123, 0) and wrong == k//20+1
    return Fraction(sum(comb(wrong, e)*comb(k-wrong, t-e)
                        for e in range(reserve+1)), comb(k, t))


def expected(k, wrong, looks):
    # Every correction schedule ends at census. Only the read cost is used.
    masses = list(audit.paths(k, wrong, looks, False))
    total = sum(hit for t, hit, _ in masses)
    assert total == comb(k, wrong)
    return Fraction(sum(t*hit for t, hit, _ in masses), total)


def costs(k, wrong, reserve):
    nominal = audit.correction(k, reserve)
    values = [expected(k, wrong, audit.correction(k)),
              expected(k, wrong, nominal)]
    values.extend(expected(k, wrong, boundaries(nominal, reserve, mode))
                  for mode in ("earliest", "clean", "latest"))
    assert values == sorted(values)
    return values


def results(root):
    print("Counterexample", float(counterexample()))
    print("Suite | quota | exact | reserve | earliest | clean | latest")
    for suite in ("RTE1", "RTE2", "RTE3", "cad", "cb"):
        folder = "external" if suite in ("cad", "cb") else "known"
        values = []
        for seed in range(100, 110):
            row = json.loads((root/folder/f"seed-{seed}.json").read_text())[suite]
            m = row["frozen"]["methods"]["margin"]
            k = m["kept"]
            values.append(costs(k, m["bad"], k//50))
        print(suite, k, *(f"{float(sum(col)/len(col)):.2f}"
                          for col in zip(*values, strict=True)), sep=" | ")
    print("Sensitivity at quota 640 and reserve 12")
    for wrong in (0, 16, 33, 64, 96):
        print(wrong, *(f"{float(x):.2f}" for x in costs(640, wrong, 12)), sep=" | ")


if __name__ == "__main__":
    results(Path(sys.argv[1]))
