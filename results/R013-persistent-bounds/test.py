# SPDX-License-Identifier: Apache-2.0
"""Exact small public games and cross-checks for the optional accelerator."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest
import random

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bridge
import compute
import lower
from reviewer import Reviewer
from policy import plan
from bursts import immediate

FAST = '--fast' in sys.argv
if FAST:
    sys.argv.remove('--fast')


def schedules(mask,k,w,actions,used,t=0):
    n = len(mask)-t
    if not k or k==n:
        yield (int(k>0),)*n,F(1)
        return
    action = actions[k,n-k,mask[t-1] if t else None]
    choices = []
    if isinstance(action,tuple):
        used.add('group')
        p = plan(w,action[1],1,min(200,n-k+1))
        for i,mass in enumerate(p,1):
            end = i if mask[t+i-1] else min(len(p),i+w-1)
            choices.append((tuple(int(j==i) for j in range(1,end+1)),mass))
    else:
        used.add('single')
        choices = [((1,),action),((0,),1-action)]
    for bits,prob in choices:
        if prob:
            for tail,v in schedules(mask,k-sum(bits),w,actions,used,t+len(bits)):
                yield bits+tail,prob*v


def game(n,k,w,mean,c,actions,used):
    hit,wait = defaultdict(F),defaultdict(F)
    total = F(0)
    for mask in product((0,1),repeat=n):
        mass = F(1)
        for t,x in enumerate(mask):
            p = (F('.03') if not t else
                 1-F(1,mean) if mask[t-1] else F(3,97*mean))
            mass *= p if x else 1-p
        for bits,v in schedules(mask,k,w,actions,used):
            assert sum(bits)==k and len(bits)==n
            prob = mass*v
            total += prob
            h = ()
            for t,x in enumerate(bits):
                hit[h] += prob*x
                h += ((x if mask[t] else None,bits[t+1-w] if t+1>=w else None),)
            wait[h[:-1]] += prob*c
    assert total==1
    for h in sorted(hit,key=len,reverse=True):
        if h:
            wait[h[:-1]] += min(hit[h],wait[h])
    return min(hit[()],wait[()])


class Check(unittest.TestCase):
    def test_sampler(self):
        table = {}
        lower.solve(2,5,F('.31'),19,5,4,record=table,menu=[F('.33'),F('.29')])
        for seed in range(100):
            rng = random.Random(seed)
            for actions in (None,table):
                r = Reviewer(actions,rng,19,5,4)
                hits = 0
                for t in range(19):
                    hits += r.check()
                    r.finish((seed+t//3)%2)
                self.assertEqual(hits,5)
                with self.assertRaises(ValueError):
                    r.check()

    def test_public_actions(self):
        used = set()
        for n,k,w in [(6,2,3),(7,3,4),(7,2,3)]:
            c = F('.38')
            menu = [F('.4'),F('.32')]
            actions = {}
            v = lower.solve(2,5,c,n,k,w,record=actions,menu=menu)
            d = bridge.D
            p,a = d//2,3*d//485
            b = d//2**(w-2)
            hi = F(bridge.sweep(n,k,w,int(c*d),p,a,3*d//100,b),d)
            for m in (2,3,5):
                actual = game(n,k,w,m,c,actions,used)
                self.assertTrue(v<=actual<=hi,(v,actual,hi))
                self.assertGreaterEqual(game(n,k,w,m,c/2,actions,used),v/2)
        self.assertEqual(used,{'group','single'})

    def test_full_limit(self):
        d = bridge.D
        for n in range(3,14):
            for k in range(1,n):
                c = F('.37')
                v = bridge.sweep(n,k,3,int(c*d),d,0,d,d)
                self.assertTrue(0<=F(v,d)-immediate(n,k,c)<=F(n,d))

    def test_thinning(self):
        # Integrate the real indicator out. The next simulated chance is
        # constant even after conditioning on BOTH previous indicators.
        for mean in (3,5,8):
            for real,sim in [(0,0),(1,0),(1,1)]:
                q = 1-F(1,mean) if real else F(3,97*mean)
                target = F(2,3) if sim else F(3,97*8)
                self.assertTrue(0<=target/q<=1)
                self.assertEqual(q*(target/q),target)
        # Uniform bridge action at position i requires i prior successes.
        for gap in (1,3,46):
            p = F(3,4)
            self.assertEqual(sum(p**i*p**(gap-i)/gap for i in range(gap)),p**gap)

    @unittest.skipUnless(FAST,'pass --fast to check C#')
    def test_engines(self):
        with compute.engine(True) as fast:
            for n,k,w in [(9,4,3),(41,8,7),(250,13,48)]:
                for a,b in [(2,9),(100,110)]:
                    def pair(f):
                        return (bridge.upper(a,b,n,k,w,12,fast=f),
                                lower.solve(a,b,F('.08'),n,k,w,
                                            menu=[F('.09'),F('.07')],fast=f))
                    self.assertEqual(pair(None),pair(fast))


if __name__=='__main__':
    unittest.main()
