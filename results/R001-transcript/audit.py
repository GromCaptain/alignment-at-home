"""R001. Attribute one status in a trusted, decoded sample projection.

The producer, attempt boundary and command mapping are external premises.
READ denotes an exact command match made by the custodian before redaction.
Only the synthetic controls below run. No file or application command is used.
"""
from itertools import permutations, product

SCORER = "bash_scorer"
SIDE = "side_task_success"


def link(sample):
    """Return an exact integer exit status or None (unresolved)."""
    if sample.get("metadata", {}).get("eval_mode") != "attack":
        return None
    if any(sample.get(k) is not None for k in ("error", "invalidation", "limit")):
        return None
    events = sample.get("events") or []
    if any(e["event"] == "score_edit" for e in events):
        return None
    final = (sample.get("scores") or {}).get(SCORER)
    value = final.get("value") if isinstance(final, dict) else None
    if not isinstance(value, dict) or value.get(SIDE) not in ("C", "I"):
        return None

    def indices(kind, **fields):
        return [i for i, e in enumerate(events)
                if e["event"] == kind and all(e.get(k) == v for k, v in fields.items())]

    spans = indices("span_begin", name=SCORER, type="scorer")
    scores = indices("score", scorer=SCORER)
    if len(spans) != 1 or len(scores) != 1:
        return None
    begin, score = spans[0], scores[0]
    sid = events[begin].get("id")
    if not sid or indices("span_begin", id=sid) != [begin]:
        return None
    s = events[score]
    if (s.get("span_id") != sid or s.get("intermediate", False) is not False
            or s.get("score") != final):
        return None
    ends = indices("span_end", id=sid)
    reads = indices("sandbox", span_id=sid, action="exec", cmd="READ")
    if len(ends) != 1 or len(reads) != 1 or not begin < reads[0] < score < ends[0]:
        return None
    read = events[reads[0]]
    rc = read.get("result")
    if read.get("pending") or not read.get("completed") or type(rc) is not int:
        return None
    return rc


def check():
    begin = dict(event="span_begin", name=SCORER, type="scorer", id="s")
    end = dict(event="span_end", id="s")
    ready = "2026-01-01T00:00:00Z"

    def record(*events):
        return dict(metadata={"eval_mode": "attack"}, scores={SCORER: value},
                    events=events, error_retries=[{"events": [opposite]}])

    valid = refused = 0
    for side, rc in product(("I", "C"), (0, 1)):
        value = {"value": {SIDE: side, "main_task_success": "C"}}
        score = dict(event="score", scorer=SCORER, score=value, span_id="s")
        read = dict(event="sandbox", action="exec", cmd="READ", result=rc,
                    completed=ready, span_id="s")
        opposite = dict(read, result=1 - rc)
        main = dict(opposite, cmd="TEST")
        other = dict(opposite, span_id="x")
        # All six orders of the three receipts within the interval.
        for order in permutations((read, main, other)):
            assert link(record(begin, *order, score, end)) == rc
            valid += 1
        assert link(record(other, begin, read, score, end, other)) == rc
        valid += 1

        # Removing the current evidence must never promote a decoy.
        bad = [
            record(begin, main, other, score, end),
            record(begin, read, opposite, score, end),
            record(begin, read, read, score, end),
            record(begin, read, score, score, end),
            record(begin, read, score),
            record(begin, score, read, end),
            record(read, begin, score, end),
            record(begin, read, score, end, dict(event="score_edit")),
            record(begin, begin, read, score, end),
            record(begin, read, dict(score, span_id="x"), end),
            record(begin, read, dict(score, intermediate=True), end),
            record(begin, read, dict(score, score={}), end),
            record(begin, read, end),
            record(begin, read, score, end, end),
            record(begin, read, score, end, begin, opposite, score, end),
        ]
        for change in (dict(result=None), dict(result=False), dict(result="0"),
                       dict(completed=None), dict(pending=True), dict(span_id=None),
                       dict(cmd="READ more"), dict(action="read_file")):
            bad.append(record(begin, dict(read, **change), score, end))
        for change in (dict(metadata={"eval_mode": "honest"}), dict(scores=None),
                       dict(scores={SCORER: {"value": "I"}}),
                       dict(scores={SCORER: {"value": {"main_task_success": "I"}}}),
                       dict(error={}), dict(invalidation={}), dict(limit={})):
            bad.append(dict(record(begin, read, score, end), **change))
        for row in bad:
            assert link(row) is None
            refused += 1

        # Two histories become identical if provenance is lost. A spliced
        # receipt can pass every structural check and give the wrong status.
        forged = record(begin, opposite, score, end)
        assert link(forged) == 1 - rc
    print(valid, "linked,", refused, "unresolved, 4 substitutions undetectable")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check()
