"""One large safe band, then individual items. Reproduce the third comparison."""
import argparse
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import flexaudit
import inputs
import rank
import reserve
import terminal
import certificates
import unknown


def layout(x,a,d=16):
    ids = rank.order(x,a,d)[::-1]
    k = 7*len(ids)//10
    return [ids[:k]]+[[i] for i in ids[k:]],sorted(set(range(len(x)))-set(ids))


def audit(confidence,risk,inspect,d=16):
    bands,defer = layout(confidence,risk,d)
    return flexaudit.audit([int(v>0) for v in confidence],bands,defer,inspect)


def replay(x,a,e,d):
    bands,_ = layout(x,a,d)
    cost,law = flexaudit.evaluate([(len(b),sum(e[i] for i in b)) for b in bands],(80-d)//20)
    return cost,sum(p for j,p in law.items() if j>(80-d)//20)


def extra(folder):
    scores = json.loads(inputs.DATA.read_text(encoding='ascii'))
    raw = reserve.panels(folder)
    assert hashlib.sha256(inputs.fresh.panel.questions(sum(raw,[])).encode()).hexdigest()==(
        '89e9f7a1754e7fc6c65c30b4d21eac3dcbbe57440609c2bd7afec5e9dd285cf5')
    rows = [[(s,p,h,x,y) for (s,g,i,p,h,y),x in
             zip(batch,scores[name]['direct'],strict=True)]
            for name,batch in zip('PQS',raw,strict=True)]
    assert hashlib.sha256(inputs.batches.packet(rows).encode()).hexdigest()==(
        '66ab27cff087e602cc359a627b254b48e71a5dbc0a69ec6f7fc4b2cd23c0322f')
    for name,b in zip('PQS',rows,strict=True):
        a = scores[name]['first']
        assert len(a)==len(b) and all(type(v)==int and 0<=v<=100 for v in a)
        yield name,b,a,None


def build(panels):
    import flexible
    import optimum
    obj = {}
    for name,rows,a,_ in panels:
        x = [r[-2] for r in rows]
        e = [int((r[-2]>0)!=r[-1]) for r in rows]
        w = sum(e[i] for i in rank.order(x,a,16))
        obj[name] = [optimum.solve(len(e)-16,w,3),flexible.solve(len(e),80,sum(e),False)]
    return obj


def table(rows):
    def fmt(x):
        return str(x) if type(x) in (str,int) else f'{float(x):.3f}'
    return '\n'.join('| '+' | '.join(map(fmt,row))+' |'
                     for row in [rows[0],['---']*len(rows[0]),*rows[1:]])


def report(panels,bounds):
    fixed = ['Panel Kept Wrong Hidden Floor Old Rank Banded Failure Closed-% P95'.split()]
    other = ['Panel N Wrong Flexible-floor All-rank All-banded Terminal Perfect-split'.split()]
    for name,rows,a,_ in panels:
        x = [r[-2] for r in rows]
        e = [int((r[-2]>0)!=r[-1]) for r in rows]
        n = len(e)
        if name=='S':
            captions = [i for i,r in enumerate(rows) if r[0]=='cad']
            kept = sorted(captions,key=lambda i:-abs(x[i]))[:-16]
            assert (len(captions),sum(e[i] for i in captions),sum(e[i] for i in kept))==(204,15,8)
        ids = rank.order(x,a,16)
        k = len(ids)
        h = [i for i in ids if abs(x[i])==5]
        old = k-len(h)+unknown.fallback(len(h),sum(e[i] for i in h),*unknown.single(len(h),3))
        w = sum(e[i] for i in ids)
        f,g = bounds[name]
        assert (f['k'],f['w'],f['limit'])==(k,w,3)
        assert (g['n'],g['w'],g['m'])==(n,sum(e),80)
        floor,flex = Q(f['reads']),Q(g['reads'])
        first = rank.mean([e[i] for i in ids],4)
        safe = layout(x,a)[0][0]
        cost,p = replay(x,a,e,16)
        dist = distribution(x,a,e,16)
        assert sum(dist.values())==1 and sum(t*q for t,q in dist.items())==cost>=floor
        p95 = next(t for t in sorted(dist) if sum(q for j,q in dist.items() if j<=t)>=Q(19,20))
        fixed.append([name,k,w,sum(e[i] for i in safe),floor,old,first,cost,p,100*(old-cost)/(old-floor),p95])
        perfect = terminal.perfect(n,sum(e),True)
        if sum(e)>=16:
            assert perfect==flex
        other.append([name,n,sum(e),flex,rank.mean([e[i] for i in rank.order(x,a,0)],5),
                      replay(x,a,e,0)[0],terminal.replay(e,x,a)[0],perfect])
    return ('# Robustness comparison\n\n[Design and interpretation](README.md)\n\n'
            'A through M informed the 70% choice. P, Q and S test it. Hidden counts mistakes '
            'in the pooled safest band. Failure and the 95th percentile refer to the banded rule. '
            'Closed is the percentage of the old gap to the fixed floor removed.\n\n'+table(fixed)+
            '\n\nThe next table allows flexible service. Both all columns serve everyone. '
            'Terminal uses the default split and excludes deliberate gambling. Perfect-split uses '
            'the key and allows gambling as a diagnostic, padding to 16 if needed.\n\n'+table(other)+'\n')


def distribution(x,a,e,d):
    """Marginal read law. On a clean stop shift the downstream law by t."""
    from collections import Counter
    bands,_ = layout(x,a,d)
    plans = flexaudit.plan(tuple(map(len,bands)),(80-d)//20)
    dist = {0:Q(1)}
    downstream = 0
    for b,stops in reversed(list(zip(bands,plans,strict=True))):
        n,w = len(b),sum(e[i] for i in b)
        left = Q(1)
        out = Counter()
        for s in stops:
            p = flexaudit.weight(n,w,s)/flexaudit.C(n,w)
            left -= p
            if s.e:
                out[s.t+downstream] += p
            else:
                for t,q in dist.items():
                    out[s.t+t] += p*q
        assert left>=0
        downstream += n
        out[downstream] += left
        dist = {t:q for t,q in out.items() if q}
    return dist


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',nargs='?',type=Path)
    parser.add_argument('--build',action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('run without optimization')
    path = HERE/'reserve-bounds.json'
    if args.build:
        if not args.data:
            parser.error('need inputs')
        obj = build(extra(args.data))
        with path.open('x',encoding='ascii',newline='\n') as f:
            print(json.dumps(obj,indent=1),file=f)
    obj = json.loads(path.read_text(encoding='ascii'),object_pairs_hook=certificates.unique)
    assert set(obj)==set('PQS')
    for fixed,flex in obj.values():
        certificates.verify(fixed,False,False)
        certificates.verify(flex,True,False)
    print('Verified three further pairs of bounds.')
    if args.data:
        obj.update(json.loads((HERE/'bounds.json').read_text(encoding='ascii')))
        text = report([*inputs.load(args.data),*inputs.final(args.data),*extra(args.data)],obj)
        path = HERE/'robust.md'
        if args.build:
            with path.open('x',encoding='utf-8',newline='\n') as f:
                f.write(text)
        assert path.read_text(encoding='utf-8')==text
        print('Matched robust.md from local sources.')
