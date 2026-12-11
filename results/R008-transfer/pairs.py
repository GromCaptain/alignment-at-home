"""Report frozen pair diagnostics and exploratory human edit results. See pairs.md."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean, stdev
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exam
import learner

SIDES = ("premise", "hypothesis")
DIRECTIONS = ("10", "01", "00")
SEEDS = range(100, 110)


def summary(rows):
    """One vector per family, one coordinate per seed. Each gets equal weight."""
    families = [mean(row) for row in rows]
    seeds = [mean(col) for col in zip(*rows, strict=True)]
    return dict(mean=mean(families), family_se=stdev(families)/len(families)**.5,
                seed_min=min(seeds), seed_max=max(seeds))


def compare(groups):
    """Paired hypothesis minus premise contrast with family membership checked."""
    a, b = [groups[s] for s in SIDES]
    assert a.keys() == b.keys()
    return summary([[y-x for x, y in zip(a[g], b[g], strict=True)] for g in a])


def triplet(labels, scores):
    assert len(labels) == len(scores) == 3 and sum(labels) == 1
    right = labels.index(1)
    high = max(scores)
    return (scores[right] == high)/scores.count(high)


def events(y, z, u, v):
    a, b = int(u >= 0), int(v >= 0)
    return dict(original=a == y, revised=b == z, both=(a == y and b == z),
                flip=a != b, both_wrong=(a != y and b != z))


def bounds(families):
    """Best possible perfect-family rate, at a shared or local logit threshold."""
    jumps = defaultdict(int)
    feasible = 0
    for endpoints in families:
        lo = max(v for y, v in endpoints if not y)
        hi = min(v for y, v in endpoints if y)
        # A family passes exactly for thresholds in (lo, hi].
        if lo < hi:
            feasible += 1
            jumps[lo] += 1
            jumps[hi] -= 1
    count = high = 0
    for z in sorted(jumps):
        count += jumps[z]
        high = max(high, count)
    assert count == 0 and high <= feasible
    return high/len(families), feasible/len(families)


def direct(data, models):
    items = {i: (learner.features(p, h), y) for suite, _, i, p, h, y in exam.load(data)
             if suite == "cad"}
    links = list(exam.contrasts(data))
    families = defaultdict(lambda: defaultdict(list))
    for group, a, b, side in links:
        part = families[group][side]
        if not part:
            part.append(a)
        assert a == part[0] and b not in part
        part.append(b)
    assert len(families) == 384 and len(links) == 1536
    counts = defaultdict(int)
    collisions = defaultdict(int)
    for _, a, b, side in links:
        x, y = items[a]
        t, z = items[b]
        counts[side, f"{y}{z}"] += 1
        collisions[side, f"{y}{z}"] += x == t
    out = {}
    for family, score in (("policy", learner.score), ("logistic", learner.baseline)):
        # Average repeated revisions within a family before calculating dispersion.
        cells = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        ranks = {s: defaultdict(list) for s in SIDES}
        perfect = defaultdict(list)
        ceilings = []
        for model in models:
            logits = {i: score(model, x) for i, (x, _) in items.items()}
            tables = []
            for g, sides in families.items():
                correct = True
                ids_all = set(sides["premise"] + sides["hypothesis"])
                assert len(ids_all) == 5
                tables.append([(items[i][1], logits[i]) for i in ids_all])
                for side in SIDES:
                    ids = sides[side]
                    labels = [items[i][1] for i in ids]
                    scores = [logits[i] for i in ids]
                    ranks[side][g].append(triplet(labels, scores))
                    correct &= all((s >= 0) == y for s, y in zip(scores, labels))
                    current = defaultdict(lambda: defaultdict(list))
                    for z, v in zip(labels[1:], scores[1:]):
                        d = f"{labels[0]}{z}"
                        for key, value in events(labels[0], z, scores[0], v).items():
                            current[d][key].append(value)
                    for d, metrics in current.items():
                        for key, values in metrics.items():
                            cells[d, side][key][g].append(mean(values))
                perfect[g].append(int(correct))
            ceilings.append(bounds(tables))
            assert mean(x[-1] for x in perfect.values()) <= ceilings[-1][0]
        report = dict(perfect=summary(list(perfect.values())), rank={
            **{s: summary(list(ranks[s].values())) for s in SIDES}, "difference": compare(ranks)})
        for name, rates in zip(("shared_ceiling", "local_ceiling"), zip(*ceilings)):
            report[name] = dict(mean=mean(rates), seed_min=min(rates), seed_max=max(rates))
        for d in DIRECTIONS:
            report[d] = {}
            groups = {s: cells[d, s]["both"] for s in SIDES}
            report[d]["difference"] = compare(groups)
            for s in SIDES:
                assert counts[s, d] == len(groups[s])*(2 if d == "10" else 1)
                detail = {k: summary(list(g.values())) for k, g in cells[d, s].items()}
                report[d][s] = dict(pairs=counts[s, d], families=len(groups[s]),
                                    identical_features=collisions[s, d], **detail)
        out[family] = report
    return out


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    return round(obj, 7) if isinstance(obj, float) else obj


def run(data, models, known, external):
    fitted = [json.loads((models/f"official-{i}.json").read_text()) for i in SEEDS]
    frozen = {}
    for folder, name, n in ((known, "SICK", 4906), (external, "cad", 384)):
        report = json.loads((folder/"causal.json").read_text())[name]
        assert report["n"] == n and report["models"] == len(fitted)
        frozen[name] = report
    return rounded(dict(frozen=frozen, direct=direct(data, fitted)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "models", "known", "external"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    result = run(args.data, args.models, args.known, args.external)
    if args.check:
        if result != json.loads(args.check.read_text()):
            raise SystemExit("Aggregate mismatch")
        print("Pair aggregates match")
    else:
        print(json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False))
