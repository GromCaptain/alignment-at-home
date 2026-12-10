"""Independent finite checks of the staged audit, without benchmark data."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import flexaudit as f


def outcomes(bits,stops):
    """Trace the coin tree on one ordered sequence, ignoring stored masses."""
    p = Q(1)
    for s in stops:
        if sum(bits[:s.t])==s.e:
            yield p*s.chance,s.t,s.e==0
            p *= 1-s.chance
    yield p,len(bits),False


class Audit(unittest.TestCase):
    def test_pairs(self):
        # Each pair of ordered strings is equally likely at fixed error totals.
        for n,m,limit,steps in [(4,4,0,24),(5,3,1,24),(5,3,3,24),
                                (2,1,4,24),(4,4,1,1)]:
            a,b = f.plan([n,m],limit,steps)
            costs,law = Counter(),{}
            for x in product((0,1),repeat=n):
                for y in product((0,1),repeat=m):
                    key = (sum(x),sum(y))
                    hist = law.setdefault(key,Counter())
                    for p,t,more in outcomes(x,a):
                        second = outcomes(y,b) if more else [(1,m,False)]
                        for q,u,_ in second:
                            v = p*q
                            hist[sum(x[t:])+sum(y[u:])] += v
                            costs[key] += v*(t+u)
            for (w,z),hist in law.items():
                total = comb(n,w)*comb(m,z)
                self.assertEqual(sum(hist.values()),total)
                self.assertLessEqual(20*sum(v for k,v in hist.items() if k>limit),total)
                reads,actual = f.evaluate([(n,w),(m,z)],limit,steps)
                self.assertEqual(reads,costs[w,z]/total)
                self.assertEqual(Counter(actual),Counter({k:v/total for k,v in hist.items()}))

    def test_all_totals(self):
        # Check each band constraint for every possible total, including
        # totals past the step cap and a final one-element band.
        caps = (Q(1),)*4+(Q(1,20),)
        for n in [299,28,13,16,1,7]:
            stops = f.boundary(n,caps)
            for s in stops:
                self.assertTrue(0<s.chance<=1)
            for w in range(n+1):
                for k,cap in enumerate(caps,1):
                    unsafe = sum(s.mass*comb(n-s.t,w-s.e) for s in stops if w-s.e>=k)
                    self.assertLessEqual(unsafe,cap*comb(n,w))
            caps = f.next_caps(n,caps,stops)

    def test_transfer(self):
        scores = [6,7,9,10,14,15]+[0]*72+[99,99]
        bands,defer = f.group(scores,[5]*79+[2],1)
        self.assertEqual(defer,[79])
        self.assertEqual([len(b) for b in bands],[73,2,2,1,1])
        self.assertEqual(bands[-1],[78])
        self.assertEqual(f.replay([0]*80,scores,[5]*80)[1][0],1)

    def test_callback(self):
        n = 120
        answers = [int(i%3==0) for i in range(n)]
        scores = [i//3 for i in range(n)]
        for d in (0,1,16):
            bands,defer = f.group(scores,answers,d)
            for seed in range(10):
                called = set()
                def read(i):
                    self.assertNotIn(i,called)
                    self.assertNotIn(i,defer)
                    called.add(i)
                    return answers[i]^(i%17==0)
                out,paid = f.audit(answers,bands,defer,read,random.Random(seed))
                self.assertEqual(paid,len(called))
                for i,x in enumerate(answers):
                    self.assertEqual(out[i],None if i in defer else x^(i in called and i%17==0))

    def test_reject(self):
        a = [0]*80
        with self.assertRaises(ValueError):
            f.audit(a,[range(80)],[],lambda i:None)
        for bands,defer in [([range(79)],[]),([range(80)],[0]),
                            ([range(63)],range(63,80)),([[],range(80)],[])]:
            with self.assertRaises(ValueError):
                f.audit(a,bands,defer,lambda i:self.fail('read before validation'))
        with self.assertRaises(ValueError):
            f.group([101]*80,a)


if __name__=='__main__':
    unittest.main()
