"""Small mask enumeration, exact LP comparisons and audit checks."""
from fractions import Fraction as Q
import itertools as it
from math import comb
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import batches
import certificates
import flexible
import flexaudit
import terminal as t


class TerminalTests(unittest.TestCase):
    def test_masks(self):
        # Exhaust the six lower rows, joint lottery and every skip set.
        # The inspected high labels cannot affect the execution path.
        high,low = list(range(21)),list(range(21,27))
        for gamble in (False,True):
            for top in ([1]*21,[0,1,1]*7):
                for tail in it.product([0,1],repeat=6):
                    gold = top+list(tail)
                    cost = failure = Q(0)
                    for (u,j,d,k),p in t.plan(6,21,gamble):
                        unit = p/comb(6,u)
                        for skip in it.combinations(low,u):
                            calls = []
                            def read(i):
                                calls.append(i)
                                return gold[i]
                            out,paid = t._release([-5]*27,high,low,set(skip),(d,k),read)
                            self.assertEqual(paid,calls)
                            self.assertEqual(len(paid),len(set(paid)))
                            self.assertTrue(all(out[i]==gold[i] for i in paid))
                            self.assertTrue(all(y in (0,None) for i,y in enumerate(out)
                                                if i not in paid))
                            deferred = out.count(None)
                            self.assertIn(deferred,(0,16))
                            wrong = sum(y is not None and y!=x for y,x in zip(out,gold))
                            failure += unit*(wrong>(80-deferred)//20)
                            cost += unit*len(paid)
                    self.assertLessEqual(failure,Q(1,20))
                    self.assertEqual((cost,failure),t._cost(top,tail,gamble))

    def test_exact_floor(self):
        for w in (16,17,18,19,20,75,78,80):
            for sure in (False,True):
                row = flexible.solve(80,80,w,sure)
                expected = certificates.verify(row,True,sure)
                self.assertEqual(expected,t.perfect(80,w,not sure))

    def test_caps(self):
        caps = (Q(1),)*4+(Q(1,20),)
        for n in (71,40,18):
            caps = flexaudit.next_caps(n,caps,flexaudit.boundary(n,caps))
            for gamble in (True,False):
                for h in (0,15,16,19,60):
                    law = t.lottery(caps,h,gamble)
                    self.assertEqual(sum(law.values()),1)
                    for (d,k),p in law.items():
                        self.assertTrue(0<=d<=16 and 0<=k<=h-d and p>0)
                        if not gamble:
                            self.assertLessEqual(int(d>0)+k,4)
                    for j,cap in enumerate(caps,1):
                        self.assertLessEqual(sum(p for (d,k),p in law.items()
                                                 if int(d>0)+k>=j),cap)

    def test_callback(self):
        x = [-5]*80
        risk = list(range(80))
        for cutoff in (-1,15,100):
            for gamble in (False,True):
                for seed in range(10):
                    out,paid = t.audit(x,risk,lambda i:1,cutoff,gamble,random.Random(seed))
                    self.assertEqual(len(paid),sum(y==1 for y in out))
                    self.assertIn(out.count(None),(0,16))
        with self.assertRaises(ValueError):
            t.run(x,[0]*16,list(range(16,80)),lambda i:1)
        with self.assertRaises(ValueError):
            t.audit(x,risk,lambda i:None,100)


if __name__=='__main__':
    unittest.main()
