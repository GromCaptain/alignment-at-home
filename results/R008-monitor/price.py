"""Smallest third-vote budget. Sensitivity to missing responses and drift."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import service
import votes


def minimum(worlds, hidden, replace, limit, target=votes.TARGET):
    # First six inequalities enforce action probabilities. Then each world
    # has cost, error and coverage rows, in that order.
    cap = F(0)
    while cap <= 1:
        value, rule, dual = service.solve(worlds, hidden, replace, limit, cap)
        if value >= target:
            return cap, rule
        slope = sum(dual[6::3])
        if not slope:
            break
        cap += (target-value)/slope
    return None, {}


def completions(rows):
    out = set(service.worlds(rows))
    for order in (0, 1):
        possible = {votes.counts(rows, order)}
        for row in rows:
            vals = row[1+3*order:4+3*order]
            if 0 not in vals:
                continue
            states = [sum(w*(x != row[0]) for w, x in zip((4, 2, 1), filled))
                      for filled in product(*[(v,) if v else (1, 2) for v in vals])]
            for _ in range(row[-1]):
                possible = {tuple(x+int(j == i) for j, x in enumerate(n))
                            for n in possible for i in states}
        for n in possible:
            assert sum(n) == sum(r[-1] for r in rows)
            out.update(votes.endpoints(n))
    return sorted(out)


def contaminate(worlds, eps):
    for n in worlds:
        for i in range(8):
            yield tuple((1-eps)*F(v, sum(n))+eps*(j == i) for j, v in enumerate(n))


def main():
    data = json.loads(votes.SOURCE.read_text())["counts"]
    cases = [("Natural", 5, 4), ("GPTInst", 10, 1), ("Manual", 20, 4)]
    for suffix, limit, hidden in cases:
        rows = next(v for k, v in data.items() if k.endswith("/"+suffix))
        w = sorted(set(service.worlds(rows)))
        expanded = completions(rows)
        print(suffix, limit, "hidden bit", hidden, "veto only")
        for label, ws in [("complete", w), ("all fills plus complete", expanded),
                          ("1% contamination of complete", list(contaminate(w, F(1, 100))))]:
            cap, rule = minimum(ws, hidden, False, F(limit, 100))
            print(label, "minimum", cap, "rule", {k: str(v) for k, v in rule.items()})
            if cap:
                assert service.solve(ws, hidden, False, F(limit, 100),
                                     cap-F(1, 1000000))[0] < votes.TARGET
            if cap is None:
                assert service.solve(ws, hidden, False, F(limit, 100), 1)[0] < votes.TARGET


if __name__ == "__main__":
    main()
