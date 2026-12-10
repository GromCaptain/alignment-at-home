"""Fit simple error flags on labeled groups, then evaluate fixed flags elsewhere."""

import hashlib
import math
import re
from functools import lru_cache

import learner


_WORDS = "a the there someone person people no not by being with and or while in on to".split()
_SUFFIXES = ("ed", "ing", "ly")
_SIDE = _WORDS + ["ends_" + s for s in _SUFFIXES] + [
    "starts_article", "starts_there", "repeated_token", "pronoun", "quantifier",
    "relative_clause_cue", "comparative_cue", "has_digit", "has_comma",
]
NAMES = learner.NAMES + [
    side + "_cue_" + name for side in ("p", "h") for name in _SIDE
] + ["first_token_changes", "last_token_changes", "same_token_bag",
     "same_token_sequence", "added_types", "deleted_types", "reversed_shared_order"]


def _side(text, words):
    vocabulary = set(words)
    return [
        *(w in vocabulary for w in _WORDS),
        *(any(w.endswith(s) for w in words) for s in _SUFFIXES),
        bool(words and words[0] in ("a", "an", "the")),
        words[:1] == ["there"], len(vocabulary) < len(words),
        bool(vocabulary.intersection("he she it they his her its their him them".split())),
        bool(vocabulary.intersection("all each every any some many few both neither none".split())),
        bool(vocabulary.intersection(("who", "which", "that"))),
        bool(vocabulary.intersection(("more", "less", "than", "most", "least"))),
        any(w.isdigit() for w in words), "," in text,
    ]


@lru_cache(maxsize=16384)
def _features(p, h):
    a, b = [re.findall(r"[a-z]+|[0-9]+", s.lower()) for s in (p, h)]
    shared = set(a) & set(b)
    left = list(dict.fromkeys(w for w in a if w in shared))
    right = list(dict.fromkeys(w for w in b if w in shared))
    extra = _side(p, a) + _side(h, b) + [
        a[:1] != b[:1], a[-1:] != b[-1:], sorted(a) == sorted(b), a == b,
        len(set(b)-set(a)), len(set(a)-set(b)),
        len(left) >= 2 and left == right[::-1],
    ]
    x = tuple(learner.features(p, h)) + tuple(map(float, extra))
    assert len(x) == len(NAMES)
    return x


def _validate(rows):
    if any(not isinstance(g, str) or y not in (0, 1) or not math.isfinite(z)
           for g, _, _, y, z in rows):
        raise ValueError("Expected string groups, binary labels and finite logits")


def _ratio(a, b):
    return a/b if b else None


def _lower(k, n):
    # Wilson lower endpoint used only as a ranking penalty for small supports.
    z = 1.96
    r = k/n
    return (r + z*z/(2*n) - z*math.sqrt((r*(1-r)+z*z/(4*n))/n))/(1+z*z/n)


def _literals(rows, minimum):
    n = len(rows)
    all_bits = (1 << n)-1
    columns = zip(*(_features(p, h) for _, p, h, _, _ in rows))
    for name, col in zip(NAMES, columns):
        values = sorted(col)
        cuts = {values[(n-1)*j//4] for j in (1, 2, 3)}
        # Express the zero and one splits using observed lower-side values.
        for side in ([v for v in values if v <= 0], [v for v in values if v < 1]):
            if side:
                cuts.add(max(side))
        for cut in sorted(cuts - {values[-1]}):
            mask = sum(1 << i for i, value in enumerate(col) if value <= cut)
            for op, bits in (("<=", mask), (">", all_bits ^ mask)):
                if bits.bit_count() >= minimum:
                    yield (name, op, cut), bits


def _name(terms):
    return " AND ".join(f"{key} {op} {cut!r}" for key, op, cut in terms) or "flag nobody"


def discover(rows):
    """Use one labeled example per group. Return aggregate-only, JSON-safe rules."""
    _validate(rows)
    n = len(rows)
    if len({r[0] for r in rows}) != n:
        raise ValueError("Discovery requires one row per group")
    errors = sum(1 << i for i, (_, _, _, y, z) in enumerate(rows) if (z >= 0) != y)
    total = errors.bit_count()
    minimum = max(6, math.ceil(0.08*n))
    best = {}
    eligible = 0

    def consider(terms, bits):
        nonlocal eligible
        count = bits.bit_count()
        if not minimum <= count <= n//2:
            return
        k = (bits & errors).bit_count()
        if k < 3 or k*n <= total*count:
            return
        eligible += 1
        rank = (_lower(k, count), -len(terms), k)
        for kind in (("rule", "single") if len(terms) == 1 else ("rule",)):
            if kind not in best or rank > best[kind][0]:
                best[kind] = rank, terms, count, k

    literals = list(_literals(rows, minimum))
    for term, bits in literals:
        consider([term], bits)
    for i, (term, bits) in enumerate(literals):
        for other, mask in literals[:i]:
            if term[0] != other[0]:
                consider([other, term], mask & bits)
    result = dict(n=n, errors=total, minimum=minimum, eligible=eligible)
    for kind in ("rule", "single"):
        _, terms, count, k = best.get(kind, (None, [], 0, 0))
        result[kind] = dict(terms=[list(t) for t in terms], name=_name(terms),
                            flagged=count, caught=k, precision=_ratio(k, count),
                            recall=_ratio(k, total))
    return result


def _flags(rule, xs):
    terms = [(NAMES.index(key), op, cut) for key, op, cut in rule["terms"]]
    return [bool(terms) and all((x[j] <= c) if op == "<=" else (x[j] > c)
                                for j, op, c in terms) for x in xs]


def _stats(flags, errors, positive):
    n, total, k = len(flags), sum(errors), sum(flags)
    caught = sum(f and e for f, e in zip(flags, errors))
    fixed = sum(f and e and pos for f, e, pos in zip(flags, errors, positive))
    harmed = sum(f and not e and pos for f, e, pos in zip(flags, errors, positive))
    return dict(flagged=k, caught=caught, precision=_ratio(caught, k),
                recall=_ratio(caught, total), lift=_ratio(caught*n, k*total),
                retained_error=_ratio(total-caught, n-k), veto_fixed=fixed,
                veto_harmed=harmed, veto_accuracy=_ratio(n-total+fixed-harmed, n))


def _cluster_ratio(groups, numerator, denominator):
    """Ratio of row sums and cluster sandwich SE with a finite-group correction."""
    d = sum(denominator)
    value = _ratio(sum(numerator), d)
    if not d:
        return [None, None]
    residual = {}
    for g, a, b in zip(groups, numerator, denominator):
        residual[g] = residual.get(g, 0.0) + a-value*b
    m = len(residual)
    se = math.sqrt(m/(m-1)*math.fsum(r*r for r in residual.values()))/d if m > 1 else None
    return [value, se]


def _paired(groups, errors, positive, flags, reference):
    delta = [int(a)-int(b) for a, b in zip(flags, reference)]
    capture = [d*e for d, e in zip(delta, errors)]
    gain = [d*pos*(2*e-1) for d, pos, e in zip(delta, positive, errors)]
    return dict(recall_delta=_cluster_ratio(groups, capture, errors),
                veto_accuracy_delta=_cluster_ratio(groups, gain, [1]*len(groups)))


def _tie(row):
    # Deliberately exclude label and logit. Length prefixes avoid field ambiguity.
    return hashlib.sha256("".join(f"{len(s)}:{s}" for s in row[:3]).encode()).digest()


def _data(rows):
    _validate(rows)
    return ([r[0] for r in rows], [(z >= 0) != y for _, _, _, y, z in rows],
            [r[4] >= 0 for r in rows], [_features(r[1], r[2]) for r in rows])


def evaluate(fitted, rows):
    """Apply frozen flags. Compare to the same number of lowest absolute margins."""
    groups, errors, positive, xs = _data(rows)
    order = sorted(range(len(rows)), key=lambda i: (abs(rows[i][4]), _tie(rows[i])))
    result = dict(n=len(rows), groups=len(set(groups)), errors=sum(errors),
                  error_rate=_ratio(sum(errors), len(rows)))
    for kind in ("rule", "single"):
        flags = _flags(fitted[kind], xs)
        margin = [False]*len(rows)
        for i in order[:sum(flags)]:
            margin[i] = True
        result[kind] = dict(name=fitted[kind]["name"], **_stats(flags, errors, positive),
                            margin=_stats(margin, errors, positive),
                            vs_margin=_paired(groups, errors, positive, flags, margin))
    return result


def compare(first, second, rows):
    """Paired first-minus-second transfer contrasts at each rule's own coverage."""
    groups, errors, positive, xs = _data(rows)
    return {k: _paired(groups, errors, positive, _flags(first[k], xs), _flags(second[k], xs))
            for k in ("rule", "single")}
