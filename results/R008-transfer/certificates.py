"""Verify the fixed and flexible audit prices without importing either optimizer."""
import argparse
from fractions import Fraction as Q
import json
from math import comb, lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ALPHA = Q(1, 20)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(x):
    require(type(x) is int and x >= 0, "expected a nonnegative integer")
    return x


def rational(x):
    require(type(x) is str, "expected a rational string")
    return Q(x)


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate JSON key")
    return obj


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"), object_pairs_hook=unique)


def misses(a, i, need, s):
    """Count missed sets by number h of flips among deferred correct answers."""
    return sum(comb(a, h)*comb(i, s-h)
               for h in range(max(0, s-i), min(a, s, s-need)+1))


def minimum(coeff, hi):
    """Minimum of sum_j coeff[j] choose(x,j) over integer x in [0,hi].

    All coefficients of degrees >=2 are nonnegative. By Pascal's identity
    the first difference is nondecreasing. Locate the first nonnegative
    increment or the right endpoint, then evaluate the polynomial there.
    """
    lo = 0
    while lo < hi:
        mid = (lo+hi)//2
        diff = sum(v*comb(mid, j-1) for j, v in enumerate(coeff) if j and v)
        if diff < 0:
            lo = mid+1
        else:
            hi = mid
    return sum(v*comb(lo, j) for j, v in enumerate(coeff) if v)


def dual_check(c, w, cap, allowance, sure, offset, weights):
    """Check all columns. Only the exchange at fixed d and v is used."""
    require(offset >= 0 and all(0 <= s <= c and p >= 0 for s, p in weights.items()),
            "invalid dual prices")
    terms = {s: p/comb(c, s) for s, p in weights.items() if p}
    scale = lcm(offset.denominator, *(q.denominator for q in terms.values()))
    prices = {s: int(q*scale) for s, q in terms.items()}
    for d in range(cap+1):
        for v in range(w+1):  # total unread wrong, including deferred
            # Among the unread, exchange deferred correct for served wrong
            # until no such pair remains. No missed set gets more errors.
            # This keeps reward, preserves sure success and minimizes penalty.
            a = max(0, d-v)
            need = allowance(d)-max(0, v-d)+1
            if a > c or (sure and need <= 0):
                continue
            # i is the number of served unread correct. Dual slack times
            # scale, expressed in the binomial basis indexed by served flips.
            coeff = [0]*(1+max([1, *prices]))
            coeff[0] = int(scale*offset)-scale*(a+v)
            coeff[1] = -scale
            for s, price in prices.items():
                for j in range(max(0, need, s-a), min(s, c-a)+1):
                    coeff[j] += price*comb(a, s-j)
            require(minimum(coeff, c-a) >= 0, f"dual gap at d={d}, v={v}")


def verify(row, flexible, sure):
    require(row["sure"] is sure, "wrong guarantee")
    n = integer(row["n" if flexible else "k"])
    w = integer(row["w"])
    c = n-w
    require(n and c >= 0, "invalid population")
    if flexible:
        m = integer(row["m"])
        require(1 <= m <= n, "invalid minimum group size")
        cap = m//5
        allowance = lambda d: (m-d)//20
        base, sparse = row["dual"]
        weights = {int(s): rational(p) for s, p in sparse.items()}
        require(set(sparse) == set(map(str, weights)), "noncanonical flip size")
    else:
        cap = 0
        limit = integer(row["limit"])
        require(limit <= n, "invalid allowance")
        allowance = lambda d: limit
        base, *dense = row["dual"]
        require(len(dense) == min(c, limit+1)+1, "wrong dual length")
        weights = dict(enumerate(map(rational, dense)))
    offset = rational(base)
    mass = reward = Q(0)
    failures = [Q(0)]*(c+1)
    for entry in row["lottery"]:
        if flexible:
            d, v, i, prob = entry
        else:
            i, v, prob = entry
            d = 0
        for value in (d, v, i):
            integer(value)
        p = rational(prob)
        a = max(0, d-v)
        need = allowance(d)-max(0, v-d)+1
        require(p >= 0 and d <= cap and v <= w and a+i <= c, "infeasible state")
        require(not sure or need > 0, "guess can fail in sure mode")
        mass += p
        reward += p*(v+a+i)
        # No missed set can be larger than the unread correct pool.
        for s in range(a+i+1):
            failures[s] += p*misses(a, i, need, s)
    # Fill unused probability with a census (zero unread, no failures).
    require(mass <= 1, "lottery mass")
    for s, value in enumerate(failures):
        require(value <= ALPHA*comb(c, s), f"excess failure probability at s={s}")
    dual_check(c, w, cap, allowance, sure, offset, weights)
    require(reward == offset+ALPHA*sum(weights.values()), "primal and dual disagree")
    require(n-reward == rational(row["reads"]), "reported read cost")
    return n-reward


def source_counts(data):
    # Optional data linkage only. Neither loader runs a price optimizer.
    sys.path.insert(0, str(HERE))
    import panel
    import replication
    counts = {}
    for loader, filename in ((panel, "readers.json"), (replication, "reviews.json")):
        labels = [r[-1] for r in loader.batch(data)]
        scores = read(filename)[0]
        require(all(y in (0, 1) for y in labels) and
                all(type(s) is int and 1 <= abs(s) <= 5 for s in scores), "input domain")
        # Python's stable sort preserves supplied order at ties.
        errors = [(s > 0) != y for s, y in sorted(zip(scores, labels, strict=True),
                                                  key=lambda pair: -abs(pair[0]))]
        counts[len(labels)] = errors
    return counts


def decimal(q):
    cents = round(100*q)
    return f"{cents//100}.{cents%100:02d}"


def report(data=None):
    raw = source_counts(data) if data is not None else None
    cases = [(n, m) for n in (400, 614) for m in (n, (n+1)//2, 80, 20, 1)]
    lines = ["| N | m | Fixed | Fixed sure | Flexible | Flexible sure |",
             "|---:|---:|---:|---:|---:|---:|"]
    totals = {}
    for (n, m), fixed, flex in zip(cases, read("prices.json"), read("flexible.json"), strict=True):
        k, limit = n-m//5, (m-m//5)//20
        w, full = fixed[0]["w"], flex[0]["w"]
        require(len(fixed) == len(flex) == 2, "missing or extra variant")
        require(0 <= full-w <= n-k and totals.setdefault(n, full) == full, "inconsistent errors")
        if raw is not None:
            require((sum(raw[n][:k]), sum(raw[n])) == (w, full), "data mismatch")
        values = []
        for j, sure in enumerate((False, True)):
            a, b = fixed[j], flex[j]
            require((a["k"], a["limit"], a["w"]) == (k, limit, w), "fixed parameters")
            require((b["n"], b["m"], b["w"]) == (n, m, full), "flexible parameters")
        for flexible, pair in ((False, fixed), (True, flex)):
            values.extend(verify(row, flexible, bool(j)) for j, row in enumerate(pair))
        x, xs, y, ys = values
        require(y <= x <= xs and y <= ys <= xs, "inconsistent optima")
        lines.append("| " + " | ".join([str(n), str(m), *map(decimal, values)]) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="also check error counts from local sources")
    print(report(parser.parse_args().data))
