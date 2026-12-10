"""Paired source-to-target replay. No network. Generated files stay local."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import causal
import corpora
import discovery
import learner
import monitor

SEEDS = range(100, 110)


def dump(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def save(path, obj):
    with path.open("x", encoding="ascii") as f:
        f.write(dump(obj)+"\n")


def shuffle(rows, name):
    out = list(rows)
    Random("transfer/"+name).shuffle(out)
    return out


def grouped(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r[0]].append(r)
    return groups


def representatives(rows, name):
    return [items[0] for items in grouped(shuffle_by_group(rows, name)).values()]


def shuffle_by_group(rows, name):
    groups = grouped(rows)
    rng = Random("groups/"+name)
    order = sorted(groups)
    rng.shuffle(order)
    for g in order:
        items = groups[g]
        rng.shuffle(items)
        yield from items


def prepare(folder, out, shadow):
    data = corpora.sick(folder)
    train = data["TRAIN"]
    if shadow:
        # Keep the largest component for training. Block a quarter of the rest.
        hold = held_groups(train)
        blocked = [r for r in train if r[0] not in hold]
        random_rows = shuffle(train, "matched-size")[:len(blocked)]
        sets = {"blocked": blocked, "random": random_rows}
    else:
        sets = {"official": train}
    for name, rows in sets.items():
        for seed in SEEDS:
            path = out/f"{name}-{seed}.json"
            if path.exists():
                raise FileExistsError(path)
            model = learner.fit([r[2:5] for r in rows], seed)
            save(path, model)
            print(name, seed, len(rows), hashlib.sha256(dump(model).encode()).hexdigest(),
                  flush=True)


def held_groups(rows):
    counts = Counter(r[0] for r in rows)
    biggest = max(counts, key=counts.get)
    return set(shuffle(sorted(set(counts)-{biggest}), "blocked")[:len(counts)//4])


@lru_cache(maxsize=60000)
def features(p, h):
    return learner.features(p, h)


def point(model, row, reverse=False):
    g, i, p, h, y = row[:5]
    if reverse:
        p, h, y = h, p, row[5]
    x = features(p, h)
    hidden = learner.hidden(model, x)
    w, b = learner.head(model)
    return (g, i, p, h, y, x, hidden, monitor.dot(w, hidden)+b, learner.baseline(model, x))


def pair(a, b):
    assert a[0] == b[0]
    return a[0], a[5], a[6], a[4], b[5], b[6], b[4]


def search_rows(rows):
    return [(r[0], r[2], r[3], r[4], r[7]) for r in rows]


def calibrate(fit, rows):
    scored = [monitor.predict(fit, r) for r in rows]
    return {k: monitor.cut([s[k] for s in scored]) for k in scored[0]}


def limits(rows):
    correct = sum((r[7] >= 0) == r[4] for r in rows)
    return dict(n=len(rows), groups=len(grouped(rows)), positives=sum(r[4] for r in rows),
                oracle_veto=monitor.oracle(rows), oracle_replace=monitor.oracle(rows, True),
                perfect_veto_possible=25*correct >= 19*len(rows))


def test(rows, fitted, cuts, name):
    audit = shuffle(range(len(rows)), "audit/"+name)
    scores = [monitor.predict(fitted, r) for r in rows]
    return monitor.compare(rows, scores, cuts, audit)


def evaluate(name, rows, fitted, cuts, rule):
    rows = shuffle(rows, "ties/"+name)
    assert len({r[1] for r in rows}) == len(rows)
    result = dict(limits=limits(rows), frozen=test(rows, fitted, cuts, name))
    reps = representatives(rows, "target/"+name)
    n = min(128, len(reps)//3)
    if n < 8:
        return result
    support = reps[:n]
    seen = {r[0] for r in support}
    rest = [r for r in rows if r[0] not in seen]
    local = monitor.fit(support)
    # No extra target labels for thresholds. Compare by unlabeled quota on rest.
    # The in-sample cut below is a diagnostic only, never an audit guarantee.
    local_cuts = calibrate(local, support)
    found = discovery.discover(search_rows(support))
    result["transfer"] = dict(labels=n, limits=limits(rest),
        source=test(rest, fitted, cuts, name+"/rest"),
        target=test(rest, local, local_cuts, name+"/rest"),
        source_rule=discovery.evaluate(rule, search_rows(rest)),
        target_rule=discovery.evaluate(found, search_rows(rest)),
        change=discovery.compare(found, rule, search_rows(rest)))
    return result


def shadow_eval(data, models, out):
    hold = held_groups(data["TRAIN"])
    evaluation = [r for r in data["TEST"] if r[0] in hold]
    trial = [r for r in data["TRIAL"] if r[0] not in hold]
    reps = representatives(trial, "source")
    result = {}
    for name in ("official", "random", "blocked"):
        result[name] = []
        for seed in SEEDS:
            m = json.loads((models/f"{name}-{seed}.json").read_text())
            dev = [point(m, r) for r in reps]
            fit = monitor.fit(dev[:128])
            rows = shuffle([point(m, r) for r in evaluation], "shadow")
            result[name].append(test(rows, fit, calibrate(fit, dev[128:]), "shadow"))
    save(out/"shadow.json", dict(groups=len(hold), n=len(evaluation), result=result))


def run(folder, models, out, external):
    data = corpora.sick(folder)
    tests, pair_ids = defaultdict(list), {}
    if external:
        import exam
        for row in exam.load(folder):
            tests[row[0]].append(row)
        for name, rows in tests.items():
            pair_ids[name] = list(exam.pair_ids(rows))
            tests[name] = [r[1:] for r in rows]
    else:
        for name, *row in corpora.rte(folder):
            tests[name].append(row)
        tests["SICK"] = data["TEST"]
        tests["reverse"] = data["TEST"]
    assert tests
    paired = defaultdict(list)
    for seed in SEEDS:
        print("score", seed, flush=True)
        model = json.loads((models/f"official-{seed}.json").read_text())
        trial = data["TRIAL"]
        dev = [point(model, r) for r in representatives(trial, "source")]
        fitted = monitor.fit(dev[:128])
        cuts = calibrate(fitted, dev[128:])
        rule = discovery.discover(search_rows(dev[:128]))
        cf = causal.fit([pair(point(model, r), point(model, r, True)) for r in trial],
                        *learner.head(model), seed)
        results = {}
        for name, raw in tests.items():
            rows = [point(model, r, name == "reverse") for r in raw]
            results[name] = evaluate(name, rows, fitted, cuts, rule)
            if name == "SICK":
                pairs = [pair(a, point(model, r, True)) for a,r in zip(rows, raw)]
            else:
                index = {r[1]: r for r in rows}
                pairs = [pair(index[a], index[b]) for a,b in pair_ids.get(name, [])]
            if pairs:
                paired[name].append(causal.evaluate(cf, pairs))
        save(out/f"seed-{seed}.json", results)
    save(out/"causal.json", {name: causal.summarize(values) for name, values in paired.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["train", "train-shadow", "known", "external", "shadow"])
    parser.add_argument("data", type=Path)
    parser.add_argument("models", type=Path)
    parser.add_argument("out", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action.startswith("train"):
        args.models.mkdir(parents=True, exist_ok=True)
        prepare(args.data, args.models, args.action == "train-shadow")
    else:
        if args.out is None:
            parser.error("supply a new output directory")
        args.out.mkdir()
        if args.action == "shadow":
            shadow_eval(corpora.sick(args.data), args.models, args.out)
        else:
            run(args.data, args.models, args.out, args.action == "external")


if __name__ == "__main__":
    main()
