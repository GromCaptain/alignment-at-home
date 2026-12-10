"""Reproduce the two announced comparisons. No sampling or fitted audit sizes."""
import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))

import flexaudit
import improved
import inputs
import rank
import symmetric
# inputs adds the pinned sibling result to sys.path.
import certificates
import unknown


def fmt(x):
    return f'{float(x):.4f}'


def floors(folder,panels,build):
    path = HERE/'bounds.json'
    if build:
        import optimum
        import flexible
        obj = {}
        for name,rows,a,_ in panels:
            x = [r[-2] for r in rows]
            e = [int((r[-2]>0)!=r[-1]) for r in rows]
            w = sum(e[i] for i in rank.order(x,a,16))
            obj[name] = [optimum.solve(len(e)-16,w,3),
                         flexible.solve(len(e),80,sum(e),False)]
        with path.open('x',encoding='utf-8',newline='\n') as f:
            print(json.dumps(obj,indent=1),file=f)
    obj = json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=certificates.unique)
    for fixed,flex in obj.values():
        certificates.verify(fixed,False,False)
        certificates.verify(flex,True,False)
    return obj


def moved(bits,h):
    # Move h early errors to the safest previously correct positions.
    out = list(bits)
    holes = [i for i,v in enumerate(bits) if not v]
    hits = [i for i,v in enumerate(bits) if v]
    if h:
        for i,j in zip(hits[:h],holes[-h:],strict=True):
            out[i],out[j] = 0,1
    return out


def evaluate(folder,panels,bounds):
    forecasts = json.loads(inputs.DATA.read_text(encoding='utf-8'))
    raw = dict(zip('KM',inputs.last.batches(folder),strict=True))
    offsets = improved.training(folder)
    tables = {}

    def add(title,header,*values):
        tables.setdefault(title,[header.split()]).append(
            [str(v) if type(v) in (str,int) else fmt(v) for v in values])

    for name,rows,a,b in panels:
        x = [r[-2] for r in rows]
        errors = [int((r[-2]>0)!=r[-1]) for r in rows]
        n = len(rows)
        k = n-16
        def bits(s,d=16):
            return [errors[i] for i in rank.order(x,s,d)]
        e = bits(a)
        w = sum(e)
        f,g = bounds[name]
        assert (f['k'],f['w'],f['limit'])==(k,w,3)
        assert (g['n'],g['w'],g['m'])==(n,sum(errors),80)
        fixed,flex = Q(f['reads']),Q(g['reads'])
        high = [i for i in rank.order(x,a,16) if abs(x[i])==5]
        h,z = len(high),sum(errors[i] for i in high)
        old = k-h+unknown.fallback(h,z,*unknown.single(h,3))
        seq = k-h+symmetric.performance(h,z,3,symmetric.greedy(h,3))[0]
        cost = rank.mean(e,4)
        perfect = rank.mean(sorted(e,reverse=True),4)
        assert fixed<=perfect<=cost and min(old,seq)>=fixed
        add('Fixed release','Panel Keep Wrong High Wrong-high Floor Old Sequential First Closed-% Excess-%',
            name,k,w,h,z,fixed,old,seq,cost,100*(old-cost)/(old-fixed),100*(cost/fixed-1))
        dist = rank.law(e,4)
        lazy = rank.calls(k,w,4)
        add('Budget for the first forecast rule',
            'Panel Median P95 Max Full-scores Lazy-scores Break-even-full Break-even-lazy',
            name,rank.quantile(dist,Q(1,2)),rank.quantile(dist,Q(19,20)),
            max(t for (t,_),p in dist.items() if p),k,lazy,(old-cost)/k,(old-cost)/lazy)
        both = [u+v for u,v in zip(a,b)]
        scores = [('confidence',[0]*n),('first',a),
                  ('challenge' if name in raw else 'second',b),('sum',both)]
        if name not in raw:
            scores.append(('context',forecasts[name]['context']))
        for label,s in scores:
            ee = bits(s)
            add('Orders','Panel Score Last-miss-rank Fixed Serve-all',
                name,label,k-ee[::-1].index(1),rank.mean(ee,4),rank.mean(bits(s,0),5))
        add('Sensitivity of fixed cost to order',
            'Panel Perfect First Move-1 Move-2 Move-4 Reverse',
            name,perfect,cost,*[rank.mean(moved(e,j),4) for j in (1,2,4)],
            rank.mean(e[::-1],4))
        staged,law = flexaudit.replay(errors,a,x)
        risk = sum(p for j,p in law.items() if j>4)
        bundle = improved.mean(errors,x,a)
        serve = rank.mean(bits(a,0),5)
        assert min(staged,bundle,serve)>=flex and risk<=Q(1,20)
        add('Flexible service','Panel N Wrong Floor Serve-all Staged Staged-failure Bundle',
            name,n,sum(errors),flex,serve,staged,risk,bundle)
        if name in raw:
            adj = improved.adjust(improved.keys(folder,raw[name],'dev',x),a,offsets)
            law = improved.law(errors,x,adj)
            price = improved.mean(errors,x,adj)
            assert price==sum(t*p for (t,j,d),p in law.items())>=flex
            failure = sum(p for (t,j,d),p in law.items() if j>(80-d)//20)
            assert failure<=Q(1,20)
            defer = sum(p for (t,j,d),p in law.items() if d)
            add('Final transfer with trained offsets',
                'Panel Fixed Serve-all Bundle Flexible-excess-% Defer-prob Failure',
                name,rank.mean(bits(adj),4),rank.mean(bits(adj,0),5),price,
                100*(price/flex-1),defer,failure)
    lines = ['# Exact replay, rounded for display','',
             '[Interpretation and plans](README.md) · [Code](evaluate.py)','']
    for title,table in tables.items():
        lines.extend(['## '+title,''])
        table.insert(1,['---']*len(table[0]))
        lines.extend('| '+' | '.join(row)+' |' for row in table)
        lines.append('')
    return '\n'.join(lines)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',nargs='?',type=Path)
    parser.add_argument('--build',action='store_true',help='create missing bounds and tables')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('run without optimization')
    panels = [] if not args.data else [*inputs.load(args.data),*inputs.final(args.data)]
    obj = floors(args.data,panels,args.build) if panels or not args.build else parser.error('need inputs')
    assert set(obj)==set('ADEFKM')
    print('Verified six fixed and six flexible certificates.')
    if panels:
        result = evaluate(args.data,panels,obj)
        path = HERE/'tables.md'
        if args.build:
            with path.open('x',encoding='utf-8',newline='\n') as f:
                f.write(result)
        assert path.read_text(encoding='utf-8')==result
        print('Matched tables.md from local sources.')
