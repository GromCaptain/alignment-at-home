"""Replay frozen subgroup results and compute exploratory controls offline."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpora
import discovery as d
import exam
import study

PERMUTATIONS = 12


def mean_present(xs):
    observed = [v for v in xs if v is not None]
    return mean(observed) if observed else None


def matched(order, positive, flags, stratify):
    """Same count, optionally separately for predicted negatives and positives."""
    remaining = Counter((p if stratify else None) for p, f in zip(positive, flags) if f)
    selected = [False]*len(flags)
    for i in order:
        key = positive[i] if stratify else None
        if remaining[key]:
            selected[i] = True
            remaining[key] -= 1
    assert not any(remaining.values())
    return selected


def group_summary(groups, vectors):
    """Keep predictions on the same row together across seeds."""
    if any(len(v) != len(groups) for v in vectors):
        raise ValueError("Unpaired rows")
    averaged = [1000*mean(v) for v in zip(*vectors)]
    return d._cluster_ratio(groups, averaged, [1]*len(groups))


def row_control(rows, fitted, kind):
    groups, errors, positive, xs = d._data(rows)
    flags = d._flags(fitted[kind], xs)
    order = sorted(range(len(rows)), key=lambda i: (abs(rows[i][-1]), d._tie(rows[i])))
    vectors = {}
    stats = d._stats(flags, errors, positive)
    stats["review"] = sum(flags)/len(rows)
    stats["veto_gain"] = (stats["veto_fixed"]-stats["veto_harmed"])/len(rows)
    for label, stratify in (("margin", False), ("sign", True)):
        ref = matched(order, positive, flags, stratify)
        delta = [a-b for a, b in zip(flags, ref)]
        vectors[label] = [e*t for e, t in zip(errors, delta)]
        vectors[label+"_veto"] = [t*p*(2*e-1) for t, p, e in zip(delta, positive, errors)]
        if not stratify:
            stats["margin_caught"] = sum(e and r for e, r in zip(errors, ref))
    return groups, stats, vectors


def summarize(runs):
    groups = runs[0][0]
    assert all(g == groups for g, _, _ in runs)
    fields = ("review", "precision", "recall", "lift", "caught", "margin_caught",
              "retained_error", "veto_fixed", "veto_harmed", "veto_gain")
    out = {k: mean_present(s[k] for _, s, _ in runs) for k in fields}
    out["active"] = sum(s["flagged"] > 0 for _, s, _ in runs)
    out["all_flagged"] = sum(s["review"] == 1 for _, s, _ in runs)
    for key in runs[0][2]:
        vectors = [v[key] for _, _, v in runs]
        out[key] = group_summary(groups, vectors)
        if key == "margin":
            out["wins_ties"] = [sum(sum(v) > 0 for v in vectors),
                                sum(sum(v) == 0 for v in vectors)]
    return out


def change(source, target):
    """Target minus source advantage over the respective matched queues."""
    vectors = []
    for (g, _, a), (h, _, b) in zip(source, target, strict=True):
        assert g == h == source[0][0]
        vectors.append([y-x for x, y in zip(a["margin"], b["margin"], strict=True)])
    return group_summary(source[0][0], vectors)


def excess(rows, fitted):
    """Extra errors caught per 1,000 decisions over uniform review at realized count."""
    _, errors, _, xs = d._data(rows)
    flags = d._flags(fitted["rule"], xs)
    return 1000*(sum(e and f for e, f in zip(errors, flags))-sum(flags)*mean(errors))/len(rows)


def placebo(rows, rng):
    errors = [(z >= 0) != y for _, _, _, y, z in rows]
    rng.shuffle(errors)
    return [(g, p, h, int((z >= 0) != e), z) for (g, p, h, _, z), e in zip(rows, errors)]


def optimism(train, rest, fitted, tag):
    assert not ({r[0] for r in train} & {r[0] for r in rest})
    assert len({r[0] for r in rest}) == len(rest)
    rng = Random("subgroups/"+tag)
    simulated = []
    for _ in range(PERMUTATIONS):
        fake = placebo(train, rng)
        rule = d.discover(fake)
        simulated.append((excess(fake, rule), excess(rest, rule)))
    return [excess(train, fitted), excess(rest, fitted), *map(mean, zip(*simulated))]


def split(rows, name):
    rows = study.shuffle(rows, "ties/"+name)
    reps = study.representatives(rows, "target/"+name)
    n = min(128, len(reps)//3)
    support = reps[:n]
    seen = {r[0] for r in support}
    return support, [r for r in rows if r[0] not in seen], reps[n:]


def load_sets(folder):
    sick = corpora.sick(folder)
    suites = defaultdict(list)
    for name, *row in [*corpora.rte(folder), *exam.load(folder)]:
        suites[name].append(row)
    suites["SICK"] = suites["reverse"] = sick["TEST"]
    return study.representatives(sick["TRIAL"], "source"), suites


def replay(data, models, known, external):
    trial, suites = load_sets(data)
    source_groups = {r[0] for r in trial[:128]}
    counts = {}
    scores = defaultdict(lambda: defaultdict(list))
    gaps = defaultdict(list)
    rules = defaultdict(Counter)
    for seed in study.SEEDS:
        model = json.loads((models/f"official-{seed}.json").read_text())
        recorded = {}
        for directory in (known, external):
            batch = json.loads((directory/f"seed-{seed}.json").read_text())
            assert not recorded.keys() & batch.keys()
            recorded.update(batch)
        assert recorded.keys() == suites.keys()
        dev = study.search_rows([study.point(model, r) for r in trial])
        source = d.discover(dev[:128])
        gaps["source"].append(optimism(dev[:128], dev[128:], source, f"source/{seed}"))
        rules["source"][source["rule"]["name"]] += 1
        for name, raw in suites.items():
            rows = study.search_rows([study.point(model, r, name == "reverse") for r in raw])
            train, rest, reps = split(rows, name)
            target = d.discover(train)
            rules[name][target["rule"]["name"]] += 1
            original = recorded[name]["transfer"]
            assert original["labels"] == len(train)
            for label, fitted in (("source", source), ("target", target)):
                assert d.evaluate(fitted, rest) == original[label+"_rule"]
                for kind in ("rule", "single"):
                    scores[name][label+"_"+kind].append(row_control(rest, fitted, kind))
            assert d.compare(target, source, rest) == original["change"]
            gaps[name].append(optimism(train, reps, target, f"{name}/{seed}"))
            detail = dict(labels=len(train), n=len(rest), groups=len(reps))
            if name in ("SICK", "reverse"):
                disjoint = [r for r in rest if r[0] not in source_groups]
                detail.update(disjoint_n=len(disjoint),
                              disjoint_groups=len({r[0] for r in disjoint}))
                for label, fitted in (("source", source), ("target", target)):
                    scores[name][label+"_disjoint"].append(row_control(disjoint, fitted, "rule"))
            assert counts.setdefault(name, detail) == detail
        print("verified", seed, file=sys.stderr, flush=True)
    return dict(seeds=len(study.SEEDS), permutations=PERMUTATIONS,
                source_fit=128, source_check=len(trial)-128, counts=counts,
                optimism={k: list(map(mean, zip(*v))) for k, v in gaps.items()},
                rules=dict(rules),
                change={k: change(v["source_rule"], v["target_rule"]) for k, v in scores.items()},
                scores={k: {label: summarize(runs) for label, runs in suite.items()}
                        for k, suite in scores.items()})


def compact(value):
    if isinstance(value, dict):
        return {k: compact(v) for k, v in value.items()}
    if isinstance(value, list):
        return [compact(v) for v in value]
    return round(value, 6) if isinstance(value, float) else value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("data", "models", "known", "external"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print(json.dumps(compact(replay(**vars(args))), sort_keys=True,
                     separators=(",", ":"), allow_nan=False))
