# SPDX-License-Identifier: Apache-2.0
"""Author cross-checks. Enumerate histories rather than using the survival recursion."""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bursts
import certificate as cert
from policy import Reviewer, mark_probability, plan


def game(paths,w,outside,hide=False):
    # A node is exactly the observed sequence of disclosures, including silence.
    # Accumulate unnormalized action costs. Waiting sums optimal child costs.
    mass,hit = defaultdict(F),defaultdict(F)
    for bits,signals,p in paths:
        h = ()
        for t,bit in enumerate(bits):
            lagged = bits[t-w] if t>=w else None
            msg = signals[t-1] if t else ''
            if hide and msg=='miss':
                msg = 'restart'
            # One-early reports concern the bit immediately after the prefix.
            early = signals[t-w+1] if t>=w-1 else ''
            h += ((lagged,'' if msg.startswith('lag') else msg,
                   early if early.startswith('lag') else None),)
            mass[h] += p
            hit[h] += bit*p
        mass[h+('end',)] += p
    costs = defaultdict(F)
    for h in sorted(mass,key=len,reverse=True):
        costs[h[:-1]] += outside*mass[h] if h[-1]=='end' else min(hit[h],costs[h])
    assert sum(v for h,v in mass.items() if len(h)==1)==1
    return costs[()]


class Branch(Exception):
    pass


class Ticket:
    """Explore both sides of each exact hazard in the actual lazy sampler."""
    def randrange(self,n):
        if not hasattr(self,'draw'):
            raise Branch(n)
        x = self.draw
        del self.draw
        return x


def paths(r,a,b,bits=(),signals=(),prob=F(1)):
    if not r.n:
        yield bits,signals,prob
        return
    initial = deepcopy(r)
    try:
        hit = r.check()
        options = [(r,hit,F(1))]
    except Branch as ex:
        # The hazard uses a reduced fraction. Recover the cutoff by binary search.
        n, = ex.args
        def at(x):
            z = deepcopy(initial)
            z.rng.draw = x
            return z,z.check()
        l,u = 0,n
        while l<u:
            m = (l+u)//2
            if at(m)[1]:
                l = m+1
            else:
                u = m
        options = [(*at(x),v) for x,v in [(0,F(l,n)),(n-1,F(n-l,n))] if v]
    for z,hit,weight in options:
        messages = [('same',1-a),('restart',a-b),('miss',b)] if hit else [
            ('same',F(1,2)),('other',F(1,2))]
        for msg,v in messages:
            if v:
                child = deepcopy(z)
                child.finish(msg=='restart')
                yield from paths(child,a,b,bits+(hit,),signals+(msg,),prob*weight*v)


def old(n,k,w,d,c):
    if not k:
        yield (False,)*n,F(1)
        return
    h = min(d,n-k*w)
    law = [c*(1-c*max(0,t-w)) for t in range(1,h+w)]
    law.append(1-sum(law))
    for i,p in enumerate(law,1):
        end = i+w-1 if i<=h else h+w
        for tail,v in old(n-end,k-1,w,d,c):
            yield tuple(j==i for j in range(1,end+1))+tail,p*v


def jitter(bits,e,now):
    choices = []
    for bit in bits:
        msg = 'yes' if now else 'lag'+str(int(bit))
        choices.append([('',F(1))] if now and not bit else [(msg,e),('',1-e)])
    for path in product(*choices):
        p = F(1)
        for _,v in path:
            p *= v
        yield tuple(x for x,_ in path),p


@lru_cache(None)
def direct(n,k,c):
    if k==0:
        return F(0)
    if n==k:
        return c
    a,b = direct(n-1,k-1,c),direct(n-1,k,c)
    return max(min(x,x*a+(1-x)*b) for x in (0,1,b/(1+b-a)))


class Checks(unittest.TestCase):
    def test_lazy(self):
        s = F(2,7)
        for w in (2,3):
            p = plan(w,s,2,7)
            for n,k in ((4,3),(5,2),(7,2),(5,5),(6,1)):
                for a,b in [(F(0),F(0)),(F(1,3),F(1,7)),(F(1),F(0))]:
                    data = list(paths(Reviewer(n,k,w,p,Ticket()),a,b))
                    self.assertTrue(all(sum(bits)==k for bits,_,_ in data))
                    # With outside s, wait for the first visible zero, else take s.
                    q = game(data,w,s)/s
                    lo,hi = cert.survival(n,k,w,p,a,b,10**20)
                    self.assertTrue(lo<=q<=hi,(w,n,k,a,b,q,lo,hi))
                    self.assertGreaterEqual(game(data,w,s,True),s*q)

    def test_old(self):
        c,e = F(1,6),F(1,5)
        for w,d,n in ((2,1,6),(3,2,8)):
            for now in (False,True):
                data = ((bits,msg,p*v) for bits,p in old(n,2,w,d,c)
                        for msg,v in jitter(bits,e,now))
                q = game(data,w,c)/c
                lo,hi = cert.original(n,2,w,d,c,e,now)
                self.assertTrue(lo<=q<=hi)

    def test_full_feedback(self):
        for n in range(2,16):
            for k in range(n+1):
                for c in (F(1),F(2,7),F(1,50)):
                    self.assertEqual(direct(n,k,c),bursts.immediate(n,k,c))

    def test_greedy(self):
        for w in (2,3):
            s,r = F(1,3),F(3,2)
            p = plan(w,s,r,6)
            for length in range(1,7):
                for weights in product(range(1,11),repeat=length):
                    if sum(weights)!=10:
                        continue
                    if all(v>=s*(sum(weights[t:])+r*sum(weights[max(0,t-w+1):t]))
                           for t,v in enumerate(weights)):
                        self.assertLessEqual(length,len(p))
                        for t in range(1,length+1):
                            self.assertGreaterEqual(F(sum(weights[:t]),10),sum(p[:t]))

    def test_padding(self):
        r = F('1.05')
        for d in (F(0),F('.003'),F('.01')):
            x = (F('.01')-d)/r
            prob = map(F,['.465','.525','.01'])
            skip = (F('.5')-x,F('.5'),x)
            self.assertEqual(sum(p*mark_probability(p,q,r) for p,q in zip(prob,skip)),d)


if __name__=='__main__':
    unittest.main()
