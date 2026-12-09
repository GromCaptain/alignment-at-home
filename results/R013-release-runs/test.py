# SPDX-License-Identifier: Apache-2.0
"""Small exact stopping trees. Enumerate public transcripts slot by slot."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import adapt
import limits
from runs import bound,plan,rho,PI


def masks(n,r,pi):
    for bits in product((0,1),repeat=n):
        mass = F(1)
        for t,x in enumerate(bits):
            a = pi if not t else pi+(bits[t-1]-pi)*r
            mass *= a if x else 1-a
        if mass:
            yield bits,mass


def schedules(mask,k,w,choose,t=0):
    n = len(mask)-t
    if not k or k==n:
        yield (int(k>0),)*n,F(1)
        return
    p = plan(w,choose(k,n-k,None if not t else mask[t-1]),1,n)
    cap = min(len(p),n-k+1)
    for i in range(1,cap+1):
        mass = p[i-1] if i<cap else sum(p[i-1:])
        end = i if mask[t+i-1] else min(cap,i+w-1)
        group = tuple(int(j==i) for j in range(1,end+1))
        for tail,v in schedules(mask,k-1,w,choose,t+end):
            yield group+tail,mass*v


def game(n,k,w,r,pi,c,choose):
    hit,wait = defaultdict(F),defaultdict(F)
    total = F(0)
    for mask,a in masks(n,r,pi):
        for bits,b in schedules(mask,k,w,choose):
            assert len(bits)==n and sum(bits)==k
            h = ()
            total += a*b
            for t,x in enumerate(bits):
                hit[h] += a*b*x
                h += ((x if mask[t] else None,bits[t+1-w] if t+1>=w else None),)
            wait[h[:-1]] += a*b*c
    assert total==1
    for h in sorted(hit,key=len,reverse=True):
        if h:
            wait[h[:-1]] += min(hit[h],wait[h])
    return min(hit[()],wait[()])


class Tests(unittest.TestCase):
    def test_exact_and_interval(self):
        pi,s = F(1,3),F(2,7)
        for n,k,w in [(6,2,2),(7,2,3),(5,3,2),(5,1,2)]:
            def q(a,b,bad):
                return bound(a,b,bad,s,n,k,w,pi)
            for r in (F(0),F(1,3),F(3,4),F(1)):
                actual = game(n,k,w,r,pi,s,lambda *_:s)/s
                self.assertTrue(q(r,r,True)<=actual<=q(r,r,False))
                self.assertTrue(q(r,r,False)-q(r,r,True)<F(1,10**16))
                self.assertTrue(q(F(0),F(1),True)<=actual<=q(F(0),F(1),False))

    def test_adaptive_actions(self):
        pi,c = F(1,3),F(3,8)
        menu = (c,F(2,7),F(1,5))
        used = set()
        for n,k,w in [(6,2,2),(7,2,2),(7,3,3),(6,3,2)]:
            record = {}
            lo = adapt.values(F(1,4),F(3,4),c,menu,n,k,w,pi,record)
            def choose(j,u,state):
                row = record[j,state]
                i = row[u] if u<len(row) else 0
                used.add(i)
                return menu[i]
            for r in (F(1,4),F(1,2),F(3,4)):
                actual = game(n,k,w,r,pi,c,choose)
                self.assertGreaterEqual(actual,lo)
                self.assertGreaterEqual(game(n,k,w,r,pi,c/2,choose),lo/2)
        self.assertGreater(len(used),1)

    def test_prefix_thinning(self):
        # A stopping rule depending on observed bits, with a different
        # probability of all releases at each possible stopping time.
        n = 5
        paths = list(masks(n,F(1,2),F(1,3)))
        weights = [sum(v for m,v in paths if all(m[:t])) for t in range(n)]
        for bits in product((0,1),repeat=n):
            stop = next((t for t in range(1,n) if bits[t-1]),n-1)
            actual = sum(v*weights[-1]/weights[stop] for m,v in paths if all(m[:stop]))
            self.assertEqual(actual,weights[-1])
        self.assertEqual(limits.ceiling(4,F(1),2,4,1),F(1,2))

    def test_matched_laws(self):
        slow = rho(10**6)
        mix = rho(6)/slow
        for bits,v in masks(2,rho(6),PI):
            self.assertEqual(v,mix*dict(masks(2,slow,PI))[bits]+
                             (1-mix)*dict(masks(2,F(0),PI))[bits])


if __name__=='__main__':
    unittest.main()
