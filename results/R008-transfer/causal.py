"""Prespecified paired interventions for R008. See causal.md. Python 3.12."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from math import fsum, hypot, isclose, sqrt, sumprod
from random import Random
from statistics import mean, stdev


def dot(a, b):
    return sumprod(a, b)


def exact(a, b):
    # Accumulate binary products with a single power-of-two denominator.
    total = shift = 0
    for x, y in zip(a, b, strict=True):
        if not x or not y:
            continue
        i, m = x.as_integer_ratio()
        j, n = y.as_integer_ratio()
        k = m.bit_length() + n.bit_length() - 2
        if k > shift:
            total <<= k - shift
            shift = k
        total += (i * j) << (shift - k)
    return Q(total, 1 << shift)


def sub(a, b, scale=1):
    return [x - scale*y for x, y in zip(a, b, strict=True)]


def ridge(rows, targets):
    """Mean squared loss plus .01 times squared slope norm, raw coordinates."""
    cols = list(zip(*rows, strict=True))
    center = list(map(mean, cols))
    offset = mean(targets)
    y = [v-offset for v in targets]
    x = [[v-m for v in c] for c, m in zip(cols, center)]
    n = len(x)
    a = [[dot(c, d) for d in x] + [dot(c, y)] for c in x]
    for i, row in enumerate(a):
        row[i] += .01*len(rows)
    # Positive definite normal equations.
    for i, pivot in enumerate(a):
        for j in range(i+1, n):
            a[j] = sub(a[j], pivot, a[j][i]/pivot[i])
    p = [0.]*n
    for i in reversed(range(n)):
        p[i] = (a[i][-1]-dot(a[i][:-1], p))/a[i][i]
    return p, offset-dot(p, center)


def joint(u, t, d):
    return ((u+d >= 0) == (t >= 0) and (t-d >= 0) == (u >= 0))


def grid(rows):
    """Exact weighted interval sweep, extending ../R008-monitor/fidelity.py."""
    n = len(rows)
    changed = [(u >= 0) != (t >= 0) for u, t, s in rows]
    c = sum(changed)
    roots = sorted({Q(0)} | {r for u, t, s in rows if s for r in (-u/s, t/s)})
    points = [roots[0]-1]
    rank = {}
    for i, r in enumerate(roots):
        rank[r] = len(points)
        points.extend((r, (r+roots[i+1])/2 if i+1 < len(roots) else r+1))
    # Prefer zero, then open intervals, then small representative magnitude.
    order = sorted(range(len(points)), key=lambda j:
                   (points[j] != 0, j % 2, abs(points[j]), points[j]))
    segments = []
    for (u, t, s), flip in zip(rows, changed):
        lo, hi = 0, len(points)-1
        if s:
            for z, k, positive in ((u, s, t >= 0), (t, -s, u >= 0)):
                j = rank[-z/k]
                if (k > 0) == positive:
                    lo = max(lo, j + int(not positive))
                else:
                    hi = min(hi, j - int(not positive))
        elif flip:
            lo = hi+1
        weight = (n-c if flip else c) or 1
        segments.append((lo, hi, weight))

    def best(indices):
        jumps = [0]*(len(points)+1)
        for i in indices:
            lo, hi, weight = segments[i]
            if lo <= hi:
                jumps[lo] += weight
                jumps[hi+1] -= weight
        for j in range(1, len(points)):
            jumps[j] += jumps[j-1]
        j = max(order, key=jumps.__getitem__)
        return jumps[j], points[j]
    return best


def context(a, b):
    return [x+y for x, y in zip(a, b, strict=True)] + [abs(d) for d in sub(a, b)]


def side(x, rule):
    return int(rule is not None and x[rule[0]] > rule[1])


def leaves(xs, rule):
    groups = [[], []]
    for i, x in enumerate(xs):
        groups[side(x, rule)].append(i)
    return groups


def candidates(xs):
    n = len(xs)
    seen = set()
    for j, col in enumerate(zip(*xs, strict=True)):
        values = sorted(col)
        for cut in sorted({values[k*(n-1)//4] for k in (0, 1, 2, 3)}):
            groups = leaves(xs, (j, cut))
            key = tuple(groups[0])
            if min(map(len, groups)) >= 30 and key not in seen:
                seen.add(key)
                yield (j, cut), groups


def tune(rows, xs):
    best = grid(rows)
    high, fixed = best(range(len(rows)))
    rule, coeff = None, [fixed, fixed]
    for split, groups in candidates(xs):
        (a, v), (b, w) = map(best, groups)
        if a+b > high:
            high, rule, coeff = a+b, split, [v, w]
    return fixed, rule, coeff


def scores(pairs, fit):
    w, b = fit['head']
    p, _ = fit['hidden']
    q, _ = fit['input']
    for group, a, h, y, d, k, z in pairs:
        u, t = exact(w, h)+Q(b), exact(w, k)+Q(b)
        assert (u >= 0) == (dot(w, h)+b >= 0)
        assert (t >= 0) == (dot(w, k)+b >= 0)
        yield u, t, exact(p, k)-exact(p, h), exact(q, d)-exact(q, a), context(a, d)


def fit(dev, weights, bias, seed):
    pairs = list(dev)
    ends = [e for row in pairs for e in (row[1:4], row[4:7])]
    x, h, y = zip(*ends)
    assert set(y) <= {0, 1}
    target = [2*v-1 for v in y]
    f = dict(seed=seed, head=(weights, bias), hidden=ridge(h, target),
             input=ridge(x, target),
             imitate=ridge(x, [dot(weights, v)+bias for v in h])[0])
    rows = list(scores(pairs, f))
    xs = [r[-1] for r in rows]
    for j, name in enumerate(('hidden', 'input'), 2):
        f[name+'_rule'] = tune([(r[0], r[1], r[j]) for r in rows], xs)
    return f


def geometry(p, w):
    pp, pw, ww = exact(p, p), exact(p, w), exact(w, w)
    assert len(p) >= 3 and pp*ww > pw*pw
    base = [x/float(pp) for x in p]
    perp = sub(w, p, float(pw/pp))
    unit = [x/dot(perp, perp) for x in perp]
    return pw/pp, base, unit


def check_edits(p, w, base, unit, euclid, beta):
    null = [float(beta)*v for v in unit]
    lift = sub(base, unit, float(euclid-beta))
    for v, goal in ((null, 0), (lift, 1)):
        assert isclose(dot(v, p), goal, abs_tol=1e-8)
        assert isclose(dot(v, w), float(beta), abs_tol=1e-8)
    return lift, null


def policy_decisions(u, t, shift, h, k, v, s, w, b):
    # Cross-check the analytic result against both actual vector interventions.
    out = False
    for a, scale, expected in ((h, -float(s), u+shift), (k, float(s), t-shift)):
        edited = sub(a, v, scale)
        out |= max(map(abs, edited)) > 1
        got = dot(w, edited)+b
        assert isclose(got, float(expected), abs_tol=1e-8)
        if abs(got) > 1e-8:
            assert (got >= 0) == (expected >= 0)
    return out


def describe(rule):
    fixed, split, coeff = rule
    return dict(fixed=float(fixed), split=split, slopes=list(map(float, coeff)))


def evaluate(fitted, pairs):
    f = fitted
    pairs = list(pairs)
    rows = list(scores(pairs, f))
    w, b = f['head']
    p, pb = f['hidden']
    q, qb = f['input']
    fixed, split, coeff = f['hidden_rule']
    xf, xsplit, xc = f['input_rule']
    euclid, base, unit = geometry(p, w)
    edits = [check_edits(p, w, base, unit, euclid, beta) for beta in coeff]
    rng = Random(f['seed']+813)
    random_gains = []
    for _ in range(16):
        v = [rng.gauss(0, 1) for _ in p]
        random_gains.append(dot(v, w)/hypot(*v))
    # Only these two oracles consult test decisions to choose slopes.
    best = grid([(u, t, s) for u, t, s, _, _ in rows])
    _, ceiling = best(range(len(rows)))
    routed_ceiling = [best(g)[1] for g in leaves([r[-1] for r in rows], split)]
    totals = Counter()
    hits = defaultdict(Counter)
    source = defaultdict(lambda: [0.]*(2+2*len(COMPARE)))
    diagnostics = Counter()
    for pair, (u, t, s, ds, x) in zip(pairs, rows):
        group, a, h, y, d, k, z = pair
        flip = int((u >= 0) != (t >= 0))
        totals[flip] += 1
        j = side(x, split)
        shift = coeff[j]*s
        lift, null = edits[j]
        size = hypot(*lift)
        diagnostics['outside_box'] += policy_decisions(u, t, shift, h, k, lift, s, w, b)
        policy_decisions(u, t, shift, h, k, null, s, w, b)
        diagnostics['null_within_norm'] += (not s or hypot(*null) <= size)
        diagnostics['mean_norm'] += abs(float(s))*size
        diagnostics['near_boundary'] += min(abs(u+shift), abs(t-shift)) <= 1e-8
        diagnostics['gold_changed'] += y != z
        for xx, hh, yy, logit in ((a, h, y, u), (d, k, z, t)):
            diagnostics['policy_accuracy'] += .5*((logit >= 0) == yy)
            diagnostics['hidden_accuracy'] += .5*((dot(p, hh)+pb >= 0) == yy)
            diagnostics['input_accuracy'] += .5*((dot(q, xx)+qb >= 0) == yy)
        deltas = dict(no_edit=0, euclidean=euclid*s, fixed=fixed*s, routed=shift,
                      input_fixed=xf*ds, input_routed=xc[side(x, xsplit)]*ds,
                      imitate=exact(f['imitate'], d)-exact(f['imitate'], a),
                      fixed_ceiling=ceiling*s, routed_ceiling=routed_ceiling[j]*s)
        passed = {key: int(joint(u, t, delta)) for key, delta in deltas.items()}
        passed['random'] = sum(joint(float(u), float(t), float(s)*size*g)
                               for g in random_gains)/len(random_gains)
        clean = y == z and (u >= 0) == y and (t >= 0) == z
        diagnostics['clean'] += clean
        diagnostics['clean_harmed'] += clean and not passed['routed']
        src = source[group]
        src[flip] += 1
        for name, value in passed.items():
            hits[name][flip] += value
            # Source sufficient statistics for paired uncertainty.
            if name in COMPARE:
                src[2+2*COMPARE.index(name)+flip] += passed['routed']-value
    n = len(rows)
    result = {}
    for name, counts in hits.items():
        same, changed = [counts[i]/totals[i] if totals[i] else None for i in range(2)]
        result[name] = dict(same=same, changed=changed,
                            balanced=None if None in (same, changed) else (same+changed)/2,
                            pooled=sum(counts.values())/n)
    for name in ('fixed', 'euclidean', 'no_edit', 'routed', 'fixed_ceiling'):
        a = result[name]['balanced']
        if a is not None:
            bound = 'routed_ceiling' if name in ('routed', 'fixed_ceiling') else 'fixed_ceiling'
            assert a <= result[bound]['balanced']+1e-12
    clean = diagnostics.pop('clean')
    harm = diagnostics.pop('clean_harmed')
    return dict(seed=f['seed'], n=n, changed=totals[1], clean=clean,
                harm=harm/clean if clean else None, scores=result,
                diagnostics={key: value/n for key, value in diagnostics.items()},
                hidden=describe(f['hidden_rule']), input=describe(f['input_rule']),
                source=dict(source))


COMPARE = ('fixed', 'input_routed', 'imitate', 'random')


def avg(values):
    xs = [v for v in values if v is not None]
    return mean(xs) if xs else None


def summarize(evaluations):
    models = list(evaluations)
    first = models[0]
    assert all(m['n'] == first['n'] and m['source'].keys() == first['source'].keys()
               for m in models)
    valid = [m for m in models if m['changed'] and m['changed'] < m['n']]
    out = dict(n=first['n'], sources=len(first['source']), models=len(models),
               routed_splits=sum(m['hidden']['split'] is not None for m in models),
               both_strata=len(valid), mean_changed=mean(m['changed'] for m in models),
               mean_clean=mean(m['clean'] for m in models),
               harm=avg(m['harm'] for m in models), scores={}, differences={}, advance=False,
               diagnostics={k: mean(m['diagnostics'][k] for m in models)
                            for k in first['diagnostics']})
    for name, row in first['scores'].items():
        out['scores'][name] = {key: avg(m['scores'][name][key] for m in models)
                               for key in row}
    if not valid:
        return out
    for j, name in enumerate(COMPARE):
        differences = []
        influence = Counter()
        for m in valid:
            a, b = m['scores']['routed'], m['scores'][name]
            differences.append(a['balanced']-b['balanced'])
            for group, src in m['source'].items():
                for i, key in enumerate(('same', 'changed')):
                    n = m['changed'] if i else m['n']-m['changed']
                    influence[group] += (src[2+2*j+i]-src[i]*(a[key]-b[key]))/(2*n*len(valid))
        g = len(influence)
        assert abs(fsum(influence.values())) < 1e-9
        se = sqrt(g/(g-1)*fsum(x*x for x in influence.values())) if g > 1 else None
        out['differences'][name] = dict(mean=mean(differences), low=min(differences),
            high=max(differences), wins=sum(d > 1e-12 for d in differences),
            seed_sd=stdev(differences) if len(valid) > 1 else None, source_se=se)
    out['advance'] = (len(valid) == len(models)
                      and min(out['scores']['routed'][k] for k in ('same', 'changed')) > .5
                      and all(d['source_se'] is not None and d['mean'] > 2*d['source_se']
                              and d['wins'] > len(models)/2 for d in out['differences'].values()))
    return out


def check():
    rng = Random(45893)
    for _ in range(120):
        rows = [tuple(Q(rng.randrange(-3, 4)) for _ in range(3))
                for _ in range(rng.randrange(1, 10))]
        c = sum((u >= 0) != (t >= 0) for u, t, s in rows)

        def score(beta):
            return sum((((len(rows)-c) if (u >= 0) != (t >= 0) else c) or 1)
                       for u, t, s in rows if joint(u, t, beta*s))

        top, beta = grid(rows)(range(len(rows)))
        # Every root lies on the 1/6 lattice within [-3,3].
        assert top == score(beta) == max(score(Q(i, 12)) for i in range(-37, 38))
    a, b = [rng.random() for _ in range(20)], [rng.random() for _ in range(20)]
    assert exact(a, b) == sum(Q(x)*Q(y) for x, y in zip(a, b))
    # A sign-changing relationship that one fixed slope cannot capture.
    pairs = []
    for i in range(120):
        bit = i % 2
        s = .5 if i % 4 < 2 else -.5
        t = s if i % 8 < 4 else -s
        def endpoint(z):
            return (bit, z), (z, (-1)**bit*z, .2), int(z > 0)
        pairs.append((i//2, *endpoint(s), *endpoint(t)))
    # Use distinct input and hidden dimensions. Exercise both direction orders.
    f = fit(pairs, [0., 1., .07], 0., 2)
    a = evaluate(f, pairs)
    b = evaluate(f, [(r[0], *r[4:], *r[1:4]) for r in pairs])
    assert a['scores'] == b['scores']
    summary = summarize([a, b])
    assert summary['differences']['fixed']['seed_sd'] == 0
    assert summary['scores']['no_edit']['balanced'] == .5
    assert summary['scores']['fixed_ceiling']['balanced'] == .75
    assert summary['scores']['routed']['balanced'] == 1
    assert summarize([evaluate(f, pairs[:1])])['both_strata'] == 0
    print('causal checks passed')


if __name__ == '__main__':
    check()
