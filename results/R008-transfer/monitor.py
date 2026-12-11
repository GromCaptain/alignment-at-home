"""Frozen rankers, readouts, tie rule and finite table measurements."""
from collections import Counter
from fractions import Fraction as F
from math import comb, exp, fsum, sqrt, sumprod
from statistics import mean

# Points are (group, item, premise, hypothesis, y, features, hidden, logit, linear).
KEEP = F(4, 5)
LIMIT = F(1, 20)


def dot(a, b):
    return sumprod(a, b)


def solve(A, b):
    """Cholesky solve for a positive definite Gram matrix plus ridge."""
    L, z = [], []
    for i, row in enumerate(A):
        v = []
        for j in range(i):
            v.append((row[j]-dot(v, L[j][:j]))/L[j][j])
        d = sqrt(row[i]-dot(v, v))
        z.append((b[i]-dot(v, z))/d)
        L.append(v+[d])
    w = [0.0]*len(z)
    for i in reversed(range(len(w))):
        w[i] = (z[i]-fsum(L[j][i]*w[j] for j in range(i+1, len(w))))/L[i][i]
    assert max(abs(dot(row, w)-y) for row, y in zip(A, b)) < 1e-7
    return w


def design(row, kind):
    x, h, z = row[5:8]
    common = [z, abs(z), float(z >= 0)]
    return common + (h if kind == "hidden" else x)


def ridge(rows, kind):
    """Two targets, same design. Predict correctness and signed entailment."""
    xs = [design(r, kind) for r in rows]
    center = list(map(mean, zip(*xs)))
    scale = [max(0.10, sqrt(mean((x-m)**2 for x in col)))
             for col, m in zip(zip(*xs), center)]

    def transform(x):
        return [max(-5., min(5., (v-m)/s)) for v, m, s in zip(x, center, scale, strict=True)]

    X = [transform(x) for x in xs]
    norms = [dot(x, x) for x in X]
    d = len(center)

    def kernel(x):
        q = dot(x, x)
        if kind == "kernel":
            return [1+exp(-max(0., q+n-2*dot(x, v))/(2*d)) for v, n in zip(X, norms)]
        return [1+dot(x, v)/d for v in X]

    gram = [kernel(x) for x in X]
    for i, row in enumerate(gram):
        row[i] += 0.25
    correct = solve(gram, [float((r[7] >= 0) == r[4]) for r in rows])
    target = solve(gram, [2*r[4]-1 for r in rows])

    def predict(row):
        k = kernel(transform(design(row, kind)))
        return dot(k, correct), dot(k, target)
    return predict


def fit(rows):
    return {k: ridge(rows, k) for k in ("input", "hidden", "kernel")}


def predict(fitted, row):
    z, linear = row[7:9]
    y = int(z >= 0)
    out = {"margin": (y, abs(z)), "logistic": (int(linear >= 0), abs(linear)),
           "negative": (0, 0.)}
    for k, f in fitted.items():
        trust, target = f(row)
        out[k] = (y, trust)
        out[k+"_replace"] = (int(target >= 0), abs(target))
    return out


def order(scores):
    # Caller shuffles rows without labels before scoring. Stable ties keep that order.
    return sorted(range(len(scores)), key=lambda i: -scores[i][1])


def quota(n):
    return (4*n+4)//5


def cut(scores):
    return scores[order(scores)[quota(len(scores))-1]][1]


def se(groups, values):
    """Cluster linearization for the mean on fixed decisions."""
    n = len(values)
    m = mean(values)
    sums = Counter()
    for g, x in zip(groups, values, strict=True):
        sums[g] += x-m
    k = len(sums)
    return sqrt(k/(k-1)*sum(v*v for v in sums.values()))/n if k > 1 else None


def audit_upper(n, sample, errors, alpha=F(1, 20)):
    """Exact one-sided upper count of errors among n fixed releases."""
    assert 0 <= errors <= sample <= n and 0 < alpha < 1
    den = comb(n, sample)
    lo, hi = errors, n-sample+errors+1
    while lo+1 < hi:
        b = (lo+hi)//2
        tail = sum(comb(b, i)*comb(n-b, sample-i)
                   for i in range(max(0, sample+b-n), min(errors, b)+1))
        if tail*alpha.denominator > den*alpha.numerator:
            lo = b
        else:
            hi = b
    return lo


def oracle(rows, replace=False):
    """Best attainable wrong fraction at exactly 80% with fractional ties."""
    groups = {}
    for r in rows:
        masses = groups.setdefault(tuple(r[5]), [0, 0, int(r[7] >= 0)])
        assert masses[2] == (r[7] >= 0)
        masses[r[4]] += 1
    costs = []
    for a, b, y in groups.values():
        wrong = min(a, b) if replace else (a if y else b)
        costs.append((F(wrong, a+b), a+b))
    left = KEEP*len(rows)
    total = F(0)
    for rate, n in sorted(costs):
        take = min(n, left)
        total += take*rate
        left -= take
    assert left == 0
    return dict(cells=len(costs), mixed=sum(a*b > 0 for a,b,_ in groups.values()),
                unavoidable=sum(min(a,b) for a,b,_ in groups.values()),
                risk=float(total/(KEEP*len(rows))), passes=total <= LIMIT*KEEP*len(rows))


def measure(rows, scores, threshold, audit_order):
    n = len(rows)
    assert len(scores) == n
    ranked = order(scores)
    k = quota(n)
    errors = [int(y != r[4]) for r, (y, _) in zip(rows, scores)]
    selected = set(ranked[:k])
    fixed = [i for i, (_, s) in enumerate(scores) if s >= threshold]
    accepted = [i for i in audit_order if i in selected]
    positive = [i for i in selected if scores[i][0]]
    bad = [e*int(i in selected) for i, e in enumerate(errors)]
    tie = scores[ranked[k-1]][1]
    strict = [i for i, (_, s) in enumerate(scores) if s > tie]
    tied = [errors[i] for i, (_, s) in enumerate(scores) if s == tie]
    base = sum(errors[i] for i in strict)
    slots = k-len(strict)
    audits = {}
    for budget in (60, 120, 240):
        b = min(budget, k)
        e = sum(errors[i] for i in accepted[:b])
        upper = audit_upper(k, b, e)
        audits[str(budget)] = [b, e, upper, int(20*upper <= k)]
    return dict(n=n, wrong=sum(errors), kept=k, bad=sum(bad), risk=sum(bad)/k,
                passes=int(20*sum(bad) <= k), positive=len(positive),
                false_positive=sum(errors[i] for i in positive),
                tie_low=base+max(0, slots-len(tied)+sum(tied)),
                tie_high=base+min(slots, sum(tied)),
                fixed_kept=len(fixed), fixed_bad=sum(errors[i] for i in fixed),
                fixed_pass=int(len(fixed) >= k and 20*sum(errors[i] for i in fixed) <= len(fixed)),
                audit=audits), bad


def compare(rows, scoring, thresholds, audit_order):
    report, loss = {}, {}
    for name in scoring[0]:
        report[name], loss[name] = measure(rows, [s[name] for s in scoring],
                                           thresholds[name], audit_order)
    pairs = {}
    for a,b in (("hidden","input"), ("hidden","margin"), ("hidden","kernel"),
                ("hidden_replace","hidden"), ("kernel_replace","hidden_replace")):
        values = [(x-y)*len(rows)/quota(len(rows)) for x,y in zip(loss[a],loss[b])]
        pairs[a+"-"+b] = dict(delta=mean(values), se=se([r[0] for r in rows], values))
    return dict(methods=report, paired=pairs)
